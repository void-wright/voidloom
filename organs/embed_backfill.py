#!/usr/bin/env python3
"""embed_backfill — give every live memory a vector in THIS brain's active tier.

WHY IT EXISTS. A fresh install loaded 66 seed memories and held **0 vectors**:
100% of a new brain's content was keyword-only, and no shipped verb could fix it.
`voidloom/cli.py:380-383` had already named the cause -- the one existing backfill,
`embedding_upgrade.cmd_re_embed`, was hardcoded to one tier and one table
and was not generic, so it was wrong for a nomic brain and wrong for a qwen brain,
which between them are every brain the installer builds.

WHEN IT RUNS, and this is the owner's ruling (2026-09-17): **at install time.** The
three candidates were install / first recall / an explicit verb. Lazy embedding
does not save the work, it MOVES it -- into the user's first moment of need, which
is the worst possible moment, because they asked for recall precisely *because*
they are mid-task. Install is already a go-and-make-tea operation with a progress
narration; the cost is invisible there and intolerable at recall. His words:
*"That way it's already pre-primed and ready to go … I would classify the embedding
as installation."*

The corollary binds this module: when embedding CANNOT happen -- Tier 0, no torch,
no model, offline -- it must SAY the brain is keyword-only, loudly and at install,
rather than leaving the user to discover it at their first recall.

WHAT IT DOES NOT DO. It does not choose a tier, encode, or write a vector: it
enumerates and it calls. `memory_write.attach_embedding` already resolves the tier
from the CONNECTION, asserts the vector's width against that tier, writes it, and
tags a failure `embedding-missing` so it is findable by SQL. Re-implementing any
of that here would be a second answer to a question that already has one.

CONTRACT
  * IDEMPOTENT, BY THE STAMP. On a brain with an install lock the unit of work is
    memory_write's one predicate, the same one `re-embed` reads: an active memory with
    no stamp under the lock's checksum at its width for the text it holds NOW, with its
    vector present. A row in the table is not "done": an unstamped vector, a legacy
    'unresolved' stamp and an edited memory are all work, and their vectors are replaced
    in place. On a brain with no lock there is no checksum to hold a row to, so the work
    is what it always was: live memories with no row in the active table.
    Running it twice embeds nothing the second time.
  * DERIVED, NEVER TYPED: every number reported is counted at the moment of
    asking, including the denominator.
  * NEVER RAISES on a missing stack. A host with no torch gets
    `status: "refused"`, `code: "encoder_unavailable"`, and a sentence saying the
    brain is keyword-only -- which is a true statement about a working brain, not
    an error. Exit 3, so an installer can tell it apart from a failure (1).
  * UNKNOWN IS NOT ZERO: if the tier cannot be resolved, it refuses. It does not
    embed into the dormant table, which is what "defaulting" would mean here.

    python3 organs/embed_backfill.py <db> [--limit N] [--dry-run] [--json]
"""
from __future__ import annotations

if __name__ == "__main__":  # a program: nothing in the current folder may stand in for a module (own_path.py)
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # noqa: E401,E702
    if os.path.isfile(os.path.join(sys.path[0], "own_path.py")): import own_path  # noqa: E701

import json
import os
import sqlite3
import sys
from typing import Any, Dict, List, Optional


COMMIT_EVERY = 64


def _organs_on_path() -> None:
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)


def _connect(db_path: str) -> sqlite3.Connection:
    """A connection that can SEE the tier tables.

    The tier tables are `vec0` VIRTUAL tables, so a bare ``sqlite3.connect``
    cannot query them: it raises ``no such module: vec0``, which reads exactly
    like "the semantic tier is absent" and is not. This module's own first run
    made that mistake and reported a 17,151-memory brain as keyword-only.
    (The same confusion cost a Tier-1 install gate earlier in this cycle, which
    is why the engine loads the extension in its own ``_get_conn`` the same way.)

    Loading the extension is BEST-EFFORT: a host with no ``sqlite_vec`` genuinely
    has no semantic tier, and the caller's own refusal path says so honestly.
    """
    conn = sqlite3.connect(db_path, timeout=60.0)
    conn.text_factory = lambda b: b.decode("utf-8", "replace")      # one damaged row cannot stop the batch
    conn.execute("PRAGMA busy_timeout=60000")
    try:
        conn.execute("SELECT vec_version()")
    except sqlite3.OperationalError:
        try:
            import sqlite_vec
            conn.enable_load_extension(True)
            sqlite_vec.load(conn)
            conn.enable_load_extension(False)
        except Exception:
            pass          # no extension on this host; the refusal path is correct
    return conn


def _sidecar_ready(conn: sqlite3.Connection) -> bool:
    return "weights_hash" in {r[1] for r in conn.execute("PRAGMA table_info(embedding_provenance)")}


