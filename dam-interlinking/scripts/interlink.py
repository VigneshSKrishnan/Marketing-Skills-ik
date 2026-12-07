#!/usr/bin/env python3
"""Interlinking analysis of one ImageKit blog post against the 109 DAM posts.

Usage:
  python3 interlink.py <post.mdoc|post.md> [--slug SLUG] [--blog-dir PATH] [--no-network] [--json]

Prints:
  1. Post facts: word count, the post's own keyword.
  2. DAM guide back-link: if the guide links to this post, this post must link back.
     (A post may link to the guide without the guide linking to it.)
  3. Audit of every ImageKit link already in the post. MUST FIX flags (broken, tracking
     parameters, killed, self, duplicate) and REVIEW flags (reserved anchor, generic
     anchor, link in heading, redirect, format, ...).
  4. Candidate passages for new links: lines that mention a DAM post's keyword, with the
     link tracker (how many other posts already link to that DAM post).
  5. "Try ImageKit" call-to-action lines.

It only reads files. Claude makes the final choice of links (see SKILL.md).
Keyword matching mirrors blog-final-check/scripts/check_post.py.
Python 3.9+, standard library only.
"""
import argparse
import csv
import json
import os
import re
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request



HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SITE = "https://imagekit.io"
GUIDE_URL = SITE + "/guides/digital-asset-management/"
GUIDE_KEYWORD = "digital asset management"
REGISTRATION_URL = SITE + "/registration/"
MAX_LINKS = 5
LONG_POST_WORDS = 3000
MAX_CANDIDATES_PER_TARGET = 3
HTTP_TIMEOUT = 15
USER_AGENT = "Mozilla/5.0 (compatible; ImageKit-dam-interlinking/1.0)"
MUST_FIX = ("BROKEN", "TRACKING", "KILLED", "SELF", "DUPLICATE")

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
    """(kind, absolute_url). kind: blog | guide | registration | product | external | anchor | other."""
    h = href.strip()
    low = h.lower()
    if low.startswith("#"):
        return "anchor", h
    if low.startswith(("mailto:", "tel:")):
        return "other", h
    if low.startswith("//"):
        h, low = "https:" + h, "https:" + low
    if low.startswith("/"):
        h = SITE + h
        low = h.lower()
    if re.match(r"^https?://(www\.)?imagekit\.io(/|$|\?|#)", low):
        path = urllib.parse.urlparse(h).path.lower().rstrip("/") + "/"
        if path.startswith("/blog/"):
            return "blog", h
        if path == "/guides/digital-asset-management/":
            return "guide", h
        if path.startswith("/registration"):
            return "registration", h
        return "product", h
    if re.match(r"^https?://docs\.imagekit\.io(/|$)", low):
        return "product", h
    if re.match(r"^https?://", low):
        return "external", h
    return "other", h


def has_tracking(url, kind):
    """Internal links must not carry utm (or, for blog/guide links, any) query parameters."""
    q = urllib.parse.urlparse(url).query
    if not q:
        return False
    if kind in ("blog", "guide"):
        return True
    return any(k.lower().startswith("utm_") for k, _ in urllib.parse.parse_qsl(q, keep_blank_values=True))


def clean_url(url, kind):
    """The URL with tracking removed, full imagekit.io form and trailing slash for blog/guide."""
    u = urllib.parse.urlparse(url)
    if kind in ("blog", "guide"):
        path = u.path if u.path.endswith("/") else u.path + "/"
        return urllib.parse.urlunparse(("https", "imagekit.io", path, "", "", u.fragment if kind == "guide" else ""))
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
    return urllib.parse.urlunparse((u.scheme, u.netloc, u.path, u.params, urllib.parse.urlencode(q), u.fragment))


def links_in(text):
    """(anchor, href) pairs for Markdown and HTML links."""
    found = [(m.group(1), m.group(2)) for m in LINK_RE.finditer(text)]
    found += [(m.group(2), m.group(1)) for m in HTML_LINK_RE.finditer(text)]
    return found


def read_post(path):
    with open(path, encoding="utf-8") as fh:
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
    body, in_code = [], False
    for n in range(start, len(lines)):
        raw = lines[n]
        if raw.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            body.append((n + 1, raw))
    return lines, fm, start, body


# --------------------------------------------------------------------------- network

