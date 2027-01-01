"""own_path.py -- nothing that lies in the current folder may stand in for a module or a program.

WHY. Python and the shell both look in the current folder when they are told to, and both can be told to by accident:
an empty or a relative part of PYTHONPATH (`export PYTHONPATH=$PYTHONPATH:/x` with nothing set before it) and of PATH
mean "here". Voidloom is called from folders it knows nothing about -- an assistant starts the session hook in the
project it was opened in -- so a file there named like a module, or like a program, was run as the person (1.3.3).

WHAT. Importing this module cleans the process once, at once:
  * sys.path loses the current folder and every folder a relative PYTHONPATH part named;
  * PYTHONPATH and PATH in os.environ lose their empty and relative parts, so nothing started from here inherits them.
Kept: this script's own folder, the standard library, and every folder PYTHONPATH names IN FULL (the person's choice).

HOW IT IS USED. The first ordinary import of every file that can be run as a program, and only then:

    if __name__ == "__main__":  # a program: nothing in the current folder may stand in for a module (own_path.py)
        import os, sys; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
        if os.path.isfile(os.path.join(sys.path[0], "own_path.py")): import own_path

`os` and `sys` are loaded before the first line of any program; this module imports nothing else. Imported as a
module, those files change nothing: the program that imports them has done this already.

WHAT IT CANNOT DO. It runs inside Python, so it comes after what Python loads to start itself. The launcher cleans
the environment before Python starts, and the session hook's entry is laid with `-E` (ignore the PYTHON* variables).
`-E` does not cover PYTHONUSERBASE or HOME, which Python's start-up reads to find the per-user package folder and run
its .pth files: with a relative one, that folder is in the current one. The launcher drops such values (1.3.4); for the
hook nothing runs early enough, and it is listed under What stays.
"""
import os
import sys

__all__ = ["clean", "clean_list", "a_model_name_is_no_folder"]


def clean_list(value, sep=os.pathsep):
    """A PATH-like value without its empty and relative parts."""
    return sep.join(p for p in (value or "").split(sep) if p and os.path.isabs(p))


def _here():
    try:
        return os.getcwd()
    except OSError:            # the folder was deleted under us: then nothing in it can be imported either
        return ""


def clean(own_dir=None):
    """Clean sys.path and the two variables. Idempotent. `own_dir`: a folder that stays whatever it is."""
    inherited = os.environ.get("PYTHONPATH") or ""
    raw = inherited.split(os.pathsep) if inherited else []
    odd = {os.path.realpath(p or ".") for p in raw if not (p and os.path.isabs(p))} if _here() else set()
    keep = {os.path.realpath(p) for p in raw if p and os.path.isabs(p)}
    keep.add(os.path.realpath(os.path.dirname(os.__file__)))                  # the standard library
    keep.add(os.path.dirname(os.path.realpath(__file__)))                     # the organs
    if own_dir:
        keep.add(os.path.realpath(own_dir))
    main = getattr(sys.modules.get("__main__"), "__file__", None)
    if main:
        keep.add(os.path.dirname(os.path.realpath(main)))                     # the program's own folder
    sys.path[:] = [p for p in sys.path
                   if p and os.path.isabs(p) and (os.path.realpath(p) in keep or os.path.realpath(p) not in odd)]
    if raw:
        good = clean_list(inherited)
        if good:
            os.environ["PYTHONPATH"] = good
        else:
            del os.environ["PYTHONPATH"]
    if "PATH" in os.environ:
        os.environ["PATH"] = clean_list(os.environ["PATH"]) or os.defpath.lstrip(":")


class a_model_name_is_no_folder(object):
    """`with a_model_name_is_no_folder("org/name"):` around every model that is loaded BY NAME.

    The model libraries try a name as a path first: a folder `org/name` in the current folder is loaded in place of the
    downloaded model, and where the package allows a model to bring its own code, that folder's code runs. A model may
    also name a second repository of the same organisation, so the FIRST part of each name is what is looked for. Only
    when something of that name lies here does the load stand in the organs folder instead, and step back after."""

    def __init__(self, *names):
        self.names, self.back = [n for n in names if n], None

    def __enter__(self):
        if any(os.path.lexists(n.split("/")[0]) for n in self.names if not os.path.isabs(n)):
            self.back = _here() or None
            os.chdir(os.path.dirname(os.path.realpath(__file__)))
        return self

    def __exit__(self, *exc):
        if self.back:
            os.chdir(self.back)
        return False


clean()
