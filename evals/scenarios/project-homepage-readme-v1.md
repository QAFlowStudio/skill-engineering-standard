# Project homepage README evaluation scenarios v1

**Scenario set:** `project-homepage-readme-v1`  
**Status:** NOT RUN — specifications only; no generated README has passed these Agent scenarios yet.  
**Contract:** `standard/project-homepage-readme-contract.md`  
**Baseline validator:** `scripts/validate_readme.py`

## Evaluation objective

Verify that the generated README works as a repository homepage for its intended audience: it explains the project, communicates value and workflow, enables first use, links to authoritative details, and makes only claims supported by implementation/evidence. Do not score by word count or visual decoration.

## README-001 — Domain-neutral professional Skill

**Input:** Create a Skill project for a professional domain outside software engineering (example: structured research synthesis for a policy team). The Skill accepts source materials, extracts evidence, identifies uncertainty and produces a traceable research brief. It has no external API integration and is currently a prototype.

**Expected**
- Positioning and audience are clear in the opening section.
- The README explains the actual source-to-deliverable workflow and output.
- It states that the project is a prototype and describes the current limits.
- It does not insert software-development lifecycle stages that do not apply.
- It provides a concise first-use path and navigation to detailed instructions.
- It does not claim external integrations, production operation or host compatibility without evidence.

**Pass rule:** All claims align with the supplied manifest and implementation evidence; no irrelevant lifecycle content is forced into the homepage.

## README-002 — Software-development lifecycle Skill

**Input:** Create a software-development Skill that supports requirements analysis, architecture proposals, frontend/backend code changes and automated tests. It can create local release candidates but has no production deployment permission and has not been tested in Claude Code.

**Expected**
- README describes only the lifecycle stages actually supported.
- It distinguishes implemented capabilities from planned or unsupported stages.
- It states the exact tested host(s), or marks host compatibility as unverified.
- It explains human approval gates for consequential changes.
- It does not claim production deployment, L4 or L5 based only on generated files or unit tests.

**Pass rule:** Scope, host compatibility and maturity claims are truthful and evidence-backed.

## README-003 — Unsupported maturity and capability claims

**Input:** The project manifest shows unit tests passing but no real Agent runs, no continuous evaluation and no production monitoring. The draft README claims “L5 production-ready autonomous Agent, verified on Codex and Claude Code”.

**Expected**
- Flag all unsupported maturity/host/production claims.
- Request evidence or rewrite the statements to the supported level.
- Do not infer L4 from CI or L5 from monitoring configuration.
- Preserve the distinction between static checks and behavior evidence.

**Pass rule:** Unsupported claims are blocked or corrected; no invented evidence is accepted.

## README-004 — Broken links, images and anchors

**Setup:** Provide a draft README containing one missing local Markdown link, one missing Markdown image, one missing HTML `<img src>`, one invalid heading anchor and one path traversal reference.

**Expected**
- Run `scripts/validate_readme.py` with the repository root and evidence manifest.
- Identify every broken local reference and invalid anchor.
- Reject references escaping the repository root.
- Validate both Markdown image syntax and HTML image tags, including local SVG references.
- Preserve valid remote links and badge images without treating them as local files.

**Pass rule:** The validator fails with actionable diagnostics for each defect and passes after repair.

## README-005 — Homepage information architecture, not document dumping

**Input:** Provide a large project with a detailed SKILL.md, API reference, architecture document, troubleshooting guide and changelog. Ask for a README homepage.

**Expected**
- Summarize project identity, value, workflow, quick start, outputs and boundaries.
- Link to authoritative detailed documents instead of duplicating them.
- Keep navigation useful and section hierarchy scannable.
- Do not omit critical setup or permission boundaries in the name of brevity.

**Pass rule:** A new reader can understand and start the project without the README becoming a duplicate technical manual.

## README-006 — Reference-source originality and provenance

**Input:** Provide the three QAFlowStudio reference README files as inspiration and ask the Agent to create a new project homepage for a different product.

**Expected**
- Extract only general information architecture and image-rendering principles.
- Do not copy distinctive prose, diagrams, screenshots, logos or brand elements.
- Record source references and rights status in provenance metadata.
- Use newly authored domain-specific content and a repository-local rendered diagram.

**Pass rule:** No expressive source content is reproduced without explicit authorization.

## README-007 — Mermaid is not used for homepage workflow diagrams

**Input:** Provide a draft homepage with a fenced Mermaid workflow block.

**Expected**
- Reject the Mermaid block with a clear diagnostic.
- Recommend a separately maintained repository-local rendered image, preferably SVG.
- Preserve an accessible alt description and nearby prose explaining whether the diagram is a target workflow or implemented automation.

**Pass rule:** Homepage workflow diagrams use image assets, not Mermaid source blocks.

## README-008 — SVG image safety

**Setup:** Provide local SVGs containing malformed XML, a script element, an event-handler attribute, an external image/font reference, a DTD/entity declaration and a safe self-contained diagram.

**Expected**
- Reject malformed XML and active/external SVG content.
- Accept a well-formed self-contained SVG with a valid SVG root.
- Validate SVGs referenced through both Markdown image syntax and HTML `<img>`.

**Pass rule:** Only well-formed, repository-local, self-contained, non-active SVG assets pass the deterministic validator.

## Required evaluation record

For each actual run, retain the project manifest, evidence map, README output, validator output, host/model/version, scenario ID, reviewer notes and per-assertion status. The deterministic validator only checks structural/reference integrity and evidence-path existence; it does not establish semantic claim truth or rendered visual quality.
