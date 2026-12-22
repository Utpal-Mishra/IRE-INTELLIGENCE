"""Direct ASGI boundary tests for abuse/timeout/exception paths."""
import asyncio
import secrets
import unittest
from unittest.mock import patch
from ai_workflow.private_http import PrivateGate

class GatewayTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.token=secrets.token_urlsafe(32)
        self.headers=[(b"host",b"127.0.0.1:8765"),(b"authorization",("Bearer "+self.token).encode())]
    async def request(self,gate,headers=None,receive=None,method="POST"):
        events=[]
        async def send(msg):events.append(msg)
        async def default_receive():return {"type":"http.request","body":b"{}","more_body":False}
        await gate({"type":"http","headers":self.headers if headers is None else headers,
                    "path":"/mcp","method":method},receive or default_receive,send)
        return events
    async def test_auth_failure_limit_separate_from_authenticated(self):
        async def app(scope,receive,send):
            await send({"type":"http.response.start","status":200,"headers":[]})
            await send({"type":"http.response.body","body":b"ok"})
        gate=PrivateGate(app,self.token,requests_per_minute=1)
        for i in range(31):
            result=await self.request(gate,[(b"host",b"localhost")])
            self.assertEqual(result[0]["status"],401 if i<30 else 429)
        self.assertEqual((await self.request(gate))[0]["status"],200)
        self.assertEqual((await self.request(gate))[0]["status"],429)
    async def test_concurrency_and_slot_release(self):
        entered=asyncio.Event();released=asyncio.Event()
        async def app(scope,receive,send):
            entered.set();await released.wait()
            await send({"type":"http.response.start","status":200,"headers":[]})
            await send({"type":"http.response.body","body":b"ok"})
        gate=PrivateGate(app,self.token,concurrent=1)
        first=asyncio.create_task(self.request(gate))
        await asyncio.wait_for(entered.wait(),1)
        self.assertEqual((await self.request(gate))[0]["status"],503)
        released.set()
        self.assertEqual((await first)[0]["status"],200)
        self.assertEqual((await self.request(gate))[0]["status"],200)
    async def test_body_deadline_and_duplicate_headers(self):
        async def app(scope,receive,send):self.fail("Invalid request reached MCP")
        gate=PrivateGate(app,self.token)
        result=await self.request(gate,self.headers+[(b"Authorization",b"Bearer wrong")])
        self.assertEqual(result[0]["status"],400)
        async def slow():
            await asyncio.sleep(.2)
            return {"type":"http.request","body":b"","more_body":False}
        with patch("ai_workflow.private_http.BODY_TIMEOUT",.01):
            self.assertEqual((await self.request(gate,receive=slow))[0]["status"],408)
        self.assertEqual(gate.active,0)
    async def test_exception_releases_slot(self):
        async def app(scope,receive,send):raise RuntimeError("fixture")
        gate=PrivateGate(app,self.token,concurrent=1)
        with self.assertRaises(RuntimeError):await self.request(gate)
        self.assertEqual(gate.active,0)
