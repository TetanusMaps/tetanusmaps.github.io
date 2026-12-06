#!/usr/bin/env python3
"""Pull the newest official Rust news post from Facepunch's RSS feed.

Writes data/rust-news.json (title, short summary, URL, date, tag). Only the
text fields are stored — no Facepunch images. The file is rewritten only when
the news content changes, so hourly checks do not create empty commits.

Env/flags:
  --out PATH          default data/rust-news.json
  --feed URL          default https://rust.facepunch.com/rss/news
  --force             ignore the one-hour freshness window
  --max-age SECONDS   skip the fetch if the existing file is younger (default 3600)
"""
import argparse, html, json, os, re, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEED = "https://rust.facepunch.com/rss/news"
UA = "TETANUS-news/1.0 (https://tetanusmaps.github.io/; official Facepunch RSS)"
ALLOWED_PREFIXES = ("https://rust.facepunch.com/", "https://www.facepunch.com/")
CONTENT_KEYS = ("title", "summary", "url", "published", "date_label", "tag", "source")


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def clean_text(raw, limit):
    text = html.unescape(raw or "")
    text = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", text)
    text = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", text)
    text = re.sub(r"(?is)<img[^>]*>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > limit:
        cut = text[:limit].rsplit(" ", 1)[0]
        text = (cut or text[:limit]).rstrip(".,;:") + "…"
    return text


def load_existing(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def parse_feed(body):
    root = ET.fromstring(body)
    item = root.find(".//item")
    if item is None:
        raise ValueError("RSS feed has no items")
    title = clean_text(item.findtext("title") or "", 80)
    url = (item.findtext("link") or item.findtext("guid") or "").strip()
    if not title:
        raise ValueError("Latest item has no title")
    if not any(url.startswith(p) for p in ALLOWED_PREFIXES):
        raise ValueError("Latest item URL is not on rust.facepunch.com")
    # Normalize article links (feed sometimes omits a trailing slash)
    if not url.endswith("/"):
        url = url + "/"
    pub_raw = (item.findtext("pubDate") or "").strip()
    try:
        pub = parsedate_to_datetime(pub_raw)
        if pub.tzinfo is None:
            pub = pub.replace(tzinfo=timezone.utc)
        pub = pub.astimezone(timezone.utc)
    except Exception as e:
        raise ValueError(f"Could not parse pubDate {pub_raw!r}: {e}")
    date_label = pub.strftime("%A, %B ") + str(pub.day) + pub.strftime(", %Y")
    summary = clean_text(item.findtext("description") or "", 280)
    if not summary:
        summary = "Read the official Facepunch Rust update."
    return {
        "title": title,
        "summary": summary,
        "url": url,
        "published": pub.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "date_label": date_label,
        "tag": "DEVBLOG",
        "source": FEED,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/rust-news.json")
    ap.add_argument("--feed", default=FEED)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--max-age", type=int, default=3600)
    a = ap.parse_args()

    existing = load_existing(a.out)
    if not a.force and existing.get("fetched"):
        try:
            fetched = datetime.strptime(existing["fetched"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            age = (datetime.now(timezone.utc) - fetched).total_seconds()
            if age < a.max_age:
                print(f"Rust news file is {int(age)}s old; skipping (hourly at most).")
                return
        except Exception:
            pass

    req = urllib.request.Request(a.feed, headers={"User-Agent": UA, "Accept": "application/rss+xml,application/xml,text/xml"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            if r.status >= 400:
                raise RuntimeError(f"HTTP {r.status}")
            body = r.read(400_000)
    except Exception as e:
        print(f"::warning::Could not fetch official Rust news ({type(e).__name__}: {e}). Leaving the existing file alone.")
        return

    try:
        news = parse_feed(body)
    except Exception as e:
        print(f"::warning::Could not parse official Rust news ({e}). Leaving the existing file alone.")
        return

    if all(existing.get(k) == news.get(k) for k in CONTENT_KEYS):
        print(f"Rust news unchanged: {news['title']} ({news['date_label']}).")
        return

    news["fetched"] = now_iso()
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    tmp = a.out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(news, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, a.out)
    print(f"Wrote {a.out}: {news['title']} — {news['date_label']}")


if __name__ == "__main__":
    main()
