"""Private metadata ingestion and candidate separation; no live feed requests."""
import asyncio
import copy
import json
import importlib.util
import os
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch, MagicMock

from ai_workflow.ingestion_sources import (
    registry, parse_feed, fetch_feed, require_active, safe_url, CATALOG, MAX_FEED, utcnow)
from ai_workflow.ingestion_store import CandidateStore, classify, private_path
from ai_workflow.ingestion_eval import synthetic_registry, synthetic_feed, review_event, evaluate
from ai_workflow.engine import EvidenceEngine


class SourceContracts(unittest.TestCase):
    def setUp(self):
        self.raw = synthetic_registry("ida", "dete")
        self.sources = registry(self.raw)
        self.s = self.sources["ida"]

    def test_default_pending(self):
        raw = {"version":1,"sources":[{"id":"ida","feed_url":None,"rights":None}]}
        s = registry(raw)["ida"]
        self.assertFalse(s["active"])
        with self.assertRaises(ValueError):
            parse_feed(s, b"")
        with patch("socket.getaddrinfo") as dns:
            with self.assertRaises(ValueError):
                fetch_feed(s)
            dns.assert_not_called()

    def test_unknown_duplicate_source(self):
        raw = copy.deepcopy(self.raw)
        raw["sources"][0]["id"] = "unknown"
        with self.assertRaises(ValueError):
            registry(raw)
        raw = copy.deepcopy(self.raw)
        raw["sources"].append(raw["sources"][0])
        with self.assertRaises(ValueError):
            registry(raw)

    def test_unapproved_expired_future_scope(self):
        for start,end in ((-3,-1),(1,3)):
            raw = copy.deepcopy(self.raw)
            for k, offset in (("reviewed_on",start),("expires_on",end)):
                raw["sources"][0]["rights"][k] = (utcnow().date()+timedelta(days=offset)).isoformat()
            self.assertFalse(registry(raw)["ida"]["active"])
        self.raw["sources"][0]["rights"]["scope"] = "full_articles"
        with self.assertRaises(ValueError):
            registry(self.raw)

    def test_strict_urls(self):
        for url in ("http://www.idaireland.com/f", "https://www.idaireland.com.evil.example/f",
                    "https://user@www.idaireland.com/f", "https://www.idaireland.com:443/f",
                    "https://127.0.0.1/f", "https://www.idaireland.com/f\n", "https://www.idaireland.com\\@elsewhere/f"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                safe_url(url, self.s["hosts"], feed=True)
        self.assertEqual(safe_url("https://www.idaireland.com/f?q=a#x", self.s["hosts"]), "https://www.idaireland.com/f?q=a")

    def test_rss_metadata(self):
        rows, rejected = parse_feed(self.s, synthetic_feed("ida", [("a","SYNTHETIC Analog Devices announces investment")]))
        self.assertEqual(rejected,0)
        self.assertEqual(set(rows[0]), {"title","url","published_at","updated_at"})
        self.assertEqual(rows[0]["published_at"], "2026-12-21T10:00:00+00:00")
        self.assertIsNone(rows[0]["updated_at"])

    def test_atom_updated_not_publication(self):
        raw = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>SYNTHETIC</title><link href="https://www.idaireland.com/a"/><updated>2026-12-21T10:00:00Z</updated></entry></feed>'
        r,_ = parse_feed(self.s,raw)
        self.assertIsNone(r[0]["published_at"])
        self.assertEqual(r[0]["updated_at"],"2026-12-21T10:00:00+00:00")

    def test_invalid_date_unknown_not_guessed(self):
        raw=b'<rss><channel><item><title>SYNTHETIC</title><link>https://www.idaireland.com/a</link><pubDate>yesterday</pubDate></item></channel></rss>'
        r,_=parse_feed(self.s,raw)
        self.assertIsNone(r[0]["published_at"])

    def test_unsafe_xml_rejected(self):
        for raw in (b'<!DOCTYPE rss [<!ENTITY x SYSTEM "file:///etc/passwd">]><rss/>',
                    b'<?xml version="1.0" encoding="ISO-8859-1"?><rss/>',
                    b'\x00<rss/>', b'x'*(MAX_FEED+1), b'<html/>'):
            with self.subTest(raw_len=len(raw)), self.assertRaises(ValueError):
                parse_feed(self.s, raw)

    def test_invalid_item_quarantined(self):
        raw=b'<rss><channel><item><title>bad</title><link>https://elsewhere.example/a</link></item><item><title>bad<b>markup</b></title><link>https://www.idaireland.com/a</link></item></channel></rss>'
        rows, bad=parse_feed(self.s,raw)
        self.assertEqual(rows,[])
        self.assertEqual(bad,2)

    def test_conflicting_same_link_rejected(self):
        with self.assertRaises(ValueError):
            parse_feed(self.s, synthetic_feed("ida",[("a","one"),("a","two")]))

    def test_duplicate_same_link_coalesced(self):
        rows,_ = parse_feed(self.s, synthetic_feed("ida",[("a","one"),("a","one")]))
        self.assertEqual(len(rows),1)

    def test_bounded_items(self):
        with self.assertRaises(ValueError):
            parse_feed(self.s, synthetic_feed("ida", [(str(i),"one") for i in range(101)]))

    def test_dns_private_or_mixed_blocked(self):
        for addresses in [["127.0.0.1"],["8.8.8.8","10.0.0.1"],["169.254.169.254"],["::1"]]:
            rows = [(0,0,0,"",(ip,443)) for ip in addresses]
            with patch("socket.getaddrinfo",return_value=rows), patch("socket.create_connection") as conn:
                with self.assertRaises(ValueError):
                    fetch_feed(self.s)
                conn.assert_not_called()

    def test_redirect_refused_mock(self):
        with patch("socket.getaddrinfo",return_value=[(0,0,0,"",("8.8.8.8",443))]), patch("http.client.HTTPSConnection.request") as request, patch("http.client.HTTPSConnection.getresponse") as response:
            response.return_value.status=302
            with self.assertRaises(ValueError):
                fetch_feed(self.s)
            self.assertEqual(request.call_count,1)
            self.assertEqual(request.call_args.args[:2],("GET","/synthetic-fixture-only.xml"))

    def test_feed_type_size_and_encoding_mock(self):
        for headers in ({"Content-Type":"text/html"},{"Content-Encoding":"gzip"},
                        {"Content-Type":"application/xml","Content-Length":str(MAX_FEED+1)}):
            with patch("socket.getaddrinfo",return_value=[(0,0,0,"",("8.8.8.8",443))]), patch("http.client.HTTPSConnection.request"), patch("http.client.HTTPSConnection.getresponse") as response:
                response.return_value.status=200
                response.return_value.getheader.side_effect=lambda k,d=None:headers.get(k,d)
                with self.assertRaises(ValueError):
                    fetch_feed(self.s)

    def test_pin_tls_hostname_mock(self):
        raw=b"<rss><channel/></rss>"
        response=MagicMock()
        response.status=200
        response.getheader.side_effect=lambda k,d=None:{"Content-Type":"application/xml"}.get(k,d)
        response.read1.side_effect=[raw,b""]
        def request(conn,*args,**kwargs):
            conn.connect()
        with patch("socket.getaddrinfo",return_value=[(0,0,0,"",("8.8.8.8",443))]), patch("socket.create_connection") as connect, patch("ssl.create_default_context") as ctx, patch("http.client.HTTPSConnection.request",autospec=True,side_effect=request), patch("http.client.HTTPSConnection.getresponse",return_value=response):
            self.assertEqual(fetch_feed(self.s),raw)
            self.assertEqual(connect.call_args.args[0],("8.8.8.8",443))
            self.assertEqual(ctx.return_value.wrap_socket.call_args.kwargs["server_hostname"],"www.idaireland.com")


class LedgerContracts(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"ledger"
        self.raw=synthetic_registry("ida","dete")
        self.sources=registry(self.raw)
        self.db=CandidateStore(self.path,self.sources,write=True,create=True)
        self.addCleanup(self.db.close)

    def stage(self,title="SYNTHETIC Analog Devices announces investment", sid="ida", path="a"):
        return self.db.ingest(sid, synthetic_feed(sid,[(path,title)]))

    def first(self):
        return self.db.queue()["data"]["results"][0]

    def test_private_modes(self):
        self.assertEqual(self.path.stat().st_mode & 0o777,0o700)
        self.assertEqual((self.path/"candidates.sqlite3").stat().st_mode & 0o777,0o600)
        os.chmod(self.path,0o755)
        with self.assertRaises(ValueError):
            private_path(self.path)

    def test_symlink_refused(self):
        other=Path(self.temp.name)/"alias"
        other.symlink_to(self.path,target_is_directory=True)
        with self.assertRaises(ValueError):
            private_path(other)

    def test_no_repository_write(self):
        from ai_workflow.release_identity import ROOT
        with self.assertRaises(ValueError):
            private_path(ROOT/"candidate-db",create=True)

    def test_idempotent_and_changed_revision(self):
        self.assertEqual(self.stage()["data"]["new"],1)
        old=self.first()
        self.assertEqual(self.stage()["data"]["unchanged_or_replayed"],1)
        self.assertEqual(self.stage("SYNTHETIC Analog Devices plans investment")["data"]["changed"],1)
        current=self.first()
        self.assertNotEqual(old["revision_id"],current["revision_id"])
        self.assertEqual(old["document_id"],current["document_id"])
        self.assertEqual(self.db.get(old["revision_id"])["status"],"insufficient_evidence")
        self.assertEqual(len(self.db.history(current["revision_id"])["data"]),2)
        self.stage()
        self.assertEqual(self.first()["revision_id"],current["revision_id"])

    def test_cross_publisher_duplicates(self):
        self.stage()
        self.stage(sid="dete")
        rows=self.db.queue()["data"]["results"]
        self.assertEqual(len(rows),2)
        self.assertEqual(len(rows[0]["potential_duplicate_revisions"]),1)
        self.assertNotEqual(rows[0]["source_id"], rows[1]["source_id"])

    def test_candidate_not_claim(self):
        self.stage("SYNTHETIC Analog Devices opens facility")
        row=self.first()
        self.assertIn("completion_language",row["event_candidate"]["headline_cues"])
        self.assertIsNone(row["event_candidate"]["event_date"])
        self.assertIsNone(row["event_candidate"]["realised_outcome"])
        self.assertEqual(row["event_candidate"]["event_status"],"unverified")
        self.assertFalse(row["canonical_promotion"])

    def test_review_and_explicit_supersession(self):
        self.stage()
        rev=self.first()["revision_id"]
        old=self.db.review(rev,{"reviewer":"TEST","reference":"TEST","disposition":"needs_changes","event":None})
        with self.assertRaises(ValueError):
            self.db.review(rev,review_event())
        new=self.db.review(rev,review_event(),old["data"]["review_id"])
        row=self.db.get(rev)["data"]
        self.assertEqual(row["review"]["review_id"],new["data"]["review_id"])
        self.assertNotIn("reviewer",row["review"])
        self.assertEqual(self.db.queue()["data"]["pending"],0)
        self.assertFalse(row["canonical_promotion"])
        self.assertEqual(self.db.db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0],2)

    def test_review_rejects_unmatched_entity_and_realised(self):
        self.stage()
        rev=self.first()["revision_id"]
        review=review_event()
        review["event"]["entity_id"]="company:anthropic"
        with self.assertRaises(ValueError):
            self.db.review(rev,review)
        review=review_event("realised")
        with self.assertRaises(ValueError):
            self.db.review(rev,review)

    def test_change_invalidates_review(self):
        self.stage()
        rev=self.first()["revision_id"]
        self.db.review(rev,review_event())
        self.stage("SYNTHETIC Analog Devices withdrawn investment")
        self.assertIsNone(self.first()["review"])
        self.assertEqual(self.db.event("synthetic-analog-event")["status"],"insufficient_evidence")
        with self.assertRaises(ValueError):
            self.db.review(rev,review_event())

    def test_distinct_source_review_conflict(self):
        self.stage()
        a=self.first()["revision_id"]
        self.db.review(a,review_event())
        self.stage("SYNTHETIC Analog Devices opens facility",sid="dete")
        b=self.first()["revision_id"]
        self.db.review(b,review_event("reported_completed","2026-12-22"))
        ev=self.db.event("synthetic-analog-event")
        self.assertEqual(ev["status"],"candidate_event_conflict")
        self.assertEqual(set(ev["data"]["conflicts"]),{"reported_status","event_date"})
        self.assertFalse(ev["data"]["independent_corroboration_verified"])

    def test_rejected_candidate_excluded_search(self):
        self.stage()
        rev=self.first()["revision_id"]
        self.db.review(rev,{"reviewer":"TEST","reference":"TEST","disposition":"reject","event":None})
        self.assertEqual(self.db.search("Analog")["status"],"insufficient_evidence")

    def test_revocation_and_grant_change(self):
        self.stage()
        rev=self.first()["revision_id"]
        raw=copy.deepcopy(self.raw)
        raw["sources"][0]["rights"]=None
        with CandidateStore(self.path,registry(raw)) as db:
            self.assertEqual(db.get(rev)["status"],"insufficient_evidence")
        raw=copy.deepcopy(self.raw)
        raw["sources"][0]["rights"]["reference"]="renewed synthetic permission"
        with CandidateStore(self.path,registry(raw),write=True) as db:
            self.assertEqual(db.queue()["data"]["active"],0)
            db.ingest("ida",synthetic_feed("ida",[("a","SYNTHETIC Analog Devices announces investment")]))
            self.assertNotEqual(db.queue()["data"]["results"][0]["revision_id"],rev)

    def test_readonly_and_canonical_isolation(self):
        self.stage()
        with CandidateStore(self.path,self.sources) as db:
            self.assertEqual(db.search("Analog")["data"]["claims"],[])
            with self.assertRaises(ValueError):
                db.ingest("ida",b"")
            with self.assertRaises(Exception):
                db.db.execute("DELETE FROM revisions")
        e=EvidenceEngine()
        try:
            self.assertEqual(len(e.records),409)
            self.assertFalse(any("SYNTHETIC" in r["title"] for r in e.records.values()))
        finally:
            e.close()

    def test_snapshot_binding(self):
        with self.db.db:
            self.db.db.execute("UPDATE meta SET value='wrong' WHERE key='snapshot'")
        with self.assertRaises(ValueError):
            CandidateStore(self.path,self.sources)

    def test_body_not_stored(self):
        self.stage()
        self.assertNotIn(b"SYNTHETIC PRIVATE DESCRIPTION",(self.path/"candidates.sqlite3").read_bytes())

    def test_rollback_transaction_limit(self):
        with patch("ai_workflow.ingestion_store.MAX_DOCUMENTS",1):
            with self.assertRaises(ValueError):
                self.db.ingest("ida",synthetic_feed("ida",[("a","one"),("b","two")]))
        self.assertEqual(self.db.queue()["data"]["active"],0)

    def test_explicit_source_purge(self):
        self.stage()
        self.db.review(self.first()["revision_id"], review_event())
        self.stage(sid="dete")
        with self.assertRaises(ValueError):
            self.db.purge_source("ida","dete")
        result=self.db.purge_source("ida","ida")
        self.assertEqual(result["data"]["revisions_deleted"],1)
        self.assertEqual(result["data"]["reviews_deleted"],1)
        self.assertEqual(self.db.queue()["data"]["active"],1)

    def test_registry_permissions(self):
        from ai_workflow.ingestion import load_registry
        config=Path(self.temp.name)/"registry.json"
        config.write_text(json.dumps(self.raw))
        config.chmod(0o644)
        with self.assertRaises(ValueError):
            load_registry(config)
        config.chmod(0o600)
        self.assertTrue(load_registry(config)["ida"]["active"])

    def test_exact_token_mapping(self):
        self.stage("SYNTHETIC Analog Deviceship")
        self.assertEqual(self.first()["mapping"]["candidate_links"],[])


class Integration(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("mcp") is not None, "optional MCP SDK; dedicated AI CI runs this test")
    def test_real_candidate_mcp_and_labelled_evaluation(self):
        report=asyncio.run(evaluate())
        self.assertEqual(report["passed"],report["total"],report)
        self.assertEqual(report["entity_link_labels"]["precision"],1)
        self.assertEqual(report["entity_link_labels"]["recall"],1)
        self.assertEqual(report["live_feed_requests"],0)


if __name__=="__main__":
    unittest.main()
