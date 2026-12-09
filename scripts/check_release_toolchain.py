"""Verify the exact release-toolchain pins before invoking the build tools."""

import argparse
import re
import tomllib
from collections.abc import Callable
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

_REQUIRED_TOOLS = {"twine", "uv-build"}


def read_tool_pins(requirements: str) -> dict[str, str]:
    """Read exactly one stable, unconditional version pin for each release tool."""
    pins: dict[str, str] = {}
    for number, raw_line in enumerate(requirements.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"(twine|uv-build)==([0-9]+\.[0-9]+\.[0-9]+)", line)
        if match is None:
            raise ValueError(f"Invalid release-tool pin on line {number}")
        name, pinned_version = match.groups()
        if name in pins:
            raise ValueError(f"Duplicate release-tool pin: {name}")
        pins[name] = pinned_version
    if pins.keys() != _REQUIRED_TOOLS:
        missing = ", ".join(sorted(_REQUIRED_TOOLS - pins.keys()))
        raise ValueError(f"Missing release-tool pins: {missing}")
    return pins


def verify_toolchain(
    requirements: str,
    build_requires: object,
    installed_version: Callable[[str], str],
) -> None:
    """Reject missing or different installed versions and backend pin drift."""
    pins = read_tool_pins(requirements)
    if build_requires != [f"uv_build=={pins['uv-build']}"]:
        raise ValueError("Build backend requirement differs from release-tool pin")
    for name, expected in pins.items():
        try:
            actual = installed_version(name)
        except PackageNotFoundError as exc:
            raise ValueError(f"Release tool not installed: {name}") from exc
        if actual != expected:
            raise ValueError(f"{name}: expected {expected}, installed {actual}")


def main() -> None:
    """Validate the installed tools against the direct pins and package metadata."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("pyproject", type=Path)
    args = parser.parse_args()
    project = tomllib.loads(args.pyproject.read_text(encoding="utf-8"))
    try:
        verify_toolchain(
            args.requirements.read_text(encoding="utf-8"),
            project["build-system"]["requires"],
            version,
        )
    except ValueError as exc:
        raise SystemExit(f"Release-toolchain verification failed: {exc}") from exc
    print("Hash-locked build backend and Twine versions verified.")


if __name__ == "__main__":
    main()