def make_ssl_context():
    ctx = ssl.create_default_context()
    for env in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE"):
        f = os.environ.get(env)
        if f and os.path.exists(f):
            try:
                ctx.load_verify_locations(cafile=f)
            except (ssl.SSLError, OSError):
                pass
    return ctx


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url, ctx, want_body=False):
    """Follow redirects by hand. Returns {status, final_url, error, body}."""
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler(), urllib.request.HTTPSHandler(context=ctx), _NoRedirect())
    current = url
    for _ in range(10):
        status, location, body = None, None, None
        for method in (("GET",) if want_body else ("HEAD", "GET")):
            req = urllib.request.Request(current, method=method, headers={
                "User-Agent": USER_AGENT, "Accept": "text/html,*/*;q=0.8"})
            try:
                with opener.open(req, timeout=HTTP_TIMEOUT) as resp:
                    status = resp.status
                    if want_body:
                        body = resp.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                status = e.code
                location = e.headers.get("Location") if e.headers else None
            except (urllib.error.URLError, socket.timeout, ssl.SSLError, ConnectionError, OSError) as e:
                return {"status": None, "final_url": current, "error": str(getattr(e, "reason", e)), "body": None}
            if method == "HEAD" and status in (400, 403, 404, 405, 406, 429, 500, 501, 502, 503):
                continue
            break
        if status in (301, 302, 303, 307, 308) and location:
            current = urllib.parse.urljoin(current, location)
            continue
        return {"status": status, "final_url": current, "error": None, "body": body}
    return {"status": None, "final_url": current, "error": "too many redirects", "body": None}


def same_page(a, b):
    pa, pb = urllib.parse.urlparse(a), urllib.parse.urlparse(b)
    ha, hb = pa.netloc.lower().replace("www.", ""), pb.netloc.lower().replace("www.", "")
    return ha == hb and pa.path.rstrip("/").lower() == pb.path.rstrip("/").lower()


def guide_blog_links(html):
    found = []
    for href in re.findall(r'href="([^"]+)"', html):
        p = blog_path(urllib.parse.urljoin(GUIDE_URL, href))
        if p and p not in found:
            found.append(p)
    return found


def load_guide_links(network, ctx):
    """Blog posts the DAM guide links to: live page if reachable, else data/dam-guide-links.txt."""
    if network:
        r = fetch(GUIDE_URL, ctx, want_body=True)
        if r["status"] == 200 and r["body"]:
            live = guide_blog_links(r["body"])
            if live:
                return set(live), "live DAM guide page"
    return load_list("dam-guide-links.txt"), "data/dam-guide-links.txt (live page not checked)"


# --------------------------------------------------------------------------- link tracker

def scan_blog(blog_dir, killed):
    """Every link between blog posts in the repo.

    Returns {"inbound": {target_path: [(source_path, anchor), ...]},
             "to_guide": {source_path: [anchor, ...]}, "posts": set(paths)}
    """
    inbound, to_guide, posts = {}, {}, set()
    for name in sorted(os.listdir(blog_dir)):
        if not name.endswith((".mdoc", ".md")):
            continue
        src = "/blog/" + os.path.splitext(name)[0] + "/"
        posts.add(src)
        if src in killed:
            continue
        try:
            _, _, _, body = read_post(os.path.join(blog_dir, name))
        except OSError:
            continue
        seen = set()
        for _, raw in body:
            for anchor, href in links_in(raw):
                kind, url = classify(href)
                a = strip_markup(anchor).strip()
                if kind == "guide":
                    to_guide.setdefault(src, []).append(a)
                elif kind == "blog":
                    tgt = blog_path(url)
                    if tgt and tgt != src and tgt not in seen:
                        seen.add(tgt)
                        inbound.setdefault(tgt, []).append((src, a))
    return {"inbound": inbound, "to_guide": to_guide, "posts": posts}


def tracker_entry(tracker, target, exclude):
    """Inbound links to one DAM post from other posts (not counting the post being edited)."""
    if not tracker:
        return None
    rows = [(s, a) for s, a in tracker["inbound"].get(target, []) if s != exclude]
    anchors = {}
    for _, a in rows:
        anchors[a.lower()] = anchors.get(a.lower(), 0) + 1
    top = sorted(anchors.items(), key=lambda kv: -kv[1])[:3]
    return {"linking_posts": len(rows), "top_anchors": [f"{a} ({n})" for a, n in top]}


# --------------------------------------------------------------------------- analysis

