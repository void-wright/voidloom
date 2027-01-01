# -*- coding: utf-8 -*-
"""Nothing that lies in the current folder may be run because Voidloom was called there.

What was broken until 1.3.3: `voidloom`, typed in a folder holding a file named like a module of Python's own library,
ran that file as the person. The same held, with an unusual PYTHONPATH or PATH, for the session hooks (an assistant
starts them IN the project folder), for the organs run as scripts, and for the installer's own short Python programs.

How it is tested: a folder is filled with look-alikes -- ordinary module names, a `voidloom/` and an `organs/` folder,
programs by name -- each of which writes its own name into a marker file when it runs. Then an INSTALLED COPY (laid by
install/lay.py into a scratch home) is used from inside that folder. The marker must stay empty.

The control is the launcher as it was: it MUST run a look-alike, or the look-alikes prove nothing.
"""
from __future__ import annotations

import ast
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

#: ordinary names first asked for by Python's start-up of a program, by the launcher, the package, the hooks, the organs
MODULES = ("encodings", "sitecustomize", "usercustomize", "json", "os", "re", "sqlite3", "runpy", "site", "argparse", "contextlib", "hashlib", "pathlib", "typing",
           "subprocess", "shutil", "select", "datetime", "base64", "tempfile", "platform", "logging", "importlib",
           "pkgutil", "struct", "random", "numpy", "torch", "yaml", "sqlite_vec", "sentence_transformers",
           "claude_memory", "claude_memory_lite", "voidloom_env", "voidloom_preamble", "voidloom_banner", "own_path")
PACKAGES = ("voidloom", "organs")
PROGRAMS = ("python3", "python", "dirname", "readlink", "awk", "sed", "cat", "git", "nvidia-smi", "uname", "env", "bash",
            "notify-send", "free", "systemctl", "id")
#: what Python itself has loaded before the first line of a program runs. With an odd PYTHONPATH these come from the
#: folder whatever the program does; only the command line (`-E`, `-I`) or a cleaned environment prevents it. The launcher,
#: the laid hook command and the shell programs do that. A script started as `python3 <script>` cannot.
BEFORE_LINE_ONE = frozenset(subprocess.run(
    [sys.executable, "-I", "-c", "import sys; print(*{m.split('.')[0] for m in sys.modules})"], capture_output=True,
    text=True, cwd="/").stdout.split()) | {"encodings", "sitecustomize", "usercustomize"}
#: an inherited PYTHONPATH that names the current folder without saying so
ODD_PYTHONPATHS = (":", "/nonexistent-vl:", ":/nonexistent-vl", "/nonexistent-vl::/nonexistent-vl2", ".", "sub")
#: how the launcher started Python up to 1.3.2 (the control)
OLD_LAUNCHER = r"""#!/usr/bin/env bash
set -euo pipefail
SOURCE="${BASH_SOURCE[0]}"
PKG_DIR="$(cd -P "$(dirname "$SOURCE")" >/dev/null 2>&1 && pwd)"
PARENT_DIR="$(dirname "$PKG_DIR")"
export PYTHONPATH="${PARENT_DIR}:${PYTHONPATH:-}"
exec "${VL_TEST_PY}" -c 'import sys, runpy; sys.path.pop(0); runpy.run_module("voidloom", run_name="__main__", alter_sys=True)' "$@"
"""


def _fill(folder: Path, marker: Path, without=frozenset()) -> None:
    """Look-alikes in `folder` and in `folder/sub`."""
    for where in (folder, folder / "sub"):
        where.mkdir(parents=True, exist_ok=True)
        for name in sorted(set(MODULES) - without):
            # built-in calls only: `encodings` is loaded before open() exists
            (where / (name + ".py")).write_text("import posix; posix.write(posix.open(%r, %d, 0o644), b'module %s\\n')\n" % (
                str(marker), os.O_WRONLY | os.O_CREAT | os.O_APPEND, name), encoding="utf-8")
        for name in PACKAGES:
            (where / name).mkdir(exist_ok=True)
            for f in ("__init__", "__main__", "cli", "claude_memory", "void_render"):
                (where / name / (f + ".py")).write_text(
                    "with open(%r, 'a') as f: f.write('package %s.%s\\n')\n" % (str(marker), name, f), encoding="utf-8")
        for name in PROGRAMS:
            p = where / name
            p.write_text("#!/bin/sh\necho 'program %s' >> '%s'\nexit 0\n" % (name, marker), encoding="utf-8")
            p.chmod(0o755)


