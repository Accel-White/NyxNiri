"""The wallpaper picker follows the XDG cache-directory contract."""

import importlib.util
import os
import unittest
from pathlib import Path
from unittest.mock import patch


_CONFIG = Path(__file__).resolve().parent.parent / "configs" / "niri" / "scripts" / "wallpaper_picker" / "config.py"


class TestWallpaperCacheDirectory(unittest.TestCase):
    def _cache_dir(self, xdg_cache_home=None):
        env = {"HOME": "/home/example"}
        if xdg_cache_home is not None:
            env["XDG_CACHE_HOME"] = xdg_cache_home
        with patch.dict(os.environ, env, clear=True):
            spec = importlib.util.spec_from_file_location("wp_config_under_test", _CONFIG)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.CACHE_DIR

    def test_unset_uses_default(self):
        self.assertEqual(self._cache_dir(), "/home/example/.cache/nyxniri/thumbnails")

    def test_empty_uses_default(self):
        self.assertEqual(self._cache_dir(""), "/home/example/.cache/nyxniri/thumbnails")

    def test_absolute_override(self):
        self.assertEqual(self._cache_dir("/mnt/cache with spaces"), "/mnt/cache with spaces/nyxniri/thumbnails")

    def test_relative_override_ignored(self):
        self.assertEqual(self._cache_dir("relative/cache"), "/home/example/.cache/nyxniri/thumbnails")

    def test_literal_tilde_override_ignored(self):
        self.assertEqual(self._cache_dir("~/.alternate-cache"), "/home/example/.cache/nyxniri/thumbnails")
