# Project homepage README engineering contract

## Purpose and status

A repository README is the project's **homepage and first-use interface**, not a shortened source-code file or a word-count target. It should let a first-time reader decide, quickly and accurately:

1. What is this project?
2. Who is it for and what problem does it solve?
3. What can it actually do?
4. How does its workflow operate?
5. How can I try or install it?
6. What will it deliver, and what are its limits?
7. Where are the authoritative details?

This contract captures high-level information-architecture lessons observed in the three QAFlowStudio reference projects. It does not authorize copying their wording, diagrams, branding or other expressive content.

## Domain-neutral requirements

The contract applies to Skills in any domain. The section set is adaptive, not a fixed template. A project should include only sections that answer real reader questions and are supported by evidence.

The README MUST:
- lead with a precise project name, one-line value proposition and intended audience;
- explain the problem and outcome in plain language before exposing implementation details;
- summarize real capabilities using concrete verbs and bounded outcomes;
- describe the workflow at the level needed to understand how work moves from input to deliverable;
- show a realistic first-use path or example;
- define inputs, outputs and important constraints;
- make limitations, permissions, safety boundaries and human approval points visible where relevant;
- provide a curated navigation to authoritative documents;
- state version, license, host compatibility and maturity only when verified;
- use relative links for repository-local resources and verify every link and anchor;
- remain consistent with the current implementation, tests and supported release.

The README MUST NOT:
- claim functionality that is only planned or described in prompts;
- equate CI success with real Agent behavior validation;
- imply broad host support from a shared SKILL.md alone;
- bury critical limitations, authorization requirements or license conditions;
- duplicate entire technical specifications or the complete SKILL.md;
- include process commentary, self-evaluation or claims of quality unsupported by evidence;
- use badges, diagrams, tables or screenshots as decoration without explanatory value.

## Language and localization

When a project publishes more than one homepage language, use **separate language-specific files** rather than placing full translations in one mixed-language README.

The repository MUST:
- keep `README.md` as the default English homepage when English is a supported project language;
- use an explicit locale suffix for translated homepages, such as `README.zh-CN.md`;
- place a concise language switch at the top of every localized homepage;
- make every language switch reciprocal and point to an existing file;
- keep section intent, capability claims, maturity/status statements, navigation and safety boundaries semantically aligned across languages;
- validate local links and required sections independently for every published language;
- review translated content for natural language and meaning, not merely literal word-for-word equivalence.

Do not duplicate the full language content in the default README. If only one language is maintained, do not add empty or placeholder translation links.

## Recommended information architecture

Select and order sections according to the project. A typical repository homepage may use:

1. **Identity** — project name, value proposition, audience and key status badges.
2. **What it is / what it solves** — scope and outcome.
3. **Core capabilities** — grouped by user-visible jobs, not internal file names.
4. **Workflow** — a concise end-to-end path, optionally with a meaningful diagram.
5. **Quick start / installation** — minimum viable first successful use, with host-specific instructions linked where needed.
6. **Example tasks or scenarios** — concrete user requests and expected outputs.
7. **Inputs and deliverables** — formats, artifacts, quality expectations.
8. **Boundaries and safety** — non-goals, permissions, human checkpoints and known limitations.
9. **Documentation navigation** — a small task-oriented map to detailed references.
10. **Version, license and contribution** — only the relevant, verified project governance information.

A small utility Skill may need only a subset. A complex software-development Skill may need a richer capability map and a lifecycle diagram. The homepage must not become an exhaustive manual.

## Software-development lifecycle profile

For Skills focused on software delivery, the README should make the supported lifecycle visible without implying every stage is automated:

**Idea / requirements → clarification and acceptance criteria → architecture and design → implementation → code review → testing and verification → release / deployment → operation and maintenance.**

For each stage, identify:
- the input or prerequisite;
- the capability the Skill provides;
- the output or artifact;
- the verification or quality gate;
- human decisions, permissions or external dependencies.

The README must clearly distinguish supported, partially supported, planned and out-of-scope stages. It must not claim an end-to-end delivery capability if the Skill only supports selected phases.

## Evidence and claim validation

Every material claim should map to one of:
- an implemented file or callable capability;
- a test or evaluation result;
- a reproducible example;
- a declared and verified host/runtime compatibility record;
- an explicit limitation or planned item.

Claims about reliability, accuracy, autonomy, security, supported hosts, production readiness or maturity require stronger evidence than descriptive capability statements.

The repository includes a deterministic baseline validator. Run it for each published language from the repository root:

```bash
python scripts/validate_readme.py --root . --readme README.md --evidence templates/readme-evidence.json
python scripts/validate_readme.py --root . --readme README.zh-CN.md --evidence templates/readme-evidence.zh-CN.json
```

The validator checks local file/image references, Markdown heading anchors, configured required sections, and evidence-path existence. Evidence-path existence is not semantic proof: a reviewer must still verify that each source supports its claim. The GitHub-rendered page must also receive a separate visual review.

The validation report should check:
- internal links, anchors, images and downloadable examples;
- consistency of version, license and host claims;
- consistency with SKILL.md, manifests, changelog and actual implementation;
- whether badges reflect the correct branch and workflow;
- whether navigation is concise and points to authoritative sources;
- whether the rendered homepage is readable on desktop and mobile widths;
- whether each language homepage offers a working reciprocal language switch.

## Quality review rubric

Assess the README on these dimensions; do not reward length:

| Dimension | Review question |
|---|---|
| Positioning | Can a new reader understand the project and audience immediately? |
| Value clarity | Are problem, outcome and differentiators concrete? |
| Capability truth | Are claims implemented and evidence-backed? |
| Workflow clarity | Can the reader understand the end-to-end operating model? |
| First-use success | Can the intended reader start without hunting through the repository? |
| Deliverable clarity | Are inputs, outputs and expected quality explicit? |
| Boundaries | Are limitations, risks and permissions easy to find? |
| Navigation | Does the homepage route readers to the right authoritative detail? |
| Consistency | Does it agree with the actual Skill, version, tests and release state? |
| Presentation | Is the rendered page scannable, accessible and free of broken media? |
| Localization | Are translations semantically aligned and language switches reciprocal? |

A README cannot compensate for missing implementation. Passing this contract certifies homepage quality only, not the Skill's overall maturity.

## Reusable asset boundary

The reusable asset is the **information architecture, claim discipline, validation checklist and generation workflow**. Domain-specific prose, product identity, images, diagrams, examples, badges and brand elements must be newly authored or explicitly licensed for the generated project.
