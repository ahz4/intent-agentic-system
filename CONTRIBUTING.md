# Contributing to INTENT

Thank you for helping test and improve this experimental project. Critical feedback and reproducible failures are especially valuable at this stage.

## Before opening an issue or pull request

1. Check existing issues and pull requests for duplicates.
2. For bugs, provide a minimal reproducible example, exact commands, expected behavior, actual behavior, OS, and Python version.
3. Remove credentials, personal information, proprietary code, and other sensitive data from examples and logs.

## Development

- Keep changes small and focused.
- Preserve the distinction between graph-connected **candidates** and semantically **confirmed** impacts.
- Do not silently change the meaning of an existing relationship type, schema field, folder, or safety invariant.
- Add or update tests for behavior changes.
- Update relevant documentation and `CHANGELOG.md`.
- Run `python -m unittest discover -s tests -v` before submitting.

## Pull requests

Explain the problem, proposed change, alternatives considered, compatibility impact, and tests performed. State clearly if tests were not run. Do not claim broader agent performance improvements without reproducible comparative evidence.

By submitting a contribution, you agree that it may be distributed under the repository's Apache-2.0 license, subject to your rights to make that contribution.