def analyse(post, blog_dir_arg=None, network=True, slug_arg=None):
    lines, fm, start, body = read_post(post)
    targets = load_targets()
    by_url = {t["url"]: t for t in targets}
    killed = load_list("killed-posts.txt")
    ctx = make_ssl_context()
    guide_paired, guide_source = load_guide_links(network, ctx)
    blog_dir = find_blog_dir(post, blog_dir_arg)
    tracker = scan_blog(blog_dir, killed) if blog_dir else None

    if slug_arg:
        slug, slug_source = slug_arg, "--slug"
    elif fm.get("slug"):
        slug, slug_source = fm["slug"], "front matter"
    else:
        slug, slug_source = os.path.splitext(os.path.basename(post))[0], "file name"
    slug = slug.strip().rstrip("/").split("/")[-1]
    own = "/blog/" + slug + "/"
    own_target = by_url.get(own)
    known = own_target is not None or (tracker is not None and own in tracker["posts"])
    slug_warning = None
    if slug_source == "file name" and not known:
        slug_warning = (f"SLUG NOT RECOGNISED: \"{slug}\" (from the file name) is not one of the 109 DAM posts"
                        + (" or any post in the blog repo" if tracker else "")
                        + ". If this is a new post, ignore this. If it is an existing post, ask the writer for its slug "
                          "and re-run with --slug <slug>.")
    words = sum(len(re.findall(r"[A-Za-z0-9']+", strip_markup(r))) for _, r in body)

    # ---------------------------------------------------------------- existing links
    links = []
    for ln, raw in body:
        for anchor, href in links_in(raw):
            kind, url = classify(href)
            if kind in ("anchor", "other", "external"):
                continue
            a = strip_markup(anchor).strip()
            link = {"line": ln, "anchor": a, "href": href, "kind": kind, "flags": [],
                    "in_heading": bool(HEADING_RE.match(raw)), "dam_post": False, "target": None}
            flag = link["flags"].append
            if kind == "blog":
                p = blog_path(url)
                link["target"] = p
                t = by_url.get(p)
                link["dam_post"] = bool(t) and p not in killed
                link["target_keyword"] = t["keyword"] if t else None
                if p == own:
                    flag("SELF: links to the post itself; remove the link")
                if p in killed:
                    flag("KILLED: target post is being removed; remove the link")
                if tracker and p and p not in tracker["posts"]:
                    flag("BROKEN: no post with this slug in the blog repo; remove the link")
                if not t and p not in killed:
                    flag("OUTSIDE MAP: not one of the 109 DAM posts (not counted in the 5)")
                link["tracker"] = tracker_entry(tracker, p, own) if link["dam_post"] else None
            elif kind == "guide":
                link["target"] = GUIDE_URL
                link["dam_post"] = True
                link["target_keyword"] = GUIDE_KEYWORD
            if kind != "registration" and has_tracking(url, kind):
                flag(f"TRACKING: internal link with tracking parameters; use {clean_url(url, kind)}")
            elif kind in ("blog", "guide"):
                want = clean_url(url, kind)
                if href.strip() != want:
                    flag(f"FORMAT: use {want}")
            if link["in_heading"]:
                flag("IN HEADING: links belong in body text")
            if a.lower().strip(" .:!") in GENERIC_ANCHORS or re.match(r"^(https?://|www\.)", a.lower()):
                flag("GENERIC ANCHOR: say what the reader gets")
            if kind in ("blog", "guide") and a:
                owner = anchor_owner(a, targets)
                tgt = link["target"]
                if owner and tgt and owner != tgt and owner != own and owner not in killed:
                    okw = GUIDE_KEYWORD if owner == GUIDE_URL else by_url[owner]["keyword"]
                    where = owner if owner.startswith("http") else SITE + owner
                    flag(f"RESERVED ANCHOR: \"{a}\" is the keyword of {where} (\"{okw}\"); point it there or change the anchor")
            if kind == "registration" and not CTA_RE.search(strip_markup(raw)) and "imagekit" not in a.lower():
                flag("CHECK: registration link outside a clear call to action")
            links.append(link)

    seen = {}
    for l in links:
        tgt = l["target"]
        if tgt and l["kind"] in ("blog", "guide"):
            if tgt in seen:
                l["flags"].append(f"DUPLICATE: same target already linked on line {seen[tgt]}; remove this one")
            else:
                seen[tgt] = l["line"]
    linked_targets = set(seen)

    # live check of every ImageKit link (blog posts already checked against the repo when found)
    link_check = "done" if network else "skipped (--no-network)"
    if network:
        cache = {}
        for l in links:
            if l["kind"] == "anchor" or any(f.startswith(("KILLED", "SELF", "BROKEN")) for f in l["flags"]):
                continue
            _, url = classify(l["href"])
            check = clean_url(url, l["kind"]) if l["kind"] != "registration" else url
            if check not in cache:
                cache[check] = fetch(check, ctx)
            r = cache[check]
            if r["error"]:
                if "Network is unreachable" in r["error"] or "Name or service" in r["error"] or "Tunnel" in r["error"]:
                    link_check = "skipped (no network access)"
                    break
                l["flags"].append(f"CHECK: could not load the page ({r['error']}); open it in a browser")
            elif r["status"] in (404, 410):
                l["flags"].append(f"BROKEN: page returns {r['status']}; remove the link or replace the target")
            elif r["status"] and r["status"] >= 400:
                l["flags"].append(f"CHECK: page returned {r['status']}; open it in a browser")
            elif not same_page(check, r["final_url"]):
                l["flags"].append(f"REDIRECT: goes to {r['final_url']}; link the final URL instead")

    for l in links:
        l["must_fix"] = [f for f in l["flags"] if f.startswith(MUST_FIX)]
        l["review"] = [f for f in l["flags"] if not f.startswith(MUST_FIX)]

    counted = [l for l in links if l["dam_post"] and not l["must_fix"]]
    must_fix_links = [l for l in links if l["must_fix"]]

    # ---------------------------------------------------------------- DAM guide, both directions
    guide_links = [l for l in links if l["kind"] == "guide" and not any(f.startswith("BROKEN") for f in l["flags"])]
    guide_to_post = own in guide_paired
    post_to_guide = bool(guide_links)
    if guide_to_post and post_to_guide:
        guide_status = "OK: linked both ways"
    elif guide_to_post:
        guide_status = ("MUST FIX: the DAM guide links to this post but this post doesn't link back. "
                        f"Add a link to {GUIDE_URL} (anchor \"{GUIDE_KEYWORD}\"); it takes one of the 5 slots.")
    elif post_to_guide:
        guide_status = "OK: this post links to the guide. (The guide doesn't link back, which is fine: it is the primary resource.)"
    else:
        guide_status = "No back-link needed: the guide does not link to this post. Link the guide only where the post uses \"digital asset management\" as a general term."

    # ---------------------------------------------------------------- candidates
    eligible = []
    for ln, raw in body:
        s = raw.strip()
        if not s or HEADING_RE.match(raw) or s.startswith(("{%", "<", "|", "![")) or s == "---":
            continue
        txt = text_without_links(raw).strip()
        if len(re.findall(r"[A-Za-z]+", txt)) < 6:
            continue
        eligible.append((ln, raw, txt))

    first_third = start + (len(lines) - start) / 3
    rank = {"exact": 0, "variant": 1, "partial": 2}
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
            hits.sort(key=lambda h: (rank[h["match"]], h["line"]))
            candidates.append({"url": t["full_url"], "keyword": t["keyword"], "title": t["title"],
                               "best_match": hits[0]["match"], "mentions": len(hits),
                               "tracker": tracker_entry(tracker, t["url"], own),
                               "passages": hits[:MAX_CANDIDATES_PER_TARGET]})
    candidates.sort(key=lambda c: (rank[c["best_match"]],
                                   c["tracker"]["linking_posts"] if c["tracker"] else 0, -c["mentions"]))

    guide_hits = []
    if GUIDE_URL not in linked_targets:
        for ln, raw, txt in eligible:
            if re.search(r"\bdigital asset management\b", txt, re.I):
                guide_hits.append({"line": ln, "match": "exact", "text": txt[:300], "early": ln <= first_third})
            elif re.search(r"\bDAM\b", txt):
                guide_hits.append({"line": ln, "match": "DAM", "text": txt[:300], "early": ln <= first_third})
        guide_hits.sort(key=lambda h: (h["match"] != "exact", h["line"]))

    cta = []
    for ln, raw in body:
        if CTA_RE.search(strip_markup(raw)):
            reg = [l for l in links if l["line"] == ln and l["kind"] == "registration"]
            cta.append({"line": ln, "heading": bool(HEADING_RE.match(raw)),
                        "text": strip_markup(raw).strip()[:300], "has_registration_link": bool(reg)})

    own_inbound = tracker_entry(tracker, own, own) if own_target else None

    return {
        "post": post, "slug": own, "slug_source": slug_source, "slug_warning": slug_warning, "title": fm.get("title", ""), "words": words,
        "long_post": words >= LONG_POST_WORDS, "max_links": MAX_LINKS,
        "own_keyword": own_target["keyword"] if own_target else None,
        "blog_repo_found": bool(blog_dir), "link_check": link_check,
        "own_inbound": own_inbound,
        "dam_guide": {"url": GUIDE_URL, "keyword": GUIDE_KEYWORD, "source": guide_source,
                      "guide_links_to_post": guide_to_post, "post_links_to_guide": post_to_guide,
                      "status": guide_status, "guide_link_lines": [l["line"] for l in guide_links],
                      "candidate_passages": guide_hits[:5]},
        "existing_links": links, "must_fix_count": len(must_fix_links),
        "counted_dam_links": len(counted),
        "candidates": candidates, "cta_lines": cta, "registration_url": REGISTRATION_URL,
    }


