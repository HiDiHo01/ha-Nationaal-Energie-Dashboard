#!/usr/bin/env bash
# Build and validate the exact candidate distributions without publishing.
set -euo pipefail

if [[ $# -ne 1 || "$1" != /* || -e "$1" || -L "$1" ]]; then
    echo "Usage: bash scripts/check_package_release.sh NEW_ABSOLUTE_OUTPUT_DIRECTORY" >&2
    exit 2
fi
root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$root"
out="$1"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV UV_PROJECT_ENVIRONMENT
export UV_PYTHON_DOWNLOADS=never

cmp LICENSE packages/ned-api/LICENSE
git diff --quiet HEAD --
# Build only tracked files; no local untracked data can enter either distribution.
git archive HEAD packages/ned-api | tar -x -C "$work"
source_package="$work/packages/ned-api"
uv venv --python "$(command -v python)" "$work/tools"
tool_python="$work/tools/bin/python"
uv pip install --python "$tool_python" --require-hashes --only-binary :all: --no-deps \
    --requirement tools/pypi-validation/requirements.txt
uv pip check --python "$tool_python"
"$tool_python" -I - "$source_package/pyproject.toml" <<'PY'
import sys
import tomllib
from importlib.metadata import version
from pathlib import Path

project = tomllib.loads(Path(sys.argv[1]).read_text())
assert project["build-system"]["requires"] == [f'uv_build=={version("uv-build")}']
assert version("twine") == "6.2.0"
print("Hash-locked build backend and Twine versions verified.")
PY
mkdir -p "$out/dist"
# The fresh tool venv is hash-verified above. The build itself uses no index.
uv build --offline --no-build-isolation --python "$tool_python" --no-sources \
    --no-create-gitignore --out-dir "$out/dist" "$source_package"

python - "$out" "$source_package" <<'PY'
import email
import json
import re
import stat
import sys
import tarfile
import tomllib
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

out = Path(sys.argv[1])
package = Path(sys.argv[2])
project = tomllib.loads((package / "pyproject.toml").read_text())["project"]
version = project["version"]
manifest = json.loads(
    Path("custom_components/nationaal_energie_dashboard/manifest.json").read_text()
)
assert project["name"] == "ned-api"
assert manifest["requirements"] == [f"ned-api=={version}"]
assert project["license"] == "GPL-3.0-only"
assert project["requires-python"] == ">=3.14.2"
assert project["license-files"] == ["LICENSE"]
assert ".".join(map(str, sys.version_info[:3])) == Path(".python-version").read_text().strip()
stem = f"ned_api-{version}"
wheel = out / "dist" / f"{stem}-py3-none-any.whl"
sdist = out / "dist" / f"{stem}.tar.gz"
assert set((out / "dist").iterdir()) == {wheel, sdist}

def requirements(values):
    result = set()
    for value in values:
        match = re.fullmatch(r"([A-Za-z0-9_.-]+)\s*(.*)", value)
        assert match is not None, "Invalid dependency metadata"
        name, spec = match.groups()
        result.add((name.lower(), tuple(sorted(spec.replace(" ", "").split(",")))))
    return result

def check_metadata(raw):
    metadata = email.message_from_bytes(raw)
    assert metadata["Name"] == project["name"]
    assert metadata["Version"] == version
    assert metadata["License-Expression"] == project["license"]
    assert metadata["Requires-Python"] == project["requires-python"]
    assert metadata["Description-Content-Type"] == "text/markdown"
    assert metadata["Summary"] == project["description"]
    description = raw.decode("utf-8").replace("\r\n", "\n").split("\n\n", 1)[1]
    assert description.strip() == (package / "README.md").read_text(encoding="utf-8").strip(), "README metadata differs"
    assert "LICENSE" in metadata.get_all("License-File", [])
    assert "test" in metadata.get_all("Provides-Extra", [])
    assert "Development Status :: 3 - Alpha" in metadata.get_all("Classifier", [])
    runtime = [value for value in metadata.get_all("Requires-Dist", []) if ";" not in value]
    assert requirements(runtime) == requirements(project["dependencies"])
    assert "homeassistant" not in str(runtime).lower()

def safe_path(name):
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts

sources = {
    path.relative_to(package / "src").as_posix(): path.read_bytes()
    for path in (package / "src" / "ned_api").rglob("*")
    if path.is_file()
}
assert "ned_api/py.typed" in sources
with ZipFile(wheel) as archive:
    names = archive.namelist()
    assert len(names) == len(set(names)) and all(map(safe_path, names))
    assert all(not stat.S_ISLNK(info.external_attr >> 16) for info in archive.infolist()), "Symlink in wheel"
    dist_info = f"{stem}.dist-info"
    expected = set(sources) | {
        f"{dist_info}/METADATA",
        f"{dist_info}/WHEEL",
        f"{dist_info}/RECORD",
        f"{dist_info}/licenses/LICENSE",
    }
    assert {name for name in names if not name.endswith("/")} == expected, "Unexpected wheel member"
    check_metadata(archive.read(f"{dist_info}/METADATA"))
    assert archive.read(f"{dist_info}/licenses/LICENSE") == (package / "LICENSE").read_bytes()
    for name, content in sources.items():
        assert archive.read(name) == content

with tarfile.open(sdist, "r:gz") as archive:
    members = archive.getmembers()
    assert all(
        safe_path(member.name)
        and (member.name == stem or member.name.startswith(stem + "/"))
        and (member.isfile() or member.isdir())
        for member in members
    )
    names = [member.name for member in members]
    assert len(names) == len(set(names))
    # uv_build 0.13.13 also includes the original, unserialized pyproject.
    expected = {f"{stem}/{name}" for name in ("LICENSE", "README.md", "pyproject.toml", "pyproject.toml.orig", "PKG-INFO")}
    expected |= {f"{stem}/src/{name}" for name in sources}
    actual = {member.name for member in members if member.isfile()}
    assert actual == expected, f"Unexpected sdist members: extra={sorted(actual - expected)}, missing={sorted(expected - actual)}"
    def read(name):
        stream = archive.extractfile(f"{stem}/{name}")
        assert stream is not None
        return stream.read()
    check_metadata(read("PKG-INFO"))
    for name in ("LICENSE", "README.md"):
        assert read(name) == (package / name).read_bytes(), f"sdist {name} differs"
    assert read("pyproject.toml.orig") == (package / "pyproject.toml").read_bytes(), "sdist original pyproject differs"
    # The backend may serialize TOML differently; require identical parsed metadata.
    source_config = tomllib.loads((package / "pyproject.toml").read_text())
    archive_config = tomllib.loads(read("pyproject.toml").decode("utf-8"))
    assert source_config == archive_config, "sdist pyproject.toml semantics differ"
    for name, content in sources.items():
        assert read(f"src/{name}") == content

print(f"Validated wheel and sdist metadata, license, README and typed source: {version}")
PY

# Use only the hash-locked validator; never invoke twine upload.
"$tool_python" -I -m twine check --strict "$out"/dist/*

version=$(python -c 'import tomllib; from pathlib import Path; print(tomllib.loads(Path("packages/ned-api/pyproject.toml").read_text())["project"]["version"])')
wheel="$out/dist/ned_api-$version-py3-none-any.whl"
# Resolve only dependencies, constrained by the complete existing root lock.
uv export --locked --only-group dev --no-hashes --no-emit-project --output-file "$work/locked.txt" >/dev/null
python - "$work/runtime.txt" <<'PY'
import sys
import tomllib
from pathlib import Path

lock = tomllib.loads(Path("uv.lock").read_text())
with Path(sys.argv[1]).open("w") as stream:
    for name in ("aiohttp", "yarl"):
        versions = {item["version"] for item in lock["package"] if item["name"] == name}
        assert len(versions) == 1, f"Ambiguous locked version: {name}"
        stream.write(f"{name}=={versions.pop()}\n")
PY
uv venv --python "$(command -v python)" "$work/venv"
runtime="$work/venv/bin/python"
uv pip install --python "$runtime" --constraint "$work/locked.txt" --requirement "$work/runtime.txt"
UV_NO_INDEX=1 UV_OFFLINE=1 UV_NO_CACHE=1 \
    uv pip install --python "$runtime" --no-index --no-deps "$wheel"
uv pip check --python "$runtime"
"$runtime" -I - "$wheel" "$version" <<'PY'
import importlib.util
import sys
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile

import ned_api

installed = distribution("ned-api")
assert installed.version == sys.argv[2]
assert installed.metadata["License-Expression"] == "GPL-3.0-only"
assert Path(ned_api.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
with ZipFile(sys.argv[1]) as archive:
    for name in archive.namelist():
        if name.startswith("ned_api/") and not name.endswith("/"):
            assert installed.locate_file(name).read_bytes() == archive.read(name)
assert importlib.util.find_spec("homeassistant") is None
assert callable(ned_api.NedTransport.async_get)
print("Standalone wheel import and installed bytes passed without NED requests.")
PY

(cd "$out" && sha256sum dist/* > SHA256SUMS)
echo "Release candidate checked; no upload performed."
