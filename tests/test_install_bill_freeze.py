import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from engine import bill_freeze as freeze
from scripts.install_bill_freeze import stage_runtime


class Runtime(unittest.TestCase):
    def test_single_ledger_and_non_destructive_reinstall(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "checkout"
            home = Path(folder) / "installed"
            for name in [*freeze.implementation(), "engine/__init__.py",
                         str(freeze.BASE.relative_to(freeze.ROOT)), str(freeze.MODEL.relative_to(freeze.ROOT))]:
                src = root / name
                src.parent.mkdir(parents=True, exist_ok=True)
                src.symlink_to(freeze.ROOT / name)
            db = root / "data/bill-freeze/v1.sqlite"
            def offline(url):
                raise OSError("Offline source")
            state = freeze.operate("enable", path=db, fetch=offline)
            inode = os.stat(db).st_ino
            with patch.object(Path, "symlink_to", side_effect=OSError("test link failure")):
                with self.assertRaises(OSError):
                    stage_runtime(root, home)
            self.assertEqual(freeze.inspect(db, deep=True), state)
            self.assertFalse(db.parent.is_symlink())
            stage_runtime(root, home)
            stage_runtime(root, home)
            self.assertEqual(freeze.inspect(home / "data/bill-freeze/v1.sqlite", deep=True), state)
            self.assertTrue(db.parent.is_symlink())
            self.assertEqual(os.stat(db).st_ino, inode)
            (home / "engine/__init__.py").write_text("changed")
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                stage_runtime(root, home)
            self.assertEqual(freeze.inspect(db, deep=True), state)
