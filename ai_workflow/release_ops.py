"""Local private release packaging, verified installation and reversible activation.

Neither this module nor the service provisions infrastructure. Host credentials
are not packaged. An operator must obtain the archive hash from trusted CI.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import tempfile
import zipfile
from .release_identity import ROOT, SNAPSHOT, REQUIREMENTS, LOCK, file_hashes, runtime_identity, sha256

META="release.json"
FORMAT=1
MAX_BYTES=16*1024*1024

def _commit(value):
    if not isinstance(value,str) or not re.fullmatch(r"[a-f0-9]{40}",value):
        raise ValueError("Expected exact 40-character commit")
    return value

def _digest(value):
    if not isinstance(value,str) or not re.fullmatch(r"[a-f0-9]{64}",value):
        raise ValueError("Expected SHA-256 digest")
    return value

def _valid_path(path):
    return path in (SNAPSHOT,REQUIREMENTS,LOCK) or bool(re.fullmatch(r"ai_workflow/[A-Za-z_][A-Za-z0-9_]*\.py",path))

def package(root, commit, output):
    root,output=Path(root),Path(output)
    commit=_commit(commit)
    hashes=file_hashes(root)
    manifest={"format":FORMAT,"commit":commit,"runtime_sha256":runtime_identity(hashes),
              "snapshot_sha256":hashes[SNAPSHOT],"files":hashes,"scope":"local_private_candidate"}
    if output.exists():
        raise ValueError("Refusing to overwrite an existing archive")
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        def add(name,data):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16
            z.writestr(info,data)
        for path,digest in hashes.items():
            raw=(root/path).read_bytes()
            if sha256(raw)!=digest:raise ValueError("Runtime changed while packaging")
            add(path,raw)
        add(META,json.dumps(manifest,sort_keys=True,indent=2).encode()+b"\n")
    return {**manifest,"archive_sha256":sha256(output.read_bytes())}

def inspect_archive(archive, expected_sha):
    archive=Path(archive)
    if archive.stat().st_size>MAX_BYTES or sha256(archive.read_bytes())!=_digest(expected_sha):
        raise ValueError("Archive hash or size mismatch")
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist()
        names=[i.filename for i in entries]
        if len(entries)>100 or len(names)!=len(set(names)) or sum(i.file_size for i in entries)>MAX_BYTES:
            raise ValueError("Unsafe archive size or duplicate member")
        if META not in names or any(n!=META and not _valid_path(n) for n in names):
            raise ValueError("Unexpected archive member")
        # No symlinks or directories; extract only validated byte contents.
        if any(i.is_dir() or (i.external_attr>>16)&0o170000 not in (0,0o100000) for i in entries):
            raise ValueError("Unsafe archive member type")
        manifest=json.loads(z.read(META))
        if (set(manifest)!={"format","commit","runtime_sha256","snapshot_sha256","files","scope"}
            or manifest["format"]!=FORMAT or manifest["scope"]!="local_private_candidate"):
            raise ValueError("Unsupported release manifest")
        _commit(manifest["commit"])
        hashes=manifest["files"]
        if not isinstance(hashes,dict) or set(hashes)!=set(names)-{META} or not {SNAPSHOT,REQUIREMENTS,"ai_workflow/engine.py","ai_workflow/mcp_server.py","ai_workflow/private_http.py"}.issubset(hashes):
            raise ValueError("Incomplete or unexpected runtime")
        if runtime_identity(hashes)!=manifest["runtime_sha256"] or hashes[SNAPSHOT]!=manifest["snapshot_sha256"]:
            raise ValueError("Release identity mismatch")
        blobs={n:z.read(n) for n in hashes}
        if any(sha256(data)!=_digest(hashes[n]) for n,data in blobs.items()):
            raise ValueError("Runtime member hash mismatch")
        return manifest,blobs

def install(archive,expected_sha,directory):
    manifest,blobs=inspect_archive(archive,expected_sha)
    directory=Path(directory).resolve()
    releases=directory/"releases"
    if releases.is_symlink():raise ValueError("Unsafe releases directory")
    releases.mkdir(parents=True,exist_ok=True,mode=0o700)
    target=releases/manifest["commit"]
    if target.exists() or target.is_symlink():
        raise ValueError("Release already exists; no overwrite")
    with tempfile.TemporaryDirectory(dir=releases,prefix=".incoming-") as temp:
        candidate=Path(temp)/"release"
        candidate.mkdir(mode=0o700)
        for name,raw in blobs.items():
            dest=candidate/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(raw)
        (candidate/META).write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
        verify_installed(candidate)
        candidate.rename(target)
    return manifest

def verify_installed(path):
    path=Path(path)
    if path.is_symlink() or (path/META).is_symlink():
        raise ValueError("Unsafe installed release")
    manifest=json.loads((path/META).read_text())
    _commit(manifest["commit"])
    hashes=file_hashes(path)
    if (manifest["format"]!=FORMAT or manifest["scope"]!="local_private_candidate"
        or hashes!=manifest["files"] or runtime_identity(hashes)!=manifest["runtime_sha256"]
        or hashes[SNAPSHOT]!=manifest["snapshot_sha256"]):
        raise ValueError("Installed runtime hash mismatch")
    return manifest

def _pointer(directory,name):
    p=directory/name
    if not p.is_symlink():
        if p.exists():raise ValueError("Unsafe release pointer")
        return None
    target=os.readlink(p)
    match=re.fullmatch(r"releases/([a-f0-9]{40})",target)
    if not match:raise ValueError("Unsafe release pointer target")
    return match[1]

def _set_pointer(directory,name,commit):
    commit=_commit(commit)
    # Private operator directory; same-filesystem atomic replace.
    with tempfile.TemporaryDirectory(dir=directory,prefix=".pointer-") as temp:
        p=Path(temp)/name
        p.symlink_to("releases/"+commit)
        os.replace(p,directory/name)

def activate(directory, commit):
    directory=Path(directory).resolve()
    commit=_commit(commit)
    if (directory/"releases").is_symlink():raise ValueError("Unsafe releases directory")
    manifest=verify_installed(directory/"releases"/commit)
    if manifest["commit"]!=commit:raise ValueError("Release directory identity mismatch")
    current=_pointer(directory,"current")
    previous=_pointer(directory,"previous")
    if current==commit:return {"current":commit,"previous":previous,"changed":False}
    if current:
        previous_manifest=verify_installed(directory/"releases"/current)
        if previous_manifest["commit"]!=current:raise ValueError("Previous identity mismatch")
        _set_pointer(directory,"previous",current)
    _set_pointer(directory,"current",commit)
    return {"current":commit,"previous":current,"changed":True}

def rollback(directory):
    directory=Path(directory).resolve()
    previous=_pointer(directory,"previous")
    if previous is None:raise ValueError("No previous release")
    return activate(directory, previous)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    p=sub.add_parser("package");p.add_argument("--root",type=Path,default=ROOT);p.add_argument("--commit",required=True);p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("install");p.add_argument("archive",type=Path);p.add_argument("--sha256",required=True);p.add_argument("--directory",type=Path,required=True)
    p=sub.add_parser("activate");p.add_argument("--directory",type=Path,required=True);p.add_argument("--commit",required=True)
    p=sub.add_parser("rollback");p.add_argument("--directory",type=Path,required=True)
    p=sub.add_parser("verify");p.add_argument("path",type=Path)
    a=parser.parse_args()
    if a.action=="package":result=package(a.root,a.commit,a.output)
    elif a.action=="install":result=install(a.archive,a.sha256,a.directory)
    elif a.action=="activate":result=activate(a.directory,a.commit)
    elif a.action=="rollback":result=rollback(a.directory)
    else:result=verify_installed(a.path)
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=="__main__":main()
