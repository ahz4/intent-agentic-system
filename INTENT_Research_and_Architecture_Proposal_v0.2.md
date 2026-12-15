# INTENT — Intent-Centered Agentic System
## Research and Architecture Proposal — Version 0.2

**Project principle:** Build what you mean, not just what you prompt.

**Status:** A first Core reference implementation (0.1.0) now exists and has passed its included automated tests. The broader architecture, cross-platform adapters, semantic impact analysis, and comparative evaluation remain incomplete and unvalidated.

## Abstract

INTENT proposes a project-aware framework for AI-assisted application development. It combines folder-based persistent project context, a standardized but extensible project graph, progressive retrieval, one coordinating AI agent, and Ripple-Based Impact Propagation. The framework is intended to help an agent understand how project elements connect, investigate the consequences of changes before implementation, preserve creator control, and maintain traceable project knowledge.

This revision separates the stable Core contract from platform-specific agent instructions. The Core reference implementation provides project initialization, graph validation, and deterministic graph traversal. The agent remains responsible for semantic interpretation, evidence inspection, conflict analysis, approvals, implementation, and testing. The initial implementation is deliberately small and does not establish that INTENT improves software quality or reduces token use; those claims require controlled evaluation.

## 1. Motivation and research foundations

AI-assisted application development involves more than generating isolated code fragments. Changes can affect features, data, interfaces, security, tests, documentation, and external services. Fragmented knowledge and repeated discovery can make coherent maintenance difficult, particularly for nontechnical creators.

INTENT is motivated in part by *Interpretable Context Methodology: Folder Structure as Agentic Architecture* by Van Clief and McDermott. That work explores filesystem organization and plain-text instructions as a workspace architecture for sequential workflows with human review. INTENT adopts the principle that a structured workspace can provide persistent, inspectable context, then proposes a graph layer connecting conceptual application elements to physical files. This extension is INTENT's proposal, not a claim made by the cited paper.

Research on change impact analysis and traceability supports the relevance of investigating dependencies and maintaining artifact relationships. It does not validate INTENT's particular combination. Filesystem organization can reduce retrieval effort in some settings, but structure alone does not guarantee better reasoning or accurate records.

## 2. Architecture

INTENT has three layers:

1. **INTENT Foundation:** standard project layout, versioned graph contract, relationship registry, schema and invariants.
2. **INTENT Engine:** deterministic mechanical operations such as initialization, validation and graph traversal. Semantic impact confirmation remains an agent responsibility.
3. **INTENT Agent Skill / Protocol:** instructions for a coordinating agent to use the Foundation and Engine, inspect evidence, manage approvals, implement changes, test, and update records.

Platform adapters package the protocol and invoke Core tools for individual AI environments. They may translate installation and tool conventions, but must not redefine graph semantics, folder meanings, traversal rules, or safety invariants. A platform without workspace access and command execution can offer advisory-only behavior, not full Core conformance.

The folder tree is the storage and governance layout. The graph is the cross-folder navigation and relationship model. Application folders remain project-specific and are mapped by graph paths. The initial Core uses plain files and Python's standard library rather than requiring a graph database.

## 3. Core reference implementation 0.1.0

The implementation supplies:

- a non-overwriting initializer that creates `INTENT/`, its navigation guide, configuration, JSON Schema 2020-12 graph contract, empty graph, and standard subfolders;
- a versioned JSON graph containing nodes and relationships;
- a core relationship registry with direction and ripple eligibility;
- validation of required fields, unique IDs, node references, statuses, evidence on verified edges, and project-relative path boundaries;
- deterministic outgoing traversal over verified, impact-propagating relationships;
- candidate-only JSON ripple reports, with shortest discovered paths and an explicit depth bound;
- automated tests for initialization, validation, indirect traversal, uncertainty exclusion, and broken references.

The Core is intentionally conservative. It does not infer code semantics, automatically discover all project relationships, confirm that a connected feature must change, edit application files, enforce host-level permissions, or guarantee a successful rollback. It does not turn an edge into a confirmed impact merely because the edge is marked verified.

## 4. Ripple-Based Impact Propagation

