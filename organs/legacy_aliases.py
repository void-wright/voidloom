# -*- coding: utf-8 -*-
"""Slugs one brain stored before the product's names were generic, read from THAT brain's folder.

Before 2026-10-15 the first installation stored its own persona and owner names as council speaker slugs and persona-
lens slugs. Every public install has been generic from the start, so the product never needs those words; only the
brain that stored them does. Such a brain keeps them in an optional file beside its database:

    <brain folder>/legacy_aliases.json
    {"speakers": {"<old slug>": "synthesizer" | "owner"}, "lenses": {"<old slug>": "<generic lens slug>"}}

Absent (every fresh install), unreadable or malformed: no aliases, and every slug is read as it is. Never written by
the engine; the owner's own landing step writes it. Values are checked against the generic slugs the caller allows.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Dict, Iterable, Optional

FILE_NAME = "legacy_aliases.json"
_SLUG = re.compile(r"[a-z0-9_-]{1,64}")
_cache: Dict[str, Dict[str, Dict[str, str]]] = {}


def brain_folder() -> Path:
    """The folder of the brain this process serves: WIZARD_LIBRARY_DB's folder, else the engine's own root (an install
    lays the engine beside its database)."""
    db = (os.environ.get("WIZARD_LIBRARY_DB") or "").strip()
    return Path(db).expanduser().resolve().parent if db else Path(__file__).resolve().parent.parent


def load(kind: str, allowed: Optional[Iterable[str]] = None, folder: Optional[Path] = None) -> Dict[str, str]:
    """{old slug: generic slug} of `kind` ('speakers' or 'lenses') for this brain; {} when there is none. `allowed`
    restricts the targets (a mapping to anything else is dropped)."""
    f = (folder or brain_folder()) / FILE_NAME
    key = str(f)
    if key not in _cache:
        data: Dict[str, Dict[str, str]] = {}
        try:
            raw = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
            if isinstance(raw, dict):
                for k, v in raw.items():
                    if isinstance(v, dict):
                        data[k] = {a: b for a, b in v.items()
                                   if isinstance(a, str) and isinstance(b, str) and _SLUG.fullmatch(a) and _SLUG.fullmatch(b)}
        except (OSError, ValueError):
            data = {}
        _cache[key] = data
    out = dict(_cache[key].get(kind, {}))
    if allowed is not None:
        ok = set(allowed)
        out = {a: b for a, b in out.items() if b in ok}
    return out


def clear_cache() -> None:
    """Forget what was read (tests, or a long-lived process after the file changed)."""
    _cache.clear()
