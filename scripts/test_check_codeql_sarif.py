"""Offline regression tests for the fail-closed CodeQL gate."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_codeql_sarif import check_reports, main


def _report(
    language: str,
    *,
    results: object = None,
    successful: bool = True,
    tool_name: object = "CodeQL",
    organization: object = "GitHub",
) -> dict[str, object]:
    """Build a synthetic, language-specific CodeQL report."""
    return {
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": tool_name,
                        "organization": organization,
                        "rules": [{"id": f"{language}/synthetic-rule"}],
                    },
                },
                "invocations": [{"executionSuccessful": successful}],
                "results": [] if results is None else results,
            },
        ],
    }


class CodeqlSarifTests(unittest.TestCase):
    """Require both language reports and refuse all reported results."""

    def setUp(self) -> None:
        """Create an isolated report directory with two clean fixtures."""
        self.directory = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.directory)
        self.write_report("python.sarif", _report("py"))
        self.write_report("actions.sarif", _report("actions"))

    def write_report(self, filename: str, report: object) -> None:
        """Write one synthetic report without invoking CodeQL."""
        (self.directory / filename).write_text(json.dumps(report), encoding="utf-8")

    def test_clean_reports(self) -> None:
        """Both complete reports with no results pass."""
        self.assertEqual(check_reports(self.directory), 0)

    def test_missing_and_extra_reports(self) -> None:
        """Require exactly both expected language reports."""
        (self.directory / "python.sarif").unlink()
        with self.assertRaises(ValueError):
            check_reports(self.directory)
        self.write_report("python.sarif", _report("py"))
        self.write_report("extra.sarif", _report("py"))
        with self.assertRaises(ValueError):
            check_reports(self.directory)

    def test_wrong_language(self) -> None:
        """A renamed report from another language cannot satisfy the gate."""
        self.write_report("python.sarif", _report("actions"))
        with self.assertRaises(ValueError):
            check_reports(self.directory)

    def test_unexpected_tool_identity(self) -> None:
        """Reject legacy or foreign tool identities and incorrect publishers."""
        for tool_name, organization in (
            ("CodeQL command-line toolchain", "GitHub"),
            ("Other tool", "GitHub"),
            ("CodeQL", "Other organization"),
            (None, "GitHub"),
            ("CodeQL", None),
        ):
            with self.subTest(tool_name=tool_name, organization=organization):
                self.write_report(
                    "actions.sarif",
                    _report("actions", tool_name=tool_name, organization=organization),
                )
                with self.assertRaisesRegex(ValueError, "Unexpected analysis tool"):
                    check_reports(self.directory)

    def test_invalid_envelope(self) -> None:
        """Reject invalid versions, absent runs and malformed results."""
        for document in (
            {},
            {"version": "2.0", "runs": []},
            {"version": "2.1.0", "runs": []},
            {"version": "2.1.0", "runs": [None]},
            {"version": "2.1.0", "runs": [{}, {}]},
            _report("py", results="invalid"),
            _report("py", results=[None]),
        ):
            with self.subTest(document=document):
                self.write_report("python.sarif", document)
                with self.assertRaises(ValueError):
                    check_reports(self.directory)

    def test_invalid_json(self) -> None:
        """Reject malformed JSON, duplicate keys and non-JSON constants."""
        for content in (
            "{",
            '{"version":"2.1.0","version":"2.1.0"}',
            '{"version":NaN}',
        ):
            with self.subTest(content=content):
                (self.directory / "python.sarif").write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    check_reports(self.directory)

    def test_findings(self) -> None:
        """Do not filter by severity, baseline state or suppression."""
        for result in (
            {"ruleId": "py/synthetic-rule", "level": "note"},
            {"ruleId": "py/synthetic-rule", "baselineState": "unchanged"},
            {"ruleId": "py/synthetic-rule", "suppressions": [{"kind": "inSource"}]},
        ):
            with self.subTest(result=result):
                self.write_report("python.sarif", _report("py", results=[result]))
                self.assertEqual(check_reports(self.directory), 1)

    def test_failed_invocation(self) -> None:
        """An explicitly unsuccessful invocation cannot pass."""
        self.write_report("python.sarif", _report("py", successful=False))
        with self.assertRaises(ValueError):
            check_reports(self.directory)

    def test_cli_status(self) -> None:
        """Preserve distinct clean, finding and invalid-evidence exit statuses."""
        with patch("sys.argv", ["gate", str(self.directory)]):
            self.assertEqual(main(), 0)
            self.write_report(
                "python.sarif", _report("py", results=[{"ruleId": "py/synthetic-rule"}])
            )
            self.assertEqual(main(), 1)
            (self.directory / "actions.sarif").unlink()
            self.assertEqual(main(), 2)

    def test_missing_argument(self) -> None:
        """Reject an absent report directory argument."""
        with patch("sys.argv", ["gate"]):
            self.assertEqual(main(), 2)