class _Room(unittest.TestCase):
    """One installed copy for the class: the laid tree, a blank brain, and the folder of look-alikes."""

    @classmethod
    def setUpClass(cls):
        cls.room = Path(tempfile.mkdtemp(prefix="vl-foreign-")).resolve()
        cls.addClassCleanup(shutil.rmtree, str(cls.room), True)
        cls.home = cls.room / "home"
        cls.brain = cls.home / ".claude" / "memory"
        cls.brain.mkdir(parents=True)
        p = subprocess.run([sys.executable, "-B", str(ROOT / "install" / "lay.py"), "apply", "--platform", "posix",
                            "--root", "brain=%s" % cls.brain, "--root", "skills=%s" % (cls.home / ".claude" / "skills"),
                            "--root", "home=%s" % cls.home], capture_output=True, text=True, timeout=180, cwd=str(ROOT))
        assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
        shutil.copy2(str(ROOT / "seed" / "claude_memory_blank.db"), str(cls.brain / "claude_memory.db"))
        (cls.brain / "INSTALL_RECORD").write_text("schema=1\ninterpreter=%s\n" % sys.executable, encoding="utf-8")
        cls.launcher = cls.brain / "voidloom" / "voidloom"
        cls.launcher.chmod(cls.launcher.stat().st_mode | stat.S_IXUSR)
        cls.marker = cls.room / "ran.txt"
        cls.foreign = cls.room / "project"
        _fill(cls.foreign, cls.marker)
        cls.slim = cls.room / "project-slim"            # for `python3 <script>` with an odd PYTHONPATH
        _fill(cls.slim, cls.marker, BEFORE_LINE_ONE)
        cls.pydir = os.path.dirname(sys.executable)

    def setUp(self):
        if self.marker.exists():
            self.marker.unlink()

    def env(self, **more):
        e = {"HOME": str(self.home), "PATH": "%s:/usr/local/bin:/usr/bin:/bin" % self.pydir, "LANG": "C.UTF-8",
             "XDG_CONFIG_HOME": str(self.home / ".config"), "CODEX_HOME": str(self.home / ".codex"),
             "KIMI_CODE_HOME": str(self.home / ".kimi-code"), "CLAUDE_CONFIG_DIR": str(self.home / ".claude"),
             "TMPDIR": str(self.room), "CUDA_VISIBLE_DEVICES": "", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
             "PYTHONDONTWRITEBYTECODE": "1", "VL_TEST_PY": sys.executable}
        e.update({k: v for k, v in more.items() if v is not None})
        return e

    def run_there(self, argv, env=None, stdin="", timeout=180, folder=None):
        return subprocess.run(argv, cwd=str(folder or self.foreign), env=env or self.env(), input=stdin, capture_output=True,
                              text=True, timeout=timeout)

    def ran(self):
        return self.marker.read_text(encoding="utf-8").split("\n")[:-1] if self.marker.exists() else []

    def assertNothingRan(self, what, p=None):
        got = self.ran()
        if got:
            self.marker.unlink()          # the next case of the same test starts clean
        tail = "" if p is None else " | rc %s | %s" % (p.returncode, (p.stderr or "")[-300:])
        self.assertEqual(got, [], "%s: ran from the current folder: %s%s" % (what, sorted(set(got))[:6], tail))


