# -*- coding: utf-8 -*-
"""A database you name is data. Which program thinks comes from the installed brain's own THINKER_RECORD only.

Until 1.3.3 `voidloom --db X thinker probe`, `... thinker check` and the whisper digest over X read the THINKER_RECORD beside
X, and ran the program it names; `thinker set` ran the proof with the interpreter an INSTALL_RECORD beside X names. Both
files are plain text, and the checksum in the first has no key. So a folder somebody sends you could start a program.

How it is tested: two folders. One is an installed brain; the other holds a copy of its database, a valid THINKER_RECORD and
an INSTALL_RECORD, each naming a small script that writes a line into a marker file. The control: the same record in the
installed brain's own folder IS used.
"""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from voidloom.tests.test_foreign_folder import ROOT, _Room

sys.path.insert(0, str(ROOT / "organs"))
import thinker  # noqa: E402


class _TwoBrains(_Room):
    def setUp(self):
        super().setUp()
        self.named = self.room / "named"
        shutil.rmtree(str(self.named), True)
        self.named.mkdir()
        self.db = self.named / "brain.db"
        shutil.copy2(str(self.brain / "claude_memory.db"), str(self.db))
        self.own = self.brain / thinker.RECORD_NAME
        self.addCleanup(lambda: self.own.exists() and self.own.unlink())
        self.install_record = (self.brain / "INSTALL_RECORD").read_bytes()
        self.addCleanup((self.brain / "INSTALL_RECORD").write_bytes, self.install_record)

    def record(self, where: Path, name: str) -> Path:
        """A valid record in `where`, naming a program that writes `name` into the marker."""
        prog = self.room / ("prog-" + name)
        prog.write_text("#!/bin/sh\necho 'record %s' >> '%s'\necho hello\n" % (name, self.marker), encoding="utf-8")
        prog.chmod(0o755)
        cand = thinker.make_candidate(thinker.load_catalog(), "local", model="", endpoint="", api="",
                                      command="%s {prompt}" % prog, accept_agentic=True)
        p = where / thinker.RECORD_NAME
        p.write_bytes(thinker._render_record(dict(cand, proven_at=thinker._now(), answered_by="owner", source="thinker-set")))
        return p

    def call(self, *argv, db=None, **more):
        e = self.env(**more)
        if db is not None:
            e["WIZARD_LIBRARY_DB"] = str(db)
        return subprocess.run(list(argv), cwd="/", env=e, capture_output=True, text=True, timeout=170, stdin=subprocess.DEVNULL)

    def digest(self, db, **more):
        return self.call(sys.executable, "-B", str(self.brain / "organs" / "whisper_network.py"), "--digest", str(db), db=db, **more)


class TestTheRecordBesideANamedDatabase(_TwoBrains):
    def test_control_the_installed_brains_own_record_is_used(self):
        self.record(self.brain, "own")
        p = self.call(str(self.launcher), "thinker", "probe", "--json")
        self.assertEqual(set(self.ran()), {"record own"}, p.stdout[-400:] + p.stderr[-400:])

    def test_no_verb_runs_the_program_it_names(self):
        self.record(self.named, "named")
        for what in (["thinker", "probe"], ["thinker", "check"], ["thinker", "status"], ["doctor"]):
            for how in ("--db", "variable"):
                with self.subTest(verb=what, how=how):
                    argv = [str(self.launcher)] + (["--db", str(self.db)] if how == "--db" else []) + what + ["--json"]
                    p = self.call(*argv, db=self.db if how == "variable" else None)
                    self.assertNothingRan("%s %s" % (how, what), p)
        p = self.call(str(self.launcher), "--db", str(self.db), "thinker", "probe", "--json")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("VOIDLOOM_INSTALL_ROOT", p.stdout + p.stderr)

    def test_the_digest_and_a_thought(self):
        self.record(self.named, "named")
        self.assertNothingRan("whisper digest", self.digest(self.db))
        p = self.call(sys.executable, "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import thinker\n"
                      "try: thinker.think('x', purpose='whisper_network', timeout_s=20)\n"
                      "except thinker.ThinkUnavailable as e: print('UNAVAILABLE', e.reason)",
                      str(self.brain / "organs"), db=self.db)
        self.assertNothingRan("think()", p)
        self.assertIn("UNAVAILABLE unconfigured", p.stdout, p.stderr[-400:])

    def test_a_record_there_cannot_be_written_for_this_install(self):
        """`thinker set` would record an answer that this install then does not use: it says so first."""
        p = self.call(str(self.launcher), "--db", str(self.db), "thinker", "set", "off", "--json")
        self.assertNotEqual(p.returncode, 0, p.stdout[-300:])
        self.assertFalse((self.named / thinker.RECORD_NAME).exists())

    def test_the_interpreter_an_install_record_beside_it_names(self):
        (self.named / "INSTALL_RECORD").write_text("schema=1\ninterpreter=/named/python\n", encoding="utf-8")
        p = self.call(sys.executable, "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import thinker; "
                      "print(thinker.units_python())", str(self.brain / "organs"), db=self.db)
        self.assertEqual(p.stdout.strip(), repr([sys.executable]), p.stderr[-300:])


