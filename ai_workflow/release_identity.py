"""Deterministic runtime identity, excluding operator secrets and generated files."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "api/v1/observations.json"
REQUIREMENTS = "requirements-ai.txt"
LOCK = "requirements-ai-lock-linux-py312.txt"

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def runtime_paths(root=ROOT):
    root=Path(root)
    return sorted([p.relative_to(root).as_posix() for p in (root/"ai_workflow").glob("*.py")]
                  + [SNAPSHOT, REQUIREMENTS] + ([LOCK] if (root/LOCK).exists() or (root/LOCK).is_symlink() else []))

def file_hashes(root=ROOT):
    root=Path(root)
    paths=runtime_paths(root)
    if "ai_workflow/engine.py" not in paths or "ai_workflow/mcp_server.py" not in paths:
        raise ValueError("Incomplete runtime")
    result={}
    for rel in paths:
        p=root/rel
        if not p.is_file() or p.is_symlink() or any(parent.is_symlink() for parent in p.parents if parent!=root and root in parent.parents):
            raise ValueError("Unsafe runtime path")
        result[rel]=sha256(p.read_bytes())
    return result

def runtime_identity(hashes):
    return sha256(json.dumps(hashes,sort_keys=True,separators=(",",":")).encode())

def identity(root=ROOT):
    return runtime_identity(file_hashes(root))
