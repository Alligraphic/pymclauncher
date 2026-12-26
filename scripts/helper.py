import json
import os

import tempfile
from pathlib import Path

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MC_PATH = str(PROJECT_ROOT / "run")


def choose(options: list[str]) -> int:
    if not options:
        raise ValueError("No available choices")
    for pos, text in enumerate(options):
        print(f"{pos + 1}: {text}")

    while True:
        try:
            answer = int(input(f"Select[1-{len(options)}]:")) - 1
            if 0 <= answer < len(options):
                return answer
        except ValueError:
            pass


def ask_yes_no(text: str) -> bool:
    while True:
        answer = input(f"{text}[y/n]:").strip().upper()

        if answer == "Y":
            return True
        elif answer == "N":
            return False
        else:
            print("Invalid answer. Use y or n.")


def cached_file(path, expected_size=None):
    path = Path(path)
    if not path.is_file():
        return False
    size = path.stat().st_size
    return size > 0 and (expected_size is None or size == expected_size)


def _download(url, path, *, validate_json=False):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, timeout=(10, 60), stream=True) as response:
        response.raise_for_status()
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as output:
                temp = Path(output.name)
                for chunk in response.iter_content(128 * 1024):
                    output.write(chunk)
            if validate_json:
                json.loads(temp.read_bytes())
            temp.replace(target)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)


def download_file(url: str, path: str):
    _download(url, path)


def download_json(url: str, path: str):
    _download(url, path, validate_json=True)


def create_dir(path):
    os.makedirs(path, exist_ok=True)


def validate_mc_version(version: str | None, mc_path) -> bool:
    if not version or version in (".", "..") or any(c in version for c in "/\\:"):
        return False
    return (Path(mc_path) / "versions" / version / f"{version}.json").is_file()


def get_expected_modloader_name(modloader: str, mc_version: str) -> str:
    if modloader.startswith("forge"):
        modloader = f"{mc_version}-{modloader}"

    return modloader



def get_game_args(mc_path: str, version: str) -> list[str]:
    with open(os.path.join(mc_path, "versions", version, f"{version}.json"), "r") as f:
        data = json.load(f)
    game_args = data["arguments"]["game"]
    return game_args


def get_jvm_args(mc_path: str, version: str) -> list[str]:
    with open(os.path.join(mc_path, "versions", version, f"{version}.json"), "r") as f:
        data = json.load(f)
    jvm_args = data["arguments"]["jvm"]

    for arg_idx in range(len(jvm_args)):
        jvm_args[arg_idx] = (
            jvm_args[arg_idx]
                .replace("${version_name}", version)
                .replace("${library_directory}", f"{os.path.join(mc_path, 'libraries')}")
                .replace("${classpath_separator}", os.pathsep)
        )

    return jvm_args


def get_main_class(mc_path: str, version: str) -> list[str]:
    with open(os.path.join(mc_path, "versions", version, f"{version}.json"), "r") as f:
        data = json.load(f)
    main_class = data["mainClass"]
    return [main_class]
