# Installation

The fully exercised reference environment is Windows with Docker Desktop. A
native-Linux workflow is included as an unverified compatibility path rather
than a claimed result.

## Requirements

- Python 3.12;
- `uv` 0.11.29;
- Rust 1.83.0 with Cargo; and
- Docker with the Compose plugin.

From the repository root:

```console
uv sync --frozen
uv run --frozen python tasks.py integrated-artifact --check
```

No cloud, identity-provider, or multi-host credentials are required. Continue
with [`../QUICKSTART.md`](../QUICKSTART.md) for quality, graph, interactive,
and disposable end-to-end commands.
