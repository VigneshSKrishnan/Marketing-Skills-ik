#!/usr/bin/env python3
"""List every image in a blog post with how old it is and whether it still loads.

Usage: python3 image_ages.py <path/to/post.mdoc> [--months 8] [--no-network]

For each image (Markdown images, gallery and <img> tags, ImageKit video embeds) prints:
  - line number, URL and caption
  - source: "imagekit" (ik.imagekit.io) with its media library path, or "external"
  - updatedAt: the date from the URL's ?updatedAt= parameter, when present
  - added to post: the date the URL first appeared in the post's git history (run from the blog repo).
    Careful: for posts migrated into the repo, this is the migration date, not the real date.
  - status: HTTP status of the image (BROKEN if it no longer loads), unless --no-network
  - OLD (>= --months, default 8) or BROKEN flags

For ImageKit images, the skill then looks up the exact createdAt / updatedAt in the media library
(search_media_library by path and name): that is the authoritative "last changed" date.
Read-only. Standard library only.
"""
import datetime
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

IMG_MD = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
URL_IN_TAG = re.compile(r"https?://[^\s\"')]+?\.(?:png|jpe?g|webp|gif|avif|svg|mp4|webm|mov)(?:\?[^\s\"')]*)?", re.I)


def months_between(d: datetime.date, today: datetime.date) -> int:
    return (today.year - d.year) * 12 + (today.month - d.month) - (1 if today.day < d.day else 0)


def git_added(path: str, needle: str):
    try:
        out = subprocess.run(["git", "log", "--format=%ad", "--date=short", "-S", needle, "--", path],
                             capture_output=True, text=True, timeout=30)
        dates = [l for l in out.stdout.split() if re.match(r"\d{4}-\d{2}-\d{2}$", l)]
        return dates[-1] if dates else None
    except Exception:
        return None


def status(url: str) -> str:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "blog-image-maker"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return str(r.status)
    except urllib.error.HTTPError as e:
        if e.code in (403, 405):  # some hosts refuse HEAD; try a tiny GET
            try:
                g = urllib.request.Request(url, headers={"User-Agent": "blog-image-maker", "Range": "bytes=0-0"})
                with urllib.request.urlopen(g, timeout=20) as r:
                    return str(r.status)
            except urllib.error.HTTPError as e2:
                return str(e2.code)
            except Exception as e2:
                return f"error ({type(e2).__name__})"
        return str(e.code)
    except Exception as e:
        return f"error ({type(e).__name__})"


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    path = args[0]
    limit = int(args[args.index("--months") + 1]) if "--months" in args else 8
    net = "--no-network" not in args
    today = datetime.date.today()
    lines = open(path, encoding="utf-8").read().splitlines()

    found = []
    in_fm = lines[:1] == ["---"]
    for i, line in enumerate(lines, 1):
        if in_fm:
            if i > 1 and line.strip() == "---":
                in_fm = False
            continue  # skip front matter (featuredImage is out of scope)
        seen = set()
        for m in IMG_MD.finditer(line):
            found.append((i, m.group(1), m.group(2)))
            seen.add(m.group(2))
        if "{%" in line or "<img" in line:
            for u in URL_IN_TAG.findall(line):
                if u not in seen:
                    found.append((i, "(embed: " + ("video" if re.search(r"\.(mp4|webm|mov)", u, re.I) else "image") + ")", u))

    print(f"Images in {path}: {len(found)} (flagging anything last changed {limit}+ months ago)\n")
    old = broken = 0
    for ln, alt, url in found:
        p = urllib.parse.urlparse(url)
        q = urllib.parse.parse_qs(p.query)
        src = "imagekit" if p.netloc == "ik.imagekit.io" else "external"
        dam_path = urllib.parse.unquote(p.path.split("/", 2)[2]) if src == "imagekit" and p.path.count("/") >= 2 else None
        if dam_path:
            dam_path = "/" + re.sub(r"^tr:[^/]+/", "", dam_path)
        upd = None
        if "updatedAt" in q:
            try:
                upd = datetime.datetime.fromtimestamp(int(q["updatedAt"][0]) / 1000, datetime.timezone.utc).date()
            except (ValueError, OverflowError, OSError):
                upd = None
            if upd and not (datetime.date(2010, 1, 1) <= upd <= today):
                upd = None  # malformed timestamp (e.g. an extra digit); ignore it
        needle = p.path.rsplit("/", 1)[-1] or url
        added = git_added(path, needle)
        st = status(url.split("?")[0] if src == "imagekit" else url) if net else "not checked"
        best = upd or (datetime.date.fromisoformat(added) if added else None)
        age = months_between(best, today) if best else None
        flags = []
        if age is not None and age >= limit:
            flags.append(f"OLD ({age} months)")
            old += 1
        if st not in ("200", "206", "not checked"):
            flags.append(f"BROKEN (HTTP {st})")
            broken += 1
        print(f"line {ln}: {', '.join(flags) or 'ok'}")
        print(f"  caption: {alt[:90] or '(none)'}")
        print(f"  url: {url}")
        print(f"  source: {src}" + (f" | media library path: {dam_path}" if dam_path else ""))
        print(f"  updatedAt in URL: {upd or '-'} | added to post (git): {added or 'unknown'} | status: {st}")
        print(f"  age used: {str(age) + ' months' if age is not None else 'unknown (look it up in the media library)'}")
        print()
    print(f"Summary: {old} OLD, {broken} BROKEN, {len(found)} total. For ImageKit images, confirm the age with the media library dates.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
