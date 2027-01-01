#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""voidloom_signoff.py — Stop / SubagentStop hook.

A quiet sign-off when the agent finishes responding: the sigil + Voidloom with
one fading star. The calm full-stop of the void.

Registered on BOTH Stop and SubagentStop. CHEAP only (no DB read, no model).
FAIL-GRACEFUL: prints nothing on any error, exits 0 so a turn never breaks.

NOTE on restraint: this is a single short line. The brand voice is "one arcane
touch, calm." A sign-off must not become a wall of output on every turn end.
"""
import os
import sys

# The assistant starts this file IN the project folder it was opened in. Before any other import: nothing lying there
# may stand in for a module or a program (organs/own_path.py; `os` and `sys` are loaded before line one).
_own = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "organs")
if os.path.isfile(os.path.join(_own, "own_path.py")):
    sys.path.insert(0, _own)
    import own_path  # noqa: E402,F401
    sys.path.remove(_own)

from pathlib import Path

HOME = os.environ.get("WIZARD_LIBRARY_HOME") or ""
if not os.path.isabs(HOME):          # a relative value would mean a folder of the project this hook was started in
    HOME = str(Path(__file__).resolve().parent.parent)
# The engine + organ modules moved into organs/ on 2026-09-07. HOME stays the
# tree root (the DB, the manifest, the CLI shim all live there); ORGANS is the
# import path. Probed, so a flat legacy tree still resolves.
ORGANS = HOME if not os.path.isdir(os.path.join(HOME, "organs")) else os.path.join(HOME, "organs")


def main() -> int:
    # Drain stdin so the hook reads cleanly regardless of what Claude Code sends.
    try:
        sys.stdin.read()
    except Exception:
        pass
    try:
        sys.path.insert(0, ORGANS)
        import voidloom_banner
        line = voidloom_banner.build_signoff_line()
        if line:
            sys.stdout.write(line + "\n")
    except Exception:
        pass  # never break a turn
    return 0


if __name__ == "__main__":
    sys.exit(main())
