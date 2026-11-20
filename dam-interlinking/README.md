# dam-interlinking

A Claude Code skill that interlinks **one** ImageKit blog post with the 109 DAM posts from the **DAM - Organic Refresh Project** sheet, so the whole team links the right post with the right anchor.

For the post you give it, it:

1. **Audits the links already in the post** and suggests what to keep, fix, retarget or remove.
2. **Suggests the top 5 internal links** to DAM posts (and the DAM guide). Each suggestion has the passage, the anchor (built on the target post's keyword) and the reason.
3. **Applies only the changes you approve** to that one file. It never commits or pushes.

## The linking rules

| Rule | What it means |
|---|---|
| **Max 5 DAM interlinks** | Links you keep plus links you add stay at 5 or fewer, so only the most suitable ones are suggested. Posts of 3,000+ words can get up to 3 extra **optional** suggestions; add them only if the reader needs them. |
| **Relevance first** | A link is suggested only where the passage is about the target post's topic. |
| **Anchor = the target's core keyword** | The anchor uses the keyword from `data/link-map.csv`, as it appears in your sentence or in a close form. If your sentence doesn't have it, you get a small before/after rewrite to approve. No new sentences just to place a link. |
| **One keyword, one post** | Each post's keyword links only to that post, everywhere on the blog. The more specific keyword wins ("digital asset management for agencies" goes to the agencies post). |
| **DAM guide** | "digital asset management" as a general term links to the [DAM guide](https://imagekit.io/guides/digital-asset-management/). The guide links to the posts in `data/dam-guide-links.txt`, and each of them must link back to it. That back-link is never removed and is one of the 5. |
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
| Audit of existing links | A1, A2, … | Keep / Fix / Retarget / Remove, with the reason |
| Top links to add | L1–L5 | Line, quoted sentence, the sentence with the link in place, why |
| Optional (3,000+ words) | O1–O3 | Only if the reader needs them |
| Calls to action and product links | C1, … | Registration links for "try ImageKit" lines |

Reply with the numbers you want applied (e.g. `A2, L1, L3, C1`), `all` or `none`. Claude edits only those lines, re-checks the post, and tells you the final link count. Then run `blog-final-check` before publishing.

### Run only the analysis

```bash
python3 path/to/dam-interlinking/scripts/interlink.py src/content/blog/dam-demo.mdoc
```

| Option | What it does |
|---|---|
| `--blog-dir PATH` | Path to the imagekit-blog clone, if you're not running inside it (enables the broken-link check) |
| `--json` | Print JSON instead of text |

The script only finds candidates by keyword (`exact`, `variant` such as plurals or "DAM", or `partial` where the keyword's words appear close together). Claude also finds topical matches without the keyword and makes the final choice.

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
