#!/usr/bin/env python3
"""Rebuild the data files of the dam-interlinking skill (maintainers only).

Writes:
  data/link-map.csv        url, keyword, title, description, in_dam_guide
  data/dam-guide-links.txt blog posts the DAM guide links to (they must link back to it)

Sources:
  --sheet-csv  CSV download of the "DAM - Organic Refresh Project" sheet (columns url, keyword).
               Without it, the url/keyword pairs already in data/link-map.csv are kept.
  --blog-dir   local clone of imagekit-internal/imagekit-blog (titles and descriptions
               are read from src/content/blog/<slug>.mdoc).
  --guide-html saved HTML of https://imagekit.io/guides/digital-asset-management/.
               Without it, the page is downloaded.

Python 3.9+, standard library only.
"""
import argparse
import csv
import os
import re
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
LINK_MAP = os.path.join(DATA, "link-map.csv")
GUIDE_LIST = os.path.join(DATA, "dam-guide-links.txt")
GUIDE_URL = "https://imagekit.io/guides/digital-asset-management/"


def blog_path(url):
    path = urllib.parse.urlparse(url.strip()).path or url.strip()
    parts = [p for p in path.split("/") if p]
    if len(parts) < 2 or parts[0].lower() != "blog":
        return None
    return "/blog/" + parts[1] + "/"


def read_sheet(path):
    rows = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            r = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
            p, kw = blog_path(r.get("url", "")), r.get("keyword", "").lower()
            if p and kw:
                rows[p] = kw
    return rows


def read_existing():
    rows = {}
    if os.path.exists(LINK_MAP):
        with open(LINK_MAP, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                rows[r["url"]] = r["keyword"]
    return rows


def front_matter(path):
    out = {}
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return out
    if not lines or lines[0].strip() != "---":
        return out
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = re.match(r"^(\w+):\s*(.*)$", line)
        if m:
            v = m.group(2).strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            out[m.group(1)] = v.replace('\\"', '"').strip()
    return out


def guide_links(html):
    found = []
    for href in re.findall(r'href="([^"]+)"', html):
        p = blog_path(urllib.parse.urljoin(GUIDE_URL, href))
        if p and p not in found and not re.match(r"^/blog/(tag|author|page)/", p):
            found.append(p)
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheet-csv")
    ap.add_argument("--blog-dir", required=True)
    ap.add_argument("--guide-html")
    a = ap.parse_args()

    kws = read_sheet(a.sheet_csv) if a.sheet_csv else read_existing()
    if not kws:
        sys.exit("No url/keyword pairs found. Pass --sheet-csv.")

    if a.guide_html:
        with open(a.guide_html, encoding="utf-8") as fh:
            html = fh.read()
    else:
        req = urllib.request.Request(GUIDE_URL, headers={"User-Agent": "dam-interlinking-build"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    guide = guide_links(html)
    if not guide:
        sys.exit("No blog links found on the DAM guide page; not overwriting the data.")

    blog_dir = os.path.join(a.blog_dir, "src", "content", "blog")
    missing = []
    with open(LINK_MAP, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["url", "keyword", "title", "description", "in_dam_guide"])
        for p in sorted(kws):
            slug = p.strip("/").split("/")[1]
            fm = front_matter(os.path.join(blog_dir, slug + ".mdoc"))
            if not fm:
                missing.append(p)
            w.writerow([p, kws[p], fm.get("title", ""), fm.get("description", ""),
                        "yes" if p in guide else "no"])

    with open(GUIDE_LIST, "w", encoding="utf-8") as fh:
        fh.write("# Blog posts that the DAM guide (" + GUIDE_URL + ") links to.\n")
        fh.write("# Each of these must link back to the guide. Rebuilt by scripts/build_data.py.\n")
        for p in guide:
            fh.write(p + "\n")

    print(f"wrote {len(kws)} posts to data/link-map.csv")
    print(f"wrote {len(guide)} guide-linked posts to data/dam-guide-links.txt")
    for p in missing:
        print(f"WARNING: no post file found in the blog repo for {p}")


if __name__ == "__main__":
    main()
