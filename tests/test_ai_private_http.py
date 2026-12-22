"""Integration tests exercise a real authenticated loopback MCP HTTP process."""
import asyncio
import json
import os
import secrets
import socket
import subprocess
import sys
import time
import unittest
try:
    import httpx
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    AVAILABLE=True
except ImportError:
    AVAILABLE=False

@unittest.skipUnless(AVAILABLE,"Install requirements-ai.txt for HTTP MCP tests")
class PrivateHTTP(unittest.IsolatedAsyncioTestCase):
    async def test_real_private_staging(self):
        token=secrets.token_urlsafe(32)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}/mcp"
        env={**os.environ,"IRE_MCP_TOKEN":token}
        proc=subprocess.Popen([sys.executable,"-m","ai_workflow.private_http","--port",str(port),
                               "--requests-per-minute","25"],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            async with httpx.AsyncClient(trust_env=False,timeout=2) as c:
                for _ in range(100):
                    if proc.poll() is not None:
                        self.fail("Private staging stopped unexpectedly")
                    try:
                        r=await c.post(url)
                        if r.status_code==401:break
                    except httpx.TransportError:
                        pass
                    await asyncio.sleep(.05)
                else:self.fail("Private staging never ready")
                self.assertEqual((await c.post(url,headers={"Authorization":"Bearer wrong"})).status_code,401)
                self.assertEqual((await c.post(url,headers={"Authorization":"Bearer "+token,"Origin":"https://evil.invalid"})).status_code,403)
                self.assertEqual((await c.post(url,headers={"Authorization":"Bearer "+token,"Host":"evil.invalid"})).status_code,403)
                self.assertEqual((await c.get(url,headers={"Authorization":"Bearer "+token})).status_code,405)
                self.assertEqual((await c.post(url,headers={"Authorization":"Bearer "+token},content=b"x"*16385)).status_code,413)
                async def chunks():
                    yield b"x"*9000
                    yield b"x"*9000
                self.assertEqual((await c.post(url,headers={"Authorization":"Bearer "+token},content=chunks())).status_code,413)
            async with httpx.AsyncClient(headers={"Authorization":"Bearer "+token},trust_env=False,timeout=10) as c:
                async with streamable_http_client(url,http_client=c,terminate_on_close=False) as (read,write,_):
                    async with ClientSession(read,write) as session:
                        await session.initialize()
                        tools=await session.list_tools()
                        self.assertEqual(len(tools.tools),21)
                        r=await session.call_tool("search_evidence",{"query":"clean energy fraction","collection":"observations","mode":"hybrid"})
                        self.assertFalse(r.isError)
                        self.assertEqual((r.structuredContent or json.loads(r.content[0].text))["data"][0]["evidence_id"],"observation:renewables")
                        r=await session.call_tool("compare_observations",{"earlier_id":"dw2024","later_id":"dw2025"})
                        self.assertFalse(r.isError)
                        self.assertEqual((r.structuredContent or json.loads(r.content[0].text))["data"]["absolute_change"],6110)
                        r=await session.call_tool("get_release_manifest",{})
                        self.assertFalse(r.isError)
                        from ai_workflow.engine import EvidenceEngine
                        engine=EvidenceEngine()
                        try:self.assertEqual(r.structuredContent or json.loads(r.content[0].text),engine.manifest())
                        finally:engine.close()
                for _ in range(30):
                    response=await c.get(url)
                    if response.status_code==429:
                        self.assertEqual(response.headers["retry-after"],"60")
                        break
                else:self.fail("Rate limit not enforced")
        finally:
            proc.terminate()
            try:out,err=proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill();out,err=proc.communicate()
            self.assertNotIn(token.encode(),out+err)
            self.assertNotIn(b"clean energy fraction",out+err)
    async def test_configuration_and_window(self):
        from ai_workflow.private_http import SlidingWindow,read_token,PrivateGate
        for bad in (None,"","short","a"*42,"a b"*20):
            with self.assertRaises(ValueError):read_token(bad)
        now=[0.0]
        w=SlidingWindow(2,clock=lambda:now[0])
        self.assertTrue(w.take());self.assertTrue(w.take());self.assertFalse(w.take())
        now[0]=60
        self.assertTrue(w.take())
        env=dict(os.environ);env.pop("IRE_MCP_TOKEN",None)
        proc=subprocess.run([sys.executable,"-m","ai_workflow.private_http"],env=env,
                            capture_output=True,timeout=5)
        self.assertNotEqual(proc.returncode,0)
        self.assertIn(b"IRE_MCP_TOKEN",proc.stderr)
