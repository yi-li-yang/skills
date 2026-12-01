#!/usr/bin/env python3
"""Open a page in a headless browser and keep what the page itself fetched: its data, its captions, its media.

    python3 page.py <url> --out <folder>                  load, play, keep the data, the captions and the media
    python3 page.py <url> --out <folder> --wait 20         wait longer for a slow player (default 12 seconds)
    python3 page.py <url> --out <folder> --no-media        keep the data and the captions only
    python3 page.py <url> --out <folder> --cookies c.txt   start with a browser's cookies (Netscape cookies.txt)
    python3 page.py <url> --out <folder> --phone           open it as a phone does

Some sites play a video to any visitor's browser but refuse a downloader such as yt-dlp, because their page
signs its own requests. A browser that loads the page gets what any visitor gets. A site that refuses a
computer's browser may still serve a share link to a phone, because share links are made to open on phones,
for example from a chat; --phone opens the page as a phone does. This script keeps:

    page.json        the final URL, the title, the description and where every other file came from
    data/NN.json     each JSON the page fetched or carried in its HTML; the details (author, date, counts,
                     caption lists) are usually in one of these, so search them with grep
    captions/NN.*    each caption file the page fetched (WebVTT, SRT, or JSON from a caption URL)
    media.<ext>      the page's audio, else its video, downloaded whole

Then read the words with transcript.py (a caption file, or media.<ext> with --speech) and take frames with
frames.py media.<ext>. It never signs in and never solves a captcha: if the page asks for either, it stops.

Needs the playwright package and a Chromium (python3 -m pip install --user playwright, then
python3 -m playwright install chromium); an installed Google Chrome also works. Ask the user before installing.
Exit codes: 0 ok · 1 failed · 3 playwright or a browser missing · 4 the page wants a sign-in or a captcha ·
5 the page loaded but played no media that could be kept.
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

CAPTION_TYPES = ("text/vtt", "application/x-subrip")
CAPTION_SUFFIXES = (".vtt", ".srt")
CAPTION_HINTS = ("subtitle", "caption")
WALL_HINTS = ("captcha", "verify", "验证", "login", "passport", "signin", "登录", "sorry")
CHECK_HINTS = ("captcha", "verifycenter")
PHONE = "iPhone 13"
SEGMENT_SUFFIXES = (".m4s", ".ts")
CHUNK = 1 << 20


def fail(message, code):
    print(message, file=sys.stderr)
    sys.exit(code)


def kind_of(url, content_type):
    """'caption', 'media', 'data' or None for one response the page received."""
    path = urllib.parse.urlparse(url).path.lower()
    content_type = (content_type or "").split(";")[0].strip().lower()
    if content_type in CAPTION_TYPES or path.endswith(CAPTION_SUFFIXES):
        return "caption"
    if content_type.startswith(("video/", "audio/")) or path.endswith((".mp4", ".m4a", ".mp3", ".webm", ".flv")):
        return "media"
    if "json" in content_type:
        return "data"
    return None


def without_range(url):
    """A media URL without the byte-range parameters some players add, so the whole file is fetched."""
    parts = urllib.parse.urlsplit(url)
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
             if k.lower() not in ("range", "bytestart", "byteend")]
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def total_size(headers):
    """The full size of a media response, from Content-Range or Content-Length."""
    match = re.search(r"/(\d+)$", headers.get("content-range", ""))
    if match:
        return int(match.group(1))
    return int(headers.get("content-length") or 0)


def choose_media(seen):
    """The media to keep: audio before video, then the largest file. `seen` maps url -> (content type, size)."""
    if not seen:
        return None

    def rank(item):
        url, (content_type, size) = item
        return (content_type.startswith("audio/"), not url.lower().split("?")[0].endswith(SEGMENT_SUFFIXES), size)
    return max(seen.items(), key=rank)[0]


def undo_double_encoding(body):
    """Text that a browser read as Windows-1252 and passed on as UTF-8, as it does when a server names no charset.

    A browser reads each byte as one Windows-1252 character, and the five bytes that Windows-1252 leaves
    undefined as the control character with the same number, so each character maps back to one byte.
    Correct text is returned unchanged: Chinese has no such byte, and correct accented Latin text does not
    decode as UTF-8 a second time.
    """
    def byte(char):
        try:
            return char.encode("cp1252")
        except UnicodeEncodeError:
            if ord(char) < 256:
                return bytes([ord(char)])
            raise
    try:
        return b"".join(byte(c) for c in body.decode("utf-8")).decode("utf-8").encode("utf-8")
    except (UnicodeDecodeError, UnicodeEncodeError):
        return body


def embedded_json(text):
    """JSON carried in a <script> of the page; some sites percent-encode it."""
    text = text.strip()
    if text.startswith("%7B") or text.startswith("%5B"):
        text = urllib.parse.unquote(text)
    try:
        return json.loads(text)
    except ValueError:
        return None


def launch(playwright):
    """A headless Chromium: Playwright's own, else an installed Chrome, else a Chromium found on this computer."""
    errors = []
    for options in ({}, {"channel": "chrome"}):
        try:
            return playwright.chromium.launch(headless=True, **options)
        except Exception as error:  # a missing browser surfaces as a generic error
            errors.append(str(error).splitlines()[0])
    candidates = ([os.environ["CHROMIUM_PATH"]] if os.environ.get("CHROMIUM_PATH") else []) + sorted(
        glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"), reverse=True) + [
        shutil.which(name) for name in ("chromium", "chromium-browser", "google-chrome")]
    for path in filter(None, candidates):
        try:
            return playwright.chromium.launch(headless=True, executable_path=path)
        except Exception as error:
            errors.append(str(error).splitlines()[0])
    fail("page.py found no browser. Ask the user before installing one: python3 -m playwright install chromium"
         f" ({errors[-1] if errors else 'no browser found'})", 3)


