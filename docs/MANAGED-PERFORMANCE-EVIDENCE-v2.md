# Managed Performance Evidence v2

The sealed corpus is stored at
`evidence/retained/managed-performance-v2/`. It contains 324 canonical raw
attempt records, 24 summary groups, 12 matched comparisons, and a closing
manifest. Twelve attempts are warm-ups and 312 are measured. There are zero
infrastructure-invalid attempts.

Each record binds the deployment/configuration identifiers, source and graph
hashes, shared image, service identities, suite/topology arm, CuePolicy,
resolver, provider, block, seed, failure schedule, and privacy-safe
pseudonymous project/client/package identifiers. Metrics cover monotonic
end-to-end and phase latency, application-body bytes by role, and persisted
bytes by role.

The artifact verifier validates every raw record, recomputes the summary,
comparison, and closing manifest in a temporary directory, and requires
byte-identical output. It does not rerun the experiment.

The corpus is descriptive evidence for one Windows/Docker Desktop,
same-host/single-operator, local-S3-compatible execution. It does not establish
suite superiority, scalability, WAN or real-provider behavior, multi-host
behavior, production capacity, or cryptographic security.
