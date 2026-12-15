# INTENT — Technical Implementation Specification
## Version 0.2 — Core Reference Implementation

**Status:** Core 0.1.0 implemented; broader requirements remain proposed. This document distinguishes implemented behavior from future work.

## 1. Design invariants

1. AI platforms may package and invoke INTENT differently, but may not redefine the Core contract.
2. The folder tree is persistent storage; the graph is the cross-folder navigation model.
3. The JSON Schema 2020-12 graph contract and core relationship semantics are versioned.
4. Project-specific node types are allowed; core relationship meanings cannot be silently redefined.
5. A verified relationship requires evidence but does not prove that a future change affects its endpoint.
6. Engine traversal returns candidates only; semantic confirmation requires agent inspection.
7. Core structure/schema changes require a versioned migration and creator approval.
8. The engine does not edit application code or grant permissions.

## 2. Architecture layers

- **Foundation:** directory template, `STRUCTURE.md`, config, JSON Schema 2020-12 graph contract and relationship registry.
- **Engine:** initializer, validator and deterministic ripple traversal.
- **Agent protocol:** request interpretation, evidence inspection, impact classification, expansion, conflict handling, planning, approvals, implementation, tests and graph maintenance.
- **Platform adapter:** native packaging and tool bridge; no authority to alter Core semantics.

## 3. Project layout

```text
PROJECT/
├── INTENT/
│   ├── STRUCTURE.md
│   ├── intent-config.json
│   ├── graph/
│   │   ├── graph.json
│   │   └── schema.json
│   ├── instructions/
│   ├── workflows/
│   ├── decisions/
│   ├── history/
│   ├── logs/
│   ├── evaluations/
│   └── risks/
├── APPLICATION/       # illustrative; project-specific
└── EXTENSIONS/         # approved additions, if needed
```

The initializer creates the `INTENT` directory and listed core contents only when that path does not already exist. It refuses any existing `INTENT` path—including an empty directory, file, or symlink—and does not support a force, overwrite, or reset option. Files are staged before publication and linked without replacing existing paths. A caught failure triggers best-effort cleanup of unchanged output created by that attempt; an uncatchable interruption may leave staging artifacts or an incomplete new `INTENT` tree, and no backup is created.

## 4. Graph data contract

Top-level graph fields: `schema_version`, `metadata`, `nodes`, `relationships`.

Node required fields: `id`, `type`, `label`, `status`. Core statuses: `active`, `proposed`, `deprecated`, `removed`. Optional fields may include `paths`, `description`, `tags`, timestamps and provenance.

Relationship required fields: `id`, `from`, `to`, `type`, `status`. Core statuses: `proposed`, `verified`, `uncertain`, `stale`, `rejected`. A verified relationship must include at least one evidence record. Evidence may include kind, path, locator, and explanation. IDs must be unique within nodes and within relationships; endpoints must resolve.

Core relationship registry (direction is from `from` to `to`):

| Type | Meaning | Ripple eligible |
|---|---|---:|
| contains | Structural containment | No |
| implements | Concept implemented by target | Yes |
| depends_on | Source depends on target | Yes |
| uses | Source uses target | Yes |
| reads_from | Source reads target | Yes |
| writes_to | Source writes target | Yes |
| displays | Source displays target | Yes |
| constrains | Source constrains target | Yes |
| tested_by | Source is tested by target | Yes |
| documented_by | Source is documented by target | Yes |
| calls | Source calls target | Yes |
| configured_by | Source is configured by target | Yes |

Project-specific relationship extensions require explicit definitions for meaning, direction and propagation. Core 0.1 warns about unregistered types and does not traverse them. It does not yet implement a general extension registry.

## 5. Core tools — implemented

Python 3.10+, standard library only.

```bash
python -m pip install -e .
intent-core init /path/to/project
intent-core validate /path/to/project
intent-core ripple feature:checkout --project /path/to/project --max-depth 5 --output /path/to/report.json
python -m unittest discover -s tests -v
```

### 5.1 Initializer