def _locked_filter(conn: sqlite3.Connection):
    """The reader's filter on a brain with an install lock, else None."""
    import memory_write
    flt = memory_write.provenance_filter(conn)
    return flt if flt.locked else None


def count_unembedded(conn: sqlite3.Connection, table: str, only_missing: bool = False) -> int:
    """The work left, counted now. On a locked brain, memory_write's predicate, so this
    and `re-embed` give one answer about one brain; a sidecar too old to name a checksum
    leaves every live memory as work. With no lock, or with `only_missing`: live memories with no
    vector in `table`, so a legacy vector that is searched today is not called work."""
    import memory_write
    flt = _locked_filter(conn)
    if flt is not None and not only_missing:
        if not _sidecar_ready(conn):
            return conn.execute("SELECT COUNT(*) FROM memories WHERE COALESCE(is_archived, 0) = 0").fetchone()[0]
        return len(_pending_rows(conn, table, None))
    # One uncorrelated `IN (SELECT memory_id FROM <vec table>)`, never a per-row EXISTS: a correlated look-up does
    # one vec0 point read per memory (~0.4 ms each; measured 10.76 s on a 31,904-memory brain, 0.016 s this way). The
    # vec0 `memory_id` is its INTEGER PRIMARY KEY, so it is never NULL and NOT IN cannot go empty on a NULL.
    return conn.execute(
        f"SELECT COUNT(*) FROM memories m "
        f"WHERE COALESCE(m.is_archived, 0) = 0 "
        f"  AND m.id NOT IN (SELECT memory_id FROM {table})"
    ).fetchone()[0]


def _pending_rows(conn: sqlite3.Connection, table: str, limit: Optional[int],
                  only_missing: bool = False) -> List[Dict[str, Any]]:
    """[{id, content}] for the work count_unembedded counts, in id order."""
    import memory_write
    flt = _locked_filter(conn)
    cap = f" LIMIT {int(limit)}" if limit else ""
    if flt is not None and _sidecar_ready(conn) and not only_missing:
        # A consolidated memory stamped as a centroid under the lock is done: its vector is the
        # average of its members, on purpose, and a text vector would bury it.
        done = {r[0] for r in conn.execute(
            f"SELECT memory_id FROM embedding_provenance WHERE input_kind = 'centroid' AND vec_table = ? "
            f"AND weights_hash = ? AND dim = ? AND memory_id IN (SELECT memory_id FROM {flt.vec_table})",
            flt.search_set_params).fetchall()}
        rows = [{"id": mid, "content": content}
                for mid, content in memory_write.pending_embeddings(conn, flt=flt) if mid not in done]
        return rows[:limit] if limit else rows
    where = "" if flt is not None and not only_missing else f"  AND m.id NOT IN (SELECT memory_id FROM {table}) "
    return [dict(r) for r in conn.execute(
        f"SELECT m.id, m.content FROM memories m WHERE COALESCE(m.is_archived, 0) = 0 {where}"
        f"ORDER BY m.id{cap}").fetchall()]


def _replace_under_lock(conn: sqlite3.Connection, memory_id: int, text: str,
                        lock: Dict[str, Any]) -> Dict[str, Any]:
    """Encode and write one row of a locked brain, replacing any vector it holds. attach_embedding's
    answer shape; a failure tags the row exactly as attach_embedding does and leaves its vector alone."""
    import memory_write
    try:
        vec = memory_write.default_encoder(text, conn)
        memory_write.attach_under_lock(conn, memory_id, memory_write.stamp_source(conn, memory_id, text), vec,
                                       lock=lock, organ="embed_backfill")
        conn.execute("DELETE FROM memory_tags WHERE memory_id = ? AND tag = ?",
                     (memory_id, memory_write.MISSING_TAG))
        return {"embedded": True, "error": None}
    except Exception as e:
        if conn.execute(f"SELECT 1 FROM {lock['vec_table']}_rowids WHERE rowid = ?", (memory_id,)).fetchone() is None:
            conn.execute("INSERT OR IGNORE INTO memory_tags (memory_id, tag) VALUES (?, ?)",
                         (memory_id, memory_write.MISSING_TAG))
        return {"embedded": False, "error": f"{type(e).__name__}: {e}"}


