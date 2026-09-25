# LOCUS Reference Implementation

This repository contains the self-contained reference implementation and
evaluation artifact for LOCUS, a composed private-key backup and recovery
system. Start with [`QUICKSTART.md`](QUICKSTART.md) to install the pinned
dependencies, verify the repository, run the automated checks, and launch the
interactive system.

The repository includes the implementation, native cryptographic components,
public test vectors, automated tests, same-host Docker deployment, evaluation
methodology, and retained privacy-safe aggregate results. It contains no
credentials, live service state, real recovery data, or manuscript source.

## What the implementation provides

LOCUS turns structured recovery input into deterministic bytes through a
versioned CuePolicy, passes suite-bound password material to one selected
password-protected threshold recovery suite, derives an encryption key from
the recovered high-entropy output, and uses that key to protect a private-key
backup. The encrypted backup is stored separately from recovery-party state.

The managed reference deployment provides:

- a loopback Manager UI and dynamically created loopback Client UIs;
- a constrained lifecycle controller for the local Docker deployment;
- separate Manager/controller, Client/controller, Manager/browser, and
  Client/browser networks;
- local synthetic admission with proof-key-bound capabilities;
- authenticated discovery, descriptors, bundles, receipts, and current state;
- an application storage gateway backed by a local S3-compatible service;
- a deterministic resolver used by the composite CuePolicy;
- five authenticated authorizer/recovery-party services;
- selectable Yi and aPPSS recovery suites with 2-of-3 and 3-of-5 profiles;
- a distinct 4-of-5 authorization quorum;
- four registered CuePolicies;
- clean-Client package import and recovery; and
- same-suite and cross-suite successor epochs without in-place state
  conversion or automatic fallback.

The demonstrated profile runs on one host, one Docker engine, and one
operator. Container and network separation do not establish host separation
or independent administration. The implementation does not establish
real-provider behavior, human usability, production security, forensic
erasure, a global rollback-resistant attempt bound, or independent
cryptographic review.

## Security-relevant deployment boundaries

The one-shot bootstrap container has no network and no Docker socket. It drops
all capabilities except `CHOWN` and `DAC_READ_SEARCH`, which are used to create
and revalidate owner-only role credentials before unprivileged services start.

Only the lifecycle controller mounts the Docker socket. The Manager and Client
containers do not. Manager requests reach the controller on `management`;
Client self-lifecycle requests use the disjoint `client-lifecycle` network.
The `manager-edge` network publishes only the Manager path and `browser-edge`
publishes only Client paths. A Client cannot reach the Manager UI or API.

Client `stop`, `kill`, and `restart` operations are destructive volatile
resets. Starting a stopped or killed Client preserves its public Client ID but
rotates its process proof identity and clears its server-side key slot,
package cache, and operation/session state. Destroying a Client removes its
container and public ID. A browser document that was already loaded can remain
rendered until it is closed or reloaded; these controls are not forensic
erasure.

The managed certificate authority is valid for 366 days and role TLS
certificates for 365 days. There is no in-place renewal. Expired or
manifest-incompatible state fails closed and requires an explicit full reset.

## Requirements

