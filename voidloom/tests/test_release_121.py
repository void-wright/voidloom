# -*- coding: utf-8 -*-
"""What 1.2.1 fixes in the schema steps and the store's answers.

WHAT WOULD BREAK WITHOUT IT: migration_047 changes a brain and no record says so, so an audit or a later release cannot
tell it ran; a fresh brain keeps a copy of the legacy names it has no use for; a fresh install's schema text still names
the persona; and a store that fails because a table is gone, or because the file cannot be written, answers with the same
code as any other failure, so a caller cannot tell a damaged brain from a read-only one.
"""
import contextlib
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _wall_brain as wb
from _wall_brain import Brain, Case, ROOT, data
from test_names_confined import LEGACY, old_brain

sys.path.insert(0, str(ROOT / "organs"))
import marks
import schema_migrator

SEED = ROOT / "seed" / "claude_memory_blank.db"
F047 = "migration_047_brain_label.sql"
F048 = "migration_048_persona_schema_text.sql"


def file_sha(name):
    return hashlib.sha256((ROOT / "migrations" / name).read_bytes()).hexdigest()


def record(db, name):
    c = sqlite3.connect(db)
    try:
        return c.execute("SELECT sha256, statements FROM schema_migrations WHERE name = ?", (name,)).fetchone()
    finally:
        c.close()


def saved(db):
    c = sqlite3.connect(db)
    try:
        return c.execute("SELECT value FROM metadata WHERE key = ?", (marks.SAVED_SQL_KEY,)).fetchone()
    finally:
        c.close()


def fresh_install(tmp):
    """The blank seed brought up by the shipped migrator, as the installer does."""
    tmp.mkdir(parents=True, exist_ok=True)
    db = tmp / "claude_memory.db"
    shutil.copy2(str(SEED), str(db))
    assert schema_migrator.apply(str(db))["ok"]
    return str(db)


HANDLE = "drew"     # the first owner's handle, as older releases wrote it into the schema
#: the owner's handle as a word; followed by an underscore it is a legacy column identifier, counted apart
WORD = re.compile(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % HANDLE, re.I)
IDENT = re.compile(r"(?<![A-Za-z_])%s_\w+" % HANDLE, re.I)
#: the persona and handle the 1.2.x schema texts held; the release itself spells neither, so its undo takes them
OLD_NAMES = (LEGACY[0], HANDLE)


def census(db, pattern):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        out = {}
        for t, n, s in c.execute("SELECT type, name, sql FROM sqlite_master WHERE sql IS NOT NULL"):
            k = pattern(s)
            if k:
                out[(t, n)] = k
        return out
    finally:
        c.close()


def persona_census(db):
    """Every schema object whose text names a legacy label or the owner's handle as a word: (type, name) -> count."""
    return census(db, lambda s: sum(s.lower().count(x) for x in LEGACY) + len(WORD.findall(s)))


def identifier_census(db):
    """The legacy column identifiers (and the two legacy values) that carry the handle: (type, name) -> sorted list."""
    return census(db, lambda s: sorted(m.lower() for m in IDENT.findall(s)))


class Recorded047(Case):
    def test_a_fresh_install_records_it_and_keeps_no_undo_copy(self):
        db = fresh_install(self.tmp)
        self.assertEqual(record(db, F047), (file_sha(F047), 0))
        self.assertIsNone(saved(db))
        self.assertEqual(marks.rollback_047(db).get("code"), "NOTHING_TO_UNDO")

    def test_a_populated_brain_records_it_and_keeps_the_undo_copy(self):
        db = old_brain(self.tmp, "027 file")
        got = schema_migrator.apply(db)["migration_047"]
        self.assertEqual((got["status"], got["undo_copy_kept"]), ("applied", True))
        self.assertEqual(record(db, F047), (file_sha(F047), 0))
        self.assertEqual(saved(db)[0].count("CHECK (source_brain"), 1)
        self.assertEqual(marks.rollback_047(db)["status"], "ok")
        self.assertIsNone(record(db, F047))                         # the undo takes the record with it

    def test_already_applied_is_recorded_and_an_empty_brains_copy_is_dropped(self):
        db = fresh_install(self.tmp)
        c = sqlite3.connect(db)
        c.execute("DELETE FROM schema_migrations WHERE name = ?", (F047,))                  # as 1.2.0 left it
        c.execute("INSERT INTO metadata (key, value) VALUES (?, 'the old text')", (marks.SAVED_SQL_KEY,))
        c.commit()
        c.close()
        got = marks.migrate_047(db)
        self.assertEqual((got["status"], got["recorded"], got["undo_copy_dropped"]), ("already", True, True))
        self.assertEqual(record(db, F047), (file_sha(F047), 0))
        self.assertIsNone(saved(db))
        self.assertEqual(marks.migrate_047(db)["status"], "already")


    def test_a_populated_brain_applied_by_1_2_0_is_recorded_and_keeps_its_copy(self):
        db = old_brain(self.tmp, "027 file")
        schema_migrator.apply(db)
        c = sqlite3.connect(db)
        c.execute("DELETE FROM schema_migrations WHERE name = ?", (F047,))                  # as 1.2.0 left it
        c.commit()
        c.close()
        copy = saved(db)
        got = marks.migrate_047(db)
        self.assertEqual((got["status"], got["recorded"]), ("already", True))
        self.assertEqual(record(db, F047), (file_sha(F047), 0))
        self.assertEqual(saved(db), copy)


