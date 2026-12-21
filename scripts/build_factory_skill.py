#!/usr/bin/env python3
"""Assemble the installable Skill Engineering Factory runtime bundle."""
from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "factory-skill"
RUNTIME_DIRS = ("scripts", "schemas", "assets", "templates")
REFERENCE_DIRS = ("standard", "rubrics", "evals")



def _rebase_bundle_markdown_links(staging: Path) -> None:
    """Adjust links after repository reference folders move under references/."""
    assets_readme = staging / "assets" / "README.md"
    if assets_readme.is_file():
        content = assets_readme.read_text(encoding="utf-8")
        content = content.replace("../standard/", "../references/standard/")
        assets_readme.write_text(content, encoding="utf-8")

    references = staging / "references"
    if references.is_dir():
        for document in references.rglob("*.md"):
            content = document.read_text(encoding="utf-8")
            content = content.replace("../schemas/", "../../schemas/")
            content = content.replace("../templates/", "../../templates/")
            document.write_text(content, encoding="utf-8")


def build(output: Path) -> Path:
    output = output.expanduser()
    if not output.is_absolute():
        output = Path.cwd() / output
    parent = output.parent.resolve(strict=False)
    parent.mkdir(parents=True, exist_ok=True)
    destination = parent / output.name
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"refusing to overwrite existing factory bundle: {destination}")
    required = (SOURCE / "SKILL.md", SOURCE / "skill-manifest.json",
                SOURCE / "requirements.txt", SOURCE / "agents" / "openai.yaml")
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing factory Skill source files: " + ", ".join(missing))

    staging = Path(tempfile.mkdtemp(prefix=".factory-skill-", dir=parent))
    try:
        for path in required:
            relative = path.relative_to(SOURCE)
            target = staging / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        for name in RUNTIME_DIRS:
            source = ROOT / name
            if source.is_dir():
                shutil.copytree(source, staging / name,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        # The bundle builder belongs to repository development, not the runtime Skill.
        (staging / "scripts" / "build_factory_skill.py").unlink(missing_ok=True)
        for name in REFERENCE_DIRS:
            source = ROOT / name
            if source.is_dir():
                shutil.copytree(source, staging / "references" / name,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        # The reference directories move under references/ in the runtime bundle.
        # Rebase only links whose targets moved; then validate the actual bundle tree.
        _rebase_bundle_markdown_links(staging)
        # Runtime commands resolve ROOT from scripts/..; keep the bundle independent
        # of the source repository and exclude tests, CI, reports, and development docs.
        from validate_skill import validate  # type: ignore
        errors = validate(staging)
        if errors:
            raise ValueError("factory bundle validation failed: " + "; ".join(errors))
        for required_path in (
            staging / "scripts" / "factory.py",
            staging / "scripts" / "generate_skill.py",
            staging / "scripts" / "package_skill.py",
            staging / "scripts" / "validate_schemas.py",
            staging / "schemas" / "factory-request.schema.json",
            staging / "schemas" / "skill-manifest.schema.json",
            staging / "templates" / "factory-request.json",
            staging / "references" / "standard" / "factory.md",
            staging / "references" / "rubrics" / "L0-L5-maturity-model.md",
        ):
            if not required_path.is_file():
                raise ValueError(f"factory runtime dependency missing: {required_path.relative_to(staging)}")
        staging.rename(destination)
        return destination
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("dist/skill-engineering-factory"))
    args = parser.parse_args(argv)
    try:
        path = build(args.output)
        print(f"FACTORY_BUNDLE: {path}")
        print("STATUS: assembled; host packaging and real-host invocation are separate steps")
        return 0
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
