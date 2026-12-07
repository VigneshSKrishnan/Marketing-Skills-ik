#!/usr/bin/env python3
"""List the places in an ImageKit blog post (.mdoc) where a reader-assist image would help.

Usage: python3 find_image_gaps.py <path/to/post.mdoc> [--run 500]

Read-only. Prints the post's front matter (title, slug), then one block per H2/H3 section with:
  - line range and word count
  - visuals already present (images, tables, videos, galleries, code blocks)
  - the longest run of words with no visual
  - hints: ordered lists (steps), comparisons ("vs", "versus", "compared"), numbers
and a GAP flag when a section has no visual and is long, or a text run exceeds --run words.
It also prints the 1-image-per-500-words baseline and a word-position timeline of the visuals.
The skill uses this as a starting point; the final choice of spots is a reading judgement.
"""
import re
import sys
from datetime import date
from pathlib import Path

VISUAL_PATTERNS = {
    "image": re.compile(r"!\[[^\]]*\]\([^)]+\)|\{%\s*image\b"),
    "gallery": re.compile(r"\{%\s*gallery\b"),
    "video": re.compile(r"\{%\s*(video|youtube|codepen)\b"),
    "table": re.compile(r"\{%\s*table\b|^\s*\|.*\|\s*$"),
}
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{2,3})\s+(.*)$")
ORDERED = re.compile(r"^\s*\d+[.)]\s+")
COMPARE = re.compile(r"\b(vs\.?|versus|compared (to|with)|comparison|difference between|before and after)\b", re.I)
NUMBER = re.compile(r"\b\d+(\.\d+)?\s?(%|ms|s|kb|mb|gb|x)\b", re.I)