A request is translated into an intended outcome, constraints and acceptance conditions. The agent identifies seed nodes, runs Core traversal, inspects current evidence for candidate impacts, classifies candidates as confirmed / not affected / unresolved, and expands investigation when consequential effects emerge. It then identifies conflicts and missing information, prepares one coherent plan, obtains required approvals, implements in a safe order, re-evaluates newly changed elements, tests, and updates graph records and history.

Core 0.1 traversal is deterministic: it follows outgoing relationships whose registry entry is marked `propagate=true`, ignores rejected relationships, follows verified edges by default, avoids cycles, respects a maximum depth, and reports candidate nodes only. Unverified exploration is an explicit mode and must remain marked uncertain. A verified relationship means there is evidence for the relationship; it does not prove that every change to one endpoint affects the other.

The agent must not silently resolve consequential ambiguity. High-impact unresolved uncertainty requires creator review. Investigation stops when no unresolved consequential impact remains within task scope; the rationale and remaining uncertainty are recorded.

## 5. Cross-platform compatibility

The canonical Core is platform-neutral: portable project files, JSON contracts, documented procedures, and a Python CLI. Each platform adapter is responsible for native skill packaging, file access, and tool invocation. Adapters are conformant only after passing shared conformance tests. Model-level reasoning quality is evaluated separately from deterministic tool behavior. Compatibility is not claimed for platforms that cannot provide the required workspace and execution capabilities.

## 6. Creator control, privacy and security

Routine reading, graph inspection, and evidence-backed graph maintenance may be automated within host permissions. Protected core changes, major extensions, destructive operations, and consequential actions require approval under project policy. Destructive operations require a verified recovery point. Local-first storage is a design preference, not a security guarantee. External AI or service transfers must be disclosed; secrets must not be stored in graph records or logs. AI risk assessments are not legal advice, security certification, or guarantees.

## 7. Evaluation questions

The framework's hypotheses remain open:

- Does graph-guided retrieval reduce files inspected, repeated discovery, tokens, or elapsed time?
- Does ripple analysis improve recall of confirmed impacts without creating excessive false positives?
- Does it reduce incomplete changes and regressions?
- Can graph relationships remain accurate after internal and external edits?
- Can nontechnical creators understand plans and approvals without excessive burden?

A fair comparison must use the same project snapshot, task requests, model version, tool permissions and environment where feasible. An independently prepared reference set should identify expected impacts, conflicts and acceptance tests. Report false positives, missed impacts, unresolved cases, model variability, and cost—not only successful examples.

## 8. Limitations and current status

Core 0.1 is a reference implementation, not a finished autonomous framework. Four included unit tests pass in the development environment. This confirms only the tested mechanical behaviors. No cross-platform adapter has yet been built; no baseline-versus-INTENT study has been run; and no claim of improved agent performance is made. The next steps are a sample application graph, a platform adapter, conformance tests, controlled external-edit tests, and a controlled evaluation.

## References

[1] J. Van Clief and D. McDermott, “Interpretable Context Methodology: Folder Structure as Agentic Architecture,” arXiv:2603.16021, 2026. https://arxiv.org/abs/2603.16021

[2] B. Li, X. Sun, H. Leung, and S. Zhang, “A survey of code-based change impact analysis techniques,” *Software Testing, Verification and Reliability*, 23(8), 613–646, 2013. DOI: 10.1002/stvr.1475.

[3] M. Kretsou et al., “Change impact analysis: A systematic mapping study,” *Journal of Systems and Software*, 174, 110892, 2021. DOI: 10.1016/j.jss.2020.110892.

[4] F. Tian et al., “The impact of traceability on software maintenance and evolution: A mapping study,” *Journal of Software: Evolution and Process*, 33(10), e2374, 2021. DOI: 10.1002/smr.2374.

[5] S. Zhou et al., “Filesystem-Based Memory for LLM Agents: Organization, Evolution, and Sustainability,” arXiv:2607.26637, 2026. https://arxiv.org/abs/2607.26637

**Research integrity note:** This is a working proposal, not a peer-reviewed publication. Cited arXiv works are preprints. The literature is selective, not a systematic review. Core test results are limited to the included test suite; empirical effectiveness remains untested.
