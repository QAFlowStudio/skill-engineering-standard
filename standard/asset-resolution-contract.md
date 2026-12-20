# Approved asset resolution and lock contract

## Purpose

The resolver selects only assets that have completed rights, verification and host-compatibility approval. Registry presence, independent implementation status or passing unit tests alone do not authorize production use.

## Mandatory gates

For every requested asset, the resolver requires:
- exact asset ID and SemVer match in the registry and manifest;
- registry and manifest status both `approved`;
- explicit reuse gate approval and rights status `approved` or `not_applicable`;
- passing manifest verification;
- `tested` or `supported` status for the requested host;
- manifest and every declared source file present inside the repository;
- unique requested asset IDs.

The resolver rejects candidates, reference-only assets, rights-review items, untested host targets and version drift. It does not silently substitute a nearby version or downgrade an unmet gate.

Registry, manifest, source, request and output paths must be repository-relative and must not traverse symlinks or escape the repository root. The resolver refuses symlinked parents and files rather than following them, including for the generated lock destination.

## Deterministic lock

The output lock records host, exact asset versions, manifest SHA-256, source repository/commit, source file paths and SHA-256 digests. Every source file digest must match the manifest's pinned provenance record for that exact repository, commit and path. The lock also records declared dependencies. Sort ordering is stable so the same inputs and files produce the same lock.

The lock is a reproducibility record, not proof that an asset's behavior is correct. Approval still requires the complete asset lifecycle, including integration and host tests.

## Scope and limitations

The initial implementation resolves explicitly requested assets and their declared external dependencies. It does not yet resolve transitive asset-to-asset dependency graphs, install Python packages, fetch remote repositories, or perform license analysis. Those behaviors must be added only with explicit contracts and tests.
