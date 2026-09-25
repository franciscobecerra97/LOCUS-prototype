"""Build and verify the standalone LOCUS implementation artifact."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
import zipfile
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import cast

ARTIFACT_ID = "LOCUS-reference-implementation-artifact-v1"
ARCHIVE_ROOT = "locus-reference-implementation-v1"
MANIFEST_SCHEMA_ID = "LOCUS-reference-implementation-artifact-manifest-v1"

ALLOWED_EXACT = frozenset(
    {
        ".gitattributes",
        ".gitignore",
        "LICENSE",
        "LICENSE-DOCUMENTATION.md",
        "LICENSES.md",
        "QUICKSTART.md",
        "README.md",
        "pyproject.toml",
        "tasks.py",
        "uv.lock",
    }
)
ALLOWED_PREFIXES = (
    "appss-core/",
    "artifact/",
    "deploy/",
    "docs/",
    "evidence/retained/",
    "locus/",
    "tests/",
    "tpass-core/",
    "tpass-python/",
)
FORBIDDEN_PARTS = frozenset(
    {
        ".git",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".uv-cache",
        ".venv",
        "__pycache__",
        "build",
        "dist",
        "target",
        "tmp",
    }
)
FORBIDDEN_SUFFIXES = (
    ".key",
    ".log",
    ".p12",
    ".pem",
    ".pfx",
    ".pdb",
    ".pyc",
    ".pyd",
    ".so",
)
LOCAL_PATH_PATTERN = re.compile(
    rb"(?:[A-Za-z]:\\Users\\[^\\/\s]+|/home/[^/\s]+|/Users/[^/\s]+)"
)
PROHIBITED_BYTES = (
    b"-----BEGIN PRIVATE KEY-----",
    b"-----BEGIN RSA PRIVATE KEY-----",
    b"-----BEGIN EC PRIVATE KEY-----",
)


@dataclass(frozen=True)
class ArtifactEntry:
    path: str
    sha256: str
    size: int


def canonical_json(value: object) -> bytes:
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    ).encode("ascii")


def _canonical_path(raw_path: str) -> str:
    normalized = raw_path.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or ".." in path.parts or normalized.startswith("./"):
        raise ValueError("artifact path is noncanonical")
    return path.as_posix()


def select_artifact_paths(paths: Iterable[str]) -> tuple[str, ...]:
    selected: list[str] = []
    for raw_path in paths:
        path = _canonical_path(raw_path)
        parts = PurePosixPath(path).parts
        if any(part in FORBIDDEN_PARTS for part in parts):
            continue
        if path.endswith(FORBIDDEN_SUFFIXES):
            continue
        if path in ALLOWED_EXACT or path.startswith(ALLOWED_PREFIXES):
            selected.append(path)
    return tuple(sorted(set(selected)))


def validate_required_paths(paths: Sequence[str]) -> None:
    required = {
        ".gitattributes",
        ".gitignore",
        "LICENSE",
        "LICENSE-DOCUMENTATION.md",
        "LICENSES.md",
        "QUICKSTART.md",
        "README.md",
        "artifact/EVALUATION.md",
        "artifact/INSTALL.md",
        "artifact/MANIFEST.md",
        "artifact/README.md",
        "artifact/PLATFORM-NOTES.md",
        "deploy/compose.managed.yaml",
        "deploy/managed-manifest.json",
        "docs/DECODER-TRANSITION-INVENTORY.md",
        "docs/decoder-transition-inventory.json",
        "docs/security-matrix-v2.json",
        "evidence/retained/managed-flow-v1/manifest.json",
        "evidence/retained/managed-performance-v2/corpus-manifest.json",
        "evidence/retained/managed-state-v1/corpus-manifest.json",
        "locus/artifact.py",
        "tasks.py",
    }
    missing = sorted(required - set(paths))
    if missing:
        raise ValueError("artifact allowlist is incomplete: " + ", ".join(missing))


def _git_output(root: Path, arguments: Sequence[str]) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout


def repository_paths(root: Path, *, include_untracked: bool) -> tuple[str, ...]:
    del include_untracked
    return tuple(
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and path.name != "artifact_manifest.json"
    )


def extracted_archive_paths(root: Path) -> tuple[str, ...]:
    """Validate an extracted artifact and return its manifest-bound paths."""

    manifest_path = root / "artifact_manifest.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    if canonical_json(manifest) != manifest_bytes:
        raise ValueError("extracted artifact manifest is noncanonical")
    if set(manifest) != {"artifact", "entries", "manifest_schema_id"}:
        raise ValueError("extracted artifact manifest envelope changed")
    if (
        manifest.get("artifact") != ARTIFACT_ID
        or manifest.get("manifest_schema_id") != MANIFEST_SCHEMA_ID
    ):
        raise ValueError("extracted artifact manifest envelope changed")

    raw_entries = manifest.get("entries")
    if not isinstance(raw_entries, list):
        raise ValueError("extracted artifact entries are invalid")
    paths: list[str] = []
    for raw_item in raw_entries:
        if not isinstance(raw_item, dict):
            raise ValueError("extracted artifact entry shape changed")
        item = cast(dict[str, object], raw_item)
        if set(item) != {"path", "sha256", "size"}:
            raise ValueError("extracted artifact entry shape changed")
        if not isinstance(item["path"], str):
            raise ValueError("extracted artifact entry path is invalid")
        path = _canonical_path(item["path"])
        if not isinstance(item["size"], int) or item["size"] < 0:
            raise ValueError("extracted artifact entry size is invalid")
        if (
            not isinstance(item["sha256"], str)
            or re.fullmatch(r"[0-9a-f]{64}", item["sha256"]) is None
        ):
            raise ValueError("extracted artifact entry digest is invalid")
        target = root.joinpath(*PurePosixPath(path).parts)
        if target.is_symlink() or not target.is_file():
            raise ValueError("extracted artifact entry is missing")
        data = target.read_bytes()
        if (
            len(data) != item["size"]
            or hashlib.sha256(data).hexdigest() != item["sha256"]
        ):
            raise ValueError("extracted artifact entry digest changed")
        paths.append(path)

    result = tuple(paths)
    if result != tuple(sorted(set(result))) or select_artifact_paths(result) != result:
        raise ValueError("extracted artifact membership is noncanonical")
    validate_required_paths(result)
    return result


def repository_is_clean(root: Path) -> bool:
    if (root / "artifact_manifest.json").is_file():
        extracted_archive_paths(root)
        return True
    return not _git_output(root, ["status", "--porcelain"]).strip()


def _identity_fragments(root: Path, *, include_git_config: bool) -> tuple[bytes, ...]:
    resolved = root.resolve()
    fragments: set[bytes] = {
        str(resolved).encode(),
        resolved.as_posix().encode(),
    }
    if not include_git_config:
        return tuple(fragments)
    for arguments in (
        ["config", "--get", "user.name"],
        ["config", "--get", "user.email"],
    ):
        result = subprocess.run(
            ["git", *arguments],
            cwd=root,
            check=False,
            capture_output=True,
        )
        if result.returncode == 0 and len(result.stdout.strip()) >= 4:
            fragments.add(result.stdout.strip())
    return tuple(fragments)


def audit_paths(
    root: Path, paths: Sequence[str], *, include_git_identity: bool = True
) -> None:
    identities = _identity_fragments(root, include_git_config=include_git_identity)
    violations: list[str] = []
    for relative in paths:
        target = root.joinpath(*PurePosixPath(relative).parts)
        if target.is_symlink() or not target.is_file():
            violations.append(f"invalid-file:{relative}")
            continue
        data = target.read_bytes()
        lowered = data.lower()
        if relative != "locus/artifact.py" and LOCAL_PATH_PATTERN.search(data):
            violations.append(f"local-path:{relative}")
        if any(fragment.lower() in lowered for fragment in identities):
            violations.append(f"developer-identity:{relative}")
        if target.suffix.lower() != ".py" and any(
            marker in data for marker in PROHIBITED_BYTES
        ):
            violations.append(f"private-key:{relative}")
    if violations:
        raise ValueError(
            "artifact privacy/anonymity audit failed (values suppressed): "
            + ", ".join(sorted(violations))
        )


def audit_source(root: Path, *, include_untracked: bool) -> tuple[str, ...]:
    manifest_path = root / "artifact_manifest.json"
    paths = (
        extracted_archive_paths(root)
        if manifest_path.is_file()
        else select_artifact_paths(
            repository_paths(root, include_untracked=include_untracked)
        )
    )
    validate_required_paths(paths)
    audit_paths(root, paths, include_git_identity=not manifest_path.is_file())
    return paths


def verify_and_regenerate_evidence(root: Path, output: Path) -> dict[str, object]:
    from locus.affordable_performance_evidence import (
        build_comparison,
        build_corpus_manifest,
        process_observations,
        validate_observation,
        validate_staged_corpus,
    )
    from locus.affordable_performance_evidence import (
        canonical_json as performance_json,
    )
    from locus.managed_flow_evidence import validate_corpus_path as validate_flow
    from locus.managed_state_evidence import validate_corpus_path as validate_state

    retained = root / "evidence" / "retained"
    state = validate_state(retained / "managed-state-v1")
    flow = validate_flow(retained / "managed-flow-v1")
    performance_root = retained / "managed-performance-v2"
    performance = validate_staged_corpus(performance_root)
    observations = [
        validate_observation(json.loads(path.read_bytes()))
        for path in sorted((performance_root / "raw").rglob("*.json"))
    ]
    summary = process_observations(observations)
    comparison = build_comparison(summary)
    manifest = build_corpus_manifest(observations, summary, comparison)
    generated = {
        "processed/summary.json": performance_json(summary),
        "derived/comparison.json": performance_json(comparison),
        "corpus-manifest.json": performance_json(manifest),
    }
    output.mkdir(parents=True, exist_ok=False)
    for relative, data in generated.items():
        target = output.joinpath(*PurePosixPath(relative).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        if data != (performance_root / relative).read_bytes():
            raise ValueError(f"regenerated evidence differs: {relative}")
    return {
        "flow_corpus_sha256": flow["corpus_sha256"],
        "performance_comparison_sha256": performance["comparison_sha256"],
        "performance_raw_attempt_count": performance["raw_attempt_count"],
        "performance_summary_sha256": performance["summary_sha256"],
        "state_records_sha256": state["records_sha256"],
        "status": "verified-byte-identical-no-collection",
    }


def verify_evidence_in_temporary_directory(root: Path) -> dict[str, object]:
    with tempfile.TemporaryDirectory() as temporary:
        return verify_and_regenerate_evidence(root, Path(temporary) / "regenerated")


def _entry(root: Path, path: str) -> ArtifactEntry:
    data = root.joinpath(*PurePosixPath(path).parts).read_bytes()
    return ArtifactEntry(path, hashlib.sha256(data).hexdigest(), len(data))


def build_manifest(root: Path, paths: Sequence[str]) -> bytes:
    """Build the canonical release-neutral manifest for a repository tree."""

    entries = tuple(_entry(root, path) for path in paths)
    return canonical_json(
        {
            "artifact": ARTIFACT_ID,
            "entries": [asdict(entry) for entry in entries],
            "manifest_schema_id": MANIFEST_SCHEMA_ID,
        }
    )


def build_artifact(
    root: Path, paths: Sequence[str], output: Path
) -> tuple[ArtifactEntry, ...]:
    if not repository_is_clean(root):
        raise ValueError("artifact archive requires a clean repository")
    if output.exists():
        raise FileExistsError("artifact archive already exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    entries = tuple(_entry(root, path) for path in paths)
    manifest = json.loads(build_manifest(root, paths))
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for entry in entries:
            info = zipfile.ZipInfo(f"{ARCHIVE_ROOT}/{entry.path}")
            info.date_time = (1980, 1, 1, 0, 0, 0)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(
                info, root.joinpath(*PurePosixPath(entry.path).parts).read_bytes()
            )
        info = zipfile.ZipInfo(f"{ARCHIVE_ROOT}/artifact_manifest.json")
        info.date_time = (1980, 1, 1, 0, 0, 0)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        archive.writestr(info, canonical_json(manifest))
    return entries


def verify_archive(archive_path: Path) -> dict[str, object]:
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        prefix = f"{ARCHIVE_ROOT}/"
        if len(names) != len(set(names)) or not all(
            name.startswith(prefix) for name in names
        ):
            raise ValueError("archive membership is noncanonical")
        manifest_name = f"{prefix}artifact_manifest.json"
        manifest_bytes = archive.read(manifest_name)
        manifest = json.loads(manifest_bytes)
        if canonical_json(manifest) != manifest_bytes:
            raise ValueError("archive manifest is noncanonical")
        if (
            manifest.get("artifact") != ARTIFACT_ID
            or manifest.get("manifest_schema_id") != MANIFEST_SCHEMA_ID
        ):
            raise ValueError("archive manifest envelope changed")
        entries = cast(list[dict[str, object]], manifest.get("entries"))
        expected_names = [f"{prefix}{item['path']}" for item in entries] + [
            manifest_name
        ]
        if names != expected_names:
            raise ValueError("archive entries differ from manifest")
        for item in entries:
            data = archive.read(f"{prefix}{item['path']}")
            if (
                len(data) != item["size"]
                or hashlib.sha256(data).hexdigest() != item["sha256"]
            ):
                raise ValueError("archive entry digest changed")
    return {
        "artifact": ARTIFACT_ID,
        "archive_sha256": hashlib.sha256(archive_path.read_bytes()).hexdigest(),
        "files": len(entries),
        "status": "verified",
    }


__all__ = [
    "ARCHIVE_ROOT",
    "ARTIFACT_ID",
    "MANIFEST_SCHEMA_ID",
    "audit_source",
    "build_artifact",
    "build_manifest",
    "canonical_json",
    "extracted_archive_paths",
    "repository_is_clean",
    "select_artifact_paths",
    "validate_required_paths",
    "verify_archive",
    "verify_evidence_in_temporary_directory",
]
