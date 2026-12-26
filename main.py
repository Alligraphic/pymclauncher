import os
from pathlib import Path
import subprocess
import requests
import json

import update_version_manifest
import create_user_profile
import instance_select
import create_dirs
import download_assets
import download_libs
import mc_run
import helper


MC_PATH = os.path.abspath("./run/")


def installed_versions():
    versions = {}
    for folder in sorted((Path(MC_PATH) / "versions").iterdir()):
        if not helper.validate_mc_version(folder.name, MC_PATH):
            continue
        try:
            data = json.loads((folder / f"{folder.name}.json").read_bytes())
            if isinstance(data, dict):
                versions[folder.name] = data
        except (OSError, ValueError) as error:
            print(f"Skipping {folder.name} ({error})")
    return versions


def select_mc_version():
    versions = [name for name, data in installed_versions().items()
                if not data.get("inheritsFrom") and "client" in data.get("downloads", {})]
    if not versions:
        print("No Minecraft versions installed.")
        return None
    return versions[helper.choose(versions)]


def select_neoforge_version(mc_version):
    loaders = [name for name, data in installed_versions().items()
               if data.get("inheritsFrom") == mc_version
               and (name.startswith("neoforge-") or "-forge-" in name)]
    if not loaders:
        raise SystemExit(f"Install Forge or NeoForge for Minecraft {mc_version} first.")
    return loaders[helper.choose(loaders)]


def prepare_version(version):
    folder = Path(MC_PATH) / "versions" / version
    data = json.loads((folder / f"{version}.json").read_bytes())
    client = data["downloads"]["client"]
    jar = folder / f"{version}.jar"
    if not helper.cached_file(jar, client.get("size")):
        helper.download_file(client["url"], jar)
    download_assets.download_assets(version, MC_PATH)
    download_libs.download_libs(version, MC_PATH)
    return data["assetIndex"]["id"]


def select_instance():
    if helper.ask_yes_no("Do you want to select an existing instance?"):
        instances = instance_select.get_instance_list(MC_PATH)
        if len(instances) == 0:
            print("No instances found")
            return None, None, None
        instance = instances[helper.choose(instances)]
        mc_version, modloader = instance_select.get_instance_version(MC_PATH, instance)
        return mc_version, modloader, instance
    return None, None, None


def get_mc_version() -> tuple[str, str, str | None]:
    mc_version, modloader, instance = select_instance()
    if instance and (not mc_version or not modloader):
        raise SystemExit(f"Cannot load instance {instance}.")
    if not instance:
        mc_version = select_mc_version()
        if not mc_version:
            raise SystemExit("Download a Minecraft version first.")
        modloader = select_neoforge_version(mc_version)

    versions = installed_versions()
    if mc_version not in versions or modloader not in versions:
        raise SystemExit(f"Install Minecraft {mc_version} and {modloader} first.")
    if versions[modloader].get("inheritsFrom") != mc_version:
        raise SystemExit(f"{modloader} is incompatible with {mc_version}.")
    return mc_version, modloader, instance


def main():
    create_dirs.create_dirs(MC_PATH)

    username, client_token = create_user_profile.user_profile(MC_PATH)

    downloaded = None
    if helper.ask_yes_no("Do you want to download a new version of Minecraft?"):
        downloaded = update_version_manifest.download_manifest(MC_PATH)
        asset_id = prepare_version(downloaded)

    mc_version, neoforge_version, instance = get_mc_version()
    if mc_version != downloaded:
        asset_id = prepare_version(mc_version)
    download_libs.download_libs(neoforge_version, MC_PATH)

    mc_run.run_neo_forge(mc_version, neoforge_version, asset_id, MC_PATH, instance, username, client_token)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Java exited with code {error.returncode}") from None
    except (OSError, requests.RequestException, ValueError, KeyError) as error:
        raise SystemExit(f"Launch failed ({error})") from None
