"""Verify Core's JSON import redirect in a fresh, isolated interpreter."""

import sys
from importlib import import_module
from importlib.machinery import EXTENSION_SUFFIXES
from importlib.metadata import requires, version
from pathlib import Path


def main() -> None:
    """Check the installed pins, native extension and Core's actual decoder."""
    # Import the public name first so the probe cannot install the alias itself.
    public = import_module("orjson")
    fork = import_module("meteorjson")
    native = import_module("meteorjson.meteorjson")
    if (
        public is not fork
        or import_module("orjson.orjson") is not native
        or public.loads is not native.loads
        or public.dumps is not native.dumps
    ):
        raise SystemExit("orjson is not redirected to the meteorjson extension")

    extension = Path(native.__file__ or "").resolve()
    if not (
        extension.is_relative_to(Path(sys.prefix).resolve())
        and extension.name.endswith(tuple(EXTENSION_SUFFIXES))
    ):
        raise SystemExit("Expected a native meteorjson extension in this environment")

    core_pins = {item.replace(" ", "") for item in requires("homeassistant") or ()}
    for name in ("orjson", "meteorjson", "meteorjson-orjson"):
        pin = f"{name}=={version(name)}"
        if pin not in core_pins:
            raise SystemExit(f"Installed {pin} differs from Core requirements")
        print(pin)

    core_json = import_module("homeassistant.util.json")
    sample = {"power": [0, None, 12.5]}
    if (
        core_json.orjson is not fork
        or core_json.json_loads(public.dumps(sample)) != sample
    ):
        raise SystemExit("Core JSON binding or round trip failed")
    print("Core uses meteorjson for orjson imports and native loads/dumps.")


if __name__ == "__main__":
    main()
