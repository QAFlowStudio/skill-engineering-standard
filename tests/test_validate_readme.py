from pathlib import Path
import importlib.util, json

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "validate_readme.py"
spec = importlib.util.spec_from_file_location("validate_readme", MODULE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def test_valid_readme_links_anchors_and_evidence(tmp_path):
    (tmp_path / "guide.md").write_text("# Setup\n", encoding="utf-8")
    (tmp_path / "image.png").write_bytes(b"fake-image")
    readme = tmp_path / "README.md"
    readme.write_text("# Project\n\n[Guide](guide.md#setup) ![image](image.png)\n", encoding="utf-8")
    evidence = tmp_path / "evidence.json"
    evidence.write_text(json.dumps({"required_sections":["Project"],"claims":[{"id":"project","claim":"Project exists","evidence":["guide.md"]}]}), encoding="utf-8")
    assert module.validate(tmp_path, readme, evidence) == []

def test_broken_local_link_is_reported(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("[missing](missing.md)\n", encoding="utf-8")
    assert any("Broken local README reference" in x for x in module.validate(tmp_path, readme))

def test_broken_markdown_image_is_reported(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("![missing](assets/missing.png)\n", encoding="utf-8")
    assert any("Broken local README reference" in x for x in module.validate(tmp_path, readme))

def test_broken_html_image_is_reported(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text('<img src="assets/missing.svg" alt="workflow">\n', encoding="utf-8")
    assert any("Broken local README reference" in x for x in module.validate(tmp_path, readme))

def test_html_svg_image_is_checked_for_xml_and_active_content(tmp_path):
    assets = tmp_path / "assets"; assets.mkdir()
    svg = assets / "workflow.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', encoding="utf-8")
    readme = tmp_path / "README.md"; readme.write_text('<img src="assets/workflow.svg" alt="workflow">\n', encoding="utf-8")
    assert any("Unsafe SVG element" in x for x in module.validate(tmp_path, readme))

def test_external_svg_reference_is_rejected(tmp_path):
    assets = tmp_path / "assets"; assets.mkdir()
    (assets / "workflow.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"><image href="https://example.com/a.png"/></svg>', encoding="utf-8")
    readme = tmp_path / "README.md"; readme.write_text('<img src="assets/workflow.svg" alt="workflow">\n', encoding="utf-8")
    assert any("External or embedded SVG resource" in x for x in module.validate(tmp_path, readme))

def test_malformed_svg_is_rejected(tmp_path):
    assets = tmp_path / "assets"; assets.mkdir()
    (assets / "workflow.svg").write_text("<svg><g></svg>", encoding="utf-8")
    readme = tmp_path / "README.md"; readme.write_text('<img src="assets/workflow.svg" alt="workflow">\n', encoding="utf-8")
    assert any("Invalid SVG XML" in x for x in module.validate(tmp_path, readme))

def test_svg_dtd_is_rejected(tmp_path):
    assets = tmp_path / "assets"; assets.mkdir()
    (assets / "workflow.svg").write_text('<!DOCTYPE svg [<!ENTITY x "boom">]><svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
    readme = tmp_path / "README.md"; readme.write_text('<img src="assets/workflow.svg" alt="workflow">\n', encoding="utf-8")
    assert any("DTD and entity declarations" in x for x in module.validate(tmp_path, readme))

def test_mermaid_block_is_rejected(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("\x60\x60\x60mermaid\nflowchart TD\nA-->B\n\x60\x60\x60\n", encoding="utf-8")
    assert any("Mermaid blocks are prohibited" in x for x in module.validate(tmp_path, readme))

def test_broken_anchor_is_reported(tmp_path):
    (tmp_path / "guide.md").write_text("# Valid\n", encoding="utf-8")
    readme = tmp_path / "README.md"; readme.write_text("[guide](guide.md#not-valid)\n", encoding="utf-8")
    assert any("Broken README anchor" in x for x in module.validate(tmp_path, readme))

def test_path_escape_is_rejected(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("[outside](../outside.md)\n", encoding="utf-8")
    assert any("escapes repository" in x for x in module.validate(tmp_path, readme))

def test_missing_required_section_is_reported(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("# Only one\n", encoding="utf-8")
    evidence = tmp_path / "evidence.json"; evidence.write_text(json.dumps({"required_sections":["Quick start"],"claims":[]}), encoding="utf-8")
    assert any("Missing required README section" in x for x in module.validate(tmp_path, readme, evidence))

def test_claim_without_evidence_is_reported(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("# Project\n", encoding="utf-8")
    evidence = tmp_path / "evidence.json"; evidence.write_text(json.dumps({"claims":[{"id":"c1","claim":"A claim","evidence":[]}]}), encoding="utf-8")
    assert any("has no evidence paths" in x for x in module.validate(tmp_path, readme, evidence))

def test_missing_evidence_file_is_reported(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("# Project\n", encoding="utf-8")
    evidence = tmp_path / "evidence.json"; evidence.write_text(json.dumps({"claims":[{"id":"c1","claim":"A claim","evidence":["missing.py"]}]}), encoding="utf-8")
    assert any("Claim evidence file does not exist" in x for x in module.validate(tmp_path, readme, evidence))

def test_duplicate_claim_id_is_reported(tmp_path):
    readme = tmp_path / "README.md"; readme.write_text("# Project\n", encoding="utf-8")
    evidence = tmp_path / "evidence.json"; evidence.write_text(json.dumps({"claims":[{"id":"same","claim":"A","evidence":["README.md"]},{"id":"same","claim":"B","evidence":["README.md"]}]}), encoding="utf-8")
    assert any("missing or duplicated" in x for x in module.validate(tmp_path, readme, evidence))
