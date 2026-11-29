"""Find and download public-domain images from Wikimedia Commons.

    python commons.py search "dancing plague 1518" [--limit 20]
    python commons.py fetch DEST_DIR "File:One.jpg" "File:Two.jpg" ...

`search` lists matching files with their licence. `fetch` downloads each file
(scaled to at most 1600px wide) into DEST_DIR, refuses anything that is not
public domain or CC0, and appends the source and licence to DEST_DIR/CREDITS.txt.
"""

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "UntoldArchiveBot/1.0 (educational history shorts)"
FREE = re.compile(r"public domain|^pd|cc0|no restrictions", re.I)


def _get(params, binary=False, url=None):
    req = urllib.request.Request(url or API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if binary and data[:15].lower().startswith((b"<!doctype", b"<html")):
                raise OSError("rate limited")
            return data if binary else json.loads(data)
        except Exception:
            time.sleep(15 * (attempt + 1))
    raise OSError(f"could not fetch {url or params}")


def _info(titles):
    d = _get({"action": "query", "titles": "|".join(titles), "prop": "imageinfo",
              "iiprop": "url|size|extmetadata", "iiurlwidth": 1280, "format": "json"})
    out = {}
    for p in d["query"]["pages"].values():
        if "imageinfo" not in p:
            continue
        i = p["imageinfo"][0]
        m = i.get("extmetadata", {})
        out[p["title"]] = {
            "url": i.get("thumburl") or i["url"],
            "page": i.get("descriptionurl", ""),
            "w": i["width"], "h": i["height"],
            "license": re.sub("<[^>]+>", "", m.get("LicenseShortName", {}).get("value", "?")),
            "artist": re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "unknown")).strip()[:80],
        }
    return out


def search(query, limit=20):
    d = _get({"action": "query", "list": "search", "srsearch": query, "srnamespace": 6,
              "srlimit": limit, "format": "json"})
    titles = [s["title"] for s in d["query"]["search"]]
    info = _info(titles) if titles else {}
    for t in titles:
        i = info.get(t)
        if i:
            ok = "OK " if FREE.search(i["license"]) else "-- "
            print(f"{ok}{i['w']}x{i['h']}  {i['license'][:22]:22}  {t}")


def category(name, limit=60):
    d = _get({"action": "query", "list": "categorymembers", "cmtitle": f"Category:{name}",
              "cmtype": "file", "cmlimit": limit, "format": "json"})
    titles = [m["title"] for m in d["query"]["categorymembers"]]
    info = {}
    for i in range(0, len(titles), 20):
        time.sleep(1)
        info.update(_info(titles[i:i + 20]))
    for t in titles:
        i = info.get(t)
        if i and FREE.search(i["license"]) and not t.lower().endswith((".pdf", ".djvu", ".svg", ".tif", ".tiff", ".webm", ".ogg")):
            print(f"{i['w']}x{i['h']}  {t}")


def fetch(dest, titles):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    info = _info(titles)
    credits = []
    for n, t in enumerate(titles, 1):
        i = info.get(t)
        if not i:
            print(f"missing: {t}")
            continue
        if not FREE.search(i["license"]):
            print(f"skipped (licence {i['license']}): {t}")
            continue
        ext = Path(urllib.parse.urlparse(i["url"]).path).suffix.lower() or ".jpg"
        if ext not in (".jpg", ".jpeg", ".png"):
            ext = ".jpg"
        name = f"img{n:02d}{ext}"
        if not (dest / name).exists():
            try:
                (dest / name).write_bytes(_get(None, binary=True, url=i["url"]))
            except OSError:
                print(f"failed: {t}")
                continue
            print(f"saved {name}  {t}")
            time.sleep(6)
        credits.append(f"{name}: {t} | {i['artist']} | {i['license']} | {i['page']}")
    (dest / "CREDITS.txt").write_text("\n".join(credits) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "search":
        limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 20
        search(sys.argv[2], limit)
    elif sys.argv[1] == "cat":
        category(sys.argv[2])
    else:
        fetch(sys.argv[2], sys.argv[3:])
