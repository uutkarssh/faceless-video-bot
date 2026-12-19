"""Fetch media for a reel, in licence-friendly order, and 9:16-crop it for the 1080x1920 frame.

  usage: python3 tools/fetch_media.py [work/<slug>/media_spec.json]
  env (optional): PEXELS_API_KEY, PIXABAY_API_KEY
  spec: [{"id": "eniac", "kind": "photo", "commons": ["ENIAC ..."], "openverse": "...",
          "pexels": "eniac computer", "pixabay": "computer room", "pollinations": "prompt...",
          "video": false, "pexelsVideo": "server room", "pixabayVideo": "server"}]

  Sources, tried in order: 1) Wikimedia Commons  2) Openverse  3) Pexels  4) Pixabay  5) Pollinations.ai
  Only free licences (PD / CC0 / CC-BY / CC-BY-SA) from Commons+Openverse; stock is free for use with credit.
  Every request failure prints the exact HTTP status + error text and moves to the next source —
  one failing source NEVER stops the pipeline.

  Outputs: public/reels/<slug>/img/<id>.jpg (1080x1920 9:16), public/reels/<slug>/vid/<id>.mp4,
           public/reels/<slug>/media.json (the credit sheet; cached assets are skipped on re-run).
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config.json").read_text())
SLUG = CFG["slug"]
PUB = ROOT / "public" / "reels" / SLUG
UA = {"User-Agent": "faceless-video-bot/1.0 (educational shorts; contact via github.com/uutkarssh)"}
BAD_LIC = ("fair use", "non-free", "non commercial", "noncommercial", "nc)", "-nc")
OK_HINT = ("public domain", "pd", "cc0", "cc by", "cc-by", "creative commons")


def log(msg: str) -> None:
    print(msg, flush=True)


def http_get(url: str, headers: dict | None = None, timeout: int = 60) -> requests.Response:
    h = dict(UA)
    if headers:
        h.update(headers)
    return requests.get(url, headers=h, timeout=timeout)


def commons_imageinfo(title: str) -> dict | None:
    """licence + author + urls for one exact Commons file title"""
    q = urllib.parse.quote(title.replace(" ", "_"))
    url = (f"https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo"
           f"&iiprop=url|size|extmetadata&iiurlwidth=1440&titles={q}")
    r = http_get(url, timeout=30)
    if r.status_code != 200:
        log(f"  commons info HTTP {r.status_code}: {r.text[:160]}")
        return None
    for p in r.json().get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not ii:
            return None
        meta = ii.get("extmetadata", {})
        lic = str((meta.get("LicenseShortName") or {}).get("value") or (meta.get("UsageTerms") or {}).get("value") or "")
        artist = re.sub(r"<[^>]+>", "", str((meta.get("Artist") or {}).get("value") or "unknown")).strip() or "unknown"
        return {"url": ii.get("thumburl") or ii.get("url"), "page": ii.get("descriptionurl") or "",
                "license": lic or "see Commons file page", "author": artist[:60]}
    return None


def _wiki_get(url: str, label: str) -> dict | None:
    """one Wikipedia API call, spaced out and with long backoffs (the API throttles bursts)"""
    import os
    import time
    time.sleep(float(os.environ.get("MEDIA_API_DELAY", "4")))  # politeness: space the calls out
    for attempt in range(3):
        r = http_get(url, timeout=40)
        if r.status_code == 200:
            return r.json()
        wait = 20 * (attempt + 1)
        log(f"  {label} HTTP {r.status_code} (attempt {attempt + 1}) — retry in {wait}s")
        time.sleep(wait)
    return None


def wiki_files(article: str, pick: str = "") -> list[dict]:
    """usable free-licence images of one Wikipedia article (one generator=images call):
    big jpeg/png/webp photos only; icons, logos, maps and drawings filtered out;
    files whose name matches the asset's `pick` hint come first, biggest next."""
    a = urllib.parse.quote(article.replace(" ", "_"))
    d = _wiki_get(f"https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1&generator=images&prop=imageinfo"
                  f"&iiprop=url|size|mime|extmetadata&iiurlwidth=1440&gimlimit=40&titles={a}", f"images '{article}'")
    if not d:
        return []
    out: list[dict] = []
    for p in d.get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not ii:
            continue
        fn = p.get("title", "")
        mime = ii.get("mime") or ""
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue  # skip svg drawings, logos
        w, h = ii.get("width") or 0, ii.get("height") or 0
        if w < 500 or h < 400:
            continue
        low = fn.lower()
        if any(b in low for b in ("logo", "icon", "commons-", "wiki", "symbol", "flag", "ambox", "padlock",
                                  "question", "folder", "speaker", "map_of", "locator", "coat_of", "signature", "chart", "diagram", "block")):
            continue
        meta = ii.get("extmetadata", {})
        lic = str((meta.get("LicenseShortName") or {}).get("value") or (meta.get("UsageTerms") or {}).get("value") or "")
        lic_l = lic.lower()
        if any(b in lic_l for b in BAD_LIC):
            continue
        artist = re.sub(r"<[^>]+>", "", str((meta.get("Artist") or {}).get("value") or "unknown")).strip() or "unknown"
        out.append({"url": ii.get("thumburl") or ii.get("url"), "page": ii.get("descriptionurl") or "",
                    "license": lic or "see Commons file page", "author": artist[:60],
                    "area": w * h, "pick": bool(pick and re.search(pick, fn, re.I))})
    out.sort(key=lambda x: (x["pick"], x["area"]), reverse=True)
    return out


