"""Enable ``python3 -m voidloom <verb> ...``."""
import os
import sys

# Python puts the folder `-m` was typed in first on its path. This package is found already; what lies in that folder may
# not stand in for the modules it imports next (`os` and `sys` are loaded before line one). From 3.11 on the start of
# `-m` itself is part of Python; before, Python looks for a module or two there first, so `voidloom` is the command to type.
_own = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
if sys.path and os.path.realpath(sys.path[0] or ".") not in (_own, os.path.dirname(os.path.realpath(os.__file__))):
    if os.path.realpath(sys.path[0] or ".") == os.path.realpath("."):
        del sys.path[0]
_organs = os.path.join(_own, "organs")
if os.path.isfile(os.path.join(_organs, "own_path.py")):     # and no empty or relative part of PYTHONPATH or PATH
    sys.path.insert(0, _organs)
    import own_path  # noqa: E402,F401
    sys.path.remove(_organs)

from .cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
