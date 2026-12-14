"""Acquire source-attributed logos locally; never fabricate artwork or hotlink at runtime."""
import argparse, base64, hashlib, io, json, pathlib, re, time, urllib.request, xml.etree.ElementTree as ET
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
FOLDER = ROOT / "assets" / "logos"
USER_AGENT = "IRE-INTELLIGENCE independent research (https://github.com/Utpal-Mishra/IRE-INTELLIGENCE)"
def verify(data, file):
    if not 30 < len(data) < 3_000_000:
        raise ValueError("Unexpected logo size")
    if file.endswith(".png"):
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Not a PNG")
        return
    root = ET.fromstring(data)
    if root.tag.split("}")[-1] != "svg":
        raise ValueError("Not an SVG")
    for node in root.iter():
        tag = node.tag.split("}")[-1].lower()
        if tag in {"script", "foreignobject", "iframe", "animate", "set"}:
            raise ValueError("Active SVG content")
        for key, value in node.attrib.items():
            local = key.split("}")[-1].lower()
            if local.startswith("on"):
                raise ValueError("SVG event handler")
            if local == "href" and tag in {"use", "image", "a", "feimage", "script"} and not value.startswith("#"):
                raise ValueError("External SVG link")
def fetch(url, file):
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=15) as response:
                data = response.read(3_000_001)
            if file.endswith('.png'):
                with Image.open(io.BytesIO(data)) as original:
                    image = original.convert('RGBA')
                    image.thumbnail((600, 240), Image.Resampling.LANCZOS)
                    output = io.BytesIO()
                    image.save(output, format='PNG', optimize=True)
                    data = output.getvalue()
            verify(data, file)
            return data
        except Exception as exc:
            last = exc
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    raise last
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--emit", action="store_true", help="Emit chunked assets for repository persistence")
    args = parser.parse_args()
    credits = json.loads((FOLDER / "credits.json").read_text())
    report = []
    for record in credits["records"]:
        file = record["file"]
        path = FOLDER / file
        data = None
        actual = None
        errors = []
        if path.exists():
            try:
                data = path.read_bytes()
                verify(data, file)
                actual = "repository"
            except Exception:
                data = None
        if data is None:
            urls = record["urls"] + [r["url"] for r in record.get("fallback", [])]
            for url in urls:
                try:
                    data = fetch(url, file)
                    path.write_bytes(data)
                    actual = url
                    break
                except Exception as exc:
                    errors.append(str(exc))
        if data is None:
            if path.exists():
                path.unlink()
            report.append({"file": file, "status": "fallback_text", "errors": errors})
            print("Logo unavailable:", file, errors, flush=True)
            continue
        sha = hashlib.sha256(data).hexdigest()
        report.append({"file":file, "status":"ready", "bytes":len(data), "sha256":sha, "retrieval":actual})
        print("Logo verified:", file, len(data), sha, flush=True)
        if args.emit:
            value = base64.b64encode(data).decode("ascii")
            chunks = [value[i:i+1800] for i in range(0,len(value),1800)]
            for i, chunk in enumerate(chunks):
                print(f"LOGO_BLOB {file} {i} {len(chunks)} {chunk}", flush=True)
    (FOLDER / "acquisition.json").write_text(json.dumps(report,indent=2)+"\n")
    print("LOGO_REPORT "+json.dumps(report,separators=(",",":")), flush=True)
    if any(r["status"] != "ready" for r in report):
        raise SystemExit("Logo acquisition incomplete; do not publish a regressed ticker.")
if __name__ == "__main__":
    main()
