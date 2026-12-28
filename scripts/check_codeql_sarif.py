"""Fail closed on missing CodeQL analysis evidence or any reported finding."""

import json
import sys
from pathlib import Path

_LANGUAGES = {"actions.sarif": "actions", "python.sarif": "py"}


class SarifError(ValueError):
    """Identify a safe, fixed SARIF contract failure."""


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate JSON keys rather than silently accepting the last value."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise SarifError("Duplicate JSON key.")
        result[key] = value
    return result


def _invalid_constant(_value: str) -> object:
    """Reject non-JSON numeric constants."""
    raise SarifError("Invalid JSON constant.")


def _validate_tool(tool: object, language: str) -> None:
    """Require CodeQL identity and language-specific query metadata."""
    if not isinstance(tool, dict):
        raise SarifError("Missing tool metadata.")
    driver = tool.get("driver")
    if (
        not isinstance(driver, dict)
        or driver.get("name") != "CodeQL"
        or driver.get("organization") != "GitHub"
    ):
        raise SarifError("Unexpected analysis tool.")
    extensions = tool.get("extensions", [])
    if not isinstance(extensions, list):
        raise SarifError("Invalid query pack metadata.")
    rule_ids: set[str] = set()
    for component in [driver, *extensions]:
        if not isinstance(component, dict):
            raise SarifError("Invalid tool component.")
        rules = component.get("rules", [])
        if not isinstance(rules, list):
            raise SarifError("Invalid query metadata.")
        for rule in rules:
            if not isinstance(rule, dict) or not isinstance(rule.get("id"), str):
                raise SarifError("Invalid query identifier.")
            rule_ids.add(rule["id"])
    if not any(rule_id.startswith(f"{language}/") for rule_id in rule_ids):
        raise SarifError("Missing language-specific query metadata.")


def _report_count(path: Path, language: str) -> int:
    """Validate the CodeQL SARIF envelope and count every result."""
    if path.is_symlink() or not path.is_file():
        raise SarifError("Expected a regular SARIF file.")
    document = json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_unique_object,
        parse_constant=_invalid_constant,
    )
    if not isinstance(document, dict) or document.get("version") != "2.1.0":
        raise SarifError("Expected SARIF 2.1.0.")
    runs = document.get("runs")
    if not isinstance(runs, list) or len(runs) != 1:
        raise SarifError("Expected exactly one analysis run.")
    run = runs[0]
    if not isinstance(run, dict):
        raise SarifError("Invalid analysis run.")
    _validate_tool(run.get("tool"), language)
    invocations = run.get("invocations", [])
    if not isinstance(invocations, list) or any(
        not isinstance(item, dict) or item.get("executionSuccessful") is not True
        for item in invocations
    ):
        raise SarifError("Analysis invocation did not succeed.")
    results = run.get("results")
    if not isinstance(results, list) or not all(
        isinstance(result, dict) and isinstance(result.get("ruleId"), str)
        for result in results
    ):
        raise SarifError("Missing or invalid results.")
    return len(results)


def check_reports(directory: Path) -> int:
    """Return the number of findings in both required language reports."""
    if directory.is_symlink() or not directory.is_dir():
        raise SarifError("SARIF directory is missing or invalid.")
    if {path.name for path in directory.glob("*.sarif")} != set(_LANGUAGES):
        raise SarifError("Expected exactly the Python and Actions SARIF reports.")
    count = 0
    for filename, language in _LANGUAGES.items():
        try:
            count += _report_count(directory / filename, language)
        except SarifError as error:
            raise SarifError(f"{filename}: {error}") from error
    return count


def main() -> int:
    """Return 0 for no findings, 1 for findings, or 2 for invalid evidence."""
    if len(sys.argv) != 2:
        print("Usage: check_codeql_sarif.py SARIF_DIRECTORY", file=sys.stderr)
        return 2
    try:
        count = check_reports(Path(sys.argv[1]))
    except SarifError as error:
        print(f"CodeQL evidence invalid: {error}", file=sys.stderr)
        return 2
    except (OSError, ValueError, RecursionError) as error:
        print(f"CodeQL evidence unreadable: {type(error).__name__}.", file=sys.stderr)
        return 2
    if count:
        print(f"CodeQL reported {count} result(s); review required.", file=sys.stderr)
        return 1
    print("CodeQL Python and Actions: both reports valid, zero results.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
