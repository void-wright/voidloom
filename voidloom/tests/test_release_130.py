# -*- coding: utf-8 -*-
"""What 1.3.0 changes: no owner or persona name in what a new install lays or builds, and no machine path in its rows.

WHAT WOULD BREAK WITHOUT IT: a stranger's fresh brain would carry the first owner's handle in its column names; an
older brain upgraded by renaming columns would lose rows or re-run destructive migrations; a run record would keep the
owner's home folder, so a copied or shared brain says where it came from; and a playbook candidate drawn from a
project whose procedures include outside text would lose the outside mark.
"""
import json
import os
import re
import sqlite3
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _wall_brain as wb
from _wall_brain import Case, ROOT

sys.path.insert(0, str(ROOT / "organs"))
import marks
import schema_migrator

SEED = ROOT / "seed" / "claude_memory_blank.db"
F049 = "migration_049_owner_identifiers.sql"
OLD_HANDLE, OLD_PERSONA = "drew", "milamber"       # what 1.2.x brains hold; the release spells neither outside tests
OLD = re.compile(r"(?<![A-Za-z])(?:%s|%s)" % (OLD_HANDLE, OLD_PERSONA), re.I)


def fresh_install(tmp):
    tmp.mkdir(parents=True, exist_ok=True)
    db = tmp / "claude_memory.db"
    db.write_bytes(SEED.read_bytes())
    assert schema_migrator.apply(str(db))["ok"]
    return str(db)


def schema_hits(db):
    c = sqlite3.connect(db)
    try:
        return sorted(n for n, s in c.execute("SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL")
                      if OLD.search(s))
    finally:
        c.close()


def table_rows(db, tables):
    c = sqlite3.connect(db)
    try:
        return {t: c.execute(f"SELECT * FROM {t} ORDER BY id").fetchall() for t in tables}
    finally:
        c.close()


TABLES = ("dream_log", "council_sessions", "arcane_manifests", "self_eval_reports", "decision_events",
          "cross_tier_bridges")


def older_brain(tmp):
    """A brain as 1.2.x left it (the owner's handle in four column names, two status values and one evidence value; the
    persona in a bridge tier), holding a row in each renamed table."""
    db = fresh_install(tmp)
    assert marks.rollback_049(db, OLD_HANDLE, OLD_PERSONA)["status"] == "ok"
    h = OLD_HANDLE
    c = sqlite3.connect(db)
    mid = c.execute("INSERT INTO memories (content, category) VALUES ('a parent', 'insight')").lastrowid
    c.execute(f"INSERT INTO dream_log (dream_type, memory_a_id, memory_b_id, {h}_flagged_interesting) "
              "VALUES ('divergent', ?, ?, 1)", (mid, mid))
    c.execute(f"INSERT INTO council_sessions (trigger_type, topic, {h}_input) VALUES ('manual', 't', 'ship it')")
    c.execute(f"INSERT INTO arcane_manifests (quarter, year, quarter_number, manifest_content, sections, {h}_addendum, "
              f"status) VALUES ('Q1', 2026, 1, 'm', '[]', 'closing', '{h}_reviewed')")
    c.execute(f"INSERT INTO self_eval_reports (month, health_scorecard, proposed_enhancements, {h}_approved, status) "
              f"VALUES ('2026-01', '{{}}', '[]', '[]', '{h}_reviewed')")
    c.execute(f"INSERT INTO cross_tier_bridges (local_memory_id, remote_tier, remote_db_path, remote_memory_id, "
              f"bridge_type) VALUES (?, '{OLD_PERSONA}-wsl', 'twin.db', 7, 'same_topic')", (mid,))
    uid = 1                                         # the event's unit is not what this test is about
    c.execute("PRAGMA foreign_keys = OFF")
    c.execute(f"INSERT INTO decision_events (unit_id, outcome, decided_at, evidence_source, actor) "
              f"VALUES (?, 'approved', '2026-01-01', '{h}_approved', 'owner')", (uid,))
    c.commit()
    c.close()
    return db


