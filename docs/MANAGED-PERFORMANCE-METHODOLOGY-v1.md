# Managed Performance Methodology v1

This document preserves the original non-collecting performance design. The
canonical machine-readable contract is
`managed-performance-methodology-v1.json`.

The design fixes the managed same-host system, four paired suite/topology arms,
three seeded blocks, warm-up ordering, central operations, failure schedules,
application-body byte accounting, persisted-role byte accounting, monotonic
latency measurement, invalid-attempt handling, and suite-separated descriptive
statistics. It permits no pooling across suites or threshold profiles and no
hypothesis test or suite-superiority interpretation.

No retained v1 performance corpus exists. The v1 schemas and identifiers remain
available only to make the evolution of the measured contract explicit; the
retained result uses the separate v2 methodology.
