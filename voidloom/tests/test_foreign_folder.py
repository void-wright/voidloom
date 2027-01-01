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
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]

#: ordinary names first asked for by Python's start-up of a program, by the launcher, the package, the hooks, the organs
MODULES = ("encodings", "sitecustomize", "usercustomize", "json", "os", "re", "sqlite3", "runpy", "site", "argparse", "contextlib", "hashlib", "pathlib", "typing",
           "subprocess", "shutil", "select", "datetime", "base64", "tempfile", "platform", "logging", "importlib",
           "pkgutil", "struct", "random", "numpy", "torch", "yaml", "sqlite_vec", "sentence_transformers",
           "claude_memory", "claude_memory_lite", "voidloom_env", "voidloom_preamble", "voidloom_banner", "own_path")
#: and every module of Python's own library: `ast` was not in the list above, and the installer asked for it (review, 1.3.3)
MODULES = tuple(sorted((set(MODULES) | set(getattr(sys, "stdlib_module_names", ()))) - {"__main__"}))
PACKAGES = ("voidloom", "organs")
PROGRAMS = ("python3", "python", "dirname", "readlink", "awk", "sed", "cat", "git", "nvidia-smi", "uname", "env", "bash",
            "notify-send", "free", "systemctl", "id")
#: what Python itself has loaded before the first line of a program runs. With an odd PYTHONPATH these come from the
#: folder whatever the program does; only the command line (`-E`, `-I`) or a cleaned environment prevents it. The launcher,
#: the laid hook command and the shell programs do that. A script started as `python3 <script>` cannot.
BEFORE_LINE_ONE = frozenset(subprocess.run(
    [sys.executable, "-I", "-c", "import sys; print(*{m.split('.')[0] for m in sys.modules})"], capture_output=True,
    text=True, cwd="/").stdout.split()) | {"encodings", "sitecustomize", "usercustomize"} \
    | {"nt", "_winapi", "winreg", "msvcrt"}             # asked for by ntpath on every system, and not there (measured: an empty program)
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
            for f in ("__init__", "__main__", "cli", "claude_memory", "claude_memory_lite", "void_render", "_self_aware",
                      "voidloom_env", "embed_resolver", "embedder_lock", "voidloom_hooks_status"):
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
        # The program on standard input, not `-c`: a `-c` start on Python 3.13+ runs the folder's `linecache` first and
        # dies there, before `import json` (1.3.4). `-` keeps the folder first on the path without that.
        self.run_there([sys.executable, "-"], stdin="import json\n")
        self.run_there(["sh", "-c", "PATH=:$PATH; dirname x"])
        self.run_there([sys.executable, "-"], stdin="import voidloom.cli\n")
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

    def test_a_relative_user_base_runs_no_pth_file_from_the_folder(self):
        # Python's start-up runs the .pth files of the per-user package folder, found through PYTHONUSERBASE or HOME;
        # `-E` does not stop it, and a relative value means "here" (1.3.4, from the independent review).
        import posix
        if sys.prefix != sys.base_prefix:
            self.skipTest("inside a venv Python turns the per-user package folder off, so nothing here can run")
        site_dir = "lib/python%d.%d/site-packages" % sys.version_info[:2]
        plants = []
        for base in (self.foreign, self.foreign / ".local"):
            d = base / site_dir
            d.mkdir(parents=True, exist_ok=True)
            pth = d / "zz_vl_plant.pth"
            pth.write_text("import posix; posix.write(posix.open(%r, %d, 0o644), b'pth user-base\\n')\n"
                           % (str(self.marker), posix.O_WRONLY | posix.O_CREAT | posix.O_APPEND), encoding="utf-8")
            plants.append(pth)
        for pth in plants:
            self.addCleanup(pth.unlink)
        # the control: the plant runs for a bare Python given the same value
        self.run_there([sys.executable, "-c", "pass"], self.env(PYTHONUSERBASE="."))
        self.assertIn("pth user-base", self.ran(), "the control ran nothing: this plant proves nothing")
        self.marker.unlink()
        for name, value in (("PYTHONUSERBASE", "."), ("PYTHONUSERBASE", "./"), ("HOME", ".")):
            with self.subTest(**{name: value}):
                env = self.env(**{name: value})
                p = self.run_there([str(self.launcher), "--version"], env)
                self.assertNothingRan("%s=%r" % (name, value), p)
                self.assertEqual(p.returncode, 0, p.stderr[-400:])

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
        p = self.run_there([sys.executable, "-", "--version", "--json"], stdin=code)   # not `-c`: see the control above
        self.assertEqual(p.returncode, 0, p.stderr[-400:])
        self.assertNothingRan("python3 -m voidloom", p)