def load_cookies(context, path):
    """Add a Netscape cookies.txt to the browser context."""
    cookies = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#HttpOnly_"):
            line = line[len("#HttpOnly_"):]
        parts = line.split("\t")
        if line.startswith("#") or len(parts) != 7:
            continue
        domain, _, cookie_path, secure, expires, name, value = parts
        cookie = {"name": name, "value": value, "domain": domain, "path": cookie_path, "secure": secure == "TRUE"}
        if expires.isdigit() and int(expires) > 0:
            cookie["expires"] = int(expires)
        cookies.append(cookie)
    context.add_cookies(cookies)


def download(url, headers, out):
    """Fetch a whole file outside the browser, with the browser's headers and cookies. Returns its size."""
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response, open(out, "wb") as sink:
        while True:
            chunk = response.read(CHUNK)
            if not chunk:
                break
            sink.write(chunk)
    return out.stat().st_size


def main():
    parser = argparse.ArgumentParser(description="Keep what a page fetched: its data, its captions, its media.")
    parser.add_argument("url")
    parser.add_argument("--out", required=True, help="the folder to save in")
    parser.add_argument("--wait", type=float, default=12.0, help="seconds to let the page play (default 12)")
    parser.add_argument("--no-media", action="store_true", help="keep the data and the captions only")
    parser.add_argument("--cookies", metavar="FILE", help="a browser's cookies.txt to start with")
    parser.add_argument("--phone", action="store_true",
                        help="open the page as a phone does; a share link made for phones often leads to a "
                             "simpler public page")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        fail("page.py needs playwright. Ask the user before installing it: python3 -m pip install --user playwright",
             3)
    out = Path(args.out)
    for sub in ("data", "captions"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    sources, media_seen, checks = {}, {}, []

    def keep(kind, url, body, suffix):
        folder = out / ("data" if kind == "data" else "captions")
        name = f"{len(list(folder.iterdir())) + 1:02d}{suffix}"
        (folder / name).write_bytes(undo_double_encoding(body))
        sources[f"{folder.name}/{name}"] = url

    def on_response(response):
        try:
            # A captcha can come in a frame while the address bar stays on the page. Only a page or frame
            # counts, because some sites load their captcha script on every page; and only the host and path,
            # because ordinary requests carry words such as verifyFp in their query.
            parts = urllib.parse.urlparse(response.url)
            if response.request.resource_type == "document" and any(
                    hint in f"{parts.hostname}{parts.path}".lower() for hint in CHECK_HINTS):
                checks.append(response.url)
            kind = kind_of(response.url, response.headers.get("content-type"))
            if kind == "media":
                media_seen.setdefault(without_range(response.url),
                                      (response.headers.get("content-type", ""), total_size(response.headers)))
            elif kind == "data":
                body = response.body()
                if any(hint in response.url.lower() for hint in CAPTION_HINTS):
                    keep("caption", response.url, body, ".json")
                else:
                    keep("data", response.url, body, ".json")
            elif kind == "caption":
                keep("caption", response.url, response.body(),
                     Path(urllib.parse.urlparse(response.url).path).suffix or ".vtt")
        except Exception:  # a response that closed before its body was read costs nothing
            pass

    with sync_playwright() as playwright:
        browser = launch(playwright)
        context = browser.new_context(**(playwright.devices[PHONE] if args.phone else {}))
        if args.cookies:
            load_cookies(context, args.cookies)
        page = context.new_page()
        page.on("response", on_response)
        try:
            page.goto(args.url, wait_until="domcontentloaded", timeout=60000)
        except Exception as error:
            fail(f"failed: the page did not load ({str(error).splitlines()[0]})", 1)
        landed = page.url
        page.wait_for_timeout(3000)
        page.evaluate("""() => document.querySelectorAll('video, audio').forEach(m => {
            m.muted = true; const p = m.play(); if (p) p.catch(() => {}); })""")
        page.wait_for_timeout(max(0.0, args.wait - 3) * 1000)

        final_url, title = page.url, page.title()
        if any(hint in final_url.lower() for hint in WALL_HINTS) and final_url.split("?")[0] != args.url.split("?")[0]:
            fail(f"stopped: the page sent the browser to a sign-in or a check ({final_url}). "
                 "Record the item as a pointer, or ask the user.", 4)
        if urllib.parse.urlsplit(final_url).path != urllib.parse.urlsplit(landed).path:
            fail(f"stopped: the page left the item while it played ({landed} -> {final_url}), as a site does when "
                 "it refuses this browser. What it kept is not the item. Try --phone, record the item as a "
                 "pointer, or ask the user.", 4)
        if checks:
            fail(f"stopped: the page showed a captcha ({checks[0].split('?')[0]}); the browser ended on "
                 f"{final_url}. What it kept is not the item. Try --phone, record the item as a pointer, or ask "
                 "the user.", 4)
        description = page.evaluate("""() => (document.querySelector('meta[property="og:description"]')
            || document.querySelector('meta[name="description"]') || {}).content || ''""")
        for text in page.evaluate("""() => [...document.querySelectorAll(
                'script[type="application/json"], script[type="application/ld+json"]')].map(s => s.textContent)"""):
            data = embedded_json(text)
            if data is not None:
                keep("data", final_url + " (in the page)", json.dumps(data, ensure_ascii=False).encode("utf-8"),
                     ".json")
        # Many pages carry their data in a global that an inline script sets, such as window._ROUTER_DATA or
        # window.__INITIAL_STATE__. Keep each one that is an object.
        for name, text in page.evaluate(r"""() => {
                const names = new Set();
                for (const s of document.querySelectorAll('script:not([src])'))
                    for (const m of s.textContent.matchAll(/(?:window|self)\.([A-Za-z_$][\w$]*)\s*=(?!=)/g))
                        names.add(m[1]);
                const kept = [];
                for (const n of names) {
                    try {
                        const v = window[n];
                        if (v && typeof v === 'object') {
                            const t = JSON.stringify(v);
                            if (t && t.length > 2 && t.length < 20e6) kept.push([n, t]);
                        }
                    } catch (e) {}
                }
                return kept; }"""):
            keep("data", f"{final_url} (window.{name})", text.encode("utf-8"), ".json")
        user_agent = page.evaluate("() => navigator.userAgent")
        cookies = context.cookies()
        browser.close()

    media_file, media_url = None, choose_media(media_seen)
    if media_url and not args.no_media:
        host = urllib.parse.urlparse(media_url).hostname or ""
        jar = "; ".join(f"{c['name']}={c['value']}" for c in cookies
                        if host == c["domain"].lstrip(".") or host.endswith("." + c["domain"].lstrip(".")))
        headers = {"User-Agent": user_agent, "Referer": final_url, **({"Cookie": jar} if jar else {})}
        suffix = {"audio/mp4": ".m4a", "audio/mpeg": ".mp3", "video/webm": ".webm", "audio/webm": ".webm"}.get(
            media_seen[media_url][0].split(";")[0], ".mp4")
        media_file = out / f"media{suffix}"
        try:
            size = download(media_url, headers, media_file)
            sources[media_file.name] = media_url
        except Exception as error:
            media_file = None
            print(f"media: the download failed ({str(error).splitlines()[0]})", file=sys.stderr)

    (out / "page.json").write_text(json.dumps({
        "url": args.url, "final_url": final_url, "title": title, "description": description,
        "fetched": time.strftime("%Y-%m-%d %H:%M"), "files": sources,
        "media_seen": [{"url": u, "type": t, "size": s} for u, (t, s) in media_seen.items()],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    data_count = sum(1 for key in sources if key.startswith("data/"))
    caption_count = sum(1 for key in sources if key.startswith("captions/"))
    print(f"# {title}\n{final_url}")
    if description:
        print(description[:500])
    print(f"Kept in {out}: {data_count} data file(s), {caption_count} caption file(s), "
          + (f"{media_file.name} ({size / 1e6:.1f} MB)" if media_file else "no media"))
    print("Next: grep data/ for the details and caption lists; transcript.py on a caption file, or on the "
          "media file with --speech; frames.py on the media file.")
    if not media_file and not caption_count and not args.no_media:
        sys.exit(5)


if __name__ == "__main__":
    main()
