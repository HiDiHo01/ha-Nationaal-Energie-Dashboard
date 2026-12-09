"""Offline regression tests for exact release-toolchain verification."""

import unittest
from importlib.metadata import PackageNotFoundError
from unittest.mock import Mock

from scripts.check_release_toolchain import read_tool_pins, verify_toolchain

_BACKEND = ["uv_build==0.13.13"]
_PINS = "twine==7.0.0\nuv-build==0.13.13\n"


class ReleaseToolchainTests(unittest.TestCase):
    """Exercise direct pins and installed-version consistency without network."""

    def test_exact_pins_follow_updates(self) -> None:
        """Both old and new exact pins work without changing the validator."""
        for twine_version in ("6.2.0", "7.0.0", "8.1.2"):
            with self.subTest(twine_version=twine_version):
                pins = f"twine=={twine_version}\nuv-build==0.13.13\n"
                installed = {"twine": twine_version, "uv-build": "0.13.13"}
                verify_toolchain(pins, _BACKEND, installed.__getitem__)

    def test_blank_lines_and_comments(self) -> None:
        """Blank lines and full-line comments are accepted."""
        self.assertEqual(
            read_tool_pins("# Direct tools\n\n" + _PINS),
            {"twine": "7.0.0", "uv-build": "0.13.13"},
        )

    def test_invalid_pins(self) -> None:
        """Reject ranges, wildcards, URLs, markers and unexpected requirements."""
        invalid = (
            "twine>=7.0.0",
            "twine==7.*",
            "twine @ https://example.invalid/twine.whl",
            'twine==7.0.0; python_version >= "3.14"',
            "twine==7.0.0a1",
            "--extra-index-url https://example.invalid",
            "other==1.0.0",
        )
        for pin in invalid:
            with (
                self.subTest(pin=pin),
                self.assertRaisesRegex(ValueError, "Invalid release-tool pin"),
            ):
                read_tool_pins(f"{pin}\nuv-build==0.13.13\n")

    def test_missing_pins(self) -> None:
        """Reject a missing Twine or backend pin."""
        for pins in ("", "twine==7.0.0\n", "uv-build==0.13.13\n"):
            with (
                self.subTest(pins=pins),
                self.assertRaisesRegex(ValueError, "Missing release-tool pins"),
            ):
                read_tool_pins(pins)

    def test_duplicate_pins(self) -> None:
        """Reject duplicate pins, even when their versions agree."""
        for pin in ("twine==7.0.0", "twine==6.2.0", "uv-build==0.13.13"):
            with (
                self.subTest(pin=pin),
                self.assertRaisesRegex(ValueError, "Duplicate release-tool pin"),
            ):
                read_tool_pins(_PINS + pin)

    def test_installed_version_mismatch(self) -> None:
        """Reject either installed tool when its exact version differs."""
        for name in ("twine", "uv-build"):
            installed = {"twine": "7.0.0", "uv-build": "0.13.13"}
            installed[name] = "0.0.1"
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(ValueError, f"{name}: expected"),
            ):
                verify_toolchain(_PINS, _BACKEND, installed.__getitem__)

    def test_missing_installed_tool(self) -> None:
        """Reject an absent tool with an explicit diagnostic."""
        installed = Mock(side_effect=PackageNotFoundError("twine"))
        with self.assertRaisesRegex(ValueError, "Release tool not installed: twine"):
            verify_toolchain(_PINS, _BACKEND, installed)

    def test_backend_pin_mismatch(self) -> None:
        """Reject backend drift, ranges and additional build requirements."""
        for build_requires in (
            ["uv_build==0.13.12"],
            ["uv_build>=0.13.13"],
            ["uv_build==0.13.13", "other==1.0.0"],
            [],
        ):
            with (
                self.subTest(build_requires=build_requires),
                self.assertRaisesRegex(ValueError, "Build backend requirement differs"),
            ):
                verify_toolchain(_PINS, build_requires, Mock())


if __name__ == "__main__":
    unittest.main()
