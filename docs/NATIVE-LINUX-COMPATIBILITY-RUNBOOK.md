# Native Linux Compatibility Runbook

This runbook describes a possible native-Linux execution of the standalone
repository. It is not a recorded Linux result. A successful run would establish
only compatibility with the exact recorded environment and commands; it would
not by itself establish broad portability, independent reproduction,
production readiness, or cryptographic validity.

## Prerequisites

- a clean x86_64 Linux host or VM;
- Python 3.12;
- `uv` 0.11.29;
- Rust 1.83.0 with Cargo;
- Docker Engine with the Compose plugin;
- permission to create local containers, networks, and volumes; and
- no external cloud or identity-provider credentials.

Record the distribution, kernel, architecture, Docker/Compose, Python, `uv`,
and Rust versions before starting. Use a fresh checkout and do not modify the
retained evidence directories.

## 1. Install the pinned environment

From the repository root:

```console
uv sync --frozen
```

## 2. Verify repository integrity and evidence

```console
uv run --frozen python tasks.py integrated-artifact --check
```

This must validate manifest membership and digests, all retained corpus
manifests, and byte-identical regeneration of the committed performance
summary, comparison, and closing manifest without collecting new evidence.

## 3. Run quality and graph checks

```console
uv run --frozen python tasks.py integrated-check
uv run --frozen python tasks.py integrated-config
```

Both commands must exit successfully before the managed runtime is attempted.

## 4. Run the disposable managed workflow

Ensure the Docker daemon is running, then execute:

```console
uv run --frozen python tasks.py integrated-smoke
```

The smoke check should exercise all four suite/topology arms, four isolated
clean Clients, 26 valid recovery subsets, lifecycle/reset behavior, role-state
and output audits, and exact cleanup.

If the command fails, preserve only privacy-safe status and diagnostics. Do not
retain container filesystems, credentials, service databases, packet captures,
raw logs containing request bodies, or secret-bearing state.

## 5. Cleanup

The smoke check removes its exact disposable project automatically. If it is
interrupted, remove only the exact project containers and networks while
preserving normal role volumes with:

```console
uv run --frozen python tasks.py integrated-stop
```

Use the following only if an irreversible deletion of every exact-project
volume and credential is intended:

```console
uv run --frozen python tasks.py integrated-stop --reset-state
```

## Reporting

Record:

- repository revision and `artifact_manifest.json` digest;
- environment versions;
- pass/fail for installation, artifact verification, quality/native checks,
  graph validation, managed smoke, and cleanup;
- whether the run used a clean machine and an evaluator unfamiliar with the
  implementation; and
- privacy-safe failure categories, if any.

A failed managed smoke means native-Linux execution remains unverified even if
the preceding checks pass. A successful same-machine or author-assisted run is
still not an independent reproduction unless evaluator and environment
independence are documented.