def words(text: str) -> int:
    text = re.sub(r"\{%.*?%\}", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]+\)", r"\1", text)
    return len(re.findall(r"[A-Za-z0-9][\w'’-]*", text))


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    run_limit = 500
    if "--run" in args:
        run_limit = int(args[args.index("--run") + 1])
    path = Path(args[0])
    if not path.is_file():
        print(f"ERROR: {path} not found")
        return 1
    lines = path.read_text(encoding="utf-8").splitlines()

    # front matter
    body_start = 0
    fm = {}
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                body_start = i + 1
                break
            m = re.match(r'^(\w+):\s*"?(.*?)"?\s*$', lines[i])
            if m:
                fm[m.group(1)] = m.group(2)
    print(f"Post: {path}")
    print(f"Slug: {path.stem}")
    print(f"Title: {fm.get('title', '(none)')}")
    print(f"Description: {fm.get('description', '(none)')}")
    last = fm.get("updatedDate") or fm.get("pubDate") or ""
    age_months = None
    try:
        y, m, d = (int(x) for x in last[:10].split("-"))
        today = date.today()
        age_months = (today.year - y) * 12 + (today.month - m) - (1 if today.day < d else 0)
    except ValueError:
        pass
    print(f"pubDate: {fm.get('pubDate', '(none)')} | updatedDate: {fm.get('updatedDate', '(none)')}")
    if age_months is None:
        print("Age: unknown (no valid pubDate/updatedDate)")
    else:
        flag = "  -> 6 MONTHS OR OLDER: check ImageKit screenshots with the writer" if age_months >= 6 else ""
        print(f"Age: {age_months} months since last update{flag}")
    print()

    # existing images, with likely ImageKit screenshots marked
    img_re = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
    shot_re = re.compile(r"screen ?shot|screenshot|dashboard|media[- ]library|console|settings|imagekit|ui|interface|\bimage-\d+\b", re.I)
    found = []
    for idx in range(body_start, len(lines)):
        for m in img_re.finditer(lines[idx]):
            alt, url = m.group(1), m.group(2)
            likely = bool(shot_re.search(alt) or shot_re.search(url.rsplit("/", 1)[-1]))
            found.append((idx + 1, alt, url, likely))
        if "{% gallery" in lines[idx] or "<img" in lines[idx]:
            for url in re.findall(r"https?://[^\s\"')]+\.(?:png|jpe?g|webp|gif|avif)[^\s\"')]*", lines[idx]):
                likely = bool(shot_re.search(url.rsplit("/", 1)[-1]))
                found.append((idx + 1, "(gallery/img tag)", url, likely))
    print(f"Existing images: {len(found)}")
    for ln, alt, url, likely in found:
        mark = "SCREENSHOT? " if likely else "            "
        print(f"  {mark}line {ln}: \"{alt[:70]}\" {url}")
    print()

    sections = []
    cur = {"title": "(intro)", "level": 2, "start": body_start + 1, "lines": []}
    in_code = False
    for idx in range(body_start, len(lines)):
        line = lines[idx]
        if FENCE.match(line):
            in_code = not in_code
            cur["lines"].append((idx + 1, line, True))
            continue
        h = HEADING.match(line) if not in_code else None
        if h:
            sections.append(cur)
            cur = {"title": h.group(2).strip(), "level": len(h.group(1)), "start": idx + 1, "lines": []}
            continue
        cur["lines"].append((idx + 1, line, in_code))
    sections.append(cur)

    # listicle detection: title words + numbered headings
    title = fm.get("title", "")
    title_hit = re.search(r"\b(alternatives?|best|top \d+|\d+ (best|top)|tools|software|platforms|competitors|vs\.?|comparison)\b", title, re.I)
    numbered = [(s["start"], s["title"]) for s in sections
                if s["title"] != "(intro)" and re.match(r"^(\d+\\?[.):]|#\d+\b)\s*", s["title"])]
    if title_hit or len(numbered) >= 3:
        why = []
        if title_hit:
            why.append(f'title has "{title_hit.group(0)}"')
        if numbered:
            why.append(f"{len(numbered)} numbered headings")
        print(f"LISTICLE: likely ({'; '.join(why)}) -> screenshot each listed product's landing page")
        for ln, t in numbered:
            print(f"  item at line {ln}: {t}")
        print()

    total_words = 0
    total_visuals = 0
    gaps = 0
    for s in sections:
        if not s["lines"] and s["title"] == "(intro)":
            continue
        end = s["lines"][-1][0] if s["lines"] else s["start"]
        visuals = {}
        run = best_run = 0
        run_start = best_start = s["start"]
        wc = 0
        ordered = 0
        compare = False
        numbers = 0
        code_open = False
        for ln, text, is_code in s["lines"]:
            if FENCE.match(text):
                if not code_open:
                    visuals["code"] = visuals.get("code", 0) + 1
                code_open = not code_open
                run = 0
                run_start = ln
                continue
            if is_code:
                continue
            hit = False
            for name, pat in VISUAL_PATTERNS.items():
                if pat.search(text):
                    if name == "table" and text.strip().startswith("|") and visuals.get("_in_md_table"):
                        hit = True
                        break
                    visuals[name] = visuals.get(name, 0) + 1
                    if name == "table" and text.strip().startswith("|"):
                        visuals["_in_md_table"] = 1
                    hit = True
                    break
            if not text.strip().startswith("|"):
                visuals.pop("_in_md_table", None)
            if hit:
                run = 0
                run_start = ln
                continue
            w = words(text)
            wc += w
            if run == 0:
                run_start = ln
            run += w
            if run > best_run:
                best_run, best_start = run, run_start
            if ORDERED.match(text):
                ordered += 1
            if COMPARE.search(text) or COMPARE.search(s["title"]):
                compare = True
            numbers += len(NUMBER.findall(text))
        visuals.pop("_in_md_table", None)
        nvis = sum(visuals.values())
        total_words += wc
        total_visuals += sum(v for k, v in visuals.items() if k != "code")
        gap = (nvis == 0 and wc >= 150) or best_run >= run_limit
        gaps += gap
        indent = "  " if s["level"] == 3 else ""
        flag = "GAP  " if gap else "ok   "
        print(f"{indent}{flag}{'#' * s['level']} {s['title']}")
        print(f"{indent}     lines {s['start']}-{end} | {wc} words | visuals: {', '.join(f'{k}×{v}' for k, v in visuals.items()) or 'none'}")
        print(f"{indent}     longest text run: {best_run} words from line {best_start}")
        hints = []
        if ordered >= 3:
            hints.append(f"ordered list ({ordered} items) → roadmap?")
        if compare:
            hints.append("comparison language → comparison?")
        if numbers >= 3:
            hints.append(f"{numbers} numbers → stat cards?")
        if hints:
            print(f"{indent}     hints: {'; '.join(hints)}")
    # H2 overview: each H2 with its H3 children added up, plus parallel-item detection
    print()
    print("H2 overview (H2 + its H3 sub-sections together). CANDIDATE = worth an image:")
    bold_bullet = re.compile(r"^\s*[-*+]\s+\**\s*\*\*[^*]+\*\*")
    groups = []
    for s in sections:
        if s["level"] == 2 or not groups:
            groups.append({"title": s["title"], "start": s["start"], "subs": [], "secs": [s]})
        else:
            groups[-1]["subs"].append(s["title"])
            groups[-1]["secs"].append(s)
    for g in groups:
        text_lines = [t for sec in g["secs"] for (_, t, code) in sec["lines"] if not code]
        wc = sum(words(t) for t in text_lines)
        vis = sum(1 for t in text_lines if any(p.search(t) for p in VISUAL_PATTERNS.values()))
        bullets = sum(1 for t in text_lines if bold_bullet.match(t))
        parallel = max(len(g["subs"]), bullets)
        reasons = []
        if vis == 0 and wc >= 150:
            reasons.append(f"{wc} words, no visual")
        if parallel >= 3 and vis == 0:
            kind = f"{len(g['subs'])} parallel sub-sections" if len(g["subs"]) >= bullets else f"{bullets} bold-lead bullets"
            reasons.append(kind + " -> hub / cards layout")
        flag = "CANDIDATE " if reasons else "          "
        print(f"  {flag}line {g['start']}: {g['title']} | {wc} words, {vis} visuals" + (f" | {'; '.join(reasons)}" if reasons else ""))
    # 1 image per 500 words baseline + timeline of visuals by word position
    print()
    pos = 0
    events = []  # (word position, line, kind, label)
    heads = {}
    for sec in sections:
        heads[sec["start"]] = sec["title"]
    in_code = False
    for idx in range(body_start, len(lines)):
        t = lines[idx]
        if FENCE.match(t):
            if not in_code:
                events.append((pos, idx + 1, "visual", "code block"))
            in_code = not in_code
            continue
        if in_code:
            continue
        h = HEADING.match(t)
        if h:
            events.append((pos, idx + 1, "heading", h.group(2).strip()))
            continue
        hit = next((n for n, p in VISUAL_PATTERNS.items() if p.search(t)), None)
        if hit and not (hit == "table" and t.strip().startswith("|") and events and events[-1][3] == "table" and events[-1][1] == idx):
            events.append((pos, idx + 1, "visual", hit))
            continue
        pos += words(t)
    target = max(1, round(total_words / 500))
    real = [e for e in events if e[2] == "visual" and e[3] != "code block"]
    print(f"Baseline: {total_words} words -> about {target} visuals at 1 per 500 words; the post has {len(real)} (code blocks not counted).")
    print("Stretches over 500 words with no image/table/video (positions are word counts from the top):")
    last_pos, last_line = 0, body_start + 1
    any_gap = False
    for e in real + [(pos, len(lines), "visual", "END")]:
        if e[0] - last_pos > 500:
            any_gap = True
            n = (e[0] - last_pos) // 500
            print(f"  words {last_pos}-{e[0]} (lines {last_line}-{e[1]}): {e[0] - last_pos} words -> needs about {n} more visual{'s' if n > 1 else ''}")
        last_pos, last_line = e[0], e[1]
    if not any_gap:
        print("  none")
    print("Heading positions (word count where each section starts):")
    for e in events:
        if e[2] == "heading":
            print(f"  word {e[0]:>5} | line {e[1]:>4} | {e[3]}")
        elif e[3] != "code block":
            print(f"  word {e[0]:>5} | line {e[1]:>4} |   [existing {e[3]}]")
    print()
    print(f"Total: {total_words} words, {total_visuals} existing images/tables/videos, {gaps} sections flagged GAP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