def commons_search(query: str) -> list[dict]:
    """Commons files for a query, with licence + author, best-first."""
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&list=search"
           f"&srnamespace=6&srlimit=8&srsearch={urllib.parse.quote(query)}")
    r = http_get(url, timeout=30)
    if r.status_code != 200:
        log(f"  commons search HTTP {r.status_code}: {r.text[:160]}")
        return []
    titles = [x["title"] for x in r.json().get("query", {}).get("search", [])]
    if not titles:
        return []
    q = urllib.parse.quote("|".join(titles))
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo"
           f"&iiprop=url|size|extmetadata&iiurlwidth=1440&titles={q}")
    r = http_get(url, timeout=30)
    if r.status_code != 200:
        log(f"  commons info HTTP {r.status_code}: {r.text[:160]}")
        return []
    out = []
    for p in r.json().get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not ii:
            continue
        meta = ii.get("extmetadata", {})
        lic = str((meta.get("LicenseShortName") or {}).get("value") or (meta.get("UsageTerms") or {}).get("value") or "")
        lic_l = lic.lower()
        if any(b in lic_l for b in BAD_LIC) or (lic and not any(h in lic_l for h in OK_HINT)):
            continue  # not clearly free
        artist = re.sub(r"<[^>]+>", "", str((meta.get("Artist") or {}).get("value") or "unknown")).strip() or "unknown"
        artist = artist[:60]
        img = ii.get("thumburl") or ii.get("url")
        if not img:
            continue
        out.append({"url": img, "page": ii.get("descriptionurl") or "", "license": lic or "unspecified (Commons)",
                    "author": artist})
    return out


def openverse_search(query: str) -> list[dict]:
    try:
        r = http_get(f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(query)}&page_size=5&license_type=commercial,modification", timeout=30)
        if r.status_code != 200:
            log(f"  openverse HTTP {r.status_code}: {r.text[:160]}")
            return []
        out = []
        for x in r.json().get("results", []):
            out.append({"url": x.get("url"), "page": x.get("foreign_landing_url"),
                        "license": f"{x.get('license','')} {x.get('license_version','')}".strip(), "author": x.get("creator") or "unknown"})
        return [x for x in out if x["url"]]
    except Exception as e:  # noqa: BLE001
        log(f"  openverse error: {e}")
        return []


