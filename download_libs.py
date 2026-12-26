import json
import os
import platform
import re
import sys
from pathlib import Path

import helper


MC_VERSION = "26.1.2"
MC_PATH = os.path.abspath("./run/")
NEO_FORGE_VERSION = "neoforge-26.1.2.64-beta"

def library_allowed(library):
    if "rules" not in library:
        return True
    system = {"win32": "windows", "darwin": "osx"}.get(sys.platform, sys.platform)
    arch = platform.machine().lower()
    arch = {"x86_64": "amd64", "arm64": "aarch64"}.get(arch, arch)
    allowed = False
    for rule in library["rules"]:
        conditions = rule.get("os", {})
        if conditions.get("name", system) != system:
            continue
        if not re.search(conditions.get("arch", ""), arch):
            continue
        if not re.search(conditions.get("version", ""), platform.release()):
            continue
        if any(rule.get("features", {}).values()):
            continue
        allowed = rule["action"] == "allow"
    return allowed


def download_libs(version, mc_path=MC_PATH):
    folder = Path(mc_path) / "versions" / version
    manifest = json.loads((folder / f"{version}.json").read_bytes())
    root = (Path(mc_path) / "libraries").resolve()
    libs = []
    for library in manifest["libraries"]:
        if not library_allowed(library):
            continue
        artifact = library["downloads"]["artifact"]
        path = (root / artifact["path"]).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"Invalid library path {path}")
        if not helper.cached_file(path, artifact.get("size")):
            if not artifact.get("url"):
                raise FileNotFoundError(f"Reinstall {version} to restore {path.name}")
            print(f"Downloading {path.name}")
            helper.download_file(artifact["url"], path)
        libs.append(str(path))

    (folder / f"libraries_{version}.json").write_text(json.dumps(libs, indent=4))


def main():
    download_libs(MC_VERSION)
    download_libs(NEO_FORGE_VERSION)


if __name__ == "__main__":
    main()