class NoPersonaInTheSchema(Case):
    ALLOWED = {("table", "cross_tier_bridges"): 1}      # its CHECK names the twin's Windows tier; the WSL tier is generic
    OLDER_ALLOWED = {("table", "cross_tier_bridges"): 2}    # as 1.2.x left it (049 renames the WSL tier, not 048)

    def test_the_seed_names_nobody(self):
        self.assertEqual(persona_census(SEED), {})

    IDENTIFIERS = {}    # since 1.3.0 (migration_049) a fresh brain carries none of them
    OLDER_IDENTIFIERS = {     # what 1.2.x declared: column names, one index on one of them, two values
        ("table", "dream_log"): [HANDLE + "_flagged_interesting"],
        ("index", "idx_dream_flagged"): [HANDLE + "_flagged_interesting"] * 2,
        ("table", "council_sessions"): [HANDLE + "_input"],
        ("table", "arcane_manifests"): [HANDLE + "_addendum", HANDLE + "_reviewed"],
        ("table", "self_eval_reports"): [HANDLE + "_approved", HANDLE + "_reviewed"],
        ("table", "decision_events"): [HANDLE + "_approved"],
    }

    def test_a_fresh_install_names_nobody_but_the_declared_check(self):
        db = fresh_install(self.tmp)
        self.assertEqual(persona_census(db), self.ALLOWED)
        self.assertEqual(identifier_census(db), self.IDENTIFIERS)
        self.assertEqual(record(db, F048), (file_sha(F048), 0))

    def test_a_brain_built_without_the_seed_names_nobody_either(self):
        self.tmp.mkdir(parents=True, exist_ok=True)
        db = str(self.tmp / "bare.db")
        sqlite3.connect(db).close()
        self.assertTrue(schema_migrator.apply(db)["ok"])
        self.assertEqual(persona_census(db), self.ALLOWED)

    def older(self):
        """A brain as 1.2.0 left it: the three tables in the frozen migrations' words, with rows."""
        db = fresh_install(self.tmp)
        self.assertEqual(marks.rollback_049(db, HANDLE, LEGACY[0])["status"], "ok")
        self.assertEqual(identifier_census(db), self.OLDER_IDENTIFIERS)
        self.assertEqual(marks.rollback_048(db, *OLD_NAMES)["status"], "ok")
        c = sqlite3.connect(db)
        c.execute("INSERT INTO council_sessions (trigger_type, topic) VALUES ('manual', 'took the DEFAULT')")
        c.execute("INSERT INTO council_sessions (trigger_type, topic, participants) VALUES ('manual', 't', '[\"orin\"]')")
        c.execute("INSERT INTO self_eval_reports (month, health_scorecard, proposed_enhancements) VALUES ('2026-01', '{}', '[]')")
        c.commit()
        c.close()
        return db

    def participants(self, db):
        c = sqlite3.connect(db)
        try:
            return c.execute("SELECT id, participants FROM council_sessions ORDER BY id").fetchall()
        finally:
            c.close()

    def test_a_populated_brain_is_edited_and_no_stored_row_changes(self):
        db = self.older()
        self.assertEqual({n for _t, n in persona_census(db)}, set(marks._persona_edits(*OLD_NAMES)) | {"cross_tier_bridges"})
        before = self.participants(db)
        self.assertIn(LEGACY[0], before[0][1])                    # a row that took the old DEFAULT keeps its own value
        got = marks.migrate_048(db)
        self.assertEqual((got["status"], got["recorded"]), ("applied", True))
        self.assertEqual(self.participants(db), before)
        self.assertEqual(persona_census(db), self.OLDER_ALLOWED)
        c = sqlite3.connect(db)
        self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        c.execute("INSERT INTO council_sessions (trigger_type, topic) VALUES ('manual', 'new')")
        self.assertNotIn(LEGACY[0], c.execute("SELECT participants FROM council_sessions ORDER BY id DESC").fetchone()[0])
        c.close()

    def test_only_the_named_pieces_change(self):
        db = self.older()
        c = sqlite3.connect(db)
        old = {n: s for n, s in c.execute("SELECT name, sql FROM sqlite_master")}
        c.close()
        marks.migrate_048(db)
        c = sqlite3.connect(db)
        new = {n: s for n, s in c.execute("SELECT name, sql FROM sqlite_master")}
        c.close()
        changed = {n for n in old if old[n] != new[n]}
        self.assertEqual(changed, set(marks._persona_edits(*OLD_NAMES)))
        for n in changed:
            back = new[n]
            for o, w in marks._persona_edits(*OLD_NAMES)[n]:
                back = back.replace(w, o)
            self.assertEqual(back, old[n], n)

    def test_a_text_it_does_not_match_is_an_abort_that_changes_nothing(self):
        db = self.older()
        c = sqlite3.connect(db)
        sql = c.execute("SELECT sql FROM sqlite_master WHERE name = 'arcane_manifests'").fetchone()[0]
        piece = marks._persona_edits(*OLD_NAMES)["arcane_manifests"][0][0]
        self.assertIn(piece, sql)
        ver = c.execute("PRAGMA schema_version").fetchone()[0]
        c.execute("PRAGMA writable_schema = ON")
        c.execute("UPDATE sqlite_master SET sql = ? WHERE name = 'arcane_manifests'",
                  (sql.replace(piece, piece + "\n    " + piece, 1),))        # the piece twice: which one is meant?
        c.execute("PRAGMA writable_schema = OFF")
        c.execute(f"PRAGMA schema_version = {ver + 1}")
        c.commit()
        c.close()
        raw = Path(db).read_bytes()
        got = marks.migrate_048(db)
        self.assertEqual((got["status"], got["code"]), ("aborted", "TEXT_NOT_MATCHED"))
        self.assertEqual(Path(db).read_bytes(), raw)

    def test_an_edit_that_breaks_the_table_is_refused(self):
        db = self.older()
        raw = Path(db).read_bytes()
        got = marks.migrate_048(db, edit=lambda t, text: text.replace("id INTEGER PRIMARY KEY AUTOINCREMENT,", "", 1))
        self.assertEqual(got["status"], "aborted")
        self.assertEqual(Path(db).read_bytes(), raw)

    def test_a_read_only_brain_is_left_alone(self):
        db = self.older()
        raw = Path(db).read_bytes()
        os.chmod(db, 0o444)
        try:
            got = marks.migrate_048(db)
        finally:
            os.chmod(db, 0o644)
        self.assertEqual((got["status"], got["code"]), ("aborted", "READ_ONLY"))
        self.assertEqual(Path(db).read_bytes(), raw)

    def test_a_row_stored_after_the_commit_is_not_a_difference(self):
        self.after_commit(update=False, want=("applied",))

    def test_a_writer_after_the_commit_never_puts_the_old_text_back(self):
        """Another process stores a council row and changes an existing one between the edit's COMMIT and its read-back."""
        self.after_commit(update=True, want=("applied", "applied-unverified"))

    def after_commit(self, update, want):
        db = self.older()
        writer = ("import sqlite3, sys\nc = sqlite3.connect(sys.argv[1], timeout=30)\n"
                  "c.execute(\"INSERT INTO council_sessions (trigger_type, topic) VALUES ('manual', 'during 048')\")\n"
                  + ("c.execute(\"UPDATE council_sessions SET status = 'completed' WHERE id = 1\")\n" if update else "")
                  + "c.commit()\nc.close()\n")
        real, fired = marks._table_sql, []

        def spy(conn, name):
            sql = real(conn, name)
            if not fired and name == "council_sessions" and not conn.in_transaction and sql and \
                    marks.SYNTHESIZER_SLUG in sql:
                fired.append(subprocess.run([sys.executable, "-c", writer, db], capture_output=True, text=True,
                                            timeout=60).returncode)
            return sql
        with mock.patch.object(marks, "_table_sql", spy):
            got = marks.migrate_048(db)
        self.assertEqual(fired, [0])
        self.assertIn(got["status"], want, got)
        self.assertEqual(persona_census(db), self.OLDER_ALLOWED)
        self.assertEqual(record(db, F048), (file_sha(F048), 0))
        c = sqlite3.connect(db)
        self.assertEqual(c.execute("SELECT COUNT(*) FROM council_sessions WHERE topic = 'during 048'").fetchone()[0], 1)
        self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        c.close()

    def test_a_default_some_rows_still_read_is_left_and_the_rest_is_done(self):
        """decision_events.actor added after rows existed: those rows read its DEFAULT, so that piece stays."""
        self.tmp.mkdir(parents=True, exist_ok=True)
        db = str(self.tmp / "late.db")
        actor_old = marks._persona_edits(*OLD_NAMES)["decision_events"][0][0]
        gap_old = marks._persona_edits(*OLD_NAMES)["gap_inventory"][0][0]
        c = sqlite3.connect(db)
        c.execute("CREATE TABLE decision_events (id INTEGER PRIMARY KEY, what TEXT)")
        c.execute("INSERT INTO decision_events (what) VALUES ('before the column')")
        c.execute(f"ALTER TABLE decision_events ADD COLUMN {actor_old}")
        c.execute(f"CREATE TABLE gap_inventory (id INTEGER PRIMARY KEY,\n    {gap_old}\n    seen INTEGER)")
        c.execute("INSERT INTO gap_inventory (seen) VALUES (1)")
        c.commit()
        rows = c.execute("SELECT * FROM decision_events").fetchall()
        c.close()
        got = marks.migrate_048(db)
        self.assertEqual((got["status"], got["tables"], sorted(got["left"])), ("applied", ["gap_inventory"], ["decision_events"]))
        c = sqlite3.connect(db)
        self.assertEqual(c.execute("SELECT * FROM decision_events").fetchall(), rows)
        self.assertIn(actor_old, c.execute("SELECT sql FROM sqlite_master WHERE name = 'decision_events'").fetchone()[0])
        self.assertNotIn(gap_old, c.execute("SELECT sql FROM sqlite_master WHERE name = 'gap_inventory'").fetchone()[0])
        self.assertEqual(marks.status_048(c)["status"], "pending")      # no schema_migrations here: nothing records it
        c.close()
        self.assertEqual(marks.migrate_048(db)["status"], "already")

    def test_an_empty_decision_events_takes_the_generic_actor(self):
        db = fresh_install(self.tmp)
        c = sqlite3.connect(db)
        sql = c.execute("SELECT sql FROM sqlite_master WHERE name = 'decision_events'").fetchone()[0]
        c.close()
        self.assertIn("DEFAULT '%s'" % marks.OWNER_WORD, sql)
        self.assertEqual(WORD.findall(sql), [])

    def test_doctor_reads_it(self):
        db = self.older()
        rc, env, _err = wb.full_cli(db, "doctor")
        self.assertEqual(data(env)["checks"]["brain_label"]["migration_048"]["status"], "pending")
        marks.migrate_048(db)
        rc, env, _err = wb.full_cli(db, "doctor")
        self.assertEqual(data(env)["checks"]["brain_label"]["migration_048"]["status"], "applied")


