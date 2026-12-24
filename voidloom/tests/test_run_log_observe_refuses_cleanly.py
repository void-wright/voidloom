# -*- coding: utf-8 -*-
"""organ-run-log observe refuses in words, not a traceback, when it has nothing to observe.

On an install that writes no systemd timers (a host whose scheduler is not systemd), observe() raises ProbeError: the
declared set cannot be empty by accident. Uncaught, that was a traceback and exit 1, the interpreter's own crash code,
so a scheduler could not tell "nothing declared here" from a crash. observe now prints one JSON refusal with the code
NO_DECLARED_UNITS and exits 2; a unit directory with a timer still observes and exits 0. Any other probe failure (a
brain without migration 030) refuses with its own code, PROBE_FAILED, so it is never reported as "nothing declared".
Each case runs in a child with its own HOME and XDG_CONFIG_HOME, so nothing on the host is read or written.
"""
from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORGAN = ROOT / "organs" / "organ_run_log.py"
MIGRATION = ROOT / "migrations" / "migration_030_decision_units.sql"
TIMER = "[Timer]\nOnCalendar=*-*-* 03:00:00\nPersistent=true\n"


class ObserveRefusesInWordsWhenThereIsNothingToObserve(unittest.TestCase):

    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.base = Path(td.name)
        self.units = self.base / "units"
        self.units.mkdir()
        self.db = self.base / "brain.db"
        conn = sqlite3.connect(self.db)
        conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT, updated_at TEXT)")
        conn.executescript(MIGRATION.read_text(encoding="utf-8"))
        conn.commit()
        conn.close()

    def run_observe(self):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.base),
               "XDG_CONFIG_HOME": str(self.base / "config"), "WIZARD_LIBRARY_DB": str(self.db)}
        return subprocess.run([sys.executable, "-I", str(ORGAN), "observe", "--db", str(self.db),
                               "--unit-dir", str(self.units)], env=env, capture_output=True, text=True, timeout=120)

    def test_no_declared_units_is_a_typed_refusal_with_exit_2(self):
        r = self.run_observe()
        self.assertEqual(r.returncode, 2, r.stderr[-400:])
        self.assertNotIn("Traceback", r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual((out["status"], out["code"]), ("refused", "NO_DECLARED_UNITS"))
        self.assertIn("no unit files matched", out["error"])

    def test_the_control_a_declared_timer_is_observed_with_exit_0(self):
        (self.units / "wizard-library-sleep.timer").write_text(TIMER, encoding="utf-8")
        r = self.run_observe()
        self.assertEqual(r.returncode, 0, r.stdout[-400:] + r.stderr[-400:])
        self.assertEqual(sqlite3.connect(self.db).execute(
            "SELECT unit_name FROM organ_declared_units").fetchall(), [("wizard-library-sleep.timer",)])

    def test_a_missing_migration_is_not_labelled_no_declared_units(self):
        (self.units / "wizard-library-sleep.timer").write_text(TIMER, encoding="utf-8")
        self.db.unlink()
        sqlite3.connect(self.db).close()
        r = self.run_observe()
        self.assertEqual(r.returncode, 2, r.stderr[-400:])
        self.assertNotIn("Traceback", r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual((out["status"], out["code"]), ("refused", "PROBE_FAILED"))
        self.assertIn("migration 030 not applied", out["error"])


if __name__ == "__main__":
    unittest.main()