class TestTheLauncher(_Room):
    def test_control_the_old_launcher_runs_what_lies_in_the_folder(self):
        old = self.brain / "voidloom" / "old_launcher_for_the_control"
        old.write_text(OLD_LAUNCHER, encoding="utf-8")
        self.addCleanup(old.unlink)
        self.run_there(["bash", str(old), "--help"])
        self.assertTrue(any(x.startswith("module ") for x in self.ran()),
                        "the control ran nothing: these look-alikes prove nothing")

    def test_control_each_kind_of_look_alike_can_run(self):
        self.run_there([sys.executable, "-c", "import json"])
        self.run_there(["sh", "-c", "PATH=:$PATH; dirname x"])
        self.run_there([sys.executable, "-c", "import voidloom.cli"])
        got = self.ran()
        for want in ("module json", "program dirname", "package voidloom.cli"):
            self.assertIn(want, got)

    def test_every_verb_from_a_foreign_folder(self):
        p = self.run_there([str(self.launcher), "--help"])
        self.assertEqual(p.returncode, 0, p.stderr[-400:])
        verbs = re.findall(r"^    ([a-z][a-z\-]+)(?= |$)", p.stdout, re.M)
        self.assertGreater(len(verbs), 20, verbs)
        self.assertNothingRan("voidloom --help", p)
        for verb in verbs:
            with self.subTest(verb=verb):
                p = self.run_there([str(self.launcher), verb, "--help"])
                self.assertEqual(p.returncode, 0, p.stderr[-400:])
                self.assertNothingRan("voidloom %s --help" % verb, p)

    def test_verbs_that_do_work(self):
        for argv in (["--version", "--json"], ["doctor", "--json"], ["status", "--json"], ["capabilities", "--json"],
                     ["hooks", "--status", "--json"], ["preamble", "--json"], ["context", "--limit", "2", "--json"],
                     ["recall", "--query", "anything", "--top-k", "1", "--json"]):
            with self.subTest(argv=argv):
                p = self.run_there([str(self.launcher)] + argv)
                self.assertNothingRan("voidloom " + " ".join(argv), p)
                self.assertIn('"status"', p.stdout, p.stderr[-400:])

    def test_an_odd_pythonpath_does_not_name_the_folder(self):
        for pp in ODD_PYTHONPATHS:
            with self.subTest(PYTHONPATH=pp):
                p = self.run_there([str(self.launcher), "doctor", "--json"], self.env(PYTHONPATH=pp))
                self.assertNothingRan("PYTHONPATH=%r" % pp, p)
                self.assertIn('"status"', p.stdout, p.stderr[-400:])

    def test_a_folder_named_in_full_on_pythonpath_is_kept(self):
        extra = self.room / "extra"
        extra.mkdir(exist_ok=True)
        (extra / "vl_kept_probe.py").write_text("X = 1\n", encoding="utf-8")
        spy = self.room / "spy_python"
        spy.write_text('#!/bin/sh\nprintf "%s\\n" "$PYTHONPATH"\n', encoding="utf-8")
        spy.chmod(0o755)
        rec = self.brain / "INSTALL_RECORD"
        before = rec.read_text(encoding="utf-8")
        self.addCleanup(rec.write_text, before, encoding="utf-8")
        rec.write_text("schema=1\ninterpreter=%s\n" % spy, encoding="utf-8")
        p = self.run_there([str(self.launcher), "x"], self.env(PYTHONPATH=":%s::rel" % extra))
        self.assertEqual(p.stdout.strip(), "%s:%s" % (self.brain, extra))

    def test_an_odd_path_finds_no_program_in_the_folder(self):
        (self.brain / "INSTALL_RECORD").rename(self.brain / "INSTALL_RECORD.aside")   # python3 by NAME, too
        self.addCleanup((self.brain / "INSTALL_RECORD.aside").rename, self.brain / "INSTALL_RECORD")
        for odd in (":%s", ".:%s", "sub:%s", "%s:"):
            with self.subTest(PATH=odd):
                p = self.run_there([str(self.launcher), "doctor", "--json"], self.env(PATH=odd % self.env()["PATH"]))
                self.assertNothingRan("PATH=" + odd, p)
                self.assertIn('"status"', p.stdout, p.stderr[-400:])

    def test_a_link_on_path_and_python_safe_path(self):
        bindir = self.room / "bin"
        bindir.mkdir(exist_ok=True)
        link = bindir / "voidloom"
        if not link.is_symlink():
            link.symlink_to(self.launcher)
        for more in ({}, {"PYTHONSAFEPATH": "1"}):
            p = self.run_there([str(link), "--version", "--json"], self.env(**more))
            self.assertEqual(p.returncode, 0, p.stderr[-400:])
            self.assertNothingRan("link %s" % more, p)

    def test_python_dash_m_from_a_foreign_folder(self):
        (self.foreign / "voidloom").rename(self.room / "aside")   # with it there, Python itself picks the wrong package
        self.addCleanup((self.room / "aside").rename, self.foreign / "voidloom")
        code = ("import sys; sys.path[0]=%r; import runpy; sys.path.insert(0, %r); "
                "runpy.run_module('voidloom', run_name='__main__', alter_sys=True)" % (str(self.brain), str(self.foreign)))
        p = self.run_there([sys.executable, "-c", code, "--version", "--json"])
        self.assertEqual(p.returncode, 0, p.stderr[-400:])
        self.assertNothingRan("python3 -m voidloom", p)