class TestTheStartFile(unittest.TestCase):
    def test_the_launcher_starts_a_file_not_dash_c(self):
        text = (ROOT / "voidloom" / "voidloom").read_text(encoding="utf-8")
        execs = [l for l in text.splitlines() if l.lstrip().startswith("exec ")]
        self.assertEqual(execs, ['exec "$PY" "${PKG_DIR}/_start.py" "$@"'])

    def test_the_start_file_imports_only_sys_and_os_before_it_cleans(self):
        tree = ast.parse((ROOT / "voidloom" / "_start.py").read_text(encoding="utf-8"))
        top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        self.assertEqual(sorted(a.name for n in top for a in n.names), ["os", "sys"])
        self.assertFalse([n for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "__future__"])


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

    def test_a_relative_brain_home_is_not_the_project(self):
        """WIZARD_LIBRARY_HOME=sub (or `.`) would load Voidloom's own modules from the project folder."""
        for f in sorted((self.brain / "hooks").glob("*.py")):
            for value in (".", "sub"):
                with self.subTest(hook=f.name, home=value):
                    p = self.run_there([sys.executable, str(f)], self.env(WIZARD_LIBRARY_HOME=value), stdin=self._payload())
                    self.assertNothingRan("%s WIZARD_LIBRARY_HOME=%s" % (f.name, value), p)

    def test_the_command_an_older_receipt_stands_for(self):
        """Uninstall compares it with the entry it finds: without `-E`, in the Windows form too."""
        sys.path.insert(0, str(ROOT / "organs"))
        import voidloom_hooks_status as hs
        for now, then in (("python3 -E /b/hooks/h.py", "python3 /b/hooks/h.py"),
                          ('"C:\\Py\\python.exe" -E "C:\\b\\h.py"', '"C:\\Py\\python.exe" "C:\\b\\h.py"'),
                          ('py -3 -E "C:\\b\\h.py"', 'py -3 "C:\\b\\h.py"')):
            with mock.patch.object(hs, "hook_command", lambda home=None, now=now: now):
                self.assertEqual(hs.v1_hook_command(), then)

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
                     ["capability/detect.py", "--json"],
                     [str(ROOT / "persona/skills/persona-forge/validate_persona.py"), str(self.home / "no-persona")]):
            self.assertTrue((self.brain / argv[0]).is_file(), argv)
            for more in ({}, {"PATH": ":" + self.env()["PATH"]}):
                with self.subTest(argv=argv, env=more):
                    p = self.run_there([sys.executable, str(self.brain / argv[0])] + argv[1:], self.env(**more))
                    self.assertNothingRan("%s %s" % (argv, more), p)

    def test_an_odd_pythonpath_is_a_limit_of_python_itself(self):
        """WHAT STAYS (1.3.4). With an empty or relative part in PYTHONPATH, Python loads `encodings` from the folder to
        start itself, before the first line of ANY program, on every version measured (3.10 to 3.14). No file of
        Voidloom's can act before that, so `python3 <organ>` typed with such a PYTHONPATH is not protected, like a PATH
        that looks in the current folder. Voidloom's own starts never pass one: the launcher cleans it, the hook is laid
        with -E, the installers' programs carry -I, a timer's job gets systemd's environment. This test is the control
        that the limit is real: if a Python stops doing this, it goes red and the limit can be taken off the list."""
        for odd in ({"PYTHONPATH": ":"}, {"PYTHONPATH": "sub:/nonexistent-vl"}):
            with self.subTest(env=odd):
                self.run_there([sys.executable, str(self.brain / "organs" / "whisper_network.py"), "--help"], self.env(**odd))
                got = self.ran()
                if self.marker.exists():
                    self.marker.unlink()
                self.assertIn("module encodings", got, odd)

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

    def test_a_real_install_a_second_run_and_an_uninstall(self):
        """A dry run skips most of install.sh. (Loading the seed pack into an ambient Tier 1 brain is not reached here; the
        census reads that line.)"""
        for name, more in (("plain", {}), ("odd", {"PYTHONPATH": "sub::.", "PATH": ":%s:." % self.env()["PATH"]})):
            home = self.room / ("home-" + name)
            home.mkdir()
            e = self.env(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), CODEX_HOME=str(home / ".codex"),
                         KIMI_CODE_HOME=str(home / ".kimi-code"), CLAUDE_CONFIG_DIR=str(home / ".claude"), **more)
            for what in (["install.sh", "--tier0-only", "--force-cpu"], ["install.sh", "--tier0-only", "--force-cpu"],
                         ["uninstall.sh", "--yes"]):
                with self.subTest(env=name, run=what):
                    p = self.run_there(["/bin/bash", str(ROOT / what[0])] + what[1:], e, timeout=900)
                    self.assertEqual(p.returncode, 0, p.stdout[-600:] + p.stderr[-600:])
                    self.assertNothingRan("%s %s" % (name, what), p)


