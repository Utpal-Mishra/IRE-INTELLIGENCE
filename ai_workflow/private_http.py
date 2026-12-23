"""Private, single-worker, loopback-only MCP staging transport.

Access via an operator-managed authenticated tunnel; never expose this HTTP
listener to the public internet. No credentials in the repository or CLI args.
"""
from __future__ import annotations
import argparse
import asyncio
from collections import deque
import hmac
import logging
import os
import re
import time

BODY_LIMIT = 16384
BODY_TIMEOUT = 5
TOKEN_ENV = "IRE_MCP_TOKEN"

class SlidingWindow:
    def __init__(self, maximum, seconds=60, clock=time.monotonic):
        self.maximum, self.seconds, self.clock = maximum, seconds, clock
        self.events = deque()

    def take(self):
        now = self.clock()
        while self.events and self.events[0] <= now - self.seconds:
            self.events.popleft()
        if len(self.events) >= self.maximum:
            return False
        self.events.append(now)
        return True

def read_token(value):
    # URL-safe 32-byte random token from secrets.token_urlsafe(32), or stronger.
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{43,128}", value):
        raise ValueError("IRE_MCP_TOKEN must be a URL-safe high-entropy secret (43–128 characters)")
    return value.encode("ascii")

def local_authority(value):
    if not isinstance(value, str):
        return False
    match = re.fullmatch(r"(?:localhost|127\.0\.0\.1|\[::1\])(?::([0-9]{1,5}))?", value, re.IGNORECASE | re.ASCII)
    return bool(match and (match[1] is None or 1 <= int(match[1]) <= 65535))

class PrivateGate:
    def __init__(self, app, token, requests_per_minute=60, concurrent=4, clock=time.monotonic):
        self.app, self.token = app, read_token(token)
        if type(requests_per_minute) is not int or not 1 <= requests_per_minute <= 600:
            raise ValueError("requests_per_minute outside allowed range")
        if type(concurrent) is not int or not 1 <= concurrent <= 16:
            raise ValueError("concurrent outside allowed range")
        self.allowed = SlidingWindow(requests_per_minute, clock=clock)
        self.denied = SlidingWindow(30, clock=clock)
        self.concurrent, self.active = concurrent, 0

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            return await self.app(scope, receive, send)
        if scope["type"] != "http":
            return
        async def reject(status, message, extra=()):
            data = message.encode("ascii")
            await send({"type":"http.response.start","status":status,"headers":[
                (b"content-type",b"text/plain"),(b"cache-control",b"no-store"),
                (b"content-length",str(len(data)).encode()),*extra]})
            await send({"type":"http.response.body","body":data})
        # Reject duplicates for sensitive headers instead of accepting an
        # ambiguous combination. No proxy forwarding or browser CORS support.
        headers = {}
        for key, value in scope["headers"]:
            key=key.lower()
            if key in headers and key in {b"host",b"authorization",b"origin",b"content-length",
                                          b"content-type",b"content-encoding",b"transfer-encoding"}:
                return await reject(400,"Ambiguous headers")
            headers[key] = value
        host = headers.get(b"host",b"").decode("latin1")
        if not local_authority(host) or b"origin" in headers:
            return await reject(403,"Forbidden")
        if scope["path"] != "/mcp":
            return await reject(404,"Not found")
        auth = headers.get(b"authorization",b"")
        if not auth.startswith(b"Bearer ") or not hmac.compare_digest(auth[7:],self.token):
            if not self.denied.take():
                return await reject(429,"Rate limit",((b"retry-after",b"60"),))
            return await reject(401,"Unauthorized",((b"www-authenticate",b"Bearer"),))
        if not self.allowed.take():
            return await reject(429,"Rate limit",((b"retry-after",b"60"),))
        if scope["method"] != "POST":
            return await reject(405,"Method not allowed",((b"allow",b"POST"),))
        if self.active >= self.concurrent:
            return await reject(503,"Busy",((b"retry-after",b"1"),))
        self.active += 1
        try:
            encoding = headers.get(b"content-encoding", b"identity")
            transfer = headers.get(b"transfer-encoding")
            length = headers.get(b"content-length")
            if encoding.lower() != b"identity":
                return await reject(415,"Unsupported content encoding")
            if transfer is not None and (length is not None or transfer.lower() != b"chunked"):
                return await reject(400,"Ambiguous request framing")
            if length is not None:
                if not re.fullmatch(rb"[0-9]{1,10}", length):
                    return await reject(400,"Invalid content length")
                if int(length) > BODY_LIMIT:
                    return await reject(413,"Request too large")
            data = bytearray()
            try:
                async with asyncio.timeout(BODY_TIMEOUT):
                    while True:
                        msg = await receive()
                        if msg["type"] == "http.disconnect":
                            return
                        chunk = msg.get("body", b"")
                        if len(data)+len(chunk) > BODY_LIMIT:
                            return await reject(413,"Request too large")
                        data.extend(chunk)
                        if not msg.get("more_body",False):
                            break
            except TimeoutError:
                return await reject(408,"Request timeout")
            if length is not None and int(length) != len(data):
                return await reject(400,"Content length mismatch")
            # Replay bounded body once; preserve disconnect behaviour.
            delivered = False
            async def replay():
                nonlocal delivered
                if not delivered:
                    delivered = True
                    return {"type":"http.request","body":bytes(data),"more_body":False}
                return await receive()
            async def no_store(msg):
                if msg["type"] == "http.response.start":
                    msg = dict(msg, headers=[(k,v) for k,v in msg["headers"] if k.lower()!=b"cache-control"]+[(b"cache-control",b"no-store")])
                await send(msg)
            await self.app(scope,replay,no_store)
        finally:
            self.active -= 1

def create_app(token, requests_per_minute=60, concurrent=4):
    # A separate process is required for HTTP transport. stdio remains intact.
    from .mcp_server import mcp
    read_token(token)
    mcp.settings.stateless_http = True
    mcp.settings.json_response = True
    mcp.settings.max_request_body_size = BODY_LIMIT
    return PrivateGate(mcp.streamable_http_app(), token, requests_per_minute, concurrent)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--requests-per-minute",type=int,default=60)
    parser.add_argument("--concurrent",type=int,default=4)
    args=parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Use an unprivileged port")
    try:
        app=create_app(os.environ.get(TOKEN_ENV),args.requests_per_minute,args.concurrent)
    except ValueError as exc:
        parser.error(str(exc))
    # No access logs, token, request bodies, tool arguments, or evidence traces
    # written by this service. Suppress SDK diagnostics that may contain inputs.
    logging.getLogger("mcp").setLevel(logging.CRITICAL)
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=args.port,access_log=False,
                proxy_headers=False,workers=1,timeout_keep_alive=5,log_level="critical",
                limit_concurrency=32)

if __name__=="__main__":
    main()