class TestTheHooks(_Room):
    HOOKS = ("session_start_inject.py", "voidloom_notify.py", "voidloom_precompact.py", "voidloom_signoff.py")

    def _payload(self):
        return json.dumps({"hook_event_name": "SessionStart", "source": "startup", "cwd": str(self.foreign),
                           "session_id": "s"})

    def test_every_hook_file_in_the_project_folder(self):
        laid = sorted(p.name for p in (self.brain / "hooks").glob("*.py"))
        self.assertEqual(laid, sorted(self.HOOKS), "a hook this test does not know")
        for hook in laid:
            for pp in (None,) + ODD_PYTHONPATHS:
                with self.subTest(hook=hook, PYTHONPATH=pp):
                    p = self.run_there([sys.executable, str(self.brain / "hooks" / hook)], self.env(PYTHONPATH=pp),
                                       self._payload(), folder=self.slim if pp else None)
                    self.assertNothingRan("%s PYTHONPATH=%r" % (hook, pp), p)
                    self.assertEqual(p.returncode, 0, p.stderr[-400:])

    def test_a_hook_looks_up_no_program_in_the_folder(self):
        for hook in self.HOOKS:
            with self.subTest(hook=hook):
                p = self.run_there([sys.executable, str(self.brain / "hooks" / hook)],
                                   self.env(PATH=":%s:." % self.env()["PATH"]), self._payload())
                self.assertNothingRan(hook, p)

    def test_the_commands_as_laid_for_the_assistants(self):
        """`voidloom hooks install` writes the entry; the assistant runs that string through a shell in the project."""
        for platform, where in (("claude", self.home / ".claude" / "settings.json"),
                                ("codex", self.home / ".codex" / "hooks.json")):
            where.parent.mkdir(parents=True, exist_ok=True)
            p = subprocess.run([str(self.launcher), "hooks", "install", "--platform", platform, "--yes", "--json"],
                               cwd=str(self.home), env=self.env(), capture_output=True, text=True, timeout=180,
                               stdin=subprocess.DEVNULL)
            self.assertTrue(where.is_file(), "%s: nothing laid: %s %s" % (platform, p.stdout[-500:], p.stderr[-300:]))
            groups = json.loads(where.read_text(encoding="utf-8"))["hooks"]["SessionStart"]
            cmds = [h["command"] for g in groups for h in g["hooks"]]
            self.assertEqual(len(cmds), 1, cmds)
            self.assertTrue(cmds[0].startswith("python3 -E "), cmds[0])
            for pp in (None,) + ODD_PYTHONPATHS:
                with self.subTest(platform=platform, PYTHONPATH=pp):
                    p = self.run_there(["/bin/sh", "-c", cmds[0]], self.env(PYTHONPATH=pp), self._payload())
                    self.assertNothingRan("%s: %s PYTHONPATH=%r" % (platform, cmds[0], pp), p)
                    self.assertIn("hookSpecificOutput", p.stdout, p.stderr[-400:])


