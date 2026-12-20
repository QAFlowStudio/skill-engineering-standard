#!/usr/bin/env python3
"""Validate README structure, local links/media, SVG safety, anchors and evidence pointers."""
from __future__ import annotations
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\((<[^>]+>|[^)]+)\)")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\((<[^>]+>|[^)]+)\)")
HTML_IMAGE_RE = re.compile(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"'][^>]*>", re.I)
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
HTML_ID_RE = re.compile(r'\b(?:id|name)=["\']([^"\']+)["\']', re.I)
MERMAID_RE = re.compile(r"^\s*\x60\x60\x60\s*mermaid\b", re.I | re.M)
SVG_NS = "{http://www.w3.org/2000/svg}"
FORBIDDEN_SVG_TAGS = {"script", "foreignObject", "iframe", "audio", "video"}
ACTIVE_SVG_ATTRS = {"onload", "onclick", "onerror", "onmouseover"}
EXTERNAL_CSS_RESOURCE_RE = re.compile(r"url\(\s*[\"']?(?:https?:|//|data:)", re.I)

def heading_text(value: str) -> str:
    value = re.sub(r"!?(?:\[([^\]]*)\])\([^)]*\)", r"\1", value)
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"[*_~]", "", value).strip().lower()

def slug(value: str) -> str:
    value = heading_text(value)
    value = re.sub(r"[^\w\- ]", "", value, flags=re.UNICODE)
    return re.sub(r"\s+", "-", value.strip())

def collect_anchors(path: Path) -> set[str]:
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return set()
    anchors = set(HTML_ID_RE.findall(content))
    counts: dict[str, int] = {}
    for line in content.splitlines():
        match = HEADING_RE.match(line)
        if match:
            base = slug(match.group(2))
            count = counts.get(base, 0)
            counts[base] = count + 1
            anchors.add(base if count == 0 else f"{base}-{count}")
    return anchors

