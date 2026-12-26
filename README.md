# PyMCLauncher

A command-line launcher for Minecraft Java Edition with Forge and NeoForge. Copy an installed CurseForge instance into the project to play with its mods, settings, and worlds, or choose an installed Minecraft version and loader manually.

PyMCLauncher uses a local username and UUID. It does not sign in to Microsoft or support servers that require account authentication.

## Setup

You'll need Python 3.10 or newer and a Java runtime compatible with your pack. The launcher uses `javaw` on Windows and `java` elsewhere. Make sure the correct executable is on your `PATH`.

| Minecraft | Java |
| --- | --- |
| 1.19.2 or 1.20.1 | 17 |
| 1.21.1 | 21 |
| 26.1.2 | 25 |

### Windows

Double-click `run.bat` to set up and launch PyMCLauncher. It creates `.venv` if needed, installs missing or mismatched packages from `requirements.txt`, and creates the game folders. It reuses the environment on later launches. The first install needs an internet connection.

To prepare the folders before copying a CurseForge instance, run this in PowerShell from the project root. It finishes without opening the launcher.

```powershell
.\run.bat --setup
```

### Linux and macOS

From the project root, run the following command to create or reuse `.venv`, install the required packages, prepare the game folders, and launch PyMCLauncher.

```bash
bash run.sh
```

To prepare the folders before copying a CurseForge instance, run `bash run.sh --setup`. Both commands use `python3` for the initial setup and need internet access to download missing packages. On Ubuntu, install `python3-venv` if Python reports that `ensurepip` is unavailable.

## Copy a CurseForge instance

1. In CurseForge, open the installed modpack's folder. Close Minecraft before copying the files.
2. Copy the **entire instance folder** into `run/versions/instances/`. Keep `manifest.json`, `mods/`, and `config/` together at the top level of the copied folder.
3. Open `manifest.json` and check `minecraft.version` and the primary entry in `minecraft.modLoaders`. Install that exact Forge or NeoForge build into the project's `run/` directory using the loader's client installer. If the installer needs the base game first, follow the download step below, then rerun the installer.

For example, a pack using Minecraft 1.21.1 and NeoForge 21.1.248 should have this layout after setup.

```text
run/
├── assets/
├── libraries/
└── versions/
    ├── 1.21.1/
    │   └── 1.21.1.json
    ├── neoforge-21.1.248/
    │   └── neoforge-21.1.248.json
    └── instances/
        └── My Modpack/
            ├── manifest.json
            ├── mods/
            ├── config/
            └── saves/
```

The launcher runs the copied instance in place. Changes to worlds and settings stay in that copy. A CurseForge export ZIP alone is insufficient because the launcher does not fetch mods listed in the manifest.

## Launch Minecraft

Run `run.bat` on Windows or `bash run.sh` on Linux or macOS from the project root.

1. Enter a username on the first run. The launcher saves it in `run/launcher_profiles.json`.
2. **Download a new version?** Enter `y` if the pack's Minecraft version is missing and choose the matching release. The launcher downloads the game client, assets, and libraries. Enter `n` if it's already installed.
3. **Select an existing instance?** Enter `y` and choose the copied pack. To play without a separate instance, enter `n` and select Minecraft and a compatible loader manually. This uses `run/` as the game directory.

If you downloaded Minecraft before installing the loader, you can exit once the download finishes, install the loader, and start the launcher again.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Cannot load instance | Check that the file is at `run/versions/instances/<pack>/manifest.json` and contains the Minecraft version and loader ID. |
| Missing or incompatible loader | Check the exact build in the pack manifest. For Forge, a loader ID of `forge-47.4.20` on Minecraft 1.20.1 maps to `run/versions/1.20.1-forge-47.4.20/`. |
| Java exits during startup | Run `java -version`, check the pack's Java requirements, and inspect `logs/latest.log` in the game directory. |
| Insufficient memory | The default maximum Java heap is 10 GB. Adjust the `ram` parameter in `run_neo_forge()` in `scripts/mc_run.py` to suit your pack and system. |

## Development

Run `python -m unittest discover -s tests -v` with the virtual environment active. The tests use temporary game directories and mock the Java process.

## License

[MIT](LICENSE)
