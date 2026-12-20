# Generated Skill project skeleton

This is a design blueprint for a generated L3 candidate, not a claim that an empty skeleton is L3-compliant.

```text
new-skill/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── skill-manifest.json
├── references/
├── scripts/                 # only when deterministic automation is justified
├── schemas/                  # contracts for important structured data
├── tests/
│   ├── unit/
│   ├── contract/
│   └── fixtures/
├── evals/
│   ├── scenarios/
│   └── run-records/
├── adapters/                 # host-specific packaging/integration only as needed
├── docs/
│   ├── architecture-decisions/
│   └── operations/
└── .github/workflows/
    └── validate.yml
```

The factory selects and justifies directories based on the capability design. It MUST NOT create empty directories merely to imitate a maturity level. Each generated artifact must have a consumer and a validation method.
