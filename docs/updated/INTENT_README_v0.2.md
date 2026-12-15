# INTENT — Intent-Centered Agentic System

**Build what you mean, not just what you prompt.**

INTENT is an open-source project exploring a more coherent way for AI agents to create and maintain applications. Its foundation is a structured project workspace: folders provide persistent organization, while a graph connects application concepts to one another and to the files where they live.

I started INTENT because I wanted AI to understand a project as a whole, not just respond to isolated prompts. A change to one feature can affect data, interfaces, tests, documentation and other features. INTENT aims to help an AI investigate those consequences before implementation, while keeping the creator informed and in control.

## What makes INTENT different?

INTENT combines three parts:

1. **Foundation:** a standardized folder layout, graph format and relationship rules.
2. **Engine:** repeatable tools for initializing, validating and traversing the project graph.
3. **Agent Skill:** instructions for an AI agent to interpret intent, inspect evidence, propagate impact, resolve conflicts, request approval, implement and verify.

The graph rules are standardized, while project-specific nodes and relationships can vary within those rules. The AI may discover project relationships, but it must not invent or redefine the framework itself.

## Ripple-Based Impact Propagation

Instead of immediately editing the first relevant file, the agent starts at the graph node closest to the requested change. It follows relevant relationships, checks current evidence, investigates consequential indirect effects, and distinguishes possible impacts from confirmed ones. It then identifies conflicts and prepares one coherent plan before implementation. After changes, it checks new impacts, runs tests and updates project records.

A graph connection is not proof that a change is required. The agent must inspect evidence. INTENT aims to make this investigation systematic and traceable, not to promise that every dependency will be found.

## Cross-platform by design

The INTENT Core is platform-independent: ordinary project files, JSON contracts, documented procedures and a command-line tool. Each AI platform may need its own adapter for skill packaging, file access and command execution. Adapters may change how INTENT is invoked, but must not change what INTENT means. Platforms without the necessary workspace and execution capabilities can only provide advisory mode.

## Current implementation status — Core 0.1.0

A first working reference implementation is included. It can:

- create the standard INTENT folder structure without overwriting an existing non-empty INTENT directory;
- create a versioned JSON graph, a JSON Schema 2020-12 contract, and core relationship registry;
- validate graph fields, IDs, references, statuses, evidence and path boundaries;
- perform deterministic graph traversal over verified impact-propagating relationships;
- produce candidate-only ripple reports;
- run an automated test suite (five tests passed in the development run).

It cannot yet infer all semantic relationships from source code, automatically confirm impacts, edit application code, enforce operating-system permissions, provide a complete migration system, or integrate with every AI platform. No cross-platform adapters or controlled performance evaluation are included yet. This is a working foundation, not a finished autonomous builder.

## The research idea

My research was inspired by *Interpretable Context Methodology: Folder Structure as Agentic Architecture* by Jake Van Clief and David McDermott. That work explores the use of folder structures and readable files as an agentic workspace. INTENT builds on the broader idea by adding a project graph that links concepts and files, plus a ripple-based process for investigating change impact.

## What comes next

- Build a realistic sample project and maintain its graph.
- Add stronger graph evidence and external-edit detection.
- Formalize and test impact classification, conflicts and stopping rules.
- Build the first platform adapter.
- Compare baseline and INTENT-enabled agents under controlled conditions.

I intend to measure whether INTENT improves reliability and reduces retrieval effort rather than assume that it does.

## Open source and collaboration

The intended direction remains open source and commercially usable. Earlier licensing proposal: Apache-2.0 for software and CC BY 4.0 for original documentation. Actual license texts and third-party rights must be checked before public release.

Contributions can include testing, code, documentation, research, examples and criticism. The goal is the smallest reliable framework that helps an AI understand a project and make coherent changes without transferring unnecessary complexity to the creator.
