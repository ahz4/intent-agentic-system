# Experimental Preview — INTENT Core 0.1.0

**Status: experimental. Not production-ready.**

INTENT Core 0.1.0 is an early reference implementation intended for inspection, testing, criticism, and research. It is not a complete autonomous software-building system.

## What is implemented

- A project initializer that creates the standard `INTENT/` workspace.
- A JSON graph contract and validator.
- A deterministic traversal tool that reports graph-connected candidate impacts.
- A small automated test suite for the currently implemented mechanics.

## What is not implemented

- Reliable automatic discovery of all semantic relationships in arbitrary codebases.
- Automatic semantic confirmation of impacts.
- Autonomous application-code editing or complete approval enforcement.
- Complete recovery, migration, or rollback guarantees.
- Platform adapters or verified compatibility with particular AI products.
- Evidence that INTENT improves software quality, agent reliability, or token efficiency compared with a baseline.

A ripple report is a list of candidates, not a decision that every listed item must change. Human/agent review and current evidence remain necessary.

## Safe use

- Test on a disposable copy or a new sample project.
- Keep version control and independent backups.
- Do not use it as the sole safeguard for production systems, sensitive data, security controls, or regulated workflows.
- Do not put credentials, API keys, personal data, or other secrets in graph files, prompts, or logs.
- Review all generated or modified files before using them.

## Feedback requested

Please report reproducible bugs, unclear behavior, missing tests, false-positive/false-negative ripple candidates, usability problems, and measured comparisons against a baseline. Include your operating system, Python version, exact commands, minimal example project, and expected versus actual result. Remove secrets and private data before sharing.

This preview may change incompatibly. Do not assume future versions will preserve the current file format or behavior.
