# Decoder and Durable-Transition Assurance Inventory

The machine-readable inventory in
[`decoder-transition-inventory.json`](decoder-transition-inventory.json) maps
the implementation's external request surfaces and durable state transitions
to their strict decoders, negative tests, authenticated transport checks, and
retry/crash controls. Its schema is
[`schemas/decoder-transition-inventory.schema.json`](schemas/decoder-transition-inventory.schema.json).

## Covered external surfaces

The inventory covers the authenticated RPC envelope, admission service,
operator/discovery service, resolver, storage gateway, recovery parties,
Manager API, controller API, managed Client API, and versioned wire codecs.
The accompanying test compares every active route literal in the relevant
source files with the inventory, so adding an unrecorded route fails the check.

## Covered durable transitions

The inventory covers admission replay state, immutable backup creation,
descriptor and current-pointer publication, party-state installation and
retirement, lifecycle-controller replay records, Client reset/destruction,
successor publication, and evidence publication boundaries. Every transition
is linked to tests for malformed input, exact retry, monotonicity, crash
recovery, or atomic publication as applicable.

## Interpretation

This inventory is implementation assurance, not retained evaluation evidence
or a cryptographic proof. It demonstrates that the current route and durable-
transition set has explicit parser and test coverage. It does not prove that
the inventory is universally complete, that the deployment is secure against
a hostile local operator, or that the implementation is production-ready.
