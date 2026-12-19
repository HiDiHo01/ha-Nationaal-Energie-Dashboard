"""Offline failure cases for the isolated Core JSON check."""

import unittest
from types import ModuleType
from unittest.mock import patch

from scripts import check_core_json


class CoreJsonTests(unittest.TestCase):
    """Reject partial redirects and inconsistent distribution metadata."""

    def test_unredirected_module(self) -> None:
        """Both the public module and its native submodule must be redirected."""
        for name in ("orjson", "orjson.orjson"):
            with (
                self.subTest(name=name),
                patch.dict("sys.modules", {name: ModuleType(name)}),
                self.assertRaisesRegex(SystemExit, "not redirected"),
            ):
                check_core_json.main()

    def test_missing_core_pin(self) -> None:
        """A working redirect alone cannot establish compatible dependencies."""
        with (
            patch.object(check_core_json, "requires", return_value=[]),
            self.assertRaisesRegex(SystemExit, "differs from Core requirements"),
        ):
            check_core_json.main()