class TestADatabaseIsDataOnly(_Room):
    def test_the_code_beside_a_named_database_is_not_run(self):
        """`--db <file>` in a folder that also holds `organs/` and `claude_memory.py`."""
        db = self.foreign / "claude_memory.db"
        shutil.copy2(str(self.brain / "claude_memory.db"), str(db))
        self.addCleanup(db.unlink)
        for argv in (["doctor", "--json"], ["status", "--json"], ["recall", "--query", "x", "--json"],
                     ["approvals", "--json"], ["capabilities", "--json"], ["hooks", "--status", "--json"],
                     ["preamble", "--json"]):
            for how in (["--db", str(db)], ["--db", "claude_memory.db"], None):
                with self.subTest(argv=argv, how=how):
                    p = self.run_there([str(self.launcher)] + (how or []) + argv,
                                       self.env(WIZARD_LIBRARY_DB=None if how else str(db)),
                                       folder=self.foreign if how and how[1] == db.name else self.room)
                    self.assertNothingRan("%s %s" % (how, argv), p)

    def test_the_order(self):
        code = ("import sys; sys.path.insert(0, %r); from voidloom import _paths; print(_paths.organ_dir(%r))"
                % (str(self.brain), str(self.foreign / "claude_memory.db")))
        p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=self.env())
        self.assertEqual(p.stdout.strip(), str(self.brain / "organs"), p.stderr[-300:])


class TestAModelNameIsNoFolder(unittest.TestCase):
    """The model libraries take a folder `org/name` in the current folder in place of the model of that name."""

    def setUp(self):
        sys.path.insert(0, str(ROOT / "organs"))
        self.addCleanup(sys.path.remove, str(ROOT / "organs"))
        import own_path
        self.guard = own_path.a_model_name_is_no_folder
        self.addCleanup(os.chdir, os.getcwd())
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="vl-model-name-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        os.chdir(self.dir)

    def test_the_load_does_not_see_the_folder_and_steps_back(self):
        os.makedirs("some-org/some-model")
        self.assertTrue(os.path.isdir("some-org/some-model"))          # the control: here it is a folder
        with self.guard("some-org/some-model"):
            self.assertFalse(os.path.exists("some-org/some-model"))
        self.assertEqual(os.getcwd(), self.dir)
        with self.assertRaises(ValueError):
            with self.guard("some-org/other"):                         # a second repository of the same organisation
                self.assertFalse(os.path.exists("some-org/some-model"))
                raise ValueError
        self.assertEqual(os.getcwd(), self.dir)

    def test_it_does_nothing_when_there_is_nothing(self):
        for names in (("some-org/some-model",), (None, ""), (self.dir,)):
            with self.guard(*names):
                self.assertEqual(os.getcwd(), self.dir)

    def test_every_load_by_name_is_guarded(self):
        """Each call that hands a model name to a model library stands inside the guard."""
        loaders = {"SentenceTransformer", "CrossEncoder", "from_pretrained", "pipeline"}
        found, bare = 0, []
        for f in sorted((ROOT / "organs").glob("*.py")) + sorted((ROOT / "install").glob("*.py")):
            tree = ast.parse(f.read_text(encoding="utf-8"))
            inside = {id(c) for w in ast.walk(tree) if isinstance(w, ast.With)
                      and any("a_model_name_is_no_folder" in ast.unparse(i.context_expr) for i in w.items)
                      for c in ast.walk(w)}
            for c in ast.walk(tree):
                if isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", "")) in loaders:
                    found += 1
                    if id(c) not in inside:
                        bare.append("%s:%s %s" % (f.name, c.lineno, ast.unparse(c)[:80]))
        self.assertGreaterEqual(found, 8)
        self.assertEqual(bare, [])


