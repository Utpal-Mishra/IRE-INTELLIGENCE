import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from ai_workflow.dependency_assurance import parse_lock, validate_audit, wheel_lock
from ai_workflow.release_identity import LOCK, file_hashes
from ai_workflow.release_ops import package, inspect_archive, install, verify_installed


class DependencyAssuranceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.lock = self.root / "lock.txt"
        self.lock.write_text("mcp==1.29.0\n")
        self.wheels = self.root / "wheels"
        self.wheels.mkdir()
        self.wheel = self.wheels / "mcp-1.29.0-py3-none-any.whl"
        with zipfile.ZipFile(self.wheel, "w") as archive:
            archive.writestr("mcp-1.29.0.dist-info/METADATA", "Name: mcp\nVersion: 1.29.0\n")

    def test_hash_lock_covers_exact_wheel(self):
        digest = hashlib.sha256(self.wheel.read_bytes()).hexdigest()
        self.assertEqual(wheel_lock(parse_lock(self.lock), self.wheels),
                         f"mcp==1.29.0 --hash=sha256:{digest}\n")

    def test_changed_wheel_rejected(self):
        self.lock.write_text("mcp==1.29.0 --hash=sha256:" + "0"*64 + "\n")
        with self.assertRaises(ValueError):
            wheel_lock(parse_lock(self.lock), self.wheels)

    def test_missing_or_unexpected_wheel_rejected(self):
        self.wheel.unlink()
        with self.assertRaises(ValueError):
            wheel_lock(parse_lock(self.lock), self.wheels)
        (self.wheels / "other.tar.gz").write_text("unexpected")
        with self.assertRaises(ValueError):
            wheel_lock(parse_lock(self.lock), self.wheels)

    def test_lock_rejects_duplicate_and_unpinned(self):
        for value in ("mcp==1.29.0\nMCP==1.29.0\n", "mcp>=1.29.0\n",
                      "--index-url https://example.invalid\nmcp==1.29.0\n"):
            self.lock.write_text(value)
            with self.assertRaises(ValueError):
                parse_lock(self.lock)

    def test_clean_audit_keeps_independent_review_pending(self):
        result = validate_audit(parse_lock(self.lock), {"dependencies": [
            {"name": "mcp", "version": "1.29.0", "vulns": []}]})
        self.assertEqual(result["status"], "clean_known_advisories")
        self.assertEqual(result["independent_security_review"], "pending")

    def test_vulnerable_report_blocks(self):
        result = validate_audit(parse_lock(self.lock), {"dependencies": [
            {"name": "mcp", "version": "1.29.0", "vulns": [{"id": "TEST-ADVISORY"}]}]})
        self.assertEqual(result["status"], "blocked")

    def test_incomplete_or_wrong_version_audit_rejected(self):
        valid = {"name": "mcp", "version": "1.29.0", "vulns": []}
        for deps in ([], [dict(valid, version="1.0")], [dict(valid, skip_reason="not found")],
                     [valid, valid], [dict(valid, vulns=None)]):
            with self.assertRaises(ValueError):
                validate_audit(parse_lock(self.lock), {"dependencies": deps})

    def test_release_identity_includes_lock_and_detects_tampering(self):
        root = self.root / "repo"
        (root / "ai_workflow").mkdir(parents=True)
        for name in ("engine", "mcp_server", "private_http"):
            (root / "ai_workflow" / (name+".py")).write_text("# test fixture")
        (root / "api/v1").mkdir(parents=True)
        (root / "api/v1/observations.json").write_text("{}")
        (root / "requirements-ai.txt").write_text("mcp==1.29.0")
        (root / LOCK).write_text(self.lock.read_text())
        archive = self.root / "release.zip"
        result = package(root, "a"*40, archive)
        manifest, _ = inspect_archive(archive, result["archive_sha256"])
        self.assertIn(LOCK, manifest["files"])
        install(archive, result["archive_sha256"], self.root / "private")
        installed = self.root / "private/releases" / ("a"*40)
        verify_installed(installed)
        (installed / LOCK).write_text("tampered")
        with self.assertRaises(ValueError):
            verify_installed(installed)


from ai_workflow.private_http import PrivateGate, local_authority


class PrivateFramingTests(unittest.IsolatedAsyncioTestCase):
    def test_strict_loopback_authority(self):
        for authority in ("localhost", "LOCALHOST:8765", "127.0.0.1:8765", "[::1]:8765"):
            self.assertTrue(local_authority(authority))
        for authority in ("localhost:", "localhost:0", "127.0.0.1:99999", "localhost:abc",
                          "localhost\t", "localhost/", "someone@localhost", "localhost?",
                          "localhost#x", "localhost\n", "localhost:1:2", "127.0.0.2"):
            self.assertFalse(local_authority(authority), authority)

    async def request(self, extra, body=b"{}", host=b"localhost:8765"):
        messages = []
        calls = []
        token = "A"*43

        async def app(scope, receive, send):
            calls.append(await receive())
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok"})

        async def receive():
            return {"type": "http.request", "body": body, "more_body": False}

        async def send(message):
            messages.append(message)

        gate = PrivateGate(app, token)
        await gate({"type": "http", "path": "/mcp", "method": "POST",
                    "headers": [(b"host", host), (b"authorization", ("Bearer "+token).encode())]+extra},
                   receive, send)
        self.assertEqual(gate.active, 0)
        return messages[0]["status"], calls

    async def test_invalid_framing_rejected_before_application(self):
        cases = [
            ([(b"content-length",b"3")], 400),
            ([(b"content-length",b"2"),(b"transfer-encoding",b"chunked")],400),
            ([(b"content-type",b"application/json"),(b"Content-Type",b"text/plain")],400),
            ([(b"content-encoding",b"gzip")],415),
            ([(b"transfer-encoding",b"gzip")],400),
        ]
        for headers, expected in cases:
            status, calls = await self.request(headers)
            self.assertEqual(status, expected)
            self.assertEqual(calls, [])

    async def test_valid_framing_reaches_application(self):
        for extra in ([(b"content-length", b"2")], [(b"transfer-encoding", b"chunked")], []):
            status, calls = await self.request(extra)
            self.assertEqual(status, 200)
            self.assertEqual(calls[0]["body"], b"{}")
