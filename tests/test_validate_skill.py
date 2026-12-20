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

def test_broken_reference_inside_nested_reference_document(tmp_path):
    write_entry(tmp_path, "Use the guide.")
    refs = tmp_path / "references" / "nested"
    refs.mkdir(parents=True)
    (refs / "overview.md").write_text("[missing](missing.md)", encoding="utf-8")
    assert any("Broken local reference in references/nested/overview.md" in e for e in module.validate(tmp_path))

def test_encoded_parent_traversal_is_rejected(tmp_path):
    write_entry(tmp_path, "Read [outside](references/%2e%2e/%2e%2e/secret.md).")
    (tmp_path / "references").mkdir()
    assert any("escapes repository" in e for e in module.validate(tmp_path))

def test_windows_absolute_reference_is_rejected(tmp_path):
    write_entry(tmp_path, r"Read [outside](C:\private\secret.md).")
    assert any("Unsafe absolute/cross-platform reference" in e for e in module.validate(tmp_path))

def test_reference_through_symlink_is_rejected(tmp_path):
    write_entry(tmp_path, "Read [external](references/external.md).")
    refs = tmp_path / "references"
    refs.mkdir()
    outside = tmp_path.parent / "external-reference.md"
    outside.write_text("external", encoding="utf-8")
    try:
        (refs / "external.md").symlink_to(outside)
    except OSError:
        return
    assert any("symlink" in e for e in module.validate(tmp_path))

def test_windows_relative_parent_traversal_is_rejected(tmp_path):
    write_entry(tmp_path, r"Read [outside](..\\outside.md).")
    assert any("escapes repository" in e for e in module.validate(tmp_path))