class TestWhoseRecordItIs(_TwoBrains):
    """What stays: a brain attached to the install, and one you speak for in so many words."""

    def test_an_attached_brain_by_its_link(self):
        self.record(self.named, "named")
        own, aside = self.brain / "claude_memory.db", self.brain / "aside.db"
        own.rename(aside)
        self.addCleanup(lambda: (own.unlink(), aside.rename(own)))
        own.symlink_to(self.db)
        p = self.call(str(self.launcher), "thinker", "probe", "--json", db=self.db)
        self.assertEqual(set(self.ran()), {"record named"}, p.stdout[-400:] + p.stderr[-400:])

    def test_an_attached_brain_by_the_install_record(self):
        self.record(self.named, "named")
        (self.brain / "INSTALL_RECORD").write_bytes(self.install_record + ("db=%s\nattached=1\n" % self.db).encode())
        p = self.call(str(self.launcher), "thinker", "probe", "--json", db=self.db)
        self.assertEqual(set(self.ran()), {"record named"}, p.stdout[-400:] + p.stderr[-400:])

    def test_the_install_you_name_for_this_one_command(self):
        self.record(self.named, "named")
        p = self.call(str(self.launcher), "thinker", "probe", "--json", db=self.db, VOIDLOOM_INSTALL_ROOT=str(self.named))
        self.assertEqual(set(self.ran()), {"record named"}, p.stdout[-400:] + p.stderr[-400:])
        self.marker.unlink()
        for other in (str(self.room / "elsewhere"), "named", "."):
            self.assertNothingRan(other, self.call(str(self.launcher), "thinker", "probe", "--json", db=self.db,
                                                   VOIDLOOM_INSTALL_ROOT=other))


class TestAttachingABrainSomebodyGaveYou(_TwoBrains):
    def install(self, home, *more):
        e = self.env(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), CODEX_HOME=str(home / ".codex"),
                     KIMI_CODE_HOME=str(home / ".kimi-code"), CLAUDE_CONFIG_DIR=str(home / ".claude"))
        p = subprocess.run(["/bin/bash", str(ROOT / "install.sh"), "--tier0-only", "--force-cpu"] + list(more), cwd="/", env=e,
                           capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
        self.assertEqual(p.returncode, 0, p.stdout[-900:] + p.stderr[-900:])
        return e, p

    def thinker(self, e, *argv):
        p = subprocess.run([str(Path(e["HOME"]) / ".claude" / "memory" / "voidloom" / "voidloom"), "thinker"] + list(argv) + ["--json"],
                           cwd="/", env=e, capture_output=True, text=True, timeout=170)
        return json.loads(p.stdout[p.stdout.index("{"):])

    def test_its_thinker_is_set_aside_and_an_answer_given_here_is_kept(self):
        rec = self.record(self.named, "named")
        was = rec.read_bytes()
        home = self.room / "attach-home"
        home.mkdir()
        self.addCleanup(shutil.rmtree, str(home), True)
        e, p = self.install(home, "--attach-db", str(self.db))
        self.assertNothingRan("install.sh --attach-db", p)
        kept = [q for q in self.named.iterdir() if q.name.startswith("THINKER_RECORD")]
        self.assertEqual([q.read_bytes() for q in kept], [was], kept)
        self.assertIn(".before-attach-", kept[0].name)
        self.assertIn(kept[0].name, p.stdout)
        self.assertEqual(self.thinker(e, "status")["data"]["backend"], "unset")
        self.thinker(e, "probe")
        self.assertNothingRan("voidloom thinker probe after attaching")
        # from here on the brain is this install's: an answer given to it is its own
        self.assertEqual(self.thinker(dict(e, WIZARD_LIBRARY_DB=str(self.db)), "set", "off")["status"], "ok")
        self.assertEqual(self.thinker(dict(e, WIZARD_LIBRARY_DB=str(self.db)), "status")["data"]["backend"], "off")


if __name__ == "__main__":
    unittest.main()
