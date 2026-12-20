import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts" / "audit_python_dependencies.py"
spec = importlib.util.spec_from_file_location("audit_python_dependencies", MODULE)
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_classifies_stdlib_local_and_third_party_imports(tmp_path):
    write(tmp_path / "pkg/__init__.py", "")
    write(tmp_path / "pkg/core.py", "import json\nimport requests\nfrom pkg import helper\n")
    write(tmp_path / "pkg/helper.py", "VALUE = 1\n")
    result = audit_module.audit(tmp_path, "example/repo", "a" * 40)
    record = next(item for item in result["files"] if item["path"] == "pkg/core.py")
    kinds = {(item["name"], item["kind"]) for item in record["imports"]}
    assert ("json", "stdlib") in kinds
    assert ("requests", "third_party_or_unresolved") in kinds
    assert ("pkg.helper", "local") in kinds
    assert "pkg.helper" in record["local_dependency_closure"]


def test_resolves_bare_imports_from_scripts_directory_as_local(tmp_path):
    write(tmp_path / "scripts/design_validation.py", "VALUE = 1\n")
    write(tmp_path / "scripts/case_contract.py", "import design_validation\n")
    result = audit_module.audit(tmp_path, "example/repo", "b" * 40)
    record = next(item for item in result["files"] if item["path"] == "scripts/case_contract.py")
    assert {"name": "scripts.design_validation", "kind": "local", "line": 1} in record["imports"]
    assert record["local_dependency_closure"] == ["scripts.design_validation"]


def test_does_not_guess_ambiguous_bare_local_module_names(tmp_path):
    write(tmp_path / "scripts/shared.py", "VALUE = 'scripts'\n")
    write(tmp_path / "plugins/shared.py", "VALUE = 'plugins'\n")
    write(tmp_path / "consumer.py", "import shared\n")
    result = audit_module.audit(tmp_path, "example/repo", "c" * 40)
    record = next(item for item in result["files"] if item["path"] == "consumer.py")
    assert {"name": "shared", "kind": "third_party_or_unresolved", "line": 1} in record["imports"]
    assert record["local_dependency_closure"] == []


def test_resolves_relative_import_and_dependency_closure(tmp_path):
    write(tmp_path / "pkg/__init__.py", "")
    write(tmp_path / "pkg/a.py", "from . import b\n")
    write(tmp_path / "pkg/b.py", "from . import c\n")
    write(tmp_path / "pkg/c.py", "VALUE = 1\n")
    result = audit_module.audit(tmp_path, "example/repo", "b" * 40)
    record = next(item for item in result["files"] if item["path"] == "pkg/a.py")
    assert record["local_dependency_closure"] == ["pkg", "pkg.b", "pkg.c"]


def test_reports_dynamic_imports_and_risky_calls_without_execution(tmp_path):
    write(tmp_path / "unsafe.py", "import importlib, os, subprocess\n"
          "plugin = importlib.import_module(name)\n"
          "os.system('echo not executed')\n"
          "subprocess.Popen(['echo', 'not executed'])\n")
    result = audit_module.audit(tmp_path, "example/repo", "c" * 40)
    record = result["files"][0]
    assert record["dynamic_imports"] == [{"call": "importlib.import_module", "literal_name": None, "line": 2}]
    categories = {item["category"] for item in record["risk_calls"]}
    assert categories == {"shell_execution", "process_execution"}


def test_records_file_write_calls_and_parse_errors(tmp_path):
    write(tmp_path / "broken.py", "def broken(:\n    pass\n")
    result = audit_module.audit(tmp_path, "example/repo", "d" * 40)
    record = result["files"][0]
    assert len(record["sha256"]) == 64
    assert record["parse_error"].startswith("SyntaxError:")
    assert result["summary"]["parse_errors"] == 1


def test_inventories_requirements_and_pyproject_declarations(tmp_path):
    write(tmp_path / "requirements-dev.txt", "jsonschema>=4.21,<5\npytest==8.2\n# comment\n")
    write(tmp_path / "pyproject.toml", "[project]\ndependencies = ['requests>=2']\n[project.optional-dependencies]\ntest = ['pytest>=8']\n")
    result = audit_module.audit(tmp_path, "example/repo", "e" * 40)
    names = {item["name"].lower() for item in result["declared_dependencies"]}
    assert names == {"jsonschema", "pytest", "requests"}


