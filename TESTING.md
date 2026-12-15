# Testing INTENT Core

## Requirements

- Python 3.10 or newer.
- No third-party runtime dependencies are currently required by the core test suite.

## Run the tests from the repository root

```bash
python -m unittest discover -s tests -v
```

## Install locally and check the command-line entry point

```bash
python -m pip install -e .
intent-core --help
```

## Try it in a disposable directory

```bash
mkdir intent-sandbox
cd intent-sandbox
intent-core init .
intent-core validate .
```

The initializer creates an `INTENT/` directory. Add graph nodes and relationships to `INTENT/graph/graph.json` before running a ripple query. The seed must match an existing node ID.

Initialization is refused if any `INTENT/` path already exists, including an empty directory, file, or symlink. There is no `--force-empty` option. On caught failures, the initializer removes unchanged output from that attempt; an uncatchable interruption can leave staging artifacts or an incomplete new tree. No backup is created.

```bash
intent-core ripple feature:example --project .
```

The ripple command follows eligible graph edges and reports candidate impacts. It does not prove that those candidates need changes and does not modify application code.

## Report a test result

Include the commit or release tested, OS, Python version, commands, output, and a minimal reproducible example. Never include secrets or private project data.
