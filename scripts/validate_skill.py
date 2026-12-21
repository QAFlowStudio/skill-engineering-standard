#!/usr/bin/env python3
"""Conservative static checks for a Skill tree; not behavior certification."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

import yaml

FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
LINK = re.compile(r"!?(?:\[[^\]]*\])\((<[^>]+>|[^)]+)\)")
RUNTIME_DIRS = ("references", "scripts", "assets", "schemas", "templates")


def _path_has_symlink(path: Path, root: Path) -> bool:
    try:
        relative = path.relative_to(root)
    except ValueError:
        return True
    cursor = root
    if cursor.is_symlink():
        return True
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            return True
    return False


def _markdown_files(root: Path) -> list[Path]:
    files = [root / "SKILL.md"]
    for name in RUNTIME_DIRS:
        folder = root / name
        if folder.is_dir():
            files.extend(folder.rglob("*.md"))
    return sorted(set(path for path in files if path.is_file()))


def validate(root: Path) -> list[str]:
    root = Path(root).resolve()
    errors: list[str] = []
    entry = root / "SKILL.md"
    if not entry.is_file() or entry.is_symlink():
        return ["Missing required entrypoint: SKILL.md"]

    text = entry.read_text(encoding="utf-8")
    match = FRONT.match(text)
    if not match:
        errors.append("SKILL.md must start with YAML frontmatter delimited by ---")
    else:
        try:
            data = yaml.safe_load(match.group(1))
            if not isinstance(data, dict):
                errors.append("SKILL.md frontmatter must be a YAML mapping")
            else:
                for key in ("name", "description"):
                    if not isinstance(data.get(key), str) or not data[key].strip():
                        errors.append(f"SKILL.md frontmatter '{key}' must be a non-empty string")
        except yaml.YAMLError as exc:
            errors.append(f"Invalid YAML frontmatter: {exc}")

    for name in RUNTIME_DIRS:
        path = root / name
        if path.exists() and not path.is_dir():
            errors.append(f"{name} must be a directory when present")
        if path.is_symlink():
            errors.append(f"{name} must not be a symlink")

    for document in _markdown_files(root):
        if _path_has_symlink(document, root):
            errors.append(f"Markdown resource must not be a symlink: {document.relative_to(root)}")
            continue
        source = document.read_text(encoding="utf-8")
        for raw in LINK.findall(source):
            target = raw.strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            decoded_target = unquote(target.split("#", 1)[0].split("?", 1)[0])
            portable_target = decoded_target.replace("\\", "/")
            # urlsplit treats a Windows drive letter as a URI scheme; reject it first.
            if portable_target.startswith("/") or re.match(r"^[A-Za-z]:", portable_target):
                errors.append(f"Unsafe absolute/cross-platform reference in {document.relative_to(root)}: {target}")
                continue
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            decoded = unquote(parsed.path)
            portable = decoded.replace("\\", "/")
            parts = PurePosixPath(portable).parts
            candidate = document.parent.joinpath(*parts)
            if _path_has_symlink(candidate, root):
                errors.append(f"Local reference traverses a symlink in {document.relative_to(root)}: {target}")
                continue
            resolved = candidate.resolve()
            try:
                resolved.relative_to(root)
            except ValueError:
                errors.append(f"Local reference escapes repository in {document.relative_to(root)}: {target}")
                continue
            if not candidate.exists():
                errors.append(f"Broken local reference in {document.relative_to(root)}: {target}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    root = Path(parser.parse_args().path).resolve()
    if not root.is_dir():
        print(f"ERROR: not a directory: {root}", file=sys.stderr)
        return 2
    errors = validate(root)
    if errors:
        print("\n".join("FAIL: " + error for error in errors))
        return 1
    print("PASS: Skill structure and Markdown local references across runtime resources")
    print("NOTE: this does not evaluate agent behavior or certify maturity")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