def test_skips_symlinked_python_files(tmp_path):
    target = tmp_path / "outside.py"
    write(target, "import os\n")
    root = tmp_path / "source"
    root.mkdir()
    (root / "linked.py").symlink_to(target)
    result = audit_module.audit(root, "example/repo", "f" * 40)
    assert result["files"] == []
    assert result["symlinked_python_paths_skipped"] == ["linked.py"]


def test_skips_symlinked_dependency_manifests_without_reading_targets(tmp_path):
    outside_requirements = tmp_path / "outside-requirements.txt"
    outside_pyproject = tmp_path / "outside-pyproject.toml"
    write(outside_requirements, "requests>=2\n")
    write(outside_pyproject, "[project]\ndependencies = ['dangerous-package']\n")
    (tmp_path / "requirements-external.txt").symlink_to(outside_requirements)
    (tmp_path / "pyproject.toml").symlink_to(outside_pyproject)

    result = audit_module.audit(tmp_path, "example/repo", "a" * 40)

    assert result["declared_dependencies"] == []
    assert result["summary"]["dependency_manifest_errors"] == 2
    assert {item["source"] for item in result["dependency_manifest_errors"]} == {
        "requirements-external.txt", "pyproject.toml"
    }


def test_normalizes_import_aliases_for_risk_and_dynamic_calls(tmp_path):
    write(tmp_path / "aliased.py", "import subprocess as proc\n"
          "import importlib as loader\n"
          "from os import system as run\n"
          "loader.import_module('extension')\n"
          "proc.run(['true'])\n"
          "run('true')\n")
    result = audit_module.audit(tmp_path, "example/repo", "1" * 40)
    record = result["files"][0]
    assert record["dynamic_imports"][0]["literal_name"] == "extension"
    assert {item["category"] for item in record["risk_calls"]} == {"process_execution", "shell_execution"}


def test_from_imported_function_is_not_misreported_as_a_module(tmp_path):
    write(tmp_path / "pkg/__init__.py", "")
    write(tmp_path / "pkg/mod.py", "def exported_function():\n    return None\n")
    write(tmp_path / "pkg/consumer.py", "from pkg.mod import exported_function\n")
    result = audit_module.audit(tmp_path, "example/repo", "2" * 40)
    record = next(item for item in result["files"] if item["path"] == "pkg/consumer.py")
    assert record["local_dependency_closure"] == ["pkg.mod"]


def test_reports_malformed_dependency_manifest_and_inventory_hash(tmp_path):
    write(tmp_path / "pkg.py", "VALUE = 1\n")
    write(tmp_path / "pyproject.toml", "[project\n")
    first = audit_module.audit(tmp_path, "example/repo", "3" * 40)
    assert first["summary"]["dependency_manifest_errors"] == 1
    assert first["dependency_manifest_errors"][0]["source"] == "pyproject.toml"
    original_hash = first["python_source_inventory_sha256"]
    write(tmp_path / "pkg.py", "VALUE = 2\n")
    second = audit_module.audit(tmp_path, "example/repo", "3" * 40)
    assert second["python_source_inventory_sha256"] != original_hash


def test_scanner_does_not_execute_scanned_python_files(tmp_path):
    marker = tmp_path / "executed.txt"
    write(tmp_path / "danger.py", f"from pathlib import Path\nPath({str(marker)!r}).write_text('executed')\n")
    audit_module.audit(tmp_path, "example/repo", "4" * 40)
    assert not marker.exists()


def test_strict_manifest_mode_fails_for_malformed_pyproject(tmp_path, capsys):
    write(tmp_path / "pyproject.toml", "[project\n")
    output = tmp_path / "report.json"
    result = audit_module.main([
        "--root", str(tmp_path), "--repository", "example/repo",
        "--commit", "5" * 40, "--output", str(output), "--strict-manifests",
    ])
    assert result == 1
    assert output.is_file()

def test_follows_nested_requirements_includes(tmp_path):
    write(tmp_path / "requirements.txt", "-r sub/base.txt\\n")
    write(tmp_path / "sub/base.txt", "requests>=2\\n-r extras.txt\\n")
    write(tmp_path / "sub/extras.txt", "PyYAML>=6\\n")
    result = audit_module.audit(tmp_path, "example/repo", "6" * 40)
    dependencies = {(item["name"], item["source"]) for item in result["declared_dependencies"]}
    assert ("requests", "sub/base.txt") in dependencies
    assert ("PyYAML", "sub/extras.txt") in dependencies
    assert result["summary"]["dependency_manifest_errors"] == 0

