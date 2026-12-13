"""Static contracts for the managed Noctalia configuration."""
import tomllib
import unittest
from pathlib import Path

_CONFIG = Path(__file__).resolve().parents[1] / "configs" / "noctalia" / "noctalia-config.toml"


class TestNoctaliaConfig(unittest.TestCase):
    def test_capture_indicator_is_visible_only_when_active(self):
        with _CONFIG.open("rb") as stream:
            config = tomllib.load(stream)

        bar = config["bar"]["bar"]
        self.assertEqual(bar["end"][0], "privacy")
        lanes = bar["start"] + bar["center"] + bar["end"]
        self.assertEqual(lanes.count("privacy"), 1)
        widget = config["widget"]["privacy"]
        self.assertEqual(widget["type"], "privacy")
        self.assertIs(widget["hide_inactive"], True)
        for key in ("mic_filter_regex", "cam_filter_regex", "screen_filter_regex"):
            self.assertEqual(config.get("shell", {}).get("privacy", {}).get(key, ""), "")