class Failing(sqlite3.Connection):
    """A connection whose row insert fails with the armed error."""
    error = None

    def execute(self, sql, *a):
        if Failing.error is not None and re.search(r"^\s*INSERT INTO memories \(", sql, re.I):
            raise Failing.error
        return super().execute(sql, *a)


@contextlib.contextmanager
def failing(db, error):
    real = sqlite3.connect
    Failing.error = error

    def connect(path, *a, **k):
        if str(Path(db).name) in str(path) and "factory" not in k:
            k["factory"] = Failing
        return real(path, *a, **k)
    with mock.patch("sqlite3.connect", connect):
        yield
    Failing.error = None


CLASSES = {
    "SCHEMA_DAMAGED": sqlite3.OperationalError("no such table: memory_embeddings_v2"),
    "DB_ERROR": sqlite3.OperationalError("attempt to write a readonly database"),
    "DISK_FULL": sqlite3.OperationalError("database or disk is full"),
    "STORE_FAILED": sqlite3.IntegrityError("CHECK constraint failed: something"),
}


class StoreCodes(Case):
    def test_each_class_keeps_its_code_on_every_engine(self):
        for n, (code, error) in enumerate(CLASSES.items()):
            for engine in ("full", "lite"):
                b = Brain(self.tmp / f"{n}{engine}")
                count = b.c.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
                env = {"VOIDLOOM_TIER0_ONLY": "1"} if engine == "lite" else None
                with failing(b.path, error):
                    rc, out, _err = wb.full_cli(b.path, "store", "--content", "a note", "--category", "insight", env=env)
                    brc, bout, _berr = wb.full_cli(b.path, "batch-store", "--items",
                                                   json.dumps([{"content": "a batch note", "category": "insight"}]), env=env)
                said = json.dumps(out)
                self.assertEqual(rc, 1, (code, engine, said))
                self.assertIn(code, said, (engine, said))
                self.assertNotEqual((out or {}).get("status"), "ok", (code, engine))
                self.assertNotIn('"row_may_exist": true', said, (code, engine))
                item = data(bout)["results"][0]
                self.assertEqual((item["status"], item.get("code")), ("error", code), (engine, bout))
                self.assertEqual(b.c.execute("SELECT COUNT(*) FROM memories").fetchone()[0], count, (code, engine))

    def test_a_dropped_vector_table_and_a_read_only_brain_on_the_engine_file(self):
        b = Brain(self.tmp / "vec")
        b.add("a note before")
        b.c.execute("DROP TABLE memory_embeddings_v2")
        b.c.commit()
        rc, out, _err = wb.full_cli(b.path, "store", "--content", "after the drop", "--category", "insight")
        self.assertEqual(rc, 1, out)
        self.assertIn("SCHEMA_DAMAGED", json.dumps(out))
        self.assertEqual(marks.write_failure(sqlite3.OperationalError("attempt to write a readonly database")).code,
                         "DB_ERROR")
        self.assertEqual(marks.write_failure(sqlite3.OperationalError("database is locked")).code, "DB_ERROR")


