# LOCUS Quick Start

This repository contains the managed LOCUS reference implementation, pinned
dependencies, public test vectors, automated tests, Docker configuration, and
retained privacy-safe evaluation records. It requires no external cloud or
identity-provider credentials.

The fully exercised reference environment is Windows with Docker Desktop.
Native Linux is documented as an unverified compatibility path; no independent
reproduction or broad portability claim is made.

## 1. Prerequisites

- Python 3.12;
- [uv](https://docs.astral.sh/uv/) 0.11.29;
- Rust 1.83.0 with Cargo; and
- Docker with the Compose plugin and permission to create local containers,
  networks, and volumes.

Docker must be running before deployment commands are used. All browser
endpoints bind only to `127.0.0.1`.

## 2. Install

Run every command from the repository root:

```console
uv sync --frozen
```

## 3. Verify

Verify repository membership and digests, the retained corpus manifests, and
byte-identical regeneration of the committed performance summaries:

```console
uv run --frozen python tasks.py integrated-artifact --check
```

Run the Python and native quality checks:

```console
uv run --frozen python tasks.py integrated-check
```

Validate the deployment manifest and resolved Compose graph:

```console
uv run --frozen python tasks.py integrated-config
```

All three commands exit with status zero on success.

## 4. Run LOCUS

```console
uv run --frozen python tasks.py integrated-start
```

The command prints a JSON result containing `manager_url`, normally
`http://127.0.0.1:8765/`. Open that address in a browser. The Manager creates
isolated Client instances and shows each Client's loopback URL. The interfaces
support enrollment, package export/import, clean-Client recovery, lifecycle
actions, and normal whole-system shutdown.

Use **Stop system** in the Manager for normal shutdown. If the UI is no longer
reachable, preserve state while removing the exact project containers and
networks with:

```console
uv run --frozen python tasks.py integrated-stop
```

The following command is an irreversible local reset. It removes all
exact-project volumes and invalidates packages that depend on the erased
deployment state:

```console
uv run --frozen python tasks.py integrated-stop --reset-state
```

## 5. Optional end-to-end check

```console
uv run --frozen python tasks.py integrated-smoke
```

This disposable workflow exercises every registered suite/topology arm and
cleans up its exact Docker project. It checks implementation conformance; it is
not a cryptographic proof or a new evidence collection.

Do not run the state, flow, or performance collection commands during artifact
review, and never use real private keys, credentials, identities, or recovery
information. All supplied fixtures are synthetic.

See [`README.md`](README.md) for architecture and command details and
[`artifact/EVALUATION.md`](artifact/EVALUATION.md) for the evaluator sequence
and interpretation limits.