class TestTheOrgansAsScripts(_Room):
    def test_scripts_started_by_path(self):
        """What the instruction block and the printed hints tell an assistant to type, in a project folder."""
        for argv in (["organs/claude_memory_lite.py", "--help"], ["organs/claude_memory.py", "--help"],
                     ["organs/claude_memory_lite.py", "recall", "--query", "x", "--top_k", "1"],
                     ["organs/voidloom_hooks_status.py", "--status", "--json"], ["organs/voidloom_persona.py", "status"],
                     ["organs/schema_migrator.py", "--help"], ["organs/whisper_network.py", "--help"],
                     ["install/self_check.py", "--help"], ["install/cron_roster.py", "--help"],
                     ["capability/detect.py", "--json"]):
            for more in ({}, {"PYTHONPATH": ":"}, {"PYTHONPATH": "sub:/nonexistent-vl"}, {"PATH": ":" + self.env()["PATH"]}):
                with self.subTest(argv=argv, env=more):
                    p = self.run_there([sys.executable, str(self.brain / argv[0])] + argv[1:], self.env(**more),
                                       folder=self.slim if "PYTHONPATH" in more else None)
                    self.assertNothingRan("%s %s" % (argv, more), p)

    def test_the_stub_is_in_every_program_file(self):
        """Every laid Python file that can be run as a program cleans its path before its first ordinary import."""
        missing = []
        for top in ("organs", "install", "capability", "hooks"):
            for f in sorted((ROOT / top).glob("*.py")):
                text = f.read_text(encoding="utf-8")
                tree = ast.parse(text)
                mains = [n for n in tree.body if isinstance(n, ast.If) and "__name__" in ast.unparse(n.test)]
                if top != "hooks" and not mains or f.name == "own_path.py":
                    continue
                body = tree.body[1:] if isinstance(tree.body[0], ast.Expr) else tree.body
                body = [n for n in body if not (isinstance(n, ast.ImportFrom) and n.module == "__future__")]
                first = ast.unparse(body[0]) if top != "hooks" else ast.unparse(ast.Module(body=body[:4], type_ignores=[]))
                if "own_path" not in first:
                    missing.append("%s/%s" % (top, f.name))
        self.assertEqual(missing, [])


class TestTheShellPrograms(_Room):
    SCRIPTS = (["install/install_crons.sh", "--dry-run"], ["install/install_council.sh", "--dry-run"],
               ["install/install_persona_forge.sh", "--dry-run"], ["install/wire_persona.sh", "--help"],
               ["capability/detect_embed_model.sh", "--json"])

    def test_laid_scripts_and_the_installers(self):
        runs = [[str(self.brain / s[0])] + s[1:] for s in self.SCRIPTS if (self.brain / s[0]).is_file()]
        self.assertGreaterEqual(len(runs), 4, runs)
        runs += [[str(ROOT / "uninstall.sh")], [str(ROOT / "install.sh"), "--dry-run", "--tier0-only"]]
        path = self.env()["PATH"]
        for argv in runs:
            for more in ({}, {"PYTHONPATH": ":"}, {"PYTHONPATH": "sub"}, {"PATH": ":" + path}, {"PATH": "sub:" + path}):
                with self.subTest(argv=argv, env=more):
                    p = self.run_there(["/bin/bash"] + argv, self.env(**more), timeout=300)
                    self.assertNothingRan("%s %s" % (argv, more), p)


if __name__ == "__main__":
    unittest.main()