class OneModelForTwoBrains(Case):
    """A note, not a change: the engine's cache is keyed by the brain, and every key holds the one model object."""
    def test_two_brains_load_the_model_once(self):
        import claude_memory as cm
        import embedding_upgrade as eu
        loads = []

        class Model:
            def __init__(self, *a, **k):
                loads.append(a)
        lock = {"weights_hash": "a" * 64, "model_id": "nomic-ai/nomic-embed-text-v1.5", "revision": "b" * 40,
                "dim": 768, "vec_table": "memory_embeddings_v2", "tier": "nomic"}
        fake_lock = types.SimpleNamespace(verify_snapshot_against_lock=lambda lk: (self.tmp, lk["weights_hash"]),
                                          register_loaded=lambda **k: None, EmbedderLockError=RuntimeError)
        one, two = Brain(self.tmp / "one"), Brain(self.tmp / "two")
        with mock.patch.dict(cm._model_cache, clear=True), mock.patch.dict(eu._model_cache, clear=True), \
                mock.patch.object(eu, "_lock_module", lambda: fake_lock), \
                mock.patch.object(eu, "_embedding_runtime", lambda m: (None, Model)), \
                mock.patch.object(eu, "_torch_device", lambda t: "cpu"), \
                mock.patch.object(eu, "brain_lock", lambda target, tier: dict(lock)), \
                contextlib.redirect_stderr(open(os.devnull, "w")):
            got = []
            for b in (one, two, one):
                with mock.patch.object(cm, "DB_PATH", Path(b.path)):
                    got.append(cm._load_model())
            self.assertEqual(len(loads), 1)
            self.assertEqual(len(cm._model_cache), 2)
            self.assertTrue(got[0] is got[1] is got[2])


if __name__ == "__main__":
    unittest.main()
