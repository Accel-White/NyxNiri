"""Tests for doctor preset-drift check (§8/§11)."""

import contextlib
import io
import unittest
import subprocess
from unittest.mock import patch

from tests.utils import TempEnv


class TestPresetDrift(unittest.TestCase):
    def setUp(self):
        self._ctx = TempEnv()
        self._ctx.__enter__()

    def tearDown(self):
        self._ctx.__exit__()

    def _run_drift(self):
        from nyxniri.doctor import _check_preset_drift
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            _check_preset_drift(self._ctx.env)
        return buf.getvalue()

    def test_default_active_no_warn(self):
        # All apps at default → no drift.
        self.assertNotIn("已不在仓库", self._run_drift())

    def test_active_existing_preset_no_warn(self):
        from nyxniri.deploy.preset import write_active_preset
        # 'transparent' exists in the shipped kitty presets → no drift.
        write_active_preset("kitty", "transparent")
        self.assertNotIn("已不在仓库", self._run_drift())

    def test_active_missing_preset_warns(self):
        from nyxniri.deploy.preset import write_active_preset
        write_active_preset("kitty", "ghost")  # not in repo or user presets
        out = self._run_drift()
        self.assertIn("kitty", out)
        self.assertIn("ghost", out)


class TestGnomePortalDiagnostic(unittest.TestCase):
    def test_package_query_outcomes(self):
        from nyxniri.doctor import _check_portal_gnome
        cases = [
            ("installed", "/usr/bin/pacman", 0, None, "doctor_ok"),
            ("missing", "/usr/bin/pacman", 1, None, "doctor_warn"),
            ("timeout", "/usr/bin/pacman", None, subprocess.TimeoutExpired("pacman", 10), "doctor_warn"),
            ("os_error", "/usr/bin/pacman", None, OSError("test"), "doctor_warn"),
            ("unsupported", None, None, None, "doctor_warn"),
        ]
        for name, executable, rc, error, expected in cases:
            with self.subTest(name=name), \
                 patch("nyxniri.doctor.shutil.which", return_value=executable), \
                 patch("nyxniri.doctor.subprocess.run", return_value=subprocess.CompletedProcess([], rc), side_effect=error) as run, \
                 patch("nyxniri.doctor.msg", side_effect=lambda key, label: f"{key}: {label}"), \
                 patch("nyxniri.doctor.text", side_effect=lambda zh, en: en), \
                 contextlib.redirect_stdout(io.StringIO()) as out:
                _check_portal_gnome(None)
                self.assertIn(expected, out.getvalue())
                if executable is None:
                    run.assert_not_called()
                else:
                    run.assert_called_once_with(
                        ["pacman", "-Qq", "xdg-desktop-portal-gnome"],
                        capture_output=True, check=False, timeout=10,
                    )
                if rc == 0:
                    self.assertIn("sharing not tested", out.getvalue())
                if rc == 1:
                    self.assertIn("custom backend", out.getvalue())

    def test_registered_in_doctor(self):
        from nyxniri.doctor import DOCTOR_CHECKS, _check_portal_gnome
        self.assertIn(_check_portal_gnome, DOCTOR_CHECKS)


if __name__ == "__main__":
    unittest.main()
