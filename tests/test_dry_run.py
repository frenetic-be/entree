"""Verify CLI previews without touching the user's configuration."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import entree


class DryRunTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        config = patch.object(entree.utils, "CONFIG_DIR", directory.name)
        config.start()
        self.addCleanup(config.stop)

    def preview(self, *args):
        output = StringIO()
        with patch.object(sys, "argv", ["entree", *args]), redirect_stdout(output):
            entree.main()
        return output.getvalue()

    def test_project(self):
        output = self.preview("python", "--dry-run", "-d", str(self.root), "demo")
        self.assertIn(str(self.root / "demo" / "demo" / "__init__.py"), output)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_single_file_default_project(self):
        output = self.preview("demo.py", "--dry-run", "-s", "-d", str(self.root))
        self.assertIn(str(self.root / "demo.py"), output)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_add_partial_build(self):
        config = Path(entree.utils.get_config_file())
        config.write_text(json.dumps({"partial_builds": {"docs": ["README.md"]}}))
        output = self.preview("python", "--dry-run", "-a", "-p", "docs", "-d", str(self.root), "demo")
        self.assertIn(str(self.root / "README.md"), output)
        self.assertNotIn("__init__.py", output)
        self.assertEqual(list(self.root.iterdir()), [config])
