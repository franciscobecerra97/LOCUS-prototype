# Managed Flow Evidence Profile v1

The retained corpus at `evidence/retained/managed-flow-v1/` contains 30
payload-free reports: 12 Yi, 12 aPPSS, and six common reports. The collector
records role-to-role contact, route categories, success/failure classes, byte
counts, and explicit bindings to the managed graph. It does not retain HTTP
payloads, packet captures, credentials, cues, candidate values, or secret
material.

The fixed scenarios exercise enrollment, package transfer, clean-Client
recovery, lifecycle and reset behavior, storage separation, and the expected
online-party path for both recovery suites and both threshold profiles.
Positive controls validate route accounting and prohibited-output detection.

The corpus is sealed and append-only. Artifact evaluation verifies its manifest
without recollection. These observations support only the declared information-
flow and service-boundary behavior of the same-host managed implementation.
They do not prove cryptographic secrecy, traffic-analysis resistance,
independent administration, WAN behavior, or production network security.
