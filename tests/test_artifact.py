from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import tasks
from locus.artifact import (
    ARTIFACT_ID,
    audit_source,
    build_artifact,
    extracted_archive_paths,
    select_artifact_paths,
    verify_archive,
    verify_evidence_in_temporary_directory,
)

ROOT = Path(__file__).resolve().parents[1]


class ArtifactTests(unittest.TestCase):
    def test_allowlist_excludes_local_state_and_manuscript(self) -> None:
        selected = select_artifact_paths(
            (
                ".venv/secret.py",
                "LICENSE",
                "artifact/README.md",
                "dist/artifact.zip",
                "docs/security-matrix-v2.json",
                "evidence/retained/managed-flow-v1/manifest.json",
                "paper/main.tex",
                "target/debug/native.so",
            )
        )
        self.assertEqual(
            selected,
            (
                "LICENSE",
                "artifact/README.md",
                "docs/security-matrix-v2.json",
                "evidence/retained/managed-flow-v1/manifest.json",
            ),
        )

    def test_current_artifact_includes_required_inputs(self) -> None:
        paths = audit_source(ROOT, include_untracked=True)
        self.assertIn("artifact/EVALUATION.md", paths)
        self.assertIn("artifact/PLATFORM-NOTES.md", paths)
        self.assertIn("docs/decoder-transition-inventory.json", paths)
        self.assertIn("locus/artifact.py", paths)
        self.assertGreater(len(paths), 100)

    def test_committed_corpora_verify_without_collection(self) -> None:
        report = verify_evidence_in_temporary_directory(ROOT)
        self.assertEqual(report["status"], "verified-byte-identical-no-collection")
        self.assertEqual(report["performance_raw_attempt_count"], 324)

    def test_artifact_archive_is_deterministic_and_self_verifying(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "README.md").write_text("LOCUS\n", encoding="utf-8")
            first = root / "first.zip"
            second = root / "second.zip"
            with patch("locus.artifact.repository_is_clean", return_value=True):
                build_artifact(root, ("README.md",), first)
                build_artifact(root, ("README.md",), second)
            self.assertEqual(
                hashlib.sha256(first.read_bytes()).digest(),
                hashlib.sha256(second.read_bytes()).digest(),
            )
            report = verify_archive(first)
            self.assertEqual(report["artifact"], ARTIFACT_ID)
            self.assertEqual(report["status"], "verified")

    def test_extracted_artifact_check_uses_manifest_without_git(self) -> None:
        paths = audit_source(ROOT, include_untracked=True)
        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            archive_path = temporary_root / "artifact.zip"
            with patch("locus.artifact.repository_is_clean", return_value=True):
                build_artifact(ROOT, paths, archive_path)
            with zipfile.ZipFile(archive_path) as archive:
                archive.extractall(temporary_root / "extracted")
            extracted_root = (
                temporary_root / "extracted" / "locus-reference-implementation-v1"
            )
            with patch(
                "locus.artifact.subprocess.run",
                side_effect=AssertionError("Git must not be consulted"),
            ):
                self.assertEqual(
                    audit_source(extracted_root, include_untracked=True), paths
                )
            self.assertEqual(extracted_archive_paths(extracted_root), paths)
            (extracted_root / "README.md").write_text("tampered\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "entry digest changed"):
                audit_source(extracted_root, include_untracked=True)

    def test_manifest_schema_is_release_neutral(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "docs"
                / "schemas"
                / "reference-implementation-artifact-manifest-v1.schema.json"
            ).read_bytes()
        )
        self.assertEqual(schema["properties"]["artifact"]["const"], ARTIFACT_ID)
        self.assertEqual(
            set(schema["required"]),
            {"artifact", "entries", "manifest_schema_id"},
        )
        self.assertNotIn("release_authorization", schema["properties"])

    def test_integrated_parser_requires_an_explicit_artifact_mode(self) -> None:
        parser = tasks.build_integrated_parser()
        arguments = parser.parse_args(["integrated-artifact", "--check"])
        self.assertTrue(arguments.check)
        with self.assertRaises(SystemExit):
            parser.parse_args(["integrated-artifact"])


if __name__ == "__main__":
    unittest.main()
