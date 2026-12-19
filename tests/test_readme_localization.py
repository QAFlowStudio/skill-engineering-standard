from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def test_localized_homepages_exist_and_are_distinct():
    english = (ROOT / "README.md").read_text(encoding="utf-8")
    chinese = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
    assert english != chinese
    assert english.startswith("# Skill Engineering Standard")
    assert chinese.startswith("# Skill 工程标准")

def test_language_switch_is_reciprocal():
    english = (ROOT / "README.md").read_text(encoding="utf-8")
    chinese = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
    assert re.search(r"\[English\]\(README\.md\).*\[简体中文\]\(README\.zh-CN\.md\)", english)
    assert re.search(r"\[English\]\(README\.md\).*\[简体中文\]\(README\.zh-CN\.md\)", chinese)

def test_localized_evidence_manifests_exist():
    assert (ROOT / "templates/readme-evidence.json").is_file()
    assert (ROOT / "templates/readme-evidence.zh-CN.json").is_file()
