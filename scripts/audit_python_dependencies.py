#!/usr/bin/env python3
"""Build a non-executing Python import/dependency and security-triage inventory."""
from __future__ import annotations

import argparse
import ast
import configparser
import shlex
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path

STDLIB = set(getattr(sys, "stdlib_module_names", ()))
REQ_NAME = re.compile(r"^\s*([A-Za-z0-9_.-]+)")
DYNAMIC_IMPORTS = {"__import__", "importlib.import_module"}
RISKY_CALLS = {
    "eval": "dynamic_code_execution",
    "exec": "dynamic_code_execution",
    "os.system": "shell_execution",
    "os.popen": "process_execution",
    "subprocess.run": "process_execution",
    "subprocess.Popen": "process_execution",
    "subprocess.call": "process_execution",
    "pickle.load": "unsafe_deserialization",
    "pickle.loads": "unsafe_deserialization",
    "yaml.load": "yaml_deserialization_review",
    "shutil.rmtree": "recursive_deletion",
    "os.remove": "file_deletion",
    "os.unlink": "file_deletion",
    "os.replace": "file_replacement",
    "os.rename": "file_move_or_rename",
    "pathlib.Path.unlink": "file_deletion",
    "pathlib.Path.rmdir": "directory_deletion",
    "pathlib.Path.write_text": "file_write",
    "pathlib.Path.write_bytes": "file_write",
    "write_text": "file_write",
    "write_bytes": "file_write",
    "unlink": "file_deletion",
    "rmdir": "directory_deletion",
    "pathlib.Path.open": "file_access_review",
    "shutil.copy": "file_copy",
    "shutil.copy2": "file_copy",
    "shutil.move": "file_move_or_rename",
    "requests.get": "network_access",
    "requests.post": "network_access",
    "urllib.request.urlopen": "network_access",
    "socket.socket": "network_socket",
    "zipfile.ZipFile": "archive_handling",
    "tarfile.open": "archive_handling",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dotted_name(node: ast.AST) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def module_for(path: Path, root: Path) -> str:
    relative = path.relative_to(root).with_suffix("")
    parts = list(relative.parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def module_index(files: list[Path], root: Path) -> set[str]:
    names = {module_for(path, root) for path in files}
    return names | {name.split(".", 1)[0] for name in names if name}


def resolve_import(node: ast.Import | ast.ImportFrom, current_module: str, modules: set[str]) -> list[tuple[str, int]]:
    if isinstance(node, ast.Import):
        return [(alias.name, node.lineno) for alias in node.names]
    if node.level:
        package = current_module.rpartition(".")[0]
        if not package and node.level == 1:
            package = current_module
        dots = "." * node.level
        try:
            import importlib.util
            base = importlib.util.resolve_name(dots + (node.module or ""), package)
        except (ImportError, ValueError):
            base = dots + (node.module or "")
    else:
        base = node.module or ""
    names = [base] if base else []
    if isinstance(node, ast.ImportFrom):
        for alias in node.names:
            if alias.name == "*":
                continue
            candidate = f"{base}.{alias.name}" if base else alias.name
            # A from-import name is a module edge only when that module exists
            # in the scanned source tree; otherwise it may be an attribute.
            if candidate in modules:
                names.append(candidate)
    return [(name, node.lineno) for name in names if name]


def local_module_name(name: str, modules: set[str]) -> str | None:
    """Resolve both package-qualified imports and bare imports from source subdirectories."""
    if name in modules:
        return name
    matches = sorted(module for module in modules if module.endswith("." + name))
    return matches[0] if len(matches) == 1 else None


def classify(name: str, modules: set[str]) -> str:
    top = name.split(".", 1)[0]
    if top in STDLIB:
        return "stdlib"
    if local_module_name(name, modules) is not None:
        return "local"
    return "third_party_or_unresolved"


def analyze_file(path: Path, root: Path, modules: set[str]) -> dict:
    rel = path.relative_to(root).as_posix()
    record = {"path": rel, "sha256": sha256(path), "module": module_for(path, root),
              "imports": [], "dynamic_imports": [], "risk_calls": [], "parse_error": None}
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=rel)
    except (OSError, UnicodeError, SyntaxError) as exc:
        record["parse_error"] = f"{type(exc).__name__}: {exc}"
        return record

    aliases = {}
    for item in ast.walk(tree):
        if isinstance(item, ast.Import):
            for alias in item.names:
                aliases[alias.asname or alias.name.split(".", 1)[0]] = alias.name if alias.asname else alias.name.split(".", 1)[0]
        elif isinstance(item, ast.ImportFrom):
            for alias in item.names:
                aliases[alias.asname or alias.name] = f"{item.module}.{alias.name}" if item.module else alias.name

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for name, line in resolve_import(node, record["module"], modules):
                local_name = local_module_name(name, modules)
                record["imports"].append({
                    "name": local_name or name,
                    "kind": classify(name, modules),
                    "line": line,
                })
        elif isinstance(node, ast.Call):
            name = dotted_name(node.func)
            head, separator, tail = name.partition(".")
            if head in aliases:
                name = aliases[head] + (separator + tail if separator else "")
            if name in DYNAMIC_IMPORTS:
                arg = node.args[0] if node.args else None
                value = arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else None
                record["dynamic_imports"].append({"call": name, "literal_name": value, "line": node.lineno})
            if name in RISKY_CALLS:
                record["risk_calls"].append({"call": name, "category": RISKY_CALLS[name], "line": node.lineno})
            if name == "open":
                mode_node = node.args[1] if len(node.args) > 1 else next((item.value for item in node.keywords if item.arg == "mode"), None)
                mode = mode_node.value if isinstance(mode_node, ast.Constant) and isinstance(mode_node.value, str) else None
                if mode and any(flag in mode for flag in ("w", "a", "x", "+")):
                    record["risk_calls"].append({"call": name, "category": "file_write", "line": node.lineno})

    for key in ("imports", "dynamic_imports", "risk_calls"):
        record[key].sort(key=lambda item: (item.get("line", 0), item.get("name", item.get("call", ""))))
    return record


def declared_dependencies(root: Path) -> tuple[list[dict], list[dict]]:
    found = {}
    errors = []
    visited: set[Path] = set()

    def add_declaration(declaration: str, source: str, line_no=None, group=None):
        stripped = declaration.strip()
        if not stripped or stripped.startswith("#"):
            return
        match = REQ_NAME.match(stripped)
        if not match:
            errors.append({"source": source, "line": line_no, "error": f"unsupported dependency declaration: {stripped}"})
            return
        name = match.group(1)
        key = (name.lower().replace("_", "-"), source, line_no if line_no is not None else str(group))
        item = {"name": name, "source": source, "declaration": stripped}
        if line_no is not None:
            item["line"] = line_no
        if group is not None:
            item["group"] = group
        found[key] = item

    def parse_requirements(path: Path, active: set[Path]):
        try:
            relative = path.relative_to(root).as_posix()
        except ValueError:
            errors.append({"source": str(path), "error": "nested requirements include escapes repository root"})
            return
        cursor = root
        for part in Path(relative).parts:
            cursor = cursor / part
            if cursor.is_symlink():
                errors.append({"source": relative, "error": "symlinked dependency manifest skipped"})
                return
        resolved = path.resolve()
        try:
            resolved.relative_to(root)
        except ValueError:
            errors.append({"source": relative, "error": "dependency manifest escapes repository root"})
            return
        if resolved in active:
            errors.append({"source": relative, "error": "cyclic requirements include detected"})
            return
        if resolved in visited:
            return
        if not resolved.is_file():
            errors.append({"source": relative, "error": "included requirements file does not exist"})
            return
        try:
            lines = resolved.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            errors.append({"source": relative, "error": f"{type(exc).__name__}: {exc}"})
            return
        visited.add(resolved)
        active.add(resolved)
        try:
            for line_no, line in enumerate(lines, 1):
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                try:
                    tokens = shlex.split(stripped, comments=True)
                except ValueError as exc:
                    errors.append({"source": relative, "line": line_no, "error": f"invalid requirement syntax: {exc}"})
                    continue
                if not tokens:
                    continue
                option = tokens[0]
                include = None
                if option in {"-r", "--requirement", "-c", "--constraint"}:
                    include = tokens[1] if len(tokens) > 1 else None
                elif option.startswith("--requirement=") or option.startswith("--constraint="):
                    include = option.split("=", 1)[1]
                elif option.startswith("-r") and len(option) > 2:
                    include = option[2:]
                elif option.startswith("-c") and len(option) > 2:
                    include = option[2:]
                if include is not None:
                    include_path = resolved.parent / include
                    parse_requirements(include_path, active)
                    continue
                if option.startswith("-"):
                    if option in {"-e", "--editable"} or "://" in option:
                        errors.append({"source": relative, "line": line_no, "error": f"editable or remote requirement needs manual review: {stripped}"})
                    continue
                add_declaration(stripped, relative, line_no=line_no)
        finally:
            active.remove(resolved)

    for path in sorted(root.rglob("requirements*.txt")):
        if any(part.startswith(".") for part in path.relative_to(root).parts):
            continue
        parse_requirements(path, set())

    setup_cfg = root / "setup.cfg"
    if setup_cfg.is_symlink():
        errors.append({"source": "setup.cfg", "error": "symlinked dependency manifest skipped"})
    elif setup_cfg.is_file():
        try:
            parser = configparser.ConfigParser()
            parser.read_string(setup_cfg.read_text(encoding="utf-8"))
            options = parser["options"] if parser.has_section("options") else {}
            for declaration in str(options.get("install_requires", "")).splitlines():
                add_declaration(declaration, "setup.cfg", group="runtime")
            extras = parser["options.extras_require"] if parser.has_section("options.extras_require") else {}
            for group, declarations in extras.items():
                for declaration in declarations.splitlines():
                    add_declaration(declaration, "setup.cfg", group=f"optional:{group}")
        except (OSError, UnicodeError, configparser.Error) as exc:
            errors.append({"source": "setup.cfg", "error": f"{type(exc).__name__}: {exc}"})

    pyproject = root / "pyproject.toml"
    if pyproject.is_symlink():
        errors.append({"source": "pyproject.toml", "error": "symlinked dependency manifest skipped"})
    elif pyproject.is_file():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            project = data.get("project", {})
            groups = {"runtime": project.get("dependencies", [])}
            groups.update({f"optional:{key}": values for key, values in project.get("optional-dependencies", {}).items()})
            for group, values in groups.items():
                for declaration in values:
                    add_declaration(declaration, "pyproject.toml", group=group)

            poetry = data.get("tool", {}).get("poetry", {})
            poetry_groups = {"poetry:runtime": poetry.get("dependencies", {})}
            poetry_groups.update({
                f"poetry:{group_name}": group_data.get("dependencies", {})
                for group_name, group_data in poetry.get("group", {}).items()
            })
            for group, dependencies in poetry_groups.items():
                for name, value in dependencies.items():
                    if name.lower() == "python":
                        continue
                    version = value.get("version", "") if isinstance(value, dict) else value
                    add_declaration(f"{name} {version}".strip(), "pyproject.toml", group=group)

            pdm = data.get("tool", {}).get("pdm", {})
            pdm_groups = {"pdm:runtime": pdm.get("dependencies", {})}
            pdm_groups.update({f"pdm:optional:{name}": values for name, values in pdm.get("optional-dependencies", {}).items()})
            pdm_groups.update({f"pdm:dev:{name}": values for name, values in pdm.get("dev-dependencies", {}).items()})
            for group, dependencies in pdm_groups.items():
                if isinstance(dependencies, list):
                    for declaration in dependencies:
                        add_declaration(declaration, "pyproject.toml", group=group)
                elif isinstance(dependencies, dict):
                    for name, value in dependencies.items():
                        version = value.get("version", "") if isinstance(value, dict) else value
                        add_declaration(f"{name} {version}".strip(), "pyproject.toml", group=group)
        except (OSError, UnicodeError, tomllib.TOMLDecodeError, AttributeError, TypeError) as exc:
            errors.append({"source": "pyproject.toml", "error": f"{type(exc).__name__}: {exc}"})
    return (
        sorted(found.values(), key=lambda item: (item["name"].lower(), item["source"], str(item.get("line", item.get("group", ""))))),
        errors,
    )


def resolved_lock_packages(root: Path) -> tuple[list[dict], list[dict]]:
    packages = []
    errors = []
    lock_names = {"poetry.lock", "pdm.lock", "uv.lock", "Pipfile.lock"}
    for path in sorted(item for item in root.rglob("*") if item.is_file() and item.name in lock_names):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            errors.append({"source": relative, "error": "symlinked lockfile skipped"})
            continue
        try:
            raw = path.read_bytes()
            if path.name == "Pipfile.lock":
                data = json.loads(raw.decode("utf-8"))
                groups = {key: data.get(key, {}) for key in ("default", "develop")}
                for group, values in groups.items():
                    for name, details in values.items():
                        version = details.get("version") if isinstance(details, dict) else None
                        packages.append({
                            "name": name, "version": version, "group": group,
                            "source": relative, "lockfile_sha256": hashlib.sha256(raw).hexdigest()
                        })
            else:
                data = tomllib.loads(raw.decode("utf-8"))
                entries = data.get("package", [])
                if not isinstance(entries, list):
                    raise ValueError("lockfile package table must be an array")
                for entry in entries:
                    if not isinstance(entry, dict) or not entry.get("name") or not entry.get("version"):
                        continue
                    packages.append({
                        "name": entry["name"], "version": entry["version"],
                        "source": relative, "lockfile_sha256": hashlib.sha256(raw).hexdigest()
                    })
        except (OSError, UnicodeError, json.JSONDecodeError, tomllib.TOMLDecodeError, ValueError) as exc:
            errors.append({"source": relative, "error": f"{type(exc).__name__}: {exc}"})
    return (
        sorted(packages, key=lambda item: (item["source"], item["name"].lower(), str(item.get("version", "")))),
        errors,
    )


def audit(root: Path, repository: str, commit: str) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f"source root is not a directory: {root}")
    files, symlinks = [], []
    for path in sorted(root.rglob("*.py")):
        if path.is_symlink():
            symlinks.append(path.relative_to(root).as_posix())
        elif path.is_file():
            files.append(path)
    modules = module_index(files, root)
    records = [analyze_file(path, root, modules) for path in files]
    graph = {record["module"]: sorted({item["name"] for item in record["imports"] if item["kind"] == "local"}) for record in records}

    def closure(start: str) -> list[str]:
        seen, pending = set(), list(graph.get(start, []))
        while pending:
            item = pending.pop()
            if item in seen:
                continue
            seen.add(item)
            pending.extend(graph.get(item, []))
        seen.discard(start)
        return sorted(seen)

    for record in records:
        record["local_dependency_closure"] = closure(record["module"])
    dependencies, dependency_errors = declared_dependencies(root)
    locked_packages, lockfile_errors = resolved_lock_packages(root)
    lockfile_paths = sorted(
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.name in {"poetry.lock", "pdm.lock", "uv.lock", "Pipfile.lock"}
    )
    python_inventory = "\n".join(f"{item['path']}\0{item['sha256']}" for item in records).encode("utf-8")
    return {
        "schema_version": "1.2", "repository": repository, "commit": commit,
        "python_source_inventory_sha256": hashlib.sha256(python_inventory).hexdigest(),
        "method": "Python AST static analysis; source files are never imported or executed",
        "summary": {
            "python_files": len(records),
            "parse_errors": sum(bool(item["parse_error"]) for item in records),
            "dynamic_import_sites": sum(len(item["dynamic_imports"]) for item in records),
            "risk_call_sites": sum(len(item["risk_calls"]) for item in records),
            "symlinked_python_paths_skipped": len(symlinks),
            "dependency_manifest_errors": len(dependency_errors),
            "lockfiles_detected": len(lockfile_paths),
            "lockfile_errors": len(lockfile_errors),
        },
        "declared_dependencies": dependencies,
        "resolved_lock_packages": locked_packages,
        "lockfiles": lockfile_paths,
        "dependency_manifest_errors": dependency_errors,
        "lockfile_errors": lockfile_errors,
        "symlinked_python_paths_skipped": symlinks,
        "files": records,
        "limitations": [
            "Static imports do not prove runtime reachability or complete dependency closure.",
            "Dynamic imports, plugin loading, generated code and environment-dependent imports may be unresolved.",
            "third_party_or_unresolved is a conservative classification, not proof that a package is installable from PyPI.",
            "Risk-call findings require manual review; absence of findings is not a security certification.",
            "Nested requirements includes, setup.cfg, PEP 621, Poetry/PDM declarations and Poetry/PDM/uv/Pipenv lockfiles are inventoried; environment markers and extras are not resolved for a specific target environment.",
            "Declared and locked dependency metadata is inventoried, not installed or vulnerability-scanned.",
        ],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Local checkout or extracted source snapshot")
    parser.add_argument("--repository", required=True, help="Immutable source repository identifier")
    parser.add_argument("--commit", required=True, help="Immutable source commit SHA")
    parser.add_argument("--output", required=True, help="Output JSON path")
    parser.add_argument("--strict-parse", action="store_true", help="Return non-zero if any Python file fails to parse")
    parser.add_argument("--strict-manifests", action="store_true", help="Return non-zero if a supported dependency manifest or lockfile cannot be read or parsed")
    args = parser.parse_args(argv)
    try:
        result = audit(Path(args.root), args.repository, args.commit)
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"PASS: inventoried {result['summary']['python_files']} Python files; "
              f"{result['summary']['dynamic_import_sites']} dynamic import site(s), "
              f"{result['summary']['risk_call_sites']} risk call site(s)")
        if args.strict_parse and result["summary"]["parse_errors"]:
            return 1
        if args.strict_manifests and (result["summary"]["dependency_manifest_errors"] or result["summary"]["lockfile_errors"]):
            return 1
        return 0
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
