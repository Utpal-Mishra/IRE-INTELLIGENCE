"""Verify a complete runtime lock against downloaded wheels and advisory results.

This does not certify third-party code or replace independent security review.
The lock is intentionally specific to Linux x86_64 CPython 3.12.
"""
from __future__ import annotations

import argparse
from email.parser import BytesParser
import hashlib
import json
from pathlib import Path
import re
import zipfile


def canonical(name):
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name):
        raise ValueError("Invalid distribution name")
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_lock(path):
    pins = {}
    for raw in Path(path).read_text().splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([a-zA-Z0-9_.-]+)==([a-zA-Z0-9.+!_-]+)(?: --hash=sha256:([a-f0-9]{64}))?", raw)
        if not match:
            raise ValueError("Only exact version pins and optional SHA-256 hashes are allowed")
        name, version, digest = match.groups()
        name = canonical(name)
        if name in pins:
            raise ValueError("Duplicate distribution")
        pins[name] = (version, digest)
    if not pins or "mcp" not in pins:
        raise ValueError("Empty or incomplete runtime lock")
    return pins


def wheel_lock(pins, directory):
    resolved = {}
    for wheel in sorted(Path(directory).iterdir()):
        if not wheel.is_file() or wheel.suffix != ".whl" or wheel.is_symlink():
            raise ValueError("Expected only wheel files")
        with zipfile.ZipFile(wheel) as archive:
            members = [x for x in archive.namelist() if re.fullmatch(r"[^/]+\.dist-info/METADATA", x)]
            if len(members) != 1:
                raise ValueError("Invalid wheel metadata")
            meta = BytesParser().parsebytes(archive.read(members[0]))
        name, version = canonical(meta["Name"]), meta["Version"]
        if name not in pins or pins[name][0] != version or name in resolved:
            raise ValueError("Unexpected wheel name/version or duplicate wheel")
        digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
        if pins[name][1] is not None and pins[name][1] != digest:
            raise ValueError("Wheel hash differs from committed lock")
        resolved[name] = (version, digest)
    if resolved.keys() != pins.keys():
        raise ValueError("Wheel set differs from complete runtime lock")
    return "".join(f"{name}=={version} --hash=sha256:{digest}\n" for name, (version, digest) in sorted(resolved.items()))


def validate_audit(pins, audit):
    if not isinstance(audit, dict) or not isinstance(audit.get("dependencies"), list):
        raise ValueError("Invalid advisory scanner report")
    seen = set()
    vulnerabilities = []
    for item in audit["dependencies"]:
        name = canonical(item["name"])
        if name in seen or name not in pins or item.get("version") != pins[name][0]:
            raise ValueError("Audit does not match locked distribution versions")
        if "skip_reason" in item or not isinstance(item.get("vulns"), list):
            raise ValueError("Advisory scan is incomplete")
        seen.add(name)
        vulnerabilities.extend({"package": name, "id": vuln["id"]} for vuln in item["vulns"])
    if seen != pins.keys():
        raise ValueError("Advisory scan missed locked distributions")
    return {"package_count": len(seen), "known_vulnerabilities": vulnerabilities,
            "status": "blocked" if vulnerabilities else "clean_known_advisories",
            "independent_security_review": "pending"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lock", type=Path)
    sub = parser.add_subparsers(dest="action", required=True)
    wheels = sub.add_parser("wheels")
    wheels.add_argument("directory", type=Path)
    wheels.add_argument("--require-committed-hashes", action="store_true")
    audit = sub.add_parser("audit")
    audit.add_argument("report", type=Path)
    args = parser.parse_args()
    pins = parse_lock(args.lock)
    if args.action == "wheels":
        if args.require_committed_hashes and any(not digest for _, digest in pins.values()):
            raise ValueError("Missing committed wheel hashes")
        print(wheel_lock(pins, args.directory), end="")
    else:
        result = validate_audit(pins, json.loads(args.report.read_text()))
        print(json.dumps(result, indent=2, sort_keys=True))
        if result["known_vulnerabilities"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
