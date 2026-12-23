# Contributing

The GitHub Preview is maintained at [Odyphus/MathModel-Copilot](https://github.com/Odyphus/MathModel-Copilot). Include a small reproduction and test results with your change. Keep private workspaces, official attachments and credentials out of public reports and patches.

Read [AGENTS.md](AGENTS.md), [LICENSE_SCOPE.md](LICENSE_SCOPE.md) and [docs/MAINTENANCE.md](docs/MAINTENANCE.md). Preserve the canonical Store transactions, immutable object versions, original tests and failure boundaries. A UI, Git merge or status label must not manufacture verified evidence.

Create a dedicated environment and install the relevant extras:

```console
python -m venv .venv
python -m pip install ".[test,build]"
python -m unittest discover -s tests -p "test_*.py" -v
```

Use the interpreter inside `.venv` in the last two commands. Full historical regression additionally requires the separately obtained authorized fixture set and `.[historical]`; see [fixture instructions](docs/HISTORICAL_FIXTURES.md). A missing fixture or dependency is a limitation, not a pass.

Change only the affected behavior, retain a reproducible failing case and rerun that path. Record actual commands, interpreter/platform, expected and actual output, and remaining unexecuted checks. CI files describe intended automation; only a completed CI run proves execution.

Use the repository's pull request template to explain the user-visible problem, resulting behavior, relevant tests and risks. Keep reports from human review, independent Agent review, runtime execution and static checks separate.
