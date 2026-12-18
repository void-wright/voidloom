# -*- coding: utf-8 -*-
"""Paths a run record keeps, written without the machine's own folders.

A brain is the owner's to copy, back up or hand to another machine, and a run record (a sleep-loop run's config, a
dream batch's config, the cognitive map's output file) has no use for where the owner's home folder happens to be. So
before such a value is stored, the brain's folder is written `<brain>` and the home folder `~`. Nothing reads these
values back as paths; they are a record of what ran.
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, List, Optional, Tuple

BRAIN_TOKEN = "<brain>"
HOME_TOKEN = "~"


def _roots(brain_folder: Optional[str] = None) -> List[Tuple[str, str]]:
    """(folder, token), longest first, so the brain's folder inside the home folder reads <brain>, not ~/..."""
    out: List[Tuple[str, str]] = []
    db = (os.environ.get("WIZARD_LIBRARY_DB") or "").strip()
    brain = brain_folder or (str(Path(db).expanduser().resolve().parent) if db else None)
    if brain:
        out.append((brain.rstrip("/\\"), BRAIN_TOKEN))
    for home in {os.path.expanduser("~"), os.environ.get("HOME") or ""}:
        if home and home not in ("/", ""):
            out.append((home.rstrip("/\\"), HOME_TOKEN))
            try:
                real = str(Path(home).resolve())
                if real != home:
                    out.append((real.rstrip("/\\"), HOME_TOKEN))
            except OSError:
                pass
    return sorted({r for r in out if len(r[0]) > 1}, key=lambda r: (-len(r[0]), r[1] != BRAIN_TOKEN))   # brain wins a tie


def portable(value: Any, brain_folder: Optional[str] = None) -> Any:
    """`value` (a string, or lists, tuples and dicts of them, nested) with every occurrence of the brain's folder and
    the home folder written as `<brain>` and `~`. Other values are returned as they are."""
    roots = _roots(brain_folder)

    def one(v: Any) -> Any:
        if isinstance(v, str):
            for folder, token in roots:
                if folder in v:     # a whole folder only: a folder never rewrites a longer sibling's name
                    v = re.sub(re.escape(folder) + r"(?=[/\\\"']|$)", lambda _m, t=token: t, v)
            return v
        if isinstance(v, dict):
            return {k: one(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)):
            return type(v)(one(x) for x in v)
        return v
    return one(value)


def brain_folder_of(db_path: Any) -> Optional[str]:
    """The folder holding `db_path`, resolved, or None."""
    try:
        return str(Path(str(db_path)).expanduser().resolve().parent) if db_path else None
    except (OSError, ValueError):
        return None


def brain_folder_of_conn(conn: Any) -> Optional[str]:
    """The folder of the main database a sqlite3 connection has open, or None."""
    try:
        for _seq, name, path in conn.execute("PRAGMA database_list").fetchall():
            if name == "main" and path:
                return brain_folder_of(path)
    except Exception:
        pass
    return None


def portable_for(conn: Any, value: Any) -> Any:
    """portable(value) with the brain folder taken from the connection's own database."""
    return portable(value, brain_folder_of_conn(conn))