# --------------------------------------------------------------------------- output

def fmt_tracker(tr):
    if tr is None:
        return "tracker: n/a (blog repo not found)"
    s = f"linked from {tr['linking_posts']} other post(s)"
    if tr["top_anchors"]:
        s += "; anchors used: " + ", ".join(tr["top_anchors"])
    return s


def print_text(r):
    p = print
    p(f"# Interlinking analysis: {r['title'] or r['post']}")
    p(f"Path: {r['post']}")
    if r["slug_warning"]:
        p("WARNING " + r["slug_warning"])
    p(f"Slug: {r['slug']} (from {r['slug_source']})   Words: {r['words']}" + ("   (3000+ words: long post)" if r["long_post"] else ""))
    p(f"Own keyword: {r['own_keyword'] or 'not one of the 109 DAM posts'}")
    p(f"Blog repo found: {'yes' if r['blog_repo_found'] else 'no (broken-slug check and link tracker skipped)'}")
    p(f"Live link check: {r['link_check']}")
    if r["own_inbound"]:
        p(f"This post is {fmt_tracker(r['own_inbound'])}")

    g = r["dam_guide"]
    p("")
    p(f"## DAM guide back-link (guide's list from: {g['source']})")
    p(f"Guide -> this post: {'yes' if g['guide_links_to_post'] else 'no'}   "
      f"This post -> guide: {'yes, line ' + ', '.join(map(str, g['guide_link_lines'])) if g['post_links_to_guide'] else 'no'}")
    p(g["status"])
    for h in g["candidate_passages"]:
        p(f"  guide passage L{h['line']} [{h['match']}{', early' if h['early'] else ''}]: {h['text']}")

    p("")
    p(f"## Existing links ({len(r['existing_links'])} ImageKit links; {r['must_fix_count']} with must-fix problems; "
      f"{r['counted_dam_links']} sound DAM interlinks count toward the 5)")
    if not r["existing_links"]:
        p("none")
    for l in r["existing_links"]:
        tag = l["kind"].upper()
        if l.get("target_keyword"):
            tag += f" (keyword: {l['target_keyword']})"
        p(f"L{l['line']} {tag}: [{l['anchor']}]({l['href']})")
        for f in l["must_fix"]:
            p(f"    - MUST FIX {f}")
        for f in l["review"]:
            p(f"    - review {f}")
        if l.get("tracker"):
            p(f"    - {fmt_tracker(l['tracker'])}")

    p("")
    p(f"## Candidate passages for new DAM links ({len(r['candidates'])} posts matched; "
      "within a match level, posts with fewer inbound links come first)")
    if not r["candidates"]:
        p("none found by keyword; look for topical matches in data/link-map.csv")
    for c in r["candidates"]:
        p(f"- {c['url']}  keyword: \"{c['keyword']}\"  best: {c['best_match']}  mentions: {c['mentions']}")
        p(f"    title: {c['title']}")
        p(f"    {fmt_tracker(c['tracker'])}")
        for h in c["passages"]:
            p(f"    L{h['line']} [{h['match']}{', early' if h['early'] else ''}]: {h['text']}")

    p("")
    p("## Call-to-action lines (link to " + r["registration_url"] + ", not counted in the 5)")
    if not r["cta_lines"]:
        p("none found")
    for c in r["cta_lines"]:
        state = "has registration link" if c["has_registration_link"] else "NO registration link"
        p(f"L{c['line']}{' (heading)' if c['heading'] else ''} {state}: {c['text']}")


def main():
    ap = argparse.ArgumentParser(description="Interlinking analysis of one blog post against the 109 DAM posts.")
    ap.add_argument("post")
    ap.add_argument("--slug", help="the post's slug, when the file name isn't the slug (e.g. a downloaded draft)")
    ap.add_argument("--blog-dir", help="root of the imagekit-blog clone (found automatically if run inside it)")
    ap.add_argument("--no-network", action="store_true", help="skip the live link check and the live DAM guide read")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isfile(a.post):
        sys.exit(f"File not found: {a.post}")
    if not a.post.lower().endswith((".mdoc", ".md")):
        sys.exit("Only .mdoc and .md files are supported.")
    r = analyse(a.post, a.blog_dir, network=not a.no_network, slug_arg=a.slug)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print_text(r)


if __name__ == "__main__":
    main()
