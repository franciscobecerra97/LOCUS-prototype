# Managed Performance Preflight v1

The preflight is a non-retaining operational check for the v2 performance
schedule. It runs one exact 27-slot `appss-3of5` project: one warm-up, 26
measured operations, the configured storage/role snapshots, positive controls,
validation, and exact cleanup.

Run it with:

```console
uv run --frozen python tasks.py integrated-performance-evidence --preflight
```

The recorded preflight completed 27/27 slots with 26 measured operations, zero
invalid attempts, passing output-safety checks, and no retained files. It is
not part of the sealed performance corpus and does not add a performance claim.
