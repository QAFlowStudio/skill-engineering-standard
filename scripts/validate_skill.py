#!/usr/bin/env python3
"""Conservative static checks for a skill repository; not behavior certification."""
from __future__ import annotations
import argparse, re, sys
from pathlib import Path
FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
LINK = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")

def validate(root: Path) -> list[str]:
    errors=[]
    entry=root/"SKILL.md"
    if not entry.is_file():
        return ["Missing required entrypoint: SKILL.md"]
    text=entry.read_text(encoding="utf-8")
    match=FRONT.match(text)
    if not match:
        errors.append("SKILL.md must start with YAML frontmatter delimited by ---")
    else:
        try:
            import yaml
            data=yaml.safe_load(match.group(1))
            if not isinstance(data,dict):
                errors.append("SKILL.md frontmatter must be a YAML mapping")
            else:
                for key in ("name","description"):
                    if not isinstance(data.get(key),str) or not data[key].strip():
                        errors.append(f"SKILL.md frontmatter '{key}' must be a non-empty string")
        except Exception as exc:
            errors.append(f"Invalid YAML frontmatter: {exc}")
    for raw in LINK.findall(text):
        target=raw.strip()
        if not target or target.startswith(("https://","http://","mailto:","#")): continue
        target=target.split("#",1)[0].split("?",1)[0]
        if not target: continue
        resolved=(root/target).resolve()
        try: resolved.relative_to(root.resolve())
        except ValueError:
            errors.append(f"Local reference escapes repository: {target}")
            continue
        if not resolved.exists(): errors.append(f"Broken local reference in SKILL.md: {target}")
    for name in ("references","scripts","assets"):
        p=root/name
        if p.exists() and not p.is_dir(): errors.append(f"{name} must be a directory when present")
    return errors

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path",nargs="?",default=".")
    root=Path(ap.parse_args().path).resolve()
    if not root.is_dir(): print(f"ERROR: not a directory: {root}",file=sys.stderr); return 2
    errors=validate(root)
    if errors:
        print("\n".join("FAIL: "+e for e in errors)); return 1
    print("PASS: basic skill structure and local entrypoint references")
    print("NOTE: this does not evaluate agent behavior or certify maturity")
    return 0
if __name__=="__main__": raise SystemExit(main())
