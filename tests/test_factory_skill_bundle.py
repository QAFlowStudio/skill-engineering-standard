from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=cwd or ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_factory_bundle_is_self_contained_and_host_packagable(tmp_path: Path) -> None:
    bundle = tmp_path / "skill-engineering-factory"
    built = run("scripts/build_factory_skill.py", "--output", str(bundle))
    assert built.returncode == 0, built.stdout + built.stderr
    assert (bundle / "SKILL.md").is_file()
    assert (bundle / "skill-manifest.json").is_file()
    assert (bundle / "requirements.txt").is_file()
    assert (bundle / "agents/openai.yaml").is_file()

    required = [
        "scripts/factory.py",
        "scripts/generate_skill.py",
        "scripts/package_skill.py",
        "scripts/validate_schemas.py",
        "scripts/validate_skill.py",
        "scripts/capability_boundaries.py",
        "schemas/factory-request.schema.json",
        "schemas/skill-manifest.schema.json",
        "templates/factory-request.json",
        "assets/registry.json",
        "references/standard/factory.md",
        "references/standard/factory-task-lifecycle.md",
        "references/rubrics/L0-L5-maturity-model.md",
        "references/evals/real-agent-execution-runbook.md",
    ]
    for relative in required:
        assert (bundle / relative).is_file(), relative

    assert not (bundle / "tests").exists()
    assert not (bundle / ".github").exists()
    assert not (bundle / "README.md").exists()

    # The bundle relocates repository references; every Markdown local link must
    # resolve from its installed location, not merely from the source repository.
    link_check = run(str(bundle / "scripts/validate_skill.py"), str(bundle))
    assert link_check.returncode == 0, link_check.stdout + link_check.stderr

    schema_check = run(str(bundle / "scripts/validate_schemas.py"))
    assert schema_check.returncode == 0, schema_check.stdout + schema_check.stderr

    for script in ("factory.py", "generate_skill.py", "package_skill.py"):
        help_result = run(str(bundle / "scripts" / script), "--help")
        assert help_result.returncode == 0, help_result.stdout + help_result.stderr

    package = tmp_path / "factory-codex-package"
    packaged = run(
        "scripts/package_skill.py",
        "--source", str(bundle),
        "--host", "codex-cli",
        "--output", str(package),
    )
    assert packaged.returncode == 0, packaged.stdout + packaged.stderr
    assert "STATE: package_only" in packaged.stdout
    assert (package / "SKILL.md").is_file()
    assert (package / "templates/factory-request.json").is_file()
    assert (package / "references/standard/factory.md").is_file()
    assert (package / "scripts/generate_skill.py").is_file()
    assert (package / "adapter-manifest.json").is_file()

    manifest = json.loads((package / "skill-manifest.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "skill-engineering-factory"
    assert manifest["maturity_claim"] == "L0"


def test_factory_bundle_builder_refuses_to_overwrite(tmp_path: Path) -> None:
    bundle = tmp_path / "existing"
    bundle.mkdir()
    result = run("scripts/build_factory_skill.py", "--output", str(bundle))
    assert result.returncode == 2
    assert "refusing to overwrite" in result.stderr


def test_installed_generator_resolves_resources_without_source_checkout(tmp_path: Path) -> None:
    bundle = tmp_path / "skill-engineering-factory"
    built = run("scripts/build_factory_skill.py", "--output", str(bundle))
    assert built.returncode == 0, built.stdout + built.stderr

    package = tmp_path / "factory-codex-package"
    packaged = run(
        "scripts/package_skill.py",
        "--source", str(bundle),
        "--host", "codex-cli",
        "--output", str(package),
    )
    assert packaged.returncode == 0, packaged.stdout + packaged.stderr

    # Execute from an unrelated working directory. The installed generator must
    # resolve schemas and relocated references from its own package, not checkout.
    output = tmp_path / "generated-from-installed-factory"
    generated = run(
        str(package / "scripts" / "generate_skill.py"),
        "--request", str(package / "templates" / "factory-request.json"),
        "--output", str(output),
        cwd=tmp_path,
    )
    assert generated.returncode == 0, generated.stdout + generated.stderr
    assert (output / "SKILL.md").is_file()
    assert (output / "README.md").is_file()
    assert (output / "README.zh-CN.md").is_file()
    assert (output / "references/capability-boundary-interaction.md").is_file()
    assert (output / "evals/scenarios/capability-boundary-interaction-v1.md").is_file()

    delivered = tmp_path / "delivered-skill-package"
    delivered_result = run(
        str(package / "scripts" / "package_skill.py"),
        "--source", str(output),
        "--host", "codex-cli",
        "--output", str(delivered),
        cwd=tmp_path,
    )
    assert delivered_result.returncode == 0, delivered_result.stdout + delivered_result.stderr
    assert (delivered / "README.md").is_file()
    assert (delivered / "README.zh-CN.md").is_file()


def test_request_snapshot_digest_uses_canonical_bytes_for_crlf_input(tmp_path: Path) -> None:
    source = ROOT / "templates/factory-request.json"
    request = tmp_path / "request-crlf.json"
    source_bytes = source.read_bytes()
    # Simulate a request file checked out or created with Windows CRLF endings.
    request.write_bytes(source_bytes.replace(b"\\r\\n", b"\\n").replace(b"\\n", b"\\r\\n"))

    output = tmp_path / "generated-from-crlf-request"
    generated = run(
        str(ROOT / "scripts/generate_skill.py"),
        "--request", str(request),
        "--output", str(output),
        cwd=tmp_path,
    )
    assert generated.returncode == 0, generated.stdout + generated.stderr

    snapshot = (output / "factory/request.json").read_bytes()
    record = json.loads((output / "factory/generation-record.json").read_text(encoding="utf-8"))
    assert b"\\r\\n" not in snapshot
    assert snapshot.endswith(b"\\n")
    assert record["request_sha256"] == hashlib.sha256(snapshot).hexdigest()

    validated = run(str(output / "devtools/validate_project.py"), cwd=tmp_path)
    assert validated.returncode == 0, validated.stdout + validated.stderr