class TestWhatStartsByItself(unittest.TestCase):
    def test_every_unit_stands_in_the_brain(self):
        """A timer's job stands in the brain's own folder, and its program is named by its full path."""
        units = sorted((ROOT / "cron").glob("*.service"))
        self.assertGreater(len(units), 10)
        for u in units:
            lines = u.read_text(encoding="utf-8").splitlines()
            self.assertIn("WorkingDirectory=%h/.claude/memory", lines, u.name)
            for x in (l for l in lines if l.startswith("Exec")):
                self.assertRegex(x, r"^Exec\w+=-?(/usr/bin/env python3 -u )?%h/|^Exec\w+=-?/", u.name)

    def test_windows_by_reading(self):
        """STATIC: nothing here ran on Windows."""
        cmd = (ROOT / "voidloom" / "voidloom.cmd").read_text(encoding="utf-8")
        ps1 = (ROOT / "install" / "install.ps1").read_text(encoding="utf-8-sig")
        for name, text in (("voidloom.cmd", cmd), ("install.ps1", ps1)):
            code = "\n".join(l for l in text.splitlines() if not re.match(r"\s*(rem|#)", l, re.I))
            self.assertIn('set "NoDefaultCurrentDirectoryInExePath=1"', code, name)
            self.assertNotIn("%PYTHONPATH%", code, name)
            self.assertNotRegex(code, r"(%VL_PY%\"|python|py -3) -m voidloom %\*", name)
            self.assertIn("_start.py", code, name)                       # a file start, never `-c` (1.3.4)
            self.assertNotIn("runpy.run_module", code, name)


#: Starts of Python that look in the current folder first and carry neither `-I` nor the cleaning line, and why that is
#: right. By their exact text: a new one is not covered by a count.
KNOWN_STARTS = {
    ("uninstall.sh", '"$PY" -m voidloom hooks --uninstall'): "stands in the install's own folder, where the package is found",
    ("uninstall.sh", '"$PY" -m voidloom instructions uninstall'): "the same",
    ("install.sh", "${PY_SYS} -m venv '${VENV_DIR}'"): "text: the plan, as a person reads it",
    ("install.sh", "python3 -m venv)"): "text: why a venv could not be built",
    ("install/install.ps1", "$PySys -m voidloom\")"): "text: a command to type in the install's own folder",
}
CLEAN = re.compile(r"sys\.path\[:\] ?= ?\[p for p in sys\.path if p\]")
#: a word that may be an interpreter: anything with a variable or a `$( )` in it, or a name that ends in python or py
WORD = r"""(?<![^\s;|&(\x01])(?:"[^"\s]*\$[^"\n]*?"|[^\s"'()|;&]*\$\{?[\w@*:!\[\]-]+\}?[^\s"'()|;&]*|"?\$\([^()\n]*\)"?|(?:[^\s"'()|;&=]*/)?(?:python|pypy|py)[\d.]*(?:\.exe)?"?)"""
#: that word, options, then a program given as `-c`, `-m` or `-` ...
GIVEN = re.compile(WORD + r"""(?P<o>(?:[ \t\x01]+-(?:[XW][ \t\x01]+[^\s\x01]+|[A-Za-z0-9]+))*?)[ \t\x01]+(?P<k>-[A-Za-z]*[cm]|-)(?=[ \t\n"'$)|;&<]|$)(?! \d)""")
#: ... or nothing but options, with the program on standard input: a here-document, a file, a pipe
ON_STDIN = re.compile(r"""(?:^|[;&|({!]|\b(?:then|do|else|if|exec)[ \t])[ \t]*(?:[A-Za-z_]\w*=\S*[ \t]+)*""" + WORD
                      + r"""(?P<o>(?:[ \t\x01]+-(?:[XW][ \t\x01]+[^\s\x01]+|[A-Za-z0-9]+))*)[ \t\x01]*(?:<<?-?(?![<(&]|/\w+>)|(?<=\w")[ \t]*$)""", re.M)


