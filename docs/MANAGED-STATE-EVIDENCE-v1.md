# Managed State Evidence Profile v1

The retained corpus at `evidence/retained/managed-state-v1/` contains 42
aggregate-only reports: 18 Yi, 18 aPPSS, and six common reports. All inputs are
synthetic. Records contain versioned identifiers, counts, Boolean checks,
bounded error categories, hashes, and explicit interpretation limits; they do
not contain cues, candidate values, recovery secrets, plaintext protected
keys, credentials, or raw role-state bytes.

The scenarios cover cloud-only, below-threshold party, matching combined,
threshold-compromise, lifecycle, Client-reset, package, controller, and
credential-state views for the exact same-host managed deployment. Positive
controls ensure that the scanner and inventory logic detect deliberately
inserted prohibited fields.

The corpus is sealed and append-only. Artifact evaluation verifies its closing
manifest and must not recollect or overwrite it. The reports support bounded
implementation-state claims for the declared inventory. They are not
cryptographic proof, a completeness proof for all possible state, forensic
erasure evidence, or a multi-host/independently administered result.
