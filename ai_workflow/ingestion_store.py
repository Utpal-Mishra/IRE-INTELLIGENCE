"""Private candidate-only ledger and retrieval, isolated from the canonical RAG."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import stat
from pathlib import Path

from .engine import EvidenceEngine, normal, tokens, check_limit, check_text
from .release_identity import ROOT, identity
from .ingestion_sources import day, digest, text, utcnow, require_active, parse_feed

MAX_DOCUMENTS = 10000
SCHEMA = 1
CAUTION = ("Unverified discovery metadata; headlines are not evidence of delivery, "
           "legal effect, investment, jobs or economic outcomes. No canonical promotion.")
EVENT_TYPES = {"investment", "policy", "statistics", "other"}
REPORTED_STATES = {"announced", "proposed", "planned", "reported_milestone", "reported_completed", "unknown"}


def _encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError("Expected immutable revision SHA-256")
    return value


def private_path(directory, *, create=False):
    """Owner-only, outside the installed runtime; no symlink directory or database."""
    raw = Path(directory).expanduser().absolute()
    if any(p.is_symlink() for p in (raw, *raw.parents)):
        raise ValueError("Candidate ledger path must not use symlinks")
    path = raw.resolve()
    if path == ROOT or ROOT in path.parents:
        raise ValueError("Candidate ledger must be outside the runtime/repository")
    if create:
        path.mkdir(mode=0o700, parents=False, exist_ok=True)
    s = path.stat()
    if not stat.S_ISDIR(s.st_mode) or s.st_uid != os.getuid() or s.st_mode & 0o077:
        raise ValueError("Candidate directory must be owner-only (0700)")
    db = path / "candidates.sqlite3"
    if create and not db.exists() and not db.is_symlink():
        try:
            fd = os.open(db, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
            os.close(fd)
        except FileExistsError:
            pass
    s = db.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid() or s.st_mode & 0o077 or s.st_nlink != 1:
        raise ValueError("Candidate database must be a private regular file (0600)")
    return db


def _entity_mapping(engine, title):
    phrase = " " + normal(title) + " "
    labels = {}
    for n in engine.graph.nodes.values():
        if n["kind"] not in {"company", "project", "sector_label", "location_label", "listed_entity"}:
            continue
        key = normal(n["label"])
        if len(key) >= 4 and " " + key + " " in phrase:
            labels.setdefault(key, []).append(n)
    matches, ambiguous = [], []
    for label, rows in sorted(labels.items()):
        if len(rows) == 1:
            matches.append(rows[0])
        else:
            ambiguous.append({"surface": label, "ids": sorted(x["id"] for x in rows)})
    # Policy references use exact title labels from the existing policy register.
    from .services import POLICY_IDS
    for sid in POLICY_IDS:
        s = engine.sources.get(sid)
        label = normal(s["title"] or "") if s else ""
        if len(label) >= 8 and " " + label + " " in phrase:
            matches.append({"id": "policy:" + sid, "kind": "policy_source", "label": s["title"]})
    return {"candidate_links": sorted(matches, key=lambda x: x["id"]), "ambiguous": ambiguous}


def classify(title):
    """Headline cue only; never assert actual delivery or effective legal status."""
    s = normal(title)
    def contains(*terms):
        return any(" " + t + " " in " " + s + " " for t in terms)
    tags = []
    if contains("investment", "invests", "invest", "jobs", "facility", "expansion", "funding"):
        tags.append("investment")
    if contains("policy", "strategy", "regulation", "directive", "bill", "legislation", "consultation"):
        tags.append("policy")
    if contains("statistics", "statistical release", "survey", "economic data"):
        tags.append("statistics")
    cues = []
    for label, words in {
        "announcement": ("announce", "announces", "announced", "announcement"),
        "proposal_or_plan": ("proposes", "proposal", "plans", "planned", "intends"),
        "completion_language": ("completed", "opens", "opened", "launches", "launched"),
        "delay_or_cancellation_language": ("delayed", "delay", "cancelled", "canceled", "withdrawn"),
    }.items():
        if contains(*words):
            cues.append(label)
    return {"topic_candidates": tags or ["other"], "headline_cues": cues,
            "event_date": None, "event_status": "unverified", "realised_outcome": None}


class CandidateStore:
    def __init__(self, directory, sources, *, write=False, create=False):
        self.sources = sources
        self.write = write
        self.engine = EvidenceEngine()
        self.snapshot = self.engine.snapshot_hash
        try:
            db = private_path(directory, create=create and write)
            self.db = sqlite3.connect(db.as_uri() + ("?mode=rw" if write else "?mode=ro"), uri=True, timeout=5)
            self.db.row_factory = sqlite3.Row
            if create and write:
                self.db.executescript("""
                    CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                    CREATE TABLE IF NOT EXISTS revisions (
                        seq INTEGER PRIMARY KEY, revision TEXT NOT NULL UNIQUE,
                        document TEXT NOT NULL, source_id TEXT NOT NULL, grant TEXT NOT NULL,
                        payload TEXT NOT NULL, observed_at TEXT NOT NULL
                    );
                    CREATE INDEX IF NOT EXISTS revisions_document ON revisions(document, seq);
                    CREATE TABLE IF NOT EXISTS reviews (
                        seq INTEGER PRIMARY KEY, review_id TEXT NOT NULL UNIQUE,
                        revision TEXT NOT NULL REFERENCES revisions(revision),
                        previous_review_id TEXT, payload TEXT NOT NULL, reviewed_at TEXT NOT NULL
                    );
                """)
                with self.db:
                    self.db.execute("INSERT OR IGNORE INTO meta VALUES (?,?)", ("schema", str(SCHEMA)))
                    self.db.execute("INSERT OR IGNORE INTO meta VALUES (?,?)", ("snapshot", self.snapshot))
            meta = dict(self.db.execute("SELECT key,value FROM meta"))
            if meta != {"schema": str(SCHEMA), "snapshot": self.snapshot}:
                raise ValueError("Ledger schema or canonical snapshot mismatch; migrate explicitly")
            if not write:
                self.db.execute("PRAGMA query_only=ON")
        except BaseException:
            if hasattr(self, "db"):
                self.db.close()
            self.engine.close()
            raise

    def close(self):
        self.db.close()
        self.engine.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def _active(self, row):
        source = self.sources.get(row["source_id"])
        if not source or row["grant"] != source["grant_sha256"]:
            return False
        try:
            require_active(source)
            return True
        except ValueError:
            return False

    def _current(self):
        # Apply the active grant after selecting latest revision; never revive older versions.
        rows = self.db.execute("""SELECT r.* FROM revisions r JOIN
            (SELECT document,MAX(seq) seq FROM revisions GROUP BY document) latest
            ON r.document=latest.document AND r.seq=latest.seq ORDER BY r.seq DESC""")
        return [r for r in rows if self._active(r)]

    def _review(self, rev):
        r = self.db.execute("SELECT review_id,payload,reviewed_at FROM reviews WHERE revision=? ORDER BY seq DESC LIMIT 1", (rev,)).fetchone()
        if not r:
            return None
        obj = json.loads(r["payload"])
        # Personal reviewer and approval reference remain on the local ledger.
        return {k: v for k, v in obj.items() if k not in {"reviewer", "reference"}} | {"reviewed_at": r["reviewed_at"], "review_id": r["review_id"]}

    def _view(self, row):
        payload = json.loads(row["payload"])
        source = self.sources[row["source_id"]]
        return {**payload, "revision_id": row["revision"], "document_id": row["document"],
                "source_id": row["source_id"], "publisher": source["publisher"],
                "publisher_group": source["group"], "grant_sha256": row["grant"],
                "rights_status": source["rights_status"], "observed_at": row["observed_at"],
                "mapping": _entity_mapping(self.engine, payload["title"]), "event_candidate": classify(payload["title"]),
                "review": self._review(row["revision"]), "candidate_only": True, "canonical_promotion": False}

    def ingest(self, sid, raw):
        if not self.write or sid not in self.sources:
            raise ValueError("Write access and known source required")
        source = self.sources[sid]
        require_active(source)
        items, rejected = parse_feed(source, raw)
        added = changed = unchanged = 0
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            count = self.db.execute("SELECT COUNT(*) FROM revisions").fetchone()[0]
            for item in items:
                document = digest([sid, item["url"]])
                revision = digest([document, source["grant_sha256"], item])
                old = self.db.execute("SELECT revision FROM revisions WHERE document=? ORDER BY seq DESC LIMIT 1", (document,)).fetchone()
                seen = self.db.execute("SELECT 1 FROM revisions WHERE revision=?", (revision,)).fetchone()
                if seen:
                    # Replayed older content is not allowed to roll back current metadata.
                    unchanged += 1
                    continue
                count += 1
                if count > MAX_DOCUMENTS:
                    raise ValueError("Candidate ledger revision limit exceeded")
                self.db.execute("INSERT INTO revisions(revision,document,source_id,grant,payload,observed_at) VALUES (?,?,?,?,?,?)",
                                (revision, document, sid, source["grant_sha256"], _encode(item), utcnow().isoformat()))
                if old:
                    changed += 1
                else:
                    added += 1
        return self._envelope("staged_candidates", {"new": added, "changed": changed, "unchanged_or_replayed": unchanged, "rejected": rejected})

    def review(self, revision, review, previous_review_id=None):
        """Append-only human dispositions; supersede only the exact current review."""
        if not self.write:
            raise ValueError("Write access required")
        revision = _identifier(revision)
        if not isinstance(review, dict) or set(review) != {"reviewer", "reference", "disposition", "event"}:
            raise ValueError("Invalid review record")
        reviewer, reference = text(review["reviewer"], 120), text(review["reference"], 500)
        status = review["disposition"]
        if status not in {"reject", "needs_changes", "reviewed_candidate"}:
            raise ValueError("Invalid candidate disposition")
        event = review["event"]
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = next((r for r in self._current() if r["revision"] == revision), None)
            if row is None:
                raise ValueError("Revision is stale, unapproved or missing")
            from .review_history import MAX_REVIEW_CHAIN
            if self.db.execute("SELECT COUNT(*) FROM reviews WHERE revision=?", (revision,)).fetchone()[0] >= MAX_REVIEW_CHAIN:
                raise ValueError("Review chain limit reached; manual audit required")
            current = self._review(revision)
            if previous_review_id != (current["review_id"] if current else None):
                raise ValueError("Review changed; explicit current review ID required to supersede")
            if status == "reviewed_candidate":
                if not isinstance(event, dict) or set(event) != {"event_key", "entity_id", "event_type", "reported_status", "event_date"}:
                    raise ValueError("Explicit reviewed event fields required")
                key = event["event_key"]
                if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,79}", key):
                    raise ValueError("Expected reviewer-assigned event key")
                view = self._view(row)
                matched = {n["id"] for n in view["mapping"]["candidate_links"]}
                if event["entity_id"] not in matched or event["event_type"] not in EVENT_TYPES or event["reported_status"] not in REPORTED_STATES:
                    raise ValueError("Unknown or unmatched canonical entity or event status")
                if event["event_date"] is not None:
                    day(event["event_date"])
            elif event is not None:
                raise ValueError("Rejected/unresolved candidates cannot carry reviewed event fields")
            payload = {"reviewer": reviewer, "reference": reference, "disposition": status, "event": event}
            review_id = digest([revision, previous_review_id, payload])
            self.db.execute("INSERT INTO reviews(review_id,revision,previous_review_id,payload,reviewed_at) VALUES (?,?,?,?,?)",
                            (review_id, revision, previous_review_id, _encode(payload), utcnow().isoformat()))
        return self._envelope("review_recorded_not_promoted", {"revision_id": revision, "review_id": review_id, "disposition": status})

    def purge_source(self, sid, confirm):
        """Explicit local erasure of one source's rows; no MCP write or automatic deletion."""
        from .ingestion_sources import CATALOG
        if not self.write or sid not in CATALOG or sid != confirm:
            raise ValueError("Write access and exact source confirmation required")
        self.db.execute("PRAGMA secure_delete=ON")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            reviews = self.db.execute("DELETE FROM reviews WHERE revision IN (SELECT revision FROM revisions WHERE source_id=?)", (sid,)).rowcount
            revisions = self.db.execute("DELETE FROM revisions WHERE source_id=?", (sid,)).rowcount
        # Best effort for this single SQLite file; backups/filesystem snapshots require separate handling.
        self.db.execute("VACUUM")
        return self._envelope("source_rows_purged", {"source_id": sid, "revisions_deleted": revisions, "reviews_deleted": reviews})

    def _envelope(self, status, data):
        return {"status": status, "scope": "private_ingestion_candidates", "snapshot_sha256": self.snapshot,
                "runtime_sha256": identity(), "canonical_promotion": False, "production_ready": False,
                "caveat": CAUTION, "data": data}

    def get(self, revision):
        revision = _identifier(revision)
        row = next((r for r in self._current() if r["revision"] == revision), None)
        return self._envelope("candidate_only" if row else "insufficient_evidence", self._view(row) if row else None)

    def history(self, revision, limit=20):
        limit = check_limit(limit)
        revision = _identifier(revision)
        row = next((r for r in self._current() if r["revision"] == revision), None)
        if row is None:
            return self._envelope("insufficient_evidence", [])
        history = self.db.execute("SELECT * FROM revisions WHERE document=? ORDER BY seq DESC LIMIT ?", (row["document"], limit))
        return self._envelope("candidate_history", [self._view(r) for r in history if self._active(r)])

    def search(self, query, limit=20):
        limit = check_limit(limit)
        q = tokens(check_text(query, 200))
        if not q:
            raise ValueError("No searchable terms")
        found = []
        for row in self._current():
            v = self._view(row)
            if v["review"] and v["review"]["disposition"] == "reject":
                continue
            terms = set(normal(v["title"] + " " + v["publisher"] + " " + " ".join(
                n["label"] for n in v["mapping"]["candidate_links"])).split())
            rank = sum(t in terms for t in q)
            if rank:
                found.append((rank, row["seq"], v))
        found.sort(key=lambda i: (-i[0], -i[1]))
        return self._envelope("candidate_only" if found else "insufficient_evidence", {
            "total": len(found), "results": [v for _, _, v in found[:limit]], "claims": []})

    def queue(self, limit=20):
        limit = check_limit(limit)
        rows = [self._view(r) for r in self._current()]
        pending = [v for v in rows if v["review"] is None or v["review"]["disposition"] == "needs_changes"]
        titles = {}
        for v in rows:
            titles.setdefault(normal(v["title"]), []).append(v["revision_id"])
        for v in pending:
            v["potential_duplicate_revisions"] = [rid for rid in titles[normal(v["title"])] if rid != v["revision_id"]][:20]
        return self._envelope("candidate_review_queue", {"active": len(rows), "pending": len(pending), "results": pending[:limit]})

    def event(self, event_key):
        """Show human-linked candidate records and conflicts, never declare corroboration."""
        if not isinstance(event_key, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,79}", event_key):
            raise ValueError("Invalid event key")
        rows = []
        for r in self._current():
            v = self._view(r)
            if v["review"] and v["review"]["disposition"] == "reviewed_candidate" and v["review"]["event"]["event_key"] == event_key:
                rows.append(v)
        events = [v["review"]["event"] for v in rows]
        fields = {}
        for field in ("entity_id", "event_type", "reported_status", "event_date"):
            values = {e[field] for e in events}
            if len(values) > 1:
                fields[field] = sorted(values, key=lambda x: str(x))
        groups = sorted({v["publisher_group"] for v in rows})
        # Same title or same URL signals potential duplication even across publishers.
        seen_titles, seen_urls, duplicates = set(), set(), False
        for v in rows:
            title = normal(v["title"])
            duplicates |= title in seen_titles or v["url"] in seen_urls
            seen_titles.add(title)
            seen_urls.add(v["url"])
        return self._envelope("candidate_event_conflict" if fields else "candidate_event_review" if rows else "insufficient_evidence", {
            "event_key": event_key, "records": rows[:20], "total": len(rows), "publisher_groups": groups,
            "potential_duplicate_or_syndication": duplicates, "conflicts": fields,
            "independent_corroboration_verified": False, "human_promotion_required": True, "claims": []})
