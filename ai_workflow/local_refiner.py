"""Opt-in loopback-only candidate search refinement, not a model planner."""
from __future__ import annotations

import asyncio
import json
import re
from .engine import check_text,normal

SCHEMA={"type":"object","properties":{"tool":{"const":"search_evidence"},"query":{"type":"string"}},
        "required":["tool","query"],"additionalProperties":False}


def validate_model(model):
    if (not isinstance(model,str) or len(model)>100 or
        not re.fullmatch(r"[A-Za-z0-9._/-]+(?::[A-Za-z0-9._-]+)?",model)
        or "cloud" in model.lower()):
        raise ValueError("Select an installed non-cloud model by name")


def validate_refinement(proposal,original):
    if not isinstance(proposal,dict) or set(proposal)!={"tool","query"} or proposal["tool"]!="search_evidence":
        raise ValueError("Unexpected local-model output")
    query=check_text(proposal["query"],200)
    if any(ord(c)<32 or ord(c)==127 for c in proposal["query"]):
        raise ValueError("Invalid query characters")
    before,after=set(normal(original).split()),set(normal(query).split())
    if not after or not after.issubset(before) or not {t for t in before if any(c.isdigit() for c in t)}.issubset(after):
        raise ValueError("Model refinement cannot introduce terms or drop numeric terms")
    return query


def _unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key]=value
    return result


async def refine(original,model):
    """Only current retrieval query sent, never evidence, context or credentials."""
    import httpx
    validate_model(model)
    original=check_text(original)
    body={"model":model,"messages":[
        {"role":"system","content":"Select concise search terms using only terms from the user query. Preserve numeric terms. No claims, actions or new terms; return the JSON search proposal only."},
        {"role":"user","content":original}],"format":SCHEMA,"stream":False,
        "options":{"temperature":0,"num_predict":100}}
    # No configurable host, proxy or redirect; this is a local service only.
    async with asyncio.timeout(7):
        async with httpx.AsyncClient(trust_env=False,follow_redirects=False,timeout=4) as client:
            async with client.stream("POST","http://127.0.0.1:11434/api/chat",json=body) as response:
                if response.status_code!=200:
                    raise ValueError("Local model unavailable")
                raw=bytearray()
                async for chunk in response.aiter_bytes():
                    if len(raw)+len(chunk)>32768:
                        raise ValueError("Local model response too large")
                    raw.extend(chunk)
    message=json.loads(raw,object_pairs_hook=_unique)["message"]["content"]
    if not isinstance(message,str) or len(message)>4096:
        raise ValueError("Invalid local model message")
    result=json.loads(message,object_pairs_hook=_unique)
    return validate_refinement(result,original)