Creates the standard `INTENT` folders, `STRUCTURE.md`, `intent-config.json`, `graph/schema.json`, and an empty `graph/graph.json`. Refuses to overwrite a non-empty `INTENT` directory by default.

### 5.2 Validator

Checks required files/directories, parseable JSON, required node/relationship fields, unique IDs, valid statuses, relationship endpoints, evidence on verified edges, project-relative paths and evidence paths. Missing mapped paths are warnings; path escapes and broken graph references are errors. It does not verify semantic correctness of source relationships.

### 5.3 Ripple traversal

Inputs: project root, seed node, max depth, optional explicit unverified mode. Algorithm: breadth-first traversal over outgoing relationships registered as impact-propagating; ignore rejected edges; by default follow verified edges only; avoid cycles; retain shortest path to each discovered node; stop at configured depth. Output: JSON candidate report. Each impact is labeled `candidate_requires_agent_review`.

Traversal does not prove that a node must change. The agent must inspect current evidence and classify each candidate as confirmed, not affected, or unresolved. It must not treat a verified edge as proof of impact.

## 6. Agent-side Ripple protocol

1. Interpret request, intended outcome, constraints and acceptance conditions.
2. Identify seed nodes; clarify consequential ambiguity.
3. Validate current graph.
4. Run ripple traversal for relevant seeds.
5. Inspect current source evidence for each candidate.
6. Classify candidates as confirmed / not affected / unresolved, with evidence and rationale.
7. Expand from confirmed or consequential candidates; record stopping rationale.
8. Identify conflicts and missing information before implementation.
9. Prepare one coherent ordered plan with approvals, risks, tests and recovery.
10. Obtain required creator approval.
11. Implement safely; stop dependent work after partial failure.
12. Re-evaluate newly changed nodes; run tests.
13. Update graph, provenance, freshness and history; validate again.
14. Report actual results and remaining uncertainty.

## 7. Permissions and recovery

Reading and inspection are subject to host access. Core structural changes, major extensions, destructive actions and consequential operations require creator approval according to policy. Before destructive work, verify a recoverable backup or version-control checkpoint. Core 0.1 does not enforce OS-level approval gates; the agent protocol specifies them. Host adapters must implement enforcement where possible and declare limitations honestly.

## 8. Security

Do not store secrets in graph, prompts or logs. Disclose when content may be sent to external AI/services. Validate paths; use least privilege and project copies/version control. The current validator checks graph paths but is not a full sandbox. Local storage is not automatically secure.

## 9. Cross-platform adapter contract

Adapters may supply platform-specific metadata, installation packaging, file access and command execution. They must preserve the Core contract and pass conformance tests. Platforms without workspace access or command execution are advisory-only. No adapter is included in 0.1.0.

## 10. Acceptance tests and current results

Implemented tests cover: valid initialized project; broken endpoint detection; indirect two-hop ripple traversal; exclusion of uncertain relationships by default. **Result in this development run: 5 tests passed.** A manual smoke test confirmed initialization and validation of a new empty project. This is not broad verification or a comparative evaluation.

Not yet implemented/tested: extension registry; semantic code analysis; graph discovery; external-edit stale detection; migration runner; approval enforcement; rollback orchestration; platform adapters; cross-platform conformance; baseline comparison.

## 11. Evaluation metrics

Measure retrieval tokens/files/nodes/time; impact recall and precision; false positives and unresolved cases; conflict detection; tests and regressions; graph precision/recall and staleness; graph maintenance cost; creator comprehension and approval burden. Compare same tasks, project snapshot, model/tool conditions and independent reference set wherever feasible.

## 12. Implementation roadmap

- Phase 1 — **Completed in 0.1:** folder initializer, JSON Schema 2020-12 graph contract, validator, deterministic traversal, basic tests.
- Phase 2 — Next: sample project graph, richer evidence conventions, external-edit detection and graph update tooling.
- Phase 3 — Formal impact assessment records, conflict records and stopping-rule conformance tests.
- Phase 4 — Platform adapter and approval/recovery integration.
- Phase 5 — Controlled baseline-vs-INTENT evaluation; revise based on measured results.
