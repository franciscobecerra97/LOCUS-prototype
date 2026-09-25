# Platform Validation Notes

## Windows reference result

The complete workflow passed on Windows with Docker Desktop:

- manifest and retained-evidence verification;
- Python formatting, linting, typing, and tests;
- native Rust builds, tests, and fixed vectors;
- managed deployment graph validation; and
- the disposable end-to-end smoke across all four suite/topology arms, four
  clean Clients, 26 valid recovery subsets, lifecycle/reset checks, role-state
  and output audits, and exact cleanup.

## Ubuntu-WSL compatibility attempt

A same-machine Ubuntu 24.04.3 LTS WSL2 attempt used x86_64, Docker
CLI/Engine 29.6.1, Compose 5.3.0, Python 3.12.13, `uv` 0.11.29, and Rust
1.83.0. Repository verification, dependency installation, Python/native
checks, and graph validation passed.

The managed smoke did not pass. Concurrent Manager-created Client creation
returned normalized HTTP 400 twice. A later diagnostic rerun could not begin
because Docker Desktop 4.82.0 failed to start with a malformed host
`dockerInference` endpoint. Each attempted smoke removed its exact disposable
project resources, and no retained evidence was written.

This is a partial same-machine compatibility observation, not a clean-host or
independent reproduction. It does not establish a Linux managed-runtime result,
broad portability, or production support.
