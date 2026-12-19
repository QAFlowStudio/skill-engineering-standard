from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def test_default_homepage_is_english():
    content = (ROOT / "README.md").read_text(encoding="utf-8")
    assert content.startswith("# Skill Engineering Standard")
    assert "[English](README.md) | [简体中文](README.zh-CN.md)" in content

def test_chinese_homepage_is_separate_and_switches_back():
    content = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
    assert content.startswith("# Skill 工程标准")
    assert "[English](README.md) | [简体中文](README.zh-CN.md)" in content

def test_bilingual_homepage_has_only_two_root_variants():
    assert (ROOT / "README.md").is_file()
    assert (ROOT / "README.zh-CN.md").is_file()
    assert not (ROOT / "README.en.md").exists()
    homepage_files = sorted(p.name for p in ROOT.glob("README*.md"))
    assert homepage_files == ["README.md", "README.zh-CN.md"]

def test_homepages_are_separate_and_semantically_structured():
    en = (ROOT / "README.md").read_text(encoding="utf-8")
    zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
    assert zh != en
    for section in ["Core capabilities", "Standard workflow", "Typical use cases", "Engineering deliverables and quality gates", "Boundaries and governance principles", "Documentation navigation"]:
        assert f"## {section}" in en
    for section in ["核心能力", "标准工作流程", "典型使用场景", "工程交付与质量门禁", "能力边界与治理原则", "文档导航"]:
        assert f"## {section}" in zh

def test_readme_language_switch_targets_exist_and_are_reciprocal():
    for filename in ["README.md", "README.zh-CN.md"]:
        content = (ROOT / filename).read_text(encoding="utf-8")
        match = re.search(r"\[English\]\(([^)]+)\) \| \[简体中文\]\(([^)]+)\)", content)
        assert match
        assert (ROOT / filename).parent.joinpath(match.group(1)).is_file()
        assert (ROOT / filename).parent.joinpath(match.group(2)).is_file()

def test_homepage_workflows_use_local_rendered_images_not_mermaid():
    for filename in ["README.md", "README.zh-CN.md"]:
        content = (ROOT / filename).read_text(encoding="utf-8")
        assert "mermaid" not in content.lower()
        assert "assets/skill-factory-workflow.svg" in content
        assert re.search(r'<img src="assets/skill-factory-workflow\.svg" width="85%" alt="[^"]+">', content)

def test_each_homepage_passes_its_own_evidence_validation():
    commands = [
        ["--readme", "README.md", "--evidence", "templates/readme-evidence.en.json"],
        ["--readme", "README.zh-CN.md", "--evidence", "templates/readme-evidence.zh-CN.json"],
    ]
    for args in commands:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate_readme.py"), "--root", str(ROOT), *args],
            capture_output=True, text=True, check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
