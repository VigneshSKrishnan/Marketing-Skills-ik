#!/usr/bin/env python3
"""Link tracker for the 109 DAM posts, across the whole blog.

Usage:
  python3 tracker.py [--blog-dir PATH] [--csv OUT.csv] [--no-network]

Reads every post in the local imagekit-blog clone and reports, for each DAM post:
  - how many other posts link to it, and with which anchors
  - how many of those anchors use its keyword, and anchors that belong to another post
  - if the DAM guide links to the post, whether the post links back to the guide
Then lists blog-wide must-fix links: internal links with tracking parameters,
links to killed posts and links to slugs that don't exist.

It only reads files (and the live DAM guide page, unless --no-network).
Python 3.9+, standard library only.
"""
import argparse
import csv
import os
import sys

from interlink import (GUIDE_URL, SITE, anchor_owner, blog_path, classify, find_blog_dir,
                       has_tracking, keyword_match, links_in, load_guide_links, load_list,
                       load_targets, make_ssl_context, read_post, scan_blog, strip_markup)

LOW = 3  # fewer inbound posts than this = "low"


def main():
    ap = argparse.ArgumentParser(description="Link tracker for the 109 DAM posts.")
    ap.add_argument("--blog-dir", help="root of the imagekit-blog clone (found automatically if run inside it)")
    ap.add_argument("--csv", help="also write the per-post table to this CSV file")
    ap.add_argument("--no-network", action="store_true", help="use data/dam-guide-links.txt instead of the live guide")
    a = ap.parse_args()

    blog_dir = find_blog_dir(os.getcwd(), a.blog_dir)
    if not blog_dir:
        sys.exit("Blog repo not found. Run this inside your imagekit-blog clone or pass --blog-dir.")
    targets = load_targets()
    killed = load_list("killed-posts.txt")
    guide, guide_source = load_guide_links(not a.no_network, make_ssl_context())
    t = scan_blog(blog_dir, killed)

    rows = []
    for tg in targets:
        if tg["url"] in killed:
            continue
        inbound = t["inbound"].get(tg["url"], [])
        kw_anchors = sum(1 for _, an in inbound if an and keyword_match(an, tg["keyword"]) in ("exact", "variant"))
        wrong = []
        for src, an in inbound:
            owner = anchor_owner(an, targets) if an else None
            if owner and owner != tg["url"]:
                wrong.append(f"{an} (from {src})")
        g_to_p = tg["url"] in guide
        p_to_g = tg["url"] in t["to_guide"]
        if g_to_p:
            guide_state = "back-link OK" if p_to_g else "MISSING back-link to guide"
        else:
            guide_state = "links to guide" if p_to_g else "-"
        rows.append({
            "url": SITE + tg["url"], "keyword": tg["keyword"], "linking_posts": len(inbound),
            "status": "orphan" if not inbound else ("low" if len(inbound) < LOW else "ok"),
            "keyword_anchors": kw_anchors,
            "anchors": "; ".join(sorted({an for _, an in inbound if an})),
            "reserved_anchor_conflicts": "; ".join(wrong),
            "dam_guide": guide_state,
        })
    rows.sort(key=lambda r: (r["linking_posts"], r["url"]))

    # blog-wide must-fix links
    must = []
    for name in sorted(os.listdir(blog_dir)):
        if not name.endswith((".mdoc", ".md")):
            continue
        src = "/blog/" + os.path.splitext(name)[0] + "/"
        if src in killed:
            continue
        _, _, _, body = read_post(os.path.join(blog_dir, name))
        for ln, raw in body:
            for anchor, href in links_in(raw):
                kind, url = classify(href)
                if kind in ("anchor", "other", "external"):
                    continue
                problem = None
                if kind == "blog":
                    p = blog_path(url)
                    if p in killed:
                        problem = "links to a killed post"
                    elif p and p not in t["posts"]:
                        problem = "broken: no such post"
                if not problem and kind != "registration" and has_tracking(url, kind):
                    problem = "tracking parameters on an internal link"
                if problem:
                    must.append((name, ln, strip_markup(anchor).strip(), href, problem))

    print(f"# DAM link tracker ({len(rows)} live DAM posts; guide list from {guide_source})")
    print(f"Blog repo: {os.path.dirname(os.path.dirname(os.path.dirname(blog_dir)))}")
    print("")
    for label, key in (("Orphans (no other post links to them)", "orphan"), (f"Low (1-{LOW - 1} linking posts)", "low")):
        sel = [r for r in rows if r["status"] == key]
        print(f"## {label}: {len(sel)}")
        for r in sel:
            print(f"- {r['url']}  \"{r['keyword']}\"  linking posts: {r['linking_posts']}")
        print("")
    print("## DAM guide back-links (the guide links to these posts, but they don't link back)")
    missing = [r for r in rows if r["dam_guide"].startswith("MISSING")]
    for r in missing:
        print(f"- {r['url']}: add a link to {GUIDE_URL} in this post")
    if not missing:
        print("none")
    print("")
    print("## Anchors that belong to another post")
    conflicts = [r for r in rows if r["reserved_anchor_conflicts"]]
    for r in conflicts:
        print(f"- to {r['url']}: {r['reserved_anchor_conflicts']}")
    if not conflicts:
        print("none")
    print("")
    print(f"## Must-fix links across the blog: {len(must)}")
    for name, ln, an, href, problem in must:
        print(f"- {name}:{ln} [{an}]({href}) -> {problem}")
    print("")
    print("## All DAM posts (fewest linking posts first)")
    print("linking posts | keyword anchors | DAM guide | url")
    for r in rows:
        print(f"{r['linking_posts']:>13} | {r['keyword_anchors']:>15} | {r['dam_guide']:<26} | {r['url']}")

    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"\nWrote {a.csv}")


if __name__ == "__main__":
    main()