def pexels_photo(query: str) -> list[dict]:
    key = os.environ.get("PEXELS_API_KEY", "")
    if not key:
        log("  pexels: no PEXELS_API_KEY set, skipping")
        return []
    r = http_get(f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&orientation=portrait&per_page=1",
                 headers={"Authorization": key}, timeout=30)
    if r.status_code != 200:
        log(f"  pexels HTTP {r.status_code}: {r.text[:160]}")
        return []
    hits = r.json().get("photos", [])
    if not hits:
        return []
    p = hits[0]
    return [{"url": p["src"].get("large2x") or p["src"].get("large"), "page": p["url"],
             "license": "Pexels License (free, credit appreciated)", "author": p["photographer"]}]


def pixabay_photo(query: str) -> list[dict]:
    key = os.environ.get("PIXABAY_API_KEY", "")
    if not key:
        log("  pixabay: no PIXABAY_API_KEY set, skipping")
        return []
    r = http_get(f"https://pixabay.com/api/?key={key}&q={urllib.parse.quote(query)}&image_type=photo&orientation=vertical&per_page=3", timeout=30)
    if r.status_code != 200:
        log(f"  pixabay HTTP {r.status_code}: {r.text[:160]}")
        return []
    hits = r.json().get("hits", [])
    if not hits:
        return []
    p = hits[0]
    return [{"url": p.get("largeImageURL") or p.get("webformatURL"), "page": p.get("pageURL"),
             "license": "Pixabay Content License (free, no attribution required)", "author": p.get("user", "unknown")}]


def pexels_video(query: str) -> list[dict]:
    key = os.environ.get("PEXELS_API_KEY", "")
    if not key:
        return []
    r = http_get(f"https://api.pexels.com/videos/search?query={urllib.parse.quote(query)}&orientation=portrait&per_page=1",
                 headers={"Authorization": key}, timeout=30)
    if r.status_code != 200:
        log(f"  pexels video HTTP {r.status_code}: {r.text[:160]}")
        return []
    vids = r.json().get("videos", [])
    if not vids:
        return []
    v = vids[0]
    files = sorted([f for f in v.get("video_files", []) if f.get("width", 0) >= 720 and f.get("height", 0) >= 1280],
                   key=lambda f: f.get("width", 0))
    if not files:
        return []
    f = files[0]
    return [{"url": f["link"], "page": v.get("url"), "author": v.get("user", {}).get("name", "unknown"),
             "license": "Pexels License (free, credit appreciated)"}]


def pixabay_video(query: str) -> list[dict]:
    key = os.environ.get("PIXABAY_API_KEY", "")
    if not key:
        return []
    r = http_get(f"https://pixabay.com/api/videos/?key={key}&q={urllib.parse.quote(query)}&per_page=3", timeout=30)
    if r.status_code != 200:
        log(f"  pixabay video HTTP {r.status_code}: {r.text[:160]}")
        return []
    hits = r.json().get("hits", [])
    if not hits:
        return []
    v = hits[0].get("videos", {})
    best = (v.get("medium") or v.get("small") or {}).get("url")
    if not best:
        return []
    return [{"url": best, "page": hits[0].get("pageURL"), "author": hits[0].get("user", "unknown"),
             "license": "Pixabay Content License (free, no attribution required)"}]


def pollinations(prompt: str) -> list[dict]:
    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width=1080&height=1920&nologo=true&seed=7&model=flux"
    try:
        r = http_get(url, timeout=180)
        if r.status_code != 200 or len(r.content) < 5000:
            log(f"  pollinations HTTP {r.status_code} ({len(r.content)} bytes)")
            return []
        return [{"url": url, "page": "https://pollinations.ai", "author": "AI (flux)",
                 "license": "AI-generated, free to use (Pollinations.ai)", "bytes": r.content}]
    except Exception as e:  # noqa: BLE001
        log(f"  pollinations error: {e}")
        return []


def download(src: dict) -> bytes | None:
    if "bytes" in src:
        return src["bytes"]
    import time
    for attempt in range(4):  # the Wikimedia CDN rate-limits bursts; back off and retry
        try:
            r = http_get(src["url"], timeout=120)
            if r.status_code == 429 and attempt < 3:
                wait = 6 * (attempt + 1)
                log(f"  CDN HTTP 429 (attempt {attempt + 1}) — waiting {wait}s")
                time.sleep(wait)
                continue
            if r.status_code != 200 or len(r.content) < 3000:
                log(f"  download HTTP {r.status_code} ({len(r.content)} bytes) for {src['url'][:80]}")
                return None
            return r.content
        except Exception as e:  # noqa: BLE001
            log(f"  download error: {e}")
            return None
    return None


