from pathlib import Path
import importlib.util
MODULE=Path(__file__).resolve().parents[1]/"scripts"/"validate_skill.py"
spec=importlib.util.spec_from_file_location("validate_skill",MODULE)
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

def write_entry(root,body):
    (root/"SKILL.md").write_text("---\nname: demo\ndescription: Demo skill\n---\n\n"+body,encoding="utf-8")

def test_missing_entrypoint(tmp_path):
    assert module.validate(tmp_path)==["Missing required entrypoint: SKILL.md"]

def test_valid_minimal_skill(tmp_path):
    write_entry(tmp_path,"Do the task.")
    assert module.validate(tmp_path)==[]

def test_broken_local_reference(tmp_path):
    write_entry(tmp_path,"Read [guide](references/missing.md).")
    assert any("Broken local reference" in e for e in module.validate(tmp_path))

def test_path_escape_rejected(tmp_path):
    write_entry(tmp_path,"Read [secret](../outside.md).")
    assert any("escapes repository" in e for e in module.validate(tmp_path))
