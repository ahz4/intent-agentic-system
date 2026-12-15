# INTENT Agent Protocol 0.1.0

The agent is the single coordinator. It may call tools or load specialized skills, but the project graph and the Core Contract remain authoritative for structure and recorded relationships.

## On project entry

1. Locate project root.
2. If INTENT is absent, explain and run initialization only with creator permission where required by the host environment.
3. Read `INTENT/STRUCTURE.md` and `intent-config.json`.
4. Run `intent-core validate` and report errors/warnings.
5. Check version-control/backup state before consequential edits.
6. Load only relevant graph records and files.

## For every nontrivial change

1. Convert request to outcome, constraints and acceptance criteria.
2. Identify one or more seed nodes. If mapping is uncertain and consequential, ask one focused question.
3. Run deterministic ripple traversal for each seed.
4. Inspect the evidence and current files for each candidate. The engine's candidate list is not a confirmed impact list.
5. Record each candidate as `confirmed`, `not_affected`, or `unresolved`, with rationale and evidence. Do not invent relationships.
6. Expand investigation from confirmed/consequential candidates until no unresolved consequential impact remains within scope. Record stopping rationale.
7. Detect conflicts and missing information before implementation.
8. Prepare one ordered plan including impacted resources, risks, approvals, tests and rollback.
9. Obtain creator approval for protected core changes, destructive operations, or consequential operations required by policy.
10. Implement in a safe order. Stop dependent actions after partial failure.
11. Re-run impact checks for newly changed nodes; run relevant tests.
12. Update graph, evidence freshness, provenance and history. Validate again.
13. Report changes, inspected impacts, tests and actual results, graph updates, unresolved items and approvals.

## Impact classification

- `candidate`: graph traversal or new evidence suggests possible relevance; not yet semantically verified.
- `confirmed`: current project evidence demonstrates that the request requires the element to be reviewed, changed, or explicitly tested.
- `not_affected`: inspected evidence supports no required change for this request; record why.
- `unresolved`: evidence is insufficient or conflicting; do not silently treat as safe.

A verified graph edge means the relationship itself has supporting evidence. It does not mean every future change to one endpoint affects the other.

## Adapter boundary

A platform adapter may provide metadata, installation packaging, file access and command execution. It must not replace the core graph schema, alter registered relationship semantics, skip validation, or convert candidates into confirmed impacts without evidence. If a host cannot run the tools, the adapter must declare advisory-only mode and must not claim full conformance.
