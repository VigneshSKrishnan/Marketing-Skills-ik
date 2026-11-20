#!/usr/bin/env python3
"""Interlinking analysis of one ImageKit blog post against the 109 DAM posts.

Usage:
  python3 interlink.py <post.mdoc|post.md> [--blog-dir PATH] [--json]

Prints:
  1. Post facts: word count, the post's own keyword, whether the DAM guide links to it.
  2. Audit of every link already in the post, with flags (killed, self, duplicate,
     reserved anchor, generic anchor, link in heading, broken slug, ...).
  3. Candidate passages for new links: lines that mention a DAM post's keyword,
     the DAM guide's keyword, or a "try ImageKit" call to action.

It only reads files. Claude makes the final choice of links (see SKILL.md).
Keyword matching mirrors blog-final-check/scripts/check_post.py.
Python 3.9+, standard library only.
"""
import argparse
import csv
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SITE = "https://imagekit.io"
GUIDE_URL = SITE + "/guides/digital-asset-management/"
GUIDE_KEYWORD = "digital asset management"
REGISTRATION_URL = SITE + "/registration/"
MAX_LINKS = 5
LONG_POST_WORDS = 3000
MAX_CANDIDATES_PER_TARGET = 3

LINK_RE = re.compile(r"(?<!!)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HTML_LINK_RE = re.compile(r"<a\s[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", re.I | re.S)
IMG_MD_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
IMG_HTML_RE = re.compile(r"<img\b[^>]*>", re.I)
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s")
GENERIC_ANCHORS = {
    "here", "click here", "read more", "learn more", "this", "this article", "this post",
    "this blog", "this guide", "link", "this link", "more", "see more", "find out more",
    "read this", "check this out", "check it out", "source", "this page",
}
CTA_RE = re.compile(
    r"\b(try imagekit|sign[\s-]?up|start (?:for )?free|free trial|forever[\s-]free|"
    r"get started (?:with imagekit|for free|free)|create (?:a |an |your )?(?:free )?(?:imagekit )?account|"
    r"try (?:it|the dam|imagekit dam|imagekit's dam) (?:for )?free)\b",
    re.I,
)
FILLERS = {"for", "of", "and", "in", "the", "a", "an", "to", "with", "how", "what", "why", "is", "your", "on"}
GUIDE_EXTRA = {"software", "system", "platform", "solution", "tool"}


# --------------------------------------------------------------------------- text helpers

def strip_markup(text):
    text = re.sub(r"\{%.*?%\}", " ", text)
    text = IMG_MD_RE.sub(" ", text)
    text = IMG_HTML_RE.sub(" ", text)
    text = LINK_RE.sub(lambda m: m.group(1), text)
    text = HTML_LINK_RE.sub(lambda m: m.group(2), text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text)
    text = re.sub(r"^\s*([-*+>]|\d+\.)\s+", "", text)
    text = re.sub(r"[*_`]+", "", text)
    return text.replace("\\", "")


def text_without_links(text):
    """Visible text with existing link anchors blanked out (they can't take a new link)."""
    text = LINK_RE.sub(" | ", text)
    text = HTML_LINK_RE.sub(" | ", text)
    return strip_markup(text)


def light_stem(word):
    if len(word) > 5 and word.endswith("ing"):
        word = word[:-3]
    elif len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    elif len(word) > 4 and word.endswith("ed"):
        word = word[:-2]
    elif len(word) > 4 and word.endswith("es") and word[-3] in "sxz":
        word = word[:-2]
    elif len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    if len(word) > 4 and word.endswith("e"):
        word = word[:-1]
    return word


def norm_tokens(text):
    text = text.lower().replace("’", "'")
    text = re.sub(r"\bdigital[\s-]+assets?[\s-]+management\b", " dam ", text)
    text = re.sub(r"\bdams\b", " dam ", text)
    text = re.sub(r"\bvs\.?(?![a-z])|\bversus\b", " vs ", text)
    text = re.sub(r"'s\b", "", text)
    return [light_stem(t) for t in re.findall(r"[a-z0-9]+", text)]


def contains_seq(hay, needle):
    n = len(needle)
    return n > 0 and any(hay[i:i + n] == needle for i in range(len(hay) - n + 1))


def keyword_match(text, keyword):
    """'exact', 'variant', 'partial' or None."""
    t = re.sub(r"[\s\-_]+", " ", text.lower())
    k = re.sub(r"[\s\-_]+", " ", keyword.lower()).strip()
    if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", t):
        return "exact"
    tt, kt = norm_tokens(text), norm_tokens(keyword)
    if contains_seq(tt, kt):
        return "variant"
    # partial: the keyword's specific words close together (and "DAM" in the passage
    # when the keyword is a DAM keyword, so "strategy" alone doesn't match "DAM strategy")
    core = [w for w in kt if w not in FILLERS and w != "dam"]
    if not core or ("dam" in kt and "dam" not in tt):
        return None
    if len(core) == 1 and ("dam" not in kt or len(core[0]) < 3):
        return None
    need = set(core) | ({"dam"} if "dam" in kt else set())
    window = len(need) + 3
    for i, w in enumerate(tt):
        if w in need and need <= set(tt[i:i + window]):
            return "partial"
    return None


def anchor_owner(anchor, targets):
    """The DAM post whose keyword the anchor *is* (longest keyword wins)."""
    a = [w for w in norm_tokens(anchor) if w not in FILLERS]
    if not a:
        return None
    if set(a) <= {"dam"} | GUIDE_EXTRA and "dam" in a:
        return GUIDE_URL
    best = None
    for t in targets:
        k = [w for w in norm_tokens(t["keyword"]) if w not in FILLERS]
        if k and contains_seq(a, k) and len(a) <= len(k) + 2:
            if best is None or len(k) > best[0]:
                best = (len(k), t["url"])
    return best[1] if best else None


# --------------------------------------------------------------------------- data

def blog_path(url):
    parts = [p for p in urllib.parse.urlparse(url).path.split("/") if p]
    if len(parts) < 2 or parts[0].lower() != "blog" or parts[1].lower() in ("tag", "author", "page"):
        return None
    return "/blog/" + urllib.parse.unquote(parts[1]) + "/"


def load_targets():
    with open(os.path.join(DATA, "link-map.csv"), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["full_url"] = SITE + r["url"]
        r["in_dam_guide"] = r.get("in_dam_guide", "no") == "yes"
    return rows


def load_list(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        return {blog_path(SITE + l.strip()) for l in fh if l.strip() and not l.startswith("#")}


def find_blog_dir(post_path, given):
    if given:
        d = os.path.join(given, "src", "content", "blog")
        return d if os.path.isdir(d) else None
    for start in (os.path.dirname(os.path.abspath(post_path)), os.getcwd()):
        cur = start
        while True:
            d = os.path.join(cur, "src", "content", "blog")
            if os.path.isdir(d):
                return d
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            cur = parent
    return None


def classify(href):
    h = href.strip()
    low = h.lower()
    if low.startswith("#"):
        return "anchor", h
    if low.startswith(("mailto:", "tel:")):
        return "other", h
    if low.startswith("/"):
        h = SITE + h
        low = h.lower()
    if re.match(r"^https?://(www\.)?imagekit\.io(/|$)", low):
        path = urllib.parse.urlparse(h).path.lower().rstrip("/") + "/"
        if path.startswith("/blog/"):
            return "blog", h
        if path == "/guides/digital-asset-management/":
            return "guide", h
        if path.startswith("/registration"):
            return "registration", h
        return "product", h
    if re.match(r"^https?://", low):
        return "external", h
    return "other", h


# --------------------------------------------------------------------------- analysis

def analyse(post, blog_dir_arg=None):
    with open(post, encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    fm, start = {}, 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
            m = re.match(r"^(\w+):\s*(.*)$", lines[i])
            if m:
                fm[m.group(1)] = m.group(2).strip().strip("\"'")

    targets = load_targets()
    by_url = {t["url"]: t for t in targets}
    killed = load_list("killed-posts.txt")
    guide_paired = load_list("dam-guide-links.txt")
    blog_dir = find_blog_dir(post, blog_dir_arg)

    slug = fm.get("slug") or os.path.splitext(os.path.basename(post))[0]
    own = "/blog/" + slug.strip("/").split("/")[-1] + "/"
    own_target = by_url.get(own)

    # body lines
    body, in_code = [], False
    for n in range(start, len(lines)):
        raw = lines[n]
        if raw.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            body.append((n + 1, raw))

    words = sum(len(re.findall(r"[A-Za-z0-9']+", strip_markup(r))) for _, r in body)

    # ---------------------------------------------------------------- existing links
    links = []
    for ln, raw in body:
        found = [(m.group(1), m.group(2)) for m in LINK_RE.finditer(raw)]
        found += [(m.group(2), m.group(1)) for m in HTML_LINK_RE.finditer(raw)]
        for anchor, href in found:
            kind, url = classify(href)
            if kind in ("anchor", "other", "external"):
                continue
            a = strip_markup(anchor).strip()
            link = {"line": ln, "anchor": a, "href": href, "kind": kind, "flags": [],
                    "in_heading": bool(HEADING_RE.match(raw))}
            if kind == "blog":
                p = blog_path(url)
                link["target"] = p
                t = by_url.get(p)
                link["dam_post"] = bool(t) and p not in killed
                link["target_keyword"] = t["keyword"] if t else None
                if p == own:
                    link["flags"].append("SELF: links to the post itself")
                if p in killed:
                    link["flags"].append("KILLED: target post is being removed")
                if blog_dir and p and not os.path.exists(os.path.join(blog_dir, p.split("/")[2] + ".mdoc")):
                    link["flags"].append("BROKEN: no post with this slug in the blog repo")
                if href.startswith("/"):
                    link["flags"].append("FORMAT: use the full https://imagekit.io/blog/<slug>/ URL")
                elif p and not urllib.parse.urlparse(url).path.endswith("/"):
                    link["flags"].append("FORMAT: add the trailing slash")
                if urllib.parse.urlparse(url).query:
                    link["flags"].append("TRACKING: remove the ?utm/query parameters from internal blog links")
                if not t and p not in killed:
                    link["flags"].append("OUTSIDE MAP: not one of the 109 DAM posts (not counted in the 5)")
            elif kind == "guide":
                link["target"] = GUIDE_URL
                link["dam_post"] = True
                link["target_keyword"] = GUIDE_KEYWORD
                if href.rstrip() != GUIDE_URL:
                    link["flags"].append(f"FORMAT: use exactly {GUIDE_URL}")
            if link["in_heading"]:
                link["flags"].append("IN HEADING: links belong in body text")
            if a.lower().strip(" .:!") in GENERIC_ANCHORS or re.match(r"^(https?://|www\.)", a.lower()):
                link["flags"].append("GENERIC ANCHOR: say what the reader gets")
            if kind in ("blog", "guide") and a:
                owner = anchor_owner(a, targets)
                tgt = link.get("target")
                if owner and tgt and owner != tgt and owner != own and not (owner in killed):
                    okw = GUIDE_KEYWORD if owner == GUIDE_URL else by_url[owner]["keyword"]
                    link["flags"].append(
                        f"RESERVED ANCHOR: \"{a}\" is the keyword of {owner if owner.startswith('http') else SITE + owner} "
                        f"(\"{okw}\"); point it there or change the anchor")
            if kind == "registration" and not CTA_RE.search(strip_markup(raw)) and "imagekit" not in a.lower():
                link["flags"].append("CHECK: registration link outside a clear call to action")
            links.append(link)

    seen = {}
    for l in links:
        tgt = l.get("target")
        if tgt and l["kind"] in ("blog", "guide"):
            if tgt in seen:
                l["flags"].append(f"DUPLICATE: same target already linked on line {seen[tgt]}")
            else:
                seen[tgt] = l["line"]
    linked_targets = set(seen)

    counted = [l for l in links if l.get("dam_post") and not any(
        f.startswith(("SELF", "KILLED", "DUPLICATE", "BROKEN")) for f in l["flags"])]

    # ---------------------------------------------------------------- guide pairing
    paired = own in guide_paired
    guide_links = [l for l in links if l["kind"] == "guide"]

    # ---------------------------------------------------------------- candidates
    eligible = []
    for ln, raw in body:
        s = raw.strip()
        if (not s or HEADING_RE.match(raw) or s.startswith(("{%", "<", "|", "![")) or s in ("---",)):
            continue
        txt = text_without_links(raw).strip()
        if len(re.findall(r"[A-Za-z]+", txt)) < 6:
            continue
        eligible.append((ln, raw, txt))

    first_third = start + (len(lines) - start) / 3
    candidates = []
    for t in targets:
        if t["url"] == own or t["url"] in killed or t["url"] in linked_targets:
            continue
        hits = []
        for ln, raw, txt in eligible:
            m = keyword_match(txt, t["keyword"])
            if m:
                hits.append({"line": ln, "match": m, "text": txt[:300], "early": ln <= first_third})
        if hits:
            rank = {"exact": 0, "variant": 1, "partial": 2}
            hits.sort(key=lambda h: (rank[h["match"]], h["line"]))
            candidates.append({"url": t["full_url"], "keyword": t["keyword"], "title": t["title"],
                               "best_match": hits[0]["match"], "mentions": len(hits),
                               "passages": hits[:MAX_CANDIDATES_PER_TARGET]})
    rank = {"exact": 0, "variant": 1, "partial": 2}
    candidates.sort(key=lambda c: (rank[c["best_match"]], -c["mentions"]))

    guide_hits = []
    if GUIDE_URL not in linked_targets:
        for ln, raw, txt in eligible:
            if re.search(r"\bdigital asset management\b", txt, re.I):
                guide_hits.append({"line": ln, "match": "exact", "text": txt[:300], "early": ln <= first_third})
            elif re.search(r"\bDAM\b", txt):
                guide_hits.append({"line": ln, "match": "DAM", "text": txt[:300], "early": ln <= first_third})
        guide_hits.sort(key=lambda h: (h["match"] != "exact", h["line"]))

    cta = []
    for ln, raw, txt in eligible + [(ln, raw, strip_markup(raw)) for ln, raw in body if HEADING_RE.match(raw)]:
        if CTA_RE.search(strip_markup(raw)):
            reg = [l for l in links if l["line"] == ln and l["kind"] == "registration"]
            cta.append({"line": ln, "text": strip_markup(raw).strip()[:300],
                        "has_registration_link": bool(reg)})
    cta.sort(key=lambda c: c["line"])

    return {
        "post": post,
        "slug": own,
        "title": fm.get("title", ""),
        "words": words,
        "long_post": words >= LONG_POST_WORDS,
        "max_links": MAX_LINKS,
        "own_keyword": own_target["keyword"] if own_target else None,
        "in_dam_map": bool(own_target),
        "blog_repo_found": bool(blog_dir),
        "dam_guide": {"url": GUIDE_URL, "keyword": GUIDE_KEYWORD, "post_is_linked_from_guide": paired,
                      "guide_link_lines": [l["line"] for l in guide_links],
                      "candidate_passages": guide_hits[:5]},
        "existing_links": links,
        "counted_dam_links": len(counted),
        "candidates": candidates,
        "cta_lines": cta,
        "registration_url": REGISTRATION_URL,
    }


# --------------------------------------------------------------------------- output

def print_text(r):
    p = print
    p(f"# Interlinking analysis: {r['title'] or r['post']}")
    p(f"Path: {r['post']}")
    p(f"Slug: {r['slug']}   Words: {r['words']}" + ("   (3000+ words: long post)" if r["long_post"] else ""))
    p(f"Own keyword: {r['own_keyword'] or 'not one of the 109 DAM posts'}")
    p(f"Blog repo found: {'yes' if r['blog_repo_found'] else 'no (broken-slug check skipped)'}")
    g = r["dam_guide"]
    p("")
    p("## DAM guide pairing")
    if g["post_is_linked_from_guide"]:
        if g["guide_link_lines"]:
            p(f"REQUIRED and PRESENT: the DAM guide links to this post; the back-link to the guide is on line(s) "
              f"{', '.join(map(str, g['guide_link_lines']))}. Keep it; it counts in the 5.")
        else:
            p("REQUIRED and MISSING: the DAM guide links to this post, so this post must link back to "
              f"{g['url']} (anchor: \"{g['keyword']}\"). It takes one of the 5 slots.")
    else:
        p("Not required: the DAM guide does not link to this post. "
          + ("Guide already linked on line(s) " + ", ".join(map(str, g["guide_link_lines"])) + "."
             if g["guide_link_lines"] else "Link the guide only if the post uses \"digital asset management\" as a general term."))
    for h in g["candidate_passages"]:
        p(f"  guide passage L{h['line']} [{h['match']}{', early' if h['early'] else ''}]: {h['text']}")

    p("")
    p(f"## Existing links ({len(r['existing_links'])} ImageKit links; {r['counted_dam_links']} count toward the 5)")
    if not r["existing_links"]:
        p("none")
    for l in r["existing_links"]:
        tag = l["kind"].upper()
        if l["kind"] == "blog" and l.get("target_keyword"):
            tag += f" (keyword: {l['target_keyword']})"
        p(f"L{l['line']} {tag}: [{l['anchor']}]({l['href']})")
        for f in l["flags"]:
            p(f"    - {f}")

    p("")
    p(f"## Candidate passages for new DAM links ({len(r['candidates'])} posts matched)")
    if not r["candidates"]:
        p("none found by keyword; look for topical matches in data/link-map.csv")
    for c in r["candidates"]:
        p(f"- {c['url']}  keyword: \"{c['keyword']}\"  best: {c['best_match']}  mentions: {c['mentions']}")
        p(f"    title: {c['title']}")
        for h in c["passages"]:
            p(f"    L{h['line']} [{h['match']}{', early' if h['early'] else ''}]: {h['text']}")

    p("")
    p("## Call-to-action lines (link to " + r["registration_url"] + ", not counted in the 5)")
    if not r["cta_lines"]:
        p("none found")
    for c in r["cta_lines"]:
        p(f"L{c['line']} {'has registration link' if c['has_registration_link'] else 'NO registration link'}: {c['text']}")


def main():
    ap = argparse.ArgumentParser(description="Interlinking analysis of one blog post against the 109 DAM posts.")
    ap.add_argument("post")
    ap.add_argument("--blog-dir", help="root of the imagekit-blog clone (found automatically if run inside it)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isfile(a.post):
        sys.exit(f"File not found: {a.post}")
    if not a.post.lower().endswith((".mdoc", ".md")):
        sys.exit("Only .mdoc and .md files are supported.")
    r = analyse(a.post, a.blog_dir)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print_text(r)


if __name__ == "__main__":
    main()
