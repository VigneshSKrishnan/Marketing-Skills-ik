# dam-interlinking

A Claude Code skill that interlinks **one** ImageKit blog post with the 109 DAM posts from the **DAM - Organic Refresh Project** sheet, so the whole team links the right post with the right anchor.

For the post you give it, it:

1. **Fixes what must be fixed:** broken links, `?utm_` parameters on internal links, links to killed posts or to the post itself, repeat links, and a missing DAM guide back-link.
2. **Audits the other links** and suggests what to keep, fix, retarget or remove.
3. **Picks the best 5 DAM links** from the existing ones plus new candidates. Each new one has the passage, the anchor (built on the target post's keyword) and the reason. On a refresh this can mean removing weaker existing links.
4. **Applies the must-fix items and the changes you approve** to that one file. It never commits or pushes.

It also has a **link tracker**: for each of the 109 DAM posts, how many other posts link to it and with which anchors. The tracker steers suggestions toward posts that get few links, and you can see the whole picture with `tracker.py`.

## The linking rules

| Rule | What it means |
|---|---|
| **Best 5 DAM interlinks** | Existing links and new candidates compete for 5 slots; existing links that lose out are suggested for removal. Posts of 3,000+ words can get up to 3 extra **optional** suggestions; add them only if the reader needs them. |
| **Relevance first, then the tracker** | A link is suggested only where the passage is about the target post's topic. Between equal choices, the DAM post with fewer linking posts wins. |
| **Must fix** | Broken links (no such post, or 404/410) are removed; `?utm_` parameters on internal links are stripped; links to killed posts, to the post itself and repeat links are removed. Registration links keep their tracking. |
| **Anchor = the target's core keyword** | The anchor uses the keyword from `data/link-map.csv`, as it appears in your sentence or in a close form. If your sentence doesn't have it, you get a small before/after rewrite to approve. No new sentences just to place a link. |
| **One keyword, one post** | Each post's keyword links only to that post, everywhere on the blog. The more specific keyword wins ("digital asset management for agencies" goes to the agencies post). |
| **DAM guide** | "digital asset management" as a general term links to the [DAM guide](https://imagekit.io/guides/digital-asset-management/). If the guide links to a post, that post must link back (a must-fix if missing). The back-link is never removed and is one of the 5. A post may link to the guide without the guide linking to it. The guide's list is read live from the page. |
| **Placement** | Body sentences only (never headings), each target once, never two links in one sentence, spread across the post. |
| **Never link to** | The post itself, killed posts (`data/killed-posts.txt`), or posts that don't exist. |
| **URL format** | `[anchor](https://imagekit.io/blog/<slug>/)`: full URL, trailing slash, no `?utm_` parameters on internal blog links. |
| **Calls to action** | "Try ImageKit", "sign up", "start for free" always link to `https://imagekit.io/registration/`. Not counted in the 5. |
| **Product pages** | Only when the line is about that product capability. Not counted in the 5. |

## Files

```
dam-interlinking/
  SKILL.md                    # instructions Claude follows
  scripts/interlink.py        # analysis of one post (Python 3, standard library only)
  scripts/tracker.py          # blog-wide DAM link tracker
  scripts/build_data.py       # rebuilds the data files (maintainers)
  data/link-map.csv           # the 109 DAM posts: url, keyword, title, description, in_dam_guide
  data/dam-guide-links.txt    # posts the DAM guide links to (they must link back)
  data/killed-posts.txt       # posts being removed; nothing should link to them
  .claude-plugin/plugin.json
```

## Requirements

- [Claude Code](https://code.claude.com/docs)
- Python 3.9 or later (nothing to `pip install`)
- Your post as a `.mdoc` or `.md` file. A local clone of `imagekit-internal/imagekit-blog` is optional; with it, links to posts that don't exist are caught too.

## Install

Same as `blog-final-check` (see its [README](../blog-final-check/README.md#install) for the GitHub credentials step).

**Option A: plugin marketplace (recommended).** In Claude Code:

```
/plugin marketplace add VigneshSKrishnan/Marketing-Skills-ik
```

```
/plugin install dam-interlinking@imagekit-marketing-skills
```

Choose the **user** scope, then run `/reload-plugins`. The command is **`/dam-interlinking:dam-interlinking`**. If you already added the marketplace for `blog-final-check`, run `claude plugin marketplace update imagekit-marketing-skills` first.

**Option B: copy into your skills folder.**

```bash
git clone https://github.com/VigneshSKrishnan/Marketing-Skills-ik.git
```

```bash
mkdir -p ~/.claude/skills && cp -R Marketing-Skills-ik/dam-interlinking ~/.claude/skills/
```

Restart Claude Code. The command is **`/dam-interlinking`**.

## Run it

Start Claude Code in your blog clone (or wherever your draft is) and run:

```
/dam-interlinking:dam-interlinking src/content/blog/dam-demo.mdoc
```

Or just ask: "Interlink src/content/blog/dam-demo.mdoc."

You get a report with four parts:

| Part | Numbered | What it is |
|---|---|---|
| ❌ Must fix | M1, M2, … | Broken links, tracking parameters, killed/self/repeat links, missing guide back-link. Always applied unless you ask to skip one |
| Audit of existing links | A1, A2, … | Keep / Fix / Retarget / Remove, with the reason |
| Top links to add | L1–L5 | Line, quoted sentence, the sentence with the link in place, why |
| Optional (3,000+ words) | O1–O3 | Only if the reader needs them |
| Calls to action and product links | C1, … | Registration links for "try ImageKit" lines |

The M items are applied. Reply with the other numbers you want applied (e.g. `A2, L1, L3, C1`), `all` or `none`. Claude edits only those lines, re-checks the post, and tells you the final link count. Then run `blog-final-check` before publishing.

### Run only the analysis

```bash
python3 path/to/dam-interlinking/scripts/interlink.py src/content/blog/dam-demo.mdoc
```

| Option | What it does |
|---|---|
| `--slug SLUG` | The post's slug, when the file name isn't the slug (e.g. a downloaded draft) |
| `--blog-dir PATH` | Path to the imagekit-blog clone, if you're not running inside it (enables the broken-slug check and the tracker) |
| `--no-network` | Skip the live link check and read the guide's list from `data/dam-guide-links.txt` |
| `--json` | Print JSON instead of text |

The script only finds candidates by keyword (`exact`, `variant` such as plurals or "DAM", or `partial` where the keyword's words appear close together). Claude also finds topical matches without the keyword and makes the final choice.

### The link tracker

From your blog clone:

```bash
python3 path/to/dam-interlinking/scripts/tracker.py --csv dam-links.csv
```

Or ask Claude: "Show the DAM link tracker." It lists:
- orphan DAM posts (no other post links to them) and posts with only 1–2 linking posts
- posts the DAM guide links to that don't link back
- anchors that belong to another post's keyword
- every must-fix link across the blog (broken, tracking parameters, killed posts)
- a full table of the 109 posts

It's built from your local clone each time, so `git pull` first for current numbers. `--csv` also saves the table so you can paste it into the sheet.

## Updating the data

When the sheet changes (new posts, new keywords), or the DAM guide's list of blog links changes:

1. In the sheet: **File → Download → Comma-separated values (.csv)**.
2. From the root of your clone of this repo, with a fresh clone of the blog repo:

   ```bash
   python3 dam-interlinking/scripts/build_data.py --sheet-csv ~/Downloads/<downloaded-file>.csv --blog-dir path/to/imagekit-blog
   ```

   This rewrites `data/link-map.csv` (keywords from the sheet; titles and descriptions from the blog repo) and `data/dam-guide-links.txt` (downloaded from the live DAM guide page). Without `--sheet-csv` it keeps the current keywords and only refreshes titles and the guide list.
3. Update `data/killed-posts.txt` by hand if posts are being removed. Keep it the same as `blog-final-check/data/killed-posts.txt`.
4. Check `git diff`, then commit and push. Everyone gets it on their next plugin update.
