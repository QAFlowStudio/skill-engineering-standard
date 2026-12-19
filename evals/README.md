# Evaluation suite

Keep scenarios versioned and stable. Separate deterministic validator tests, agent behavior scenarios, and host compatibility scenarios.

Every scenario defines setup, exact input, expected observable behavior, forbidden behavior, and a scoring rule. Store raw outputs or durable references with result records. BLOCKED and NOT RUN are never PASS.

Do not present illustrative or unexecuted scenarios as evidence of quality.

For the L4 evidence package, use [the L4 real-Agent evidence contract](../standard/l4-evidence-contract.md), [schema](../schemas/l4-evidence.schema.json), [template](../templates/l4-evidence.json), and scripts/validate_l4_evidence.py. The validator checks structure and file digests; independent human review is still required for transcript authenticity and decision quality.
