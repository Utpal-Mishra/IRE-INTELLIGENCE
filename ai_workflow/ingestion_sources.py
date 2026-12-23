"""Private metadata-only RSS/Atom discovery. Explicit local rights grant required."""
from __future__ import annotations

import hashlib
import http.client
import ipaddress
import json
import re
import socket
import ssl
import time
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, urlunsplit

MAX_FEED = 512 * 1024
MAX_ITEMS = 100
# Discovery entry points, not approved feeds. No rights inference from public access.
DISCOVERY = (
    {"id": "ida", "publisher": "IDA Ireland", "page": "https://www.idaireland.com/latest-news/press-release", "hosts": ("www.idaireland.com", "idaireland.com"), "group": "ida"},
    {"id": "dete", "publisher": "Department of Enterprise, Tourism and Employment", "page": "https://www.enterprise.gov.ie/en/news-and-events/", "hosts": ("www.enterprise.gov.ie", "enterprise.gov.ie"), "group": "irish-government"},
    {"id": "cso", "publisher": "Central Statistics Office", "page": "https://www.cso.ie/en/releasesandpublications/", "hosts": ("www.cso.ie", "cso.ie"), "group": "cso"},
    {"id": "eurostat", "publisher": "Eurostat", "page": "https://ec.europa.eu/eurostat/web/rss", "hosts": ("ec.europa.eu",), "group": "eu-commission"},
    {"id": "ec-trade", "publisher": "European Commission: Trade", "page": "https://policy.trade.ec.europa.eu/news_en", "hosts": ("policy.trade.ec.europa.eu", "ec.europa.eu"), "group": "eu-commission"},
)
CATALOG = {s["id"]: s for s in DISCOVERY}
ATOM = "{http://www.w3.org/2005/Atom}"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def text(value, maximum=300):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError("Invalid metadata text")
    return " ".join(value.split())


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Expected explicit ISO calendar date")
    return date.fromisoformat(value)


def utcnow():
    return datetime.now(timezone.utc)


def safe_url(value, hosts, *, feed=False):
    if not isinstance(value, str) or len(value) > 2048 or not value.isascii() or any(ord(c) <= 32 or ord(c) == 127 for c in value) or "\\" in value:
        raise ValueError("Unsafe URL")
    u = urlsplit(value)
    if (u.scheme != "https" or u.hostname not in hosts or u.netloc != u.hostname
            or u.username is not None or not u.path.startswith("/") or (feed and u.fragment)):
        raise ValueError("URL outside exact HTTPS source hosts")
    # Keep path and query verbatim. Dropping only fragment avoids merging distinct articles.
    return urlunsplit((u.scheme, u.netloc, u.path, u.query, ""))


def registry(raw, *, today=None, catalog=None):
    """Validate exact endpoints and operator-supplied, time-bounded metadata grants.
    A recorded grant is an operator attestation, not a legal determination.
    Unreviewed sources may be listed, but no feed bytes may be fetched or parsed.
    """
    today = today or utcnow().date()
    catalog = CATALOG if catalog is None else catalog
    if not isinstance(raw, dict) or set(raw) != {"version", "sources"} or type(raw["version"]) is not int or raw["version"] != 1 or not isinstance(raw["sources"], list) or len(raw["sources"]) > len(catalog):
        raise ValueError("Invalid source registry")
    result = {}
    for entry in raw["sources"]:
        if not isinstance(entry, dict) or set(entry) != {"id", "feed_url", "rights"}:
            raise ValueError("Invalid source entry")
        sid = entry["id"]
        if not isinstance(sid, str) or sid not in catalog or sid in result:
            raise ValueError("Unknown or duplicate source")
        source = catalog[sid]
        url = entry["feed_url"]
        if url is not None:
            url = safe_url(url, source["hosts"], feed=True)
            if url != entry["feed_url"]:
                raise ValueError("Noncanonical endpoint")
        grant = entry["rights"]
        active = False
        if grant is not None:
            if not isinstance(grant, dict) or set(grant) != {"reviewer", "reference", "reviewed_on", "expires_on", "scope"} or grant["scope"] != "private_headline_link_dates":
                raise ValueError("Invalid or excessive rights scope")
            text(grant["reviewer"], 120)
            text(grant["reference"], 500)
            start, end = day(grant["reviewed_on"]), day(grant["expires_on"])
            if not start <= end or url is None:
                raise ValueError("Invalid rights dates or missing endpoint")
            active = start <= today <= end
        stamp = digest({"source": source, "feed_url": url, "rights": grant})
        result[sid] = {**source, "feed_url": url, "rights": grant, "active": active, "grant_sha256": stamp,
                       "rights_status": "operator_attested_active" if active else "unapproved_or_expired"}
    return result


def require_active(source):
    if not source["active"] or source["rights"] is None or not source["feed_url"] or not day(source["rights"]["reviewed_on"]) <= utcnow().date() <= day(source["rights"]["expires_on"]):
        raise ValueError("Source-specific active metadata rights required")