- Python 3.12;
- [uv](https://docs.astral.sh/uv/) 0.11.29;
- Rust 1.83.0 with Cargo; and
- Docker with the Compose plugin.

The fully exercised reference environment is Windows with Docker Desktop. A
native-Linux runbook is included, but this repository does not claim a
completed Linux managed-runtime result, broad portability, or independent
reproduction.

Run every command from the repository root.

## Install and verify

Install the exact locked dependency environment:

```console
uv sync --frozen
```

Verify repository membership and digests, validate the retained corpus
manifests, and regenerate the committed performance summaries in a temporary
directory:

```console
uv run --frozen python tasks.py integrated-artifact --check
```

Run formatting, linting, type checks, Python tests, native tests, and public
vectors:

```console
uv run --frozen python tasks.py integrated-check
```

Validate the canonical deployment manifest and resolved Compose graph:

```console
uv run --frozen python tasks.py integrated-config
```

Each command exits with status zero on success.

## Run LOCUS interactively

Start the service plane and Manager UI:

```console
uv run --frozen python tasks.py integrated-start
```

The command prints a JSON object containing `manager_url`, normally
`http://127.0.0.1:8765/`. Open it in a browser. The Manager creates isolated
Client instances and displays each Client's separate loopback URL. Enrollment,
package export/import, clean-Client recovery, lifecycle actions, and normal
whole-system shutdown are available through the two UIs.

Use **Stop system** in the Manager for normal shutdown. If the UI is no longer
reachable, remove the exact project containers and networks while preserving
role/provider volumes with:

```console
uv run --frozen python tasks.py integrated-stop
```

To irreversibly remove all exact-project volumes, credentials, provider
objects, party state, and enrolled epochs, run:

```console
uv run --frozen python tasks.py integrated-stop --reset-state
```

After a full reset, packages that depend on the erased deployment state can no
longer recover.

## Run the disposable end-to-end check

```console
uv run --frozen python tasks.py integrated-smoke
```

This check exercises all four suite/topology arms, 26 valid threshold subsets,
four isolated clean Clients, lifecycle and reset behavior, role-state audits,
output-safety scans, and exact cleanup. It is an implementation-conformance
check, not a cryptographic proof or a new evidence collection.

## Additional verification commands

Reproduce the bounded attempt-control model and its rollback counterexamples:

```console
uv run --frozen python tasks.py integrated-attempt-boundary
```

This verifies local signed attempt certificates and the five-authorizer,
4-of-5 authorization configuration. The rollback scenarios demonstrate that
the system does not provide a global, lifetime, or rollback-resistant attempt
bound.

The repository also contains state, flow, and performance collection commands.
They are included for transparency, but the committed corpora are sealed and
must not be overwritten, pooled with new runs, or presented as new evidence.
Artifact reviewers should use the read-only verification command above rather
than rerunning collection.

## Retained evaluation records

The checked-in evaluation material contains:

- 42 aggregate-only persistent-state reports: 18 Yi, 18 aPPSS, and six common
  reports;
- 30 payload-free service-flow reports: 12 Yi, 12 aPPSS, and six common
  reports; and
- 324 scheduled performance attempts, comprising 12 warm-ups and 312 measured
  observations across 24 separate summary groups and 12 non-pooled matched
  comparisons.

All supplied inputs are synthetic. Performance results are descriptive for the
same-host, single-operator, local-S3-compatible profile. They do not establish
suite superiority, scalability, WAN behavior, multi-host behavior, production
capacity, or real-provider performance.

## Repository layout

| Path | Purpose |
| --- | --- |
| `tasks.py` | Supported command-line entry point |
| `locus/` | Python implementation and Manager/Client UI assets |
| `appss-core/` | Native aPPSS component and public vector |
| `tpass-core/` | Native Yi TPASS component and public vector |
| `tpass-python/` | PyO3 bindings for both native suites |
| `deploy/` | Dockerfile, Compose graphs, fixtures, and manifests |
| `tests/` | Unit, integration, boundary, and conformance tests |
| `docs/` | Protocol contracts, schemas, methodology, and runbooks |
| `evidence/retained/` | Sealed aggregate state, flow, and performance records |
| `artifact/` | Evaluator instructions and platform notes |

See [`artifact/EVALUATION.md`](artifact/EVALUATION.md) for the bounded evaluator
workflow and [`docs/NATIVE-LINUX-COMPATIBILITY-RUNBOOK.md`](docs/NATIVE-LINUX-COMPATIBILITY-RUNBOOK.md)
for the unverified native-Linux compatibility path.

## Safety and interpretation

Use only generated keys, fictional cues, generated credentials, and disposable
local services. Never supply real private keys, credentials, accounts,
identities, or personal recovery information.

Passing tests demonstrates behavior of this implementation in the tested
environment. It does not prove the cryptographic constructions, discharge the
documented suite-mapping assumptions, establish human usability, or certify
the system for production use.