class Migration049(Case):
    def test_a_fresh_install_names_nobody_and_records_it(self):
        db = fresh_install(self.tmp)
        self.assertEqual(schema_hits(db), [])
        c = sqlite3.connect(db)
        self.assertEqual(marks.status_049(c)["status"], "applied")
        self.assertIsNotNone(c.execute("SELECT 1 FROM schema_migrations WHERE name = ?", (F049,)).fetchone())
        c.close()

    def test_an_older_brain_is_upgraded_in_place_and_keeps_every_row(self):
        db = older_brain(self.tmp)
        self.assertTrue(schema_hits(db))                                  # the fixture really is older
        before = table_rows(db, TABLES)
        c = sqlite3.connect(db)
        fk_before = c.execute("PRAGMA foreign_key_check").fetchall()       # the fixture's event has no unit: kept as is
        c.close()
        got = schema_migrator.apply(db)
        self.assertTrue(got["ok"], got)
        self.assertEqual(got["migration_049"]["status"], "applied", got["migration_049"])
        self.assertEqual(got["skipped_already_applied"] and got["statements_executed"], 0, "a migration file re-ran")
        self.assertEqual(schema_hits(db), [])
        after = table_rows(db, TABLES)
        mapped = json.loads(json.dumps(before).replace(OLD_HANDLE + "_", "owner_"))     # tier values are kept
        self.assertEqual(json.loads(json.dumps(after)), mapped)           # same rows, values renamed, nothing else
        c = sqlite3.connect(db)
        self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), fk_before)
        c.close()
        self.assertEqual(marks.migrate_049(db)["status"], "already")

    def test_a_twin_keeps_its_tier_rows_and_can_write_its_own_label(self):
        db = older_brain(self.tmp)
        self.assertEqual(marks.migrate_049(db)["status"], "applied")
        c = sqlite3.connect(db)
        self.assertEqual(c.execute("SELECT remote_tier FROM cross_tier_bridges").fetchall(), [(OLD_PERSONA + "-wsl",)])
        self.assertNotIn("CHECK(remote_tier", c.execute("SELECT sql FROM sqlite_master WHERE name = "
                                                       "'cross_tier_bridges'").fetchone()[0].replace(" ", ""))
        mid = c.execute("SELECT id FROM memories LIMIT 1").fetchone()[0]
        c.execute("INSERT INTO cross_tier_bridges (local_memory_id, remote_tier, remote_db_path, remote_memory_id, "
                  "bridge_type) VALUES (?, 'mine-wsl', 'twin.db', 8, 'same_topic')", (mid,))
        c.close()

    def test_a_registered_divergence_moves_with_its_status(self):
        import decision_units as du
        db = older_brain(self.tmp)
        c = sqlite3.connect(db)
        rid = c.execute("SELECT id FROM self_eval_reports LIMIT 1").fetchone()[0]
        old = OLD_HANDLE + "_reviewed"
        fp = du.divergence_fingerprint(rid, old, "pending", 2, 1, 1, 0, ["a"])
        c.execute("INSERT INTO decision_status_divergence (report_id, stored_status, derived_status, unit_count, "
                  "open_units, enacted_units, discarded_units, open_titles, divergence_fingerprint, evidence) "
                  "VALUES (?, ?, 'pending', 2, 1, 1, 0, '[\"a\"]', ?, 'test')", (rid, old, fp))
        c.commit()
        c.close()
        got = marks.migrate_049(db)
        self.assertEqual((got["status"], got["divergences_moved"]), ("applied", 1), got)
        c = sqlite3.connect(db)
        st, fp2 = c.execute("SELECT stored_status, divergence_fingerprint FROM decision_status_divergence").fetchone()
        c.close()
        self.assertEqual(st, "owner_reviewed")
        self.assertEqual(fp2, du.divergence_fingerprint(rid, "owner_reviewed", "pending", 2, 1, 1, 0, ["a"]))

    def test_a_brain_it_cannot_edit_first_still_gets_its_files_then_the_step(self):
        """A view over a table a file recreates: the rename is refused until the file has run, and then it applies."""
        db = older_brain(self.tmp)
        c = sqlite3.connect(db)
        c.execute("DROP TABLE map_generation_log")
        c.execute("CREATE VIEW v_probe AS SELECT * FROM map_generation_log")
        c.commit()
        c.close()
        self.assertEqual(marks.migrate_049(db)["status"], "aborted")
        got = schema_migrator.apply(db)
        self.assertEqual(got["migration_049"]["status"], "applied", got["migration_049"])
        self.assertEqual(schema_hits(db), [])
        c = sqlite3.connect(db)
        self.assertIsNotNone(c.execute("SELECT 1 FROM sqlite_master WHERE name = 'map_generation_log'").fetchone())
        c.close()

    def test_the_undo_needs_the_old_names_and_puts_them_back(self):
        db = older_brain(self.tmp)
        marks.migrate_049(db)
        self.assertEqual(marks.rollback_049(db, None)["code"], "NAMES_REQUIRED")
        self.assertEqual(marks.rollback_049(db, "Upper", OLD_PERSONA)["code"], "NAMES_REQUIRED")
        self.assertEqual(marks.rollback_048(db, OLD_PERSONA)["code"], "NAMES_REQUIRED")
        self.assertEqual(marks.rollback_049(db, OLD_HANDLE, OLD_PERSONA)["status"], "ok")
        c = sqlite3.connect(db)
        cols = {r[1] for r in c.execute("PRAGMA table_info(council_sessions)")}
        c.close()
        self.assertIn(OLD_HANDLE + "_input", cols)

    def test_two_handles_are_an_abort_that_changes_nothing_of_its_own(self):
        db = older_brain(self.tmp)
        c = sqlite3.connect(db)
        c.execute(f"ALTER TABLE council_sessions RENAME COLUMN {OLD_HANDLE}_input TO someone_input")
        c.commit()
        c.close()
        got = marks.migrate_049(db)
        self.assertEqual((got["status"], got["code"]), ("aborted", "TEXT_NOT_MATCHED"))
        out = schema_migrator.apply(db)                       # the files still run; the step stays pending
        self.assertEqual(out["migration_049"]["status"], "aborted")
        c = sqlite3.connect(db)
        cols = {r[1] for r in c.execute("PRAGMA table_info(dream_log)")}
        c.close()
        self.assertIn(OLD_HANDLE + "_flagged_interesting", cols)

    def test_doctor_reads_it(self):
        db = older_brain(self.tmp)
        rc, env, _err = wb.full_cli(db, "doctor")
        self.assertEqual(wb.data(env)["checks"]["brain_label"]["migration_049"]["status"], "pending")


