# LOCUS Bounded Attempt-Control Model

LOCUS uses a distinct five-authorizer configuration with a 4-of-5
authorization quorum. Each party maintains local attempt state and emits
signed attempt certificates. Ordinary restart preserves each party's local
history.

The executable model deliberately includes coordinated rollback. If enough
party histories are restored together, the quorum can authorize additional
attempts because no global monotonic witness or consensus authority exists.
LOCUS therefore provides neither a global lifetime attempt bound nor a
rollback-resistant global rate limit.

Run the bounded model and seven registered scenarios with:

```console
uv run --frozen python tasks.py integrated-attempt-boundary
```

The wrapper validates the configured authorizers and quorum, the model and
certificate schemas, and the absence of a monotonic-witness role before
running the scenarios. Reaching the bounded state limit without a
counterexample is reported as `no-counterexample-within-bound`; it is not a
proof for unbounded executions.

These tests are negative regression controls. They show that below-threshold
copied state can require live infrastructure participation while also making
clear that a persistently authorized online attacker is not globally bounded
by this implementation.
