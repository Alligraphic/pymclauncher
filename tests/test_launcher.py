import json
import os
import tempfile
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import download_libs
import helper
import main
import mc_run


class LauncherTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name, data in [
            ("1.21.1", {"downloads": {"client": {}}}),
            ("neoforge-21.1.248", {"inheritsFrom": "1.21.1", "mainClass": "Launcher",
                                   "arguments": {"game": [], "jvm": ["a${classpath_separator}b"]}}),
        ]:
            folder = self.root / "versions" / name
            folder.mkdir(parents=True)
            (folder / f"{name}.json").write_text(json.dumps(data))
            (folder / f"libraries_{name}.json").write_text(json.dumps([name, "shared"]))

    def test_manual_launch(self):
        with patch.object(main, "MC_PATH", str(self.root)), patch("builtins.input", side_effect=["n", "1", "1"]):
            base, loader, instance = main.get_mc_version()
        self.assertIsNone(instance)
        with patch("mc_run.subprocess.run") as run:
            mc_run.run_neo_forge(base, loader, 1, str(self.root), instance, java_path="custom")
        command = run.call_args.args[0]
        self.assertEqual(command[0], "custom")
        self.assertEqual(run.call_args.kwargs["cwd"], str(self.root))
        self.assertIn(os.pathsep.join([loader, "shared", base]), command)
        self.assertIn("a" + os.pathsep + "b", command)

    def test_invalid_download_preserves_cache(self):
        target = self.root / "index.json"
        target.write_text("{}")
        with patch("helper.requests.get") as get:
            response = get.return_value.__enter__.return_value
            response.iter_content.return_value = [b"invalid"]
            with self.assertRaises(ValueError):
                helper.download_json("https://example.invalid", target)
            response.raise_for_status.assert_called_once()
        self.assertEqual(target.read_text(), "{}")
        self.assertEqual(len(list(self.root.iterdir())), 2)

    def test_os_rules(self):
        rules = [{"action": "allow"}, {"action": "disallow", "os": {"name": "windows"}}]
        with patch("sys.platform", "win32"):
            self.assertFalse(download_libs.library_allowed({"rules": rules}))
        with patch("sys.platform", "linux"):
            self.assertTrue(download_libs.library_allowed({"rules": rules}))

    def test_empty_selection(self):
        with self.assertRaises(ValueError):
            helper.choose([])
