# Project homepage README engineering contract

## Purpose and status

A repository README is the project's **homepage and first-use interface**, not a shortened source-code file or a word-count target. It should let a first-time reader decide, quickly and accurately:

1. What is this project?
2. Who is it for and what problem does it solve?
3. What can it actually do?
4. How does its workflow operate?
5. What will it deliver, and what are its limits?
6. Where are the authoritative details?

This contract captures high-level information-architecture lessons observed in the three QAFlowStudio reference projects. It does not authorize copying their wording, diagrams, branding or other expressive content.

## Domain-neutral requirements

The contract applies to Skills in any domain. The section set is adaptive, not a fixed template. A project should include only sections that answer real reader questions and are supported by evidence.

The README MUST:
- lead with a precise project name, a concise value proposition and intended audience;
- explain the problem and outcome before exposing implementation details;
- summarize real capabilities using concrete verbs and bounded outcomes;
- make the end-to-end workflow understandable through a concise diagram or staged explanation when it materially helps;
- include representative user tasks and explain the expected deliverables;
- define inputs, outputs and important constraints;
- make limitations, permissions, safety boundaries and human approval points visible where relevant;
- provide a curated, task-oriented documentation navigation;
- place quick-start instructions in navigation when the homepage is primarily an introduction, rather than expanding into a full manual;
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

A repository may publish one or more homepage languages. The **default GitHub homepage language is a project-level choice** and MUST be explicitly defined. For this repository, Simplified Chinese is the default homepage language and English is provided as a separate translation.

When multiple languages are published:
- use separate language-specific files; never place full translations in one mixed-language README;
- keep the default language in `README.md`;
- use explicit locale or language suffixes for additional files, such as `README.en.md` or `README.zh-CN.md`;
- place a concise language switch at the top of every localized homepage;
- make every language switch reciprocal and point to an existing file;
- keep section intent, capability claims, maturity/status statements, navigation and safety boundaries semantically aligned;
- validate local links and required sections independently for every published language;
- review translations for natural language and meaning, not merely literal word-for-word equivalence.

Do not add empty or placeholder translation links. If only one language is maintained, omit the language switch.

## Recommended information architecture

For a complex engineering Skill or standard repository, the homepage should normally follow this reader journey, adapting or omitting sections where evidence or user needs do not justify them:

1. **Identity and positioning** — project name, value proposition, intended audience and a small number of meaningful status badges.
2. **Project introduction** — the problem, intended outcome and scope.
3. **Core capabilities** — capability groups described from the user's perspective, not internal file names.
4. **Workflow** — a concise, readable flow diagram or staged process; clearly distinguish target workflow from implemented automation.
5. **Typical use cases** — representative user tasks and what the project actually provides.
6. **Deliverables and quality gates** — inputs, outputs, verification, evidence and completion states.
7. **Boundaries and governance** — non-goals, permissions, risks, human checkpoints and current limitations.
8. **Documentation navigation** — task-oriented links to authoritative details; quick start may live here.
9. **Project status and contribution** — only verified maturity, development and governance information.

This pattern reflects the information architecture refined across the three QAFlowStudio project homepages: concise identity, capability overview, workflow, example tasks, delivery expectations, boundaries and task-oriented navigation. It is a structural reference, not a requirement to copy their visual assets or domain-specific prose.

A small utility Skill may need only a subset. A complex software-development Skill may need a richer capability map and lifecycle diagram. The homepage must not become an exhaustive manual.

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

Run the validator independently for every published language:

```bash
python scripts/validate_readme.py --root . --readme README.md --evidence templates/readme-evidence.zh-CN.json
python scripts/validate_readme.py --root . --readme README.en.md --evidence templates/readme-evidence.en.json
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
| Workflow clarity | Can the reader understand the operating model and distinguish target from implemented behavior? |
| First-use success | Can the intended reader find a realistic first-use path? |
| Deliverable clarity | Are inputs, outputs and expected quality explicit? |
| Boundaries | Are limitations, risks and permissions easy to find? |
| Navigation | Does the homepage route readers to the right authoritative detail? |
| Consistency | Does it agree with the actual Skill, version, tests and release state? |
| Presentation | Is the rendered page scannable, accessible and free of broken media? |
| Localization | Are translations semantically aligned, and is the default language intentional? |

A README cannot compensate for missing implementation. Passing this contract certifies homepage quality only, not the Skill's overall maturity.

## Reusable asset boundary

The reusable asset is the **information architecture, claim discipline, validation checklist and generation workflow**. Domain-specific prose, product identity, images, diagrams, examples, badges and brand elements must be newly authored or explicitly licensed for the generated project.