def crop_916(src_path: Path, dst: Path) -> None:
    """centre-crop to 9:16, scale to 1080x1920"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src_path),
                    "-vf", "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920:flags=lanczos",
                    "-q:v", "3", str(dst)], check=True)


def process_video(src_path: Path, dst: Path, dur: float = 6.0) -> None:
    """trim to `dur` s, 9:16 cover-crop, 30 fps, h264"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src_path), "-t", str(dur),
                    "-vf", "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920:flags=lanczos,fps=30",
                    "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", str(dst)],
                   check=True)


def main() -> None:
    spec_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work" / SLUG / "media_spec.json"
    spec = json.loads(spec_path.read_text())
    (PUB / "img").mkdir(parents=True, exist_ok=True)
    (PUB / "vid").mkdir(parents=True, exist_ok=True)
    (PUB / "raw").mkdir(parents=True, exist_ok=True)
    media_path = PUB / "media.json"
    media = json.loads(media_path.read_text()) if media_path.exists() else {}

    for a in spec:
        aid = a["id"]
        is_video = bool(a.get("video"))
        ext_dir, out_ext = ("vid", ".mp4") if is_video else ("img", ".jpg")
        dst = PUB / ext_dir / f"{aid}{out_ext}"
        if aid in media and dst.exists():
            log(f"[{aid}] cached ({dst.name})")
            continue

        chains: list[tuple[str, list[dict]]] = []
        if is_video:
            if a.get("pexelsVideo"):
                chains.append(("Pexels video", pexels_video(a["pexelsVideo"])))
            if a.get("pixabayVideo"):
                chains.append(("Pixabay video", pixabay_video(a["pixabayVideo"])))
        else:
            for art in a.get("wikipedia", []):
                files = wiki_files(art, a.get("pick", ""))
                if files:
                    chains.append((f"Wikipedia '{art}' files", files))
            if a.get("commons"):
                for q in a["commons"]:
                    chains.append((f"Wikimedia Commons '{q}'", commons_search(q)))
            if a.get("openverse"):
                chains.append((f"Openverse '{a['openverse']}'", openverse_search(a["openverse"])))
            if a.get("pexels"):
                chains.append((f"Pexels '{a['pexels']}'", pexels_photo(a["pexels"])))
            if a.get("pixabay"):
                chains.append((f"Pixabay '{a['pixabay']}'", pixabay_photo(a["pixabay"])))
            if a.get("pollinations"):
                chains.append(("Pollinations.ai AI image", pollinations(a["pollinations"])))

        got = None
        for name, results in chains:
            if got:
                break
            log(f"[{aid}] {name}: {len(results)} candidate(s)")
            for src in results[:3]:
                data = download(src)
                if not data:
                    continue
                raw = PUB / "raw" / (aid + (".mp4" if is_video else ".img"))
                raw.write_bytes(data)
                try:
                    if is_video:
                        process_video(raw, dst)
                    else:
                        crop_916(raw, dst)
                    got = src
                    break
                except subprocess.CalledProcessError as e:
                    log(f"  ffmpeg failed for {aid}: {e}")
        if not got:
            log(f"[{aid}] !! no usable source — plan must fall back to motion graphics")
            continue
        media[aid] = {"id": aid, "file": f"reels/{SLUG}/{'vid' if is_video else 'img'}/{dst.name}",
                      "source": got.get("page"), "url": got.get("url"), "license": got.get("license"),
                      "author": got.get("author")}
        log(f"[{aid}] OK -> {dst.name} ({got['license']}, {got['author']})")

    media_path.write_text(json.dumps(media, ensure_ascii=False, indent=1))
    log(f"media.json: {len(media)} assets")
    # tidy raw downloads (they can be big; crops are what we keep)
    for f in (PUB / "raw").glob("*"):
        f.unlink()


if __name__ == "__main__":
    main()
