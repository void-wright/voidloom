# -*- coding: utf-8 -*-
"""The launcher's first Python. It is started as a FILE (`python3 <brain>/voidloom/_start.py`), never with `-c`.

WHY A FILE (1.3.4). Up to 1.3.3 the launchers started Python with `-c '<program>'` and let the program's first line take
the current folder off `sys.path`. From Python 3.13 on, a `-c` start loads `linecache` (and with it `collections`, and on
3.14 `re`) to remember the program's text, BEFORE that first line runs and while the current folder is still the first
place Python looks. A file of that name in the folder was run as the person. Measured with every start-up module planted
in a folder: 3.13.7 and 3.14.4 ran them, 3.12.11 and 3.10.9 did not, and a start as a file ran none on any of them.

A file start puts this file's own folder first on `sys.path`, not the current one. That folder is the package itself, so
it is taken off too: the package is found through its parent, which the launcher put on PYTHONPATH.

Only `sys` and `os` are used before `runpy`: both are loaded by Python's start-up of every program, so neither is looked
for on the path. Nothing from `__future__`: that import is a real import, and it would come before this cleaning.
"""
import os
import sys


def _clean():
    """`sys.path` without this file's folder and without an empty or relative part (both mean "here")."""
    here = os.path.normcase(os.path.realpath(os.path.dirname(os.path.abspath(__file__))))
    sys.path[:] = [p for p in sys.path
                   if p and os.path.isabs(p) and os.path.normcase(os.path.realpath(p)) != here]


if __name__ == "__main__":
    _clean()
    import runpy
    runpy.run_module("voidloom", run_name="__main__", alter_sys=True)