def test_reports_cyclic_and_escaping_requirements_includes(tmp_path):
    write(tmp_path / "requirements.txt", "-r sub/a.txt\\n")
    write(tmp_path / "sub/a.txt", "-r b.txt\\n")
    write(tmp_path / "sub/b.txt", "-r a.txt\\n-r ../../outside.txt\\n")
    result = audit_module.audit(tmp_path, "example/repo", "7" * 40)
    messages = [item["error"] for item in result["dependency_manifest_errors"]]
    assert any("cyclic requirements include" in message for message in messages)
    assert any("escapes repository root" in message for message in messages)

def test_rejects_symlinked_nested_requirements_include(tmp_path):
    write(tmp_path / "requirements.txt", "-r nested/linked.txt\\n")
    write(tmp_path / "outside.txt", "requests>=2\\n")
    (tmp_path / "nested").mkdir()
    try:
        (tmp_path / "nested/linked.txt").symlink_to(tmp_path / "outside.txt")
    except OSError:
        return
    result = audit_module.audit(tmp_path, "example/repo", "8" * 40)
    assert result["declared_dependencies"] == []
    assert any("symlinked dependency manifest skipped" in item["error"] for item in result["dependency_manifest_errors"])

def test_inventories_setup_cfg_poetry_and_pdm_declarations(tmp_path):
    write(tmp_path / "setup.cfg", "[options]\\ninstall_requires =\\n    requests>=2\\n    PyYAML>=6\\n\\n[options.extras_require]\\ntest =\\n    pytest>=8\\n")
    write(tmp_path / "pyproject.toml", "[tool.poetry.dependencies]\\npython = '^3.12'\\nhttpx = '^0.27'\\n[tool.poetry.group.dev.dependencies]\\nruff = '^0.5'\\n[tool.pdm.dependencies]\\nrich = '>=13'\\n[tool.pdm.dev-dependencies]\\ntest = ['coverage>=7']\\n")
    result = audit_module.audit(tmp_path, "example/repo", "9" * 40)
    names = {item["name"].lower() for item in result["declared_dependencies"]}
    assert {"requests", "pyyaml", "pytest", "httpx", "ruff", "rich", "coverage"}.issubset(names)

def test_inventories_locked_versions_from_poetry_uv_and_pipenv(tmp_path):
    write(tmp_path / "poetry.lock", '[[package]]\\nname = "requests"\\nversion = "2.32.0"\\n')
    write(tmp_path / "uv.lock", '[[package]]\\nname = "httpx"\\nversion = "0.27.2"\\n')
    write(tmp_path / "Pipfile.lock", json.dumps({
        "default": {"pyyaml": {"version": "==6.0.2"}},
        "develop": {"pytest": {"version": "==8.3.0"}}
    }))
    result = audit_module.audit(tmp_path, "example/repo", "a" * 40)
    locked = {(item["name"].lower(), item.get("version")) for item in result["resolved_lock_packages"]}
    assert ("requests", "2.32.0") in locked
    assert ("httpx", "0.27.2") in locked
    assert ("pyyaml", "==6.0.2") in locked
    assert ("pytest", "==8.3.0") in locked
    assert result["summary"]["lockfile_errors"] == 0

def test_reports_malformed_lockfile(tmp_path):
    write(tmp_path / "uv.lock", "[[package]\\nname = ")
    result = audit_module.audit(tmp_path, "example/repo", "b" * 40)
    assert result["summary"]["lockfile_errors"] == 1
    assert result["lockfile_errors"][0]["source"] == "uv.lock"

def test_strict_manifest_mode_fails_for_malformed_lockfile(tmp_path, capsys):
    write(tmp_path / "uv.lock", "[[package]\\nname = ")
    output = tmp_path / "report.json"
    result = audit_module.main([
        "--root", str(tmp_path), "--repository", "example/repo",
        "--commit", "c" * 40, "--output", str(output), "--strict-manifests",
    ])
    assert result == 1
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["summary"]["lockfile_errors"] == 1