def inside_root(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False

def validate_svg(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        raw = path.read_text(encoding="utf-8")
        if re.search(r"<!DOCTYPE|<!ENTITY", raw, re.I):
            return [f"SVG DTD and entity declarations are not allowed: {path.name}"]
        root = ET.fromstring(raw)
    except (ET.ParseError, OSError, UnicodeError) as exc:
        return [f"Invalid SVG XML: {path.name}: {exc}"]
    if root.tag != f"{SVG_NS}svg":
        errors.append(f"SVG root element or namespace is invalid: {path.name}")
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1]
        if tag in FORBIDDEN_SVG_TAGS:
            errors.append(f"Unsafe SVG element '{tag}': {path.name}")
        if element.text and EXTERNAL_CSS_RESOURCE_RE.search(element.text):
            errors.append(f"External SVG CSS resource is not allowed: {path.name}")
        for attr, value in element.attrib.items():
            attr_name = attr.rsplit("}", 1)[-1].lower()
            if attr_name in ACTIVE_SVG_ATTRS:
                errors.append(f"Active SVG attribute '{attr_name}': {path.name}")
            if attr_name in {"href", "src"} and value.strip().startswith(("http:", "https:", "//", "data:")):
                errors.append(f"External or embedded SVG resource is not allowed: {path.name}")
            if EXTERNAL_CSS_RESOURCE_RE.search(value):
                errors.append(f"External SVG CSS resource is not allowed: {path.name}")
    return errors

def validate_image_target(target: str, root: Path, readme: Path) -> list[str]:
    parsed = urlsplit(target.strip().strip("<>"))
    if parsed.scheme or parsed.netloc:
        return []
    image_path = (readme.parent / unquote(parsed.path)).resolve()
    if not inside_root(image_path, root):
        return [f"Local README image escapes repository: {target}"]
    if not image_path.exists():
        return [f"Broken local README reference: {target}"]
    if image_path.suffix.lower() == ".svg" and image_path.is_file():
        return validate_svg(image_path)
    return []

def validate(root: Path, readme: Path, evidence_path: Path | None = None) -> list[str]:
    root, readme = root.resolve(), readme.resolve()
    errors: list[str] = []
    if not inside_root(readme, root):
        return ["README path escapes repository root"]
    if not readme.is_file():
        return [f"README file does not exist: {readme.relative_to(root)}"]
    content = readme.read_text(encoding="utf-8")
    if MERMAID_RE.search(content):
        errors.append("Mermaid blocks are prohibited in homepage README; use a repository-local rendered image asset")
    for raw_target in LINK_RE.findall(content):
        target = raw_target.strip()
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        target = target.strip()
        if not target:
            continue
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc:
            continue
        local_part = unquote(parsed.path)
        local_path = (readme.parent / local_part).resolve() if local_part else readme
        if not inside_root(local_path, root):
            errors.append(f"Local README reference escapes repository: {target}")
            continue
        if not local_path.exists():
            errors.append(f"Broken local README reference: {target}")
            continue
        if parsed.fragment and local_path.is_file() and local_path.suffix.lower() in {".md", ".markdown", ".html", ".htm"}:
            if unquote(parsed.fragment) not in collect_anchors(local_path):
                errors.append(f"Broken README anchor: {target}")
    for raw_target in IMAGE_RE.findall(content):
        errors.extend(validate_image_target(raw_target, root, readme))
    for raw_target in HTML_IMAGE_RE.findall(content):
        errors.extend(validate_image_target(raw_target, root, readme))

    if evidence_path is not None:
        evidence_path = evidence_path.resolve()
        if not inside_root(evidence_path, root):
            errors.append("Evidence manifest path escapes repository root")
        elif not evidence_path.is_file():
            errors.append(f"Evidence manifest does not exist: {evidence_path.relative_to(root)}")
        else:
            try:
                evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                errors.append(f"Invalid README evidence manifest: {exc}")
            else:
                headings = {heading_text(m.group(2)) for line in content.splitlines() if (m := HEADING_RE.match(line))}
                for required in evidence.get("required_sections", []):
                    if heading_text(str(required)) not in headings:
                        errors.append(f"Missing required README section: {required}")
                claims = evidence.get("claims", [])
                if not isinstance(claims, list):
                    errors.append("README claim entries must be an array")
                else:
                    seen_ids: set[str] = set()
                    for claim in claims:
                        if not isinstance(claim, dict):
                            errors.append("Each README claim entry must be an object")
                            continue
                        claim_id = str(claim.get("id", "")).strip()
                        refs = claim.get("evidence", [])
                        if not claim_id or claim_id in seen_ids:
                            errors.append(f"README claim id is missing or duplicated: {claim_id or '<empty>'}")
                        seen_ids.add(claim_id)
                        if not isinstance(refs, list) or not refs:
                            errors.append(f"README claim '{claim_id or '<unknown>'}' has no evidence paths")
                            continue
                        for ref in refs:
                            evidence_file = (root / str(ref)).resolve()
                            if not inside_root(evidence_file, root):
                                errors.append(f"Claim evidence path escapes repository: {ref}")
                            elif not evidence_file.is_file():
                                errors.append(f"Claim evidence file does not exist: {ref}")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root")
    parser.add_argument("--readme", default="README.md", help="README path relative to root")
    parser.add_argument("--evidence", help="Optional JSON claims-to-evidence manifest")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    readme = (root / args.readme).resolve()
    evidence = (root / args.evidence).resolve() if args.evidence else None
    errors = validate(root, readme, evidence)
    if errors:
        print("\n".join(f"FAIL: {error}" for error in errors))
        return 1
    print("PASS: README links, Markdown/HTML media, SVG safety, anchors and configured evidence pointers")
    print("LIMITATION: evidence pointers are checked for existence, not semantic support; GitHub rendering and claim truth still require review.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