def _open_starts(text: str):
    """(how many starts of Python `text` holds, [(line, text)] of those that look in the current folder first).

    Nothing is skipped but comments. The first census knew interpreters by name (`python`, `PY...`) and skipped the lines
    that begin with `say`: so it passed over `"$1" - "$2" <<EOF`, and over a start inside `say "$( ... )"`."""
    # a comment becomes blanks, a continued line one line; both keep their length, so the line numbers hold
    text = re.sub(r"(?m)^[ \t]*(?:#|rem\b).*$", lambda m: " " * len(m.group(0)), text)
    flat = text.replace("\\\n", "\x01 ")
    seen, bad = 0, []
    for m in sorted(list(GIVEN.finditer(flat)) + list(ON_STDIN.finditer(flat)), key=lambda m: m.start()):
        seen += 1
        kind = m.groupdict().get("k") or "-"
        opts = m.group("o") + (kind if kind != "-" else "")
        if re.search(r"-[A-Za-z]*[IP]", opts):
            continue
        # A program on standard input may clean its own first line. A `-c` program may NOT (1.3.4): from Python 3.13 on
        # the start loads `linecache` from the current folder before that line runs. A `-m` start looks there first too.
        if kind == "-" and _cleans_first(flat[m.end():m.end() + 700]):
            continue
        end = flat.find("\n", m.end())
        bad.append((flat.count("\n", 0, m.start()) + flat.count("\x01", 0, m.start()) + 1,
                    flat[m.start():end if end > 0 else None].strip()))
    return seen, bad


def _cleans_first(program: str) -> bool:
    """The cleaning line stands before the first import of anything but sys."""
    c = CLEAN.search(program)
    return bool(c) and not re.search(r"\bimport\b(?! sys\b(?! *,))|\bfrom \w", program[:c.start()])


