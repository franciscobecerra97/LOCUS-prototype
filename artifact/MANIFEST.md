# Manifest and Safety Policy

`artifact_manifest.json` records the artifact identifier, schema identifier,
and a sorted list of member paths, sizes, and SHA-256 digests. These entries
bind the standalone repository contents used by `integrated-artifact --check`.

The manifest includes source, tests, public vectors and configuration, retained
aggregate evidence, evaluator documents, and licenses. It excludes Git
metadata, identities, credentials, keys, live state, logs, packet traces,
caches, virtual environments, build products, staging paths, checkpoints, and
manuscript source.

Verification checks canonical membership and every member digest without Git
metadata. It also scans for local developer paths, private-key material, and
forbidden generated files. The included `.gitattributes` keeps text files on
canonical LF line endings, including Docker and Compose configuration.