def _stamp(value):
    if not value:
        return None
    value = value.strip()
    try:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            return None
        return dt.astimezone(timezone.utc).isoformat()
    except (ValueError, TypeError, OverflowError):
        return None


def _one(parent, tag):
    matches = parent.findall(tag)
    if len(matches) > 1:
        raise ValueError("Duplicate feed metadata field")
    return matches[0] if matches else None


def _plain(parent, tag):
    node = _one(parent, tag)
    if node is None:
        return None
    if len(node):
        raise ValueError("Nested markup in metadata")
    return node.text


def parse_feed(source, raw):
    require_active(source)
    if not isinstance(raw, bytes) or len(raw) > MAX_FEED:
        raise ValueError("Feed exceeds byte limit")
    # Reject alternate encodings and entity declarations before parsing.
    xml = raw.decode("utf-8-sig", errors="strict")
    if "\x00" in xml or re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", xml, re.I) or re.search(r"<\?xml[^?]*encoding\s*=\s*['\"](?!utf-8['\"])", xml, re.I):
        raise ValueError("Unsupported or unsafe XML")
    root = ET.fromstring(xml)
    if root.tag == "rss":
        channel = _one(root, "channel")
        if channel is None:
            raise ValueError("RSS channel missing")
        items, atom = channel.findall("item"), False
    elif root.tag == ATOM + "feed":
        items, atom = root.findall(ATOM + "entry"), True
    else:
        raise ValueError("Only RSS 2.x and Atom are supported")
    if len(items) > MAX_ITEMS:
        raise ValueError("Feed exceeds item limit")
    parsed = {}
    rejected = 0
    for item in items:
        try:
            prefix = ATOM if atom else ""
            title = text(_plain(item, prefix + "title"), 400)
            if atom:
                links = [n.get("href") for n in item.findall(ATOM + "link") if n.get("rel", "alternate") == "alternate"]
                if len(links) != 1:
                    raise ValueError("Ambiguous article link")
                link = links[0]
                published, updated = _stamp(_plain(item, ATOM + "published")), _stamp(_plain(item, ATOM + "updated"))
            else:
                link = _plain(item, "link")
                published, updated = _stamp(_plain(item, "pubDate")), None
            url = safe_url(link, source["hosts"])
            content = {"title": title, "url": url, "published_at": published, "updated_at": updated}
        except (ValueError, TypeError):
            rejected += 1
            continue
        if url in parsed and parsed[url] != content:
            raise ValueError("Conflicting entries for same URL in one feed")
        parsed[url] = content
    return list(parsed.values()), rejected


def fetch_feed(source, *, timeout=10):
    """Opt-in direct HTTPS; fixed reviewed endpoint, public IP pinned for TLS.
    No credentials, proxy, redirects, cookies, compression, or article fetching.
    """
    require_active(source)
    u = urlsplit(source["feed_url"])
    deadline = time.monotonic() + timeout
    addresses = sorted({row[4][0] for row in socket.getaddrinfo(u.hostname, 443, type=socket.SOCK_STREAM)})
    if not addresses or any(not ipaddress.ip_address(ip).is_global or ipaddress.ip_address(ip).is_multicast for ip in addresses):
        raise ValueError("DNS returned a non-public address")
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("DNS budget exceeded")

    class Pinned(http.client.HTTPSConnection):
        def connect(self):
            raw = socket.create_connection((addresses[0], 443), timeout=self.timeout)
            try:
                self.sock = self._context.wrap_socket(raw, server_hostname=self.host)
            except BaseException:
                raw.close()
                raise

    conn = Pinned(u.hostname, timeout=remaining, context=ssl.create_default_context())
    try:
        conn.request("GET", u.path + ("?" + u.query if u.query else ""), headers={
            "User-Agent": "IRE-INTELLIGENCE-Private-Review/0.28",
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml",
            "Accept-Encoding": "identity", "Connection": "close"})
        response = conn.getresponse()
        if response.status != 200 or response.getheader("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Feed request rejected; redirects not followed")
        typ = response.getheader("Content-Type", "").split(";", 1)[0].strip().lower()
        if typ not in {"application/rss+xml", "application/atom+xml", "application/xml", "text/xml"}:
            raise ValueError("Unsupported feed content type")
        length = response.getheader("Content-Length")
        if length is not None and (not length.isdecimal() or int(length) > MAX_FEED):
            raise ValueError("Feed exceeds byte limit")
        body = bytearray()
        while True:
            if time.monotonic() > deadline:
                raise TimeoutError("Feed read budget exceeded")
            part = response.read1(min(65536, MAX_FEED + 1 - len(body)))
            if not part:
                break
            body.extend(part)
            if len(body) > MAX_FEED:
                raise ValueError("Feed exceeds byte limit")
        return bytes(body)
    finally:
        conn.close()