class TestTheCensus(unittest.TestCase):
    CLEAN = "sys.path[:] = [p for p in sys.path if p]"

    def _unknown(self, rel, bad):
        return ["%s:%d: %s" % (rel, n, line[:100]) for n, line in bad
                if not any(f == rel and known in line for f, known in KNOWN_STARTS)]

    def test_control_a_new_start_goes_red_however_it_is_spelled(self):
        for line in ('"$1" - "$2" <<\'EOF\'\nimport ast', 'say "x $(printf a | "${PY_SYS}" -B -c \'import json,sys\')"',
                     'python3 -c "import json"', '"$VENV_PY" -Bc "import json"', "/usr/bin/python3.12 -m venv x",
                     '"$PY" <<EOF\nimport json', '"$PY" -B < prog.py', 'cat prog | "$PY"', 'X=1 "$PY" -u <<EOF',
                     '"${SIDECAR_PY:-$PY_SYS}" - a', '"${CMD[@]}" -c "import json"', '"$PY" \\\n   -B \\\n   -m pip list',
                     'echo "$("$PY" - </dev/null)"', '$PYBIN -m pip', 'if "$p" -c "import json"; then',
                     '"$PY" -c "import json, sys; sys.path[:] = [p for p in sys.path if p]"', "py -3 -c 'import json'",
                     '"$PY" -c "import sys; sys.path[:] = [p for p in sys.path if p]; import json"',
                     '"$PY" -B -c \'import sys\nsys.path[:] = [p for p in sys.path if p]\nimport json\'',
                     '"$PY" -X utf8 -c "import json"', '"$PY" -W ignore -c "import json"', '"$PY" -X utf8 - <<EOF\nimport json',
                     '"$(command -v python3)" -c "import json"', "env python3 - <<X"):
            with self.subTest(line=line):
                self.assertTrue(_open_starts(line + "\n")[1], line)
        for line in ('"$1" -I - "$2" <<EOF', '"$PY" -IB -c "import json"', '"$PY" -B -I -m pip', '# python3 -c "import json"',
                     '"$PY" -P -c "import json"', '"$PY" -X utf8 -I -c "import json"', '"$PY" - <<EOF\nimport sys; sys.path[:] = [p for p in sys.path if p]\nimport json',
                     '"$PY" "$script" --check',
                     '"$PY" -B "$script" <<EOF', 'cat <<EOF', 'grep -c x "$f"'):
            with self.subTest(line=line):
                self.assertEqual(_open_starts(line + "\n")[1], [], line)

    def test_shell(self):
        files = [f for f in ROOT.rglob("*.sh") if not {".git", "node_modules", ".pytest_boxes"} & set(f.relative_to(ROOT).parts)]
        unknown, seen = [], 0
        for f in sorted(files) + [ROOT / "voidloom" / "voidloom"]:
            n, bad = _open_starts(f.read_text(encoding="utf-8"))
            seen += n
            unknown += self._unknown(f.relative_to(ROOT).as_posix(), bad)
        self.assertGreater(seen, 70)
        self.assertEqual(unknown, [])

    def test_python_started_by_a_program_inside_a_shell_script(self):
        seen = 0
        for f in (ROOT / "install.sh", ROOT / "uninstall.sh", ROOT / "install" / "install_crons.sh"):
            for m in re.finditer(r"sys\.executable,([^\]]*?)\"-[cm]\",", f.read_text(encoding="utf-8")):
                seen += 1
                self.assertTrue('"-I"' in m.group(1) or re.search(r"\bcwd=(?!None\b)(?!os\.getcwd)", m.string[m.end():m.end() + 600]),
                                m.string[m.start():m.end() + 80])     # cleaning the first line is too late for `-c` (1.3.4)
        self.assertGreater(seen, 0)

    def test_windows(self):
        """By reading. PowerShell hands the program over as a list (`@("-c", ...)`), or writes it out as the shell does."""
        unknown, seen = [], 0
        for rel in ("install/install.ps1", "install/wire_persona.ps1", "voidloom/voidloom.cmd"):
            text = (ROOT / rel).read_text(encoding="utf-8-sig")
            n, bad = _open_starts(text)
            seen += n
            unknown += self._unknown(rel, bad)
            for m in re.finditer(r"""@\(((?:"-\w+", *)*)"-[cm]?", *(\$(\w+))?""", text):
                seen += 1
                program = text[m.end():m.end() + 300]
                if m.group(3):
                    program = re.search(r"\$%s = \"(.*)" % m.group(3), text).group(1)
                if '"-I"' not in m.group(1):          # a `-c` program cannot clean first (1.3.4)
                    unknown.append("%s:%d: %s" % (rel, text.count("\n", 0, m.start()) + 1, text[m.start():m.end() + 60]))
        self.assertGreater(seen, 12)
        self.assertEqual(unknown, [])

    def test_python(self):
        """A `-c` or `-m` start needs `-I`, or runs from a folder of its own (`cwd=`): from Python 3.13 on a `-c` start
        loads `linecache` from the current folder before its first line, so cleaning there is too late (1.3.4)."""
        open_, seen = [], 0
        for top in ("organs", "install", "capability", "hooks", "voidloom", "tools", "persona"):
            for f in sorted((ROOT / top).rglob("*.py")):
                if "tests" in f.relative_to(ROOT).parts:
                    continue
                text = f.read_text(encoding="utf-8")
                tree = ast.parse(text)
                calls = {id(a): c for c in ast.walk(tree) if isinstance(c, ast.Call) for a in c.args}
                for node in ast.walk(tree):
                    if not isinstance(node, (ast.List, ast.Tuple)) or len(node.elts) < 2:
                        continue
                    words = [e.value if isinstance(e, ast.Constant) and isinstance(e.value, str) else "" for e in node.elts]
                    first = ast.unparse(node.elts[0])
                    given = [i for i, w in enumerate(words) if re.fullmatch(r"-[A-Za-z]*[cm]", w)]   # -c, -m, -Bc, -Im ...
                    if not re.search(r"executable|\bpy\b|vpy|interp|python", first) or not given:
                        continue
                    seen += 1
                    k = given[0]
                    if any(re.fullmatch(r"-[A-Za-z]*[IP][A-Za-z]*", w) for w in words[:k + 1]):
                        continue
                    call = calls.get(id(node))
                    if call is not None and any(kw.arg == "cwd" and not (isinstance(kw.value, ast.Constant) and kw.value.value is None)
                                                and "getcwd" not in ast.unparse(kw.value) for kw in call.keywords):
                        continue
                    open_.append("%s:%d %s" % (f.name, node.lineno, ast.unparse(node)[:90]))
        self.assertGreater(seen, 8)
        self.assertEqual(open_, [])

    def test_no_empty_part_is_put_on_pythonpath(self):
        """`X + ":" + os.environ.get("PYTHONPATH", "")` leaves an empty part when nothing was inherited."""
        bad = []
        for top in ("organs", "install", "capability", "hooks", "voidloom", "tools"):
            for f in sorted((ROOT / top).glob("*.py")):
                for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    if re.search(r"(pathsep|[\"']:[\"']) *\+ *(os\.)?env\w*\.get\([\"']PYTHONPATH[\"'], *[\"']{2}\)", line):
                        bad.append("%s:%d" % (f.name, n))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