def outstanding(db_path: str) -> Dict[str, Any]:
    """What an existing brain still owes, read only: live memories with no vector, and on a locked brain the legacy ones
    (searched, not yet checked against the lock), with the command for each. An upgrade prints this and embeds nothing."""
    _organs_on_path()
    import embed_resolver
    import memory_write
    import embedder_lock
    conn = _connect(db_path)
    try:
        table, dim = embed_resolver.resolve(conn)
        live = conn.execute("SELECT COUNT(*) FROM memories WHERE COALESCE(is_archived, 0) = 0").fetchone()[0]
        missing = count_unembedded(conn, table, only_missing=True)
        cov = memory_write.coverage_envelope(conn, detail=False)
    finally:
        conn.close()
    legacy = cov.get("legacy_unverified") if isinstance(cov.get("legacy_unverified"), dict) else {}
    return {"status": "ok", "table": table, "dim": dim, "live_memories": live, "without_a_vector": missing,
            "legacy_unverified": legacy.get("legacy", 0), "legacy_of": legacy.get("of", 0),
            "embed_command": embedder_lock.organ_command("embed_backfill.py", db_path, "--only-missing"),
            "verify_command": embedder_lock.organ_command("embedding_upgrade.py", "--db-path", db_path, "re-embed")}


def backfill(db_path: str, limit: Optional[int] = None,
             dry_run: bool = False, only_missing: bool = False) -> Dict[str, Any]:
    """Embed every live memory that is work (see CONTRACT) in the active tier; with `only_missing`, only those with no
    vector at all.

    Returns an envelope. Never raises for an absent encoder or an unresolved
    tier -- both are REFUSALS with a named code, because both describe a brain
    that works and is keyword-only, not a brain that is broken.
    """
    _organs_on_path()
    out: Dict[str, Any] = {"status": "ok", "code": "backfill_ok", "db": db_path,
                           "table": None, "dim": None,
                           "live_memories": None, "unembedded_before": None,
                           "embedded": 0, "failed": 0, "unembedded_after": None,
                           "dry_run": bool(dry_run), "errors": []}
    try:
        import embed_resolver
        import embedder_lock
        import memory_write
    except Exception as e:
        out.update({"status": "refused", "code": "organs_unavailable",
                    "message": f"cannot import the embedding organs: "
                               f"{type(e).__name__}: {e}"})
        return out

    conn = _connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        try:
            embedder_lock.refuse_lost_lock(conn)
        except embedder_lock.EmbedderLockError as e:
            # a brain that HAD a lock and lost it is broken, not keyword-only: never the declared-success 3
            out.update({"status": "error", "code": e.code, "message": str(e)})
            return out
        try:
            table, dim = embed_resolver.resolve(conn)
        except Exception as e:
            # UNKNOWN, NOT ZERO. Defaulting here means writing into whichever
            # table happens to exist, which is how a brain ends up with vectors
            # in a space nothing reads.
            out.update({"status": "refused", "code": "tier_unresolved",
                        "message": (f"this brain does not declare an embedding tier "
                                    f"({type(e).__name__}: {e}). Refusing to guess a "
                                    "table: same dimension is not the same space.")})
            return out
        out["table"], out["dim"] = table, dim
        out["live_memories"] = conn.execute(
            "SELECT COUNT(*) FROM memories WHERE COALESCE(is_archived, 0) = 0"
        ).fetchone()[0]

        try:
            missing = count_unembedded(conn, table, only_missing)
        except sqlite3.Error as e:
            out.update({"status": "refused", "code": "tier_table_absent",
                        "message": (f"the active tier's table {table!r} is not "
                                    f"queryable ({e}). The semantic tier is not "
                                    "installed; this brain is keyword-only.")})
            return out
        out["unembedded_before"] = missing

        if missing == 0:
            out["code"] = "backfill_nothing_to_do"
            out["unembedded_after"] = 0
            out["message"] = (f"every live memory already has a vector in {table}"
                              + (" stamped under the lock for its current text" if _locked_filter(conn) else "")
                              + ". Nothing to do, and that is a measurement, not a default.")
            return out

        rows = _pending_rows(conn, table, limit, only_missing)

        if dry_run:
            out["code"] = "backfill_plan"
            out["would_embed"] = len(rows)
            out["unembedded_after"] = missing
            out["message"] = (f"would embed {len(rows)} of {missing} unembedded live "
                              f"memories into {table} ({dim}-wide). Nothing written.")
            return out

        # ONE probe before the loop: an absent encoder is a property of the HOST,
        # not of the first memory, and discovering it 66 times in a row would bury the
        # one sentence the operator needs under 66 identical tracebacks.
        try:
            probe = memory_write.default_encoder("probe", conn)
            memory_write.assert_width(bytes(probe), dim)
        except Exception as e:
            out.update({"status": "refused", "code": "encoder_unavailable",
                        "unembedded_after": missing,
                        "message": (
                            f"no usable encoder for tier {table!r} on this host "
                            f"({type(e).__name__}: {e}). NOTHING WAS WRITTEN and "
                            f"nothing is broken: {missing} memories remain "
                            "keyword-only (FTS5), which is Tier 0 working as "
                            "designed. Install the Tier-1 stack and re-run this to "
                            "make them semantically findable.")})
            return out

        lock = None
        if _locked_filter(conn) is not None:
            memory_write.ensure_provenance_table(conn)
            lock = embedder_lock.resolve(conn)
            # A consolidated memory waits for its members, then takes their average; one
            # whose member is gone can only take a text vector, below.
            import tier_set
            derived = tier_set.derived_members(conn, [r["id"] for r in rows])
            if derived:
                res = tier_set.rebuild_centroids(conn, derived, lock, organ="embed_backfill")
                out["embedded"] += res["rebuilt"]
                out["centroids_waiting_for_members"] = len(res["waiting"])
                keep = set(res["orphaned"])
                rows = [r for r in rows if r["id"] not in derived or r["id"] in keep]
        for n, r in enumerate(rows, 1):
            if lock is not None:
                res = _replace_under_lock(conn, r["id"], r["content"] or "", lock)
            else:
                res = memory_write.attach_embedding(
                    conn, r["id"], r["content"] or "", policy="best_effort",
                    organ="embed_backfill")
            if n % COMMIT_EVERY == 0:
                conn.commit()                    # a pinned brain's backfill can be long: a kill keeps its work
            if res.get("embedded"):
                out["embedded"] += 1
            else:
                out["failed"] += 1
                if len(out["errors"]) < 5:
                    out["errors"].append({"memory_id": r["id"],
                                          "error": res.get("error")})
        conn.commit()
        out["unembedded_after"] = count_unembedded(conn, table, only_missing)
        if out["failed"]:
            out["status"] = "incomplete"
            out["code"] = "backfill_incomplete"
            out["message"] = (
                f"embedded {out['embedded']}, FAILED {out['failed']}. The failures "
                "are tagged 'embedding-missing' in memory_tags and are findable by "
                "SQL. A partial backfill is not an ok.")
        else:
            out["message"] = (f"embedded {out['embedded']} memories into {table} "
                              f"({dim}-wide); {out['unembedded_after']} remain.")
        return out
    finally:
        conn.close()


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(
        description="Embed every live memory missing a vector in this brain's "
                    "ACTIVE tier. Idempotent; refuses rather than guessing a tier.")
    ap.add_argument("db_path")
    ap.add_argument("--limit", type=int, default=None,
                    help="embed at most N (the rest stay queued for the next run)")
    ap.add_argument("--dry-run", action="store_true",
                    help="count and report; write nothing")
    ap.add_argument("--only-missing", action="store_true",
                    help="only memories with no vector; a legacy vector is left for `re-embed`")
    ap.add_argument("--outstanding", action="store_true",
                    help="say what is owed and the commands, and write nothing")
    ap.add_argument("--json", action="store_true", help="envelope only")
    args = ap.parse_args(argv)

    if args.outstanding:
        try:
            due = outstanding(args.db_path)
        except Exception as e:  # noqa: BLE001 -- said, never raised: this runs inside an install
            print(f"  could not read what is outstanding: {type(e).__name__}: {e}")
            return 3
        if args.json:
            print(json.dumps(due, indent=2, default=str))
            return 0
        print(f"  {due['without_a_vector']} of {due['live_memories']} live memories have no vector in {due['table']}; "
              "they are found by keyword until embedded.")
        if due["without_a_vector"]:
            print(f"    to embed them: {due['embed_command']}")
        if due["legacy_unverified"]:
            print(f"  legacy_unverified: {due['legacy_unverified']} of {due['legacy_of']}: searched today, not yet "
                  "checked against the lock.")
            print(f"    to verify them: {due['verify_command']}")
        return 0

    res = backfill(args.db_path, limit=args.limit, dry_run=args.dry_run, only_missing=args.only_missing)
    if args.json:
        print(json.dumps(res, indent=2, default=str))
    else:
        print(f"  tier        : {res.get('table')} ({res.get('dim')}-wide)")
        print(f"  live memories: {res.get('live_memories')}")
        print(f"  to embed    : {res.get('unembedded_before')} before, "
              f"{res.get('unembedded_after')} after")
        if not args.dry_run:
            print(f"  embedded    : {res.get('embedded')}   failed: {res.get('failed')}")
        print(f"  {res.get('status').upper()}: {res.get('message', res.get('code'))}")
        for e in res.get("errors", []):
            print(f"    memory {e['memory_id']}: {e['error']}")
    # 0 ok · 1 incomplete (some failed) · 3 refused (nothing written, nothing broken)
    return {"ok": 0, "incomplete": 1, "refused": 3}.get(res["status"], 1)


if __name__ == "__main__":
    sys.exit(main())