class RunRecordsKeepNoMachinePath(Case):
    """A4: run records write the brain's folder as <brain> and the home folder as ~."""

    def test_the_helper(self):
        import row_paths
        home, brain = "/home/someone", "/home/someone/.claude/memory"
        with mock.patch.dict(os.environ, {"HOME": home}), mock.patch("os.path.expanduser", lambda p: home if p == "~" else p):
            got = row_paths.portable({"db": brain + "/claude_memory.db", "out": [home + "/x.html"], "n": 3}, brain)
        self.assertEqual(got, {"db": "<brain>/claude_memory.db", "out": ["~/x.html"], "n": 3})

    def test_the_writers(self):
        db = fresh_install(self.tmp)
        folder = str(Path(db).resolve().parent)
        import sleep_loop
        import dream_pipeline
        import cognitive_map
        c = sqlite3.connect(db)
        sleep_loop._start_run(c, {"db_path": db, "consolidation_mode": "heuristic"})
        dream_pipeline._open_batch(c, {"db_path": db, "log": folder + "/dream.log"})
        c.commit()
        c.close()
        cognitive_map.generate_map(db, str(Path(folder) / "map.html"), trigger="manual")
        c = sqlite3.connect(db)
        texts = [r[0] or "" for r in c.execute("SELECT config_snapshot FROM sleep_loop_runs")]
        texts += [r[0] or "" for r in c.execute("SELECT config_snapshot FROM dream_batches")]
        texts += [r[0] or "" for r in c.execute("SELECT output_path FROM map_generation_log")]
        c.close()
        self.assertGreaterEqual(len(texts), 3)
        for t in texts:
            self.assertNotIn(folder, t)
            self.assertIn("<brain>", t)


class PlaybookKeepsTheOutsideMark(Case):
    """A5: a playbook candidate for a project whose procedures include outside text carries the mark."""

    def _brain(self, marked):
        import warden
        db = fresh_install(self.tmp / ("m" if marked else "c"))
        c = sqlite3.connect(db)
        ids = [c.execute("INSERT INTO memories (content, category, kind, source_project) VALUES (?, 'workflow_pattern', "
                         "'procedural', 'probeproj')", ("step %d of the nightly backup" % i,)).lastrowid for i in range(4)]
        if marked:
            warden.stamp_untrusted_source(c, ids[0])
        c.commit()
        return c

    def test_a_marked_procedure_marks_the_candidate(self):
        import dream_pipeline
        c = self._brain(True)
        pid = dream_pipeline._emit_playbook(c, {}, "probeproj", 4, 0.9)
        c.commit()
        self.assertIsNotNone(pid)
        self.assertEqual(c.execute("SELECT untrusted_source FROM memories WHERE id = ?", (pid,)).fetchone()[0], 1)
        c.close()

    def test_a_clean_project_stays_clean(self):
        import dream_pipeline
        c = self._brain(False)
        pid = dream_pipeline._emit_playbook(c, {}, "probeproj", 4, 0.9)
        c.commit()
        self.assertIsNotNone(pid)
        self.assertIn(c.execute("SELECT untrusted_source FROM memories WHERE id = ?", (pid,)).fetchone()[0], (0, None))
        c.close()


class TheLaidTreeNamesNobody(unittest.TestCase):
    """A1/A3 ratchet over every file the lay manifest lays: no owner or persona name, no memory citation, no home path."""
    # the three citation forms a downstream scan counts: `memory #N`, `#NNNN`, and a parenthesised `(#NNN)`
    CITATION = re.compile(r"memor(?:y|ies)\s*#\s*\d|(?<![\w&#])#[0-9]{4,5}(?![0-9A-Fa-f])|\(#[0-9]{3,}\)", re.I)
    HOME = re.compile(r"(?<![\w/])/(?:home|Users)/[A-Za-z0-9_.-]+|[A-Za-z]:\\Users\b|/mnt/[a-z]/Users/")

    def test_counts_are_zero(self):
        man = json.loads((ROOT / "install" / "lay_manifest.json").read_text(encoding="utf-8"))
        entries = man.get("entries") or man.get("files") or []
        srcs = sorted({e["src"] for e in entries if isinstance(e, dict) and e.get("root")})     # laid files only
        self.assertGreater(len(srcs), 200)
        bad = {}
        for rel in srcs:
            p = ROOT / rel
            if not p.is_file() or p.suffix in (".db",):
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            for kind, rx in (("name", OLD), ("citation", self.CITATION), ("home", self.HOME)):
                n = len(rx.findall(text))
                if n:
                    bad.setdefault(rel, {})[kind] = n
        self.assertEqual(bad, {})


if __name__ == "__main__":
    unittest.main()
