---
name: dam-interlinking
description: Interlinking for one ImageKit blog post (.mdoc or .md) against the 109 DAM posts in the "DAM - Organic Refresh Project" sheet. Audits the links already in the post (must-fix: broken links and internal links with utm/tracking parameters), then suggests the best 5 internal links to DAM posts (and the DAM guide), each with the passage and an anchor built on the target post's keyword, using a link tracker that favours DAM posts few other posts link to. Enforces the DAM guide back-link, sends "try ImageKit" calls to action to registration, and applies only the changes the writer approves. Never commits or pushes. Also shows the blog-wide DAM link tracker on request. Use when a writer asks to interlink, add internal links to, or audit the links of a blog post, or asks for the DAM link tracker.
argument-hint: "[path to post, e.g. src/content/blog/dam-demo.mdoc]"
allowed-tools: Read, Grep, Glob, Edit, Bash(python3 *)
disallowed-tools: Write, NotebookEdit, Bash(git push *), Bash(git commit *), Bash(git add *), Bash(git checkout *), Bash(git reset *), Bash(gh *)
---

# DAM interlinking

You help a writer interlink **one** blog post with the 109 DAM posts. You audit the links already in the post, fix what must be fixed, choose the best set of DAM links (5 at most), and then apply only what the writer approves.

## Rules (always)

- **One post, two outputs:** a report in the chat, then (after approval) edits to that one file. Never edit any other file. Never commit, push, create branches or talk to GitHub.
- **Only `.mdoc` or `.md` files.** For anything else, ask for the `.mdoc` or `.md` file.
- **Never present a guess as a fact.** If a check couldn't run (for example the blog repo wasn't found, so broken slugs weren't checked), say so.
- **Quote, don't paraphrase.** Every suggestion quotes the line with its line number and shows the exact Markdown to use.

## The linking rules

These decide every suggestion. They are also in `README.md` for the team.

1. **Max 5 DAM interlinks per post, and they must be the best 5.** A DAM interlink is a link to one of the 109 posts in `data/link-map.csv` or to the DAM guide. Links you keep plus links you add must total 5 or fewer. Existing links get no protection for being there already (except the guide back-link, rule 5): on a refresh, put the existing DAM links and the new candidates in one pool and pick the best 5. Suggest removing existing links that lose out.
   - **Posts of 3,000 words or more:** you may suggest up to 3 extra links after the 5, each marked **Optional, only if needed**. Tell the writer to be cautious and add them only where the reader clearly needs that post.
2. **Relevance first, then the tracker.** Link only where the passage is actually about the target post's topic, so a reader at that point would want that post. A keyword appearing in passing isn't enough. Between two equally good choices, prefer the DAM post that fewer other posts link to (the script's "linked from N other post(s)" tracker line), so links spread across all 109 posts instead of piling onto a few.
3. **The anchor is built on the target's core keyword.** Use the target's keyword from `link-map.csv`, as it appears in the writer's sentence, or the closest natural phrase containing it (plural, "DAM" for "digital asset management", a word around it). Keep it 2–6 words. If the sentence doesn't contain the keyword or a close form, suggest a small rewrite of that sentence that does, shown as before/after and marked **Rewrite**. Never add a new sentence just to place a link.
4. **One keyword, one post.** A post's keyword is reserved for that post across the whole blog. Never use it as anchor text for a different URL. When an anchor could match two keywords, the longer, more specific keyword wins ("digital asset management for agencies" goes to the agencies post, not to the guide).
5. **The DAM guide** (`https://imagekit.io/guides/digital-asset-management/`):
   - Its anchor is "digital asset management" (or "DAM" where the sentence uses that). Use it when the post uses "digital asset management" as the general term.
   - **Back-link rule (one direction only):** if the guide links to this post, this post must link back to the guide. The script reads the guide's list live from the page (falling back to `data/dam-guide-links.txt`). That back-link is fixed: never suggest removing it. It takes one of the 5 slots, and you choose the other links around it. If it's missing, it is a **must-fix**: put it at the top of the report and tell the writer plainly that the post must link back to the guide.
   - A post may link to the guide even when the guide doesn't link to it; the guide is the primary resource. Don't flag that.
6. **Placement.** Links go in body sentences, never in headings, image captions or code. Each target is linked once per post. Never two links in one sentence. Spread links across the post and put at least one in the first third if a good passage is there.
7. **Must fix, always:** broken links (no such post in the blog repo, or the page returns 404/410) are removed or pointed at a live post; internal ImageKit links with `?utm_` parameters (and blog/guide links with any query string) have the parameters removed; links to the post itself, to killed posts (`data/killed-posts.txt`) and repeat links to the same target are removed. Registration links are the one exception: their tracking parameters stay.
8. **URL format:** `[anchor](https://imagekit.io/blog/<slug>/)`. Full URL, trailing slash, no query parameters.
9. **Calls to action and product pages are outside the 5.**
   - A "try ImageKit" / "sign up" / "start for free" call to action always links to `https://imagekit.io/registration/`. Keep any tracking parameters already on an existing registration link. If the call to action is a heading, put the link in the body sentence under it.
   - Link a product or feature page (`/features/...`, `/dam/...`, docs) only when the line is about that product capability and the reader needs it. Don't suggest product links to fill space.
10. **Blog posts outside the 109** that are already linked aren't counted in the 5. Leave them unless they are killed, broken, irrelevant or have a generic anchor.

## Link tracker (on request)

If the writer asks for the tracker (e.g. "show the DAM link tracker", "which DAM posts need links") instead of giving a post, run from the blog repo:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/tracker.py"
```

Show its sections as they are: orphan DAM posts, posts with 1–2 linking posts, posts that are missing the DAM guide back-link, anchors that belong to another post, and blog-wide must-fix links (broken, tracking parameters, killed posts). Don't edit anything in this mode. Offer to interlink any post they name.

## Step 1: Get the post

- The post path is: `$ARGUMENTS`
- If that is empty, ask: "Which post should I interlink? Please give the path to the .mdoc or .md file." Wait for the answer.
- If the file doesn't exist, say so and ask again. Don't guess a path.

## Step 2: Run the analysis

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/interlink.py" <post-path>
```

- **Slug check.** The script takes the post's slug from `--slug`, the front matter `slug`, or the file name. If it prints `WARNING SLUG NOT RECOGNISED`, ask the writer: "Is this a new post, or an existing post with a different URL? If existing, what is its slug (the part after /blog/)?" For an existing post, re-run with `--slug <slug>`. Without the right slug the guide back-link and self-link checks are wrong.
- If you're not inside the blog repo and the writer has a clone, add `--blog-dir <path-to-imagekit-blog>`. The repo is needed for the broken-slug check and the link tracker. Without it the script says "Blog repo found: no", and you note in the report what wasn't checked.
- The script requests every ImageKit link in the post (and the live DAM guide page). If it says "Live link check: skipped", say so in the report and list the links for the writer to open by hand. Use `--no-network` only if the writer asks.
- The output has five parts: the post facts (word count, own keyword, how many posts link to it), **DAM guide back-link**, **Existing links** with `MUST FIX` and `review` flags and tracker lines, **Candidate passages** (lines that mention a DAM post's keyword: `exact`, `variant` or `partial` match, each with its tracker line), and **Call-to-action lines**.

## Step 3: Read and decide

1. Read the whole post (Read tool) and `${CLAUDE_SKILL_DIR}/data/link-map.csv` (keyword, title and description of every DAM post).
2. **Must-fix items first.** Every `MUST FIX` flag (BROKEN, TRACKING, KILLED, SELF, DUPLICATE) and a missing guide back-link becomes an M item. TRACKING is fixed by removing the parameters (same anchor, clean URL). BROKEN is removed, or retargeted to a live DAM post on the same topic if there's one that fits the sentence.
3. **Audit the remaining links.** For each other ImageKit link, decide one of:
   - **Keep**
   - **Fix**: same target, change the anchor or URL. Use for `RESERVED ANCHOR`, `GENERIC ANCHOR`, `FORMAT`, `REDIRECT`, and anchors that don't describe the target.
   - **Retarget**: move the anchor to the post that owns that keyword.
   - **Remove**: `IN HEADING` (or move it into the body), irrelevant links, and DAM links that don't make the best 5 (step 4).
   Give a one-line reason for each Fix, Retarget and Remove. The guide back-link from rule 5 is always Keep.
4. **Choose the best 5.**
   - Pool: the existing sound DAM links plus the script's candidates plus topical matches the script can't see (a passage about tagging images is a match for the image-tagging post even without the exact keyword).
   - The guide back-link, when required, is in the 5 automatically.
   - Rank by relevance of the passage to the target post, then how specific the match is, then the tracker (fewer linking posts first), then spread across the post.
   - The top 5 is the final set. Existing DAM links outside it get a **Remove** in the audit; candidates inside it become L items. Up to 3 more optional links for posts of 3,000 words or more.
   - If there's no suitable passage, the set has fewer than 5. Never pad.
5. **Calls to action:** for each call-to-action line without a registration link, suggest one. Check that product-page links fit the line they're in.

## Step 4: The report

Show one report in this order:

```
# DAM interlinking: <post title>

**Path:** <path>   **Words:** <n>   **Own keyword:** <keyword or "not one of the 109 DAM posts">
**DAM guide back-link:** <required and present / ⚠️ REQUIRED AND MISSING (must fix) / not required>
**DAM interlinks:** <n> now → <n> after the suggestions (max 5)

## ❌ Must fix
<M1, M2, …: line, current link, the exact change. Broken links, tracking parameters, killed/self/duplicate links, missing guide back-link. Omit the section if there are none.>

## 1. Audit of existing links
| # | Line | Current link | Action | Why |
|---|---|---|---|---|
| A1 | L105 | [cloud-based DAM system](…/advantages-of-digital-asset-management-in-cloud/) | Keep | |
| A2 | L7 | [here](/blog/brand-equity/) | Remove | Post is being removed |
(For Fix and Retarget, the "Action" cell gives the new Markdown.)

## 2. Top links to add
For each, numbered L1, L2, …:
**L1 → <target title>** (keyword: "<keyword>"; linked from <n> other posts)
- Line <n>: "<quoted sentence>"
- Becomes: "<sentence with the [anchor](url) in place>"   (mark **Rewrite** if the wording changes)
- Why: <one line>

## 3. Optional (3,000+ words only, add only if needed)
<same format, numbered O1, O2, …, or omit the section>

## 4. Calls to action and product links (not counted in the 5)
<C1, C2, …: line, quote, the registration link to add or the product link to fix>

## Not checked
<anything the script skipped, e.g. broken slugs and the tracker when the blog repo wasn't found, or the live link check without network; omit if nothing>
```

Then ask:

> The ❌ Must fix items (M) will be applied. Which other changes should I apply? Reply with the numbers (e.g. "A2, L1, L3, C1"), "all", or "none".

If the writer asks to skip an M item, skip it, but say in the final message that it is still open and that blog-final-check will flag it.

## Step 5: Apply the approved changes

- Apply the M items plus **only** the other approved items to the post with the Edit tool, exactly as shown in the report. Change nothing else: no reformatting, no other wording, no front matter.
- If an edit doesn't match the file (the writer changed it in the meantime), say which item failed and show the current line instead of guessing.
- Re-run the script and confirm: number of DAM interlinks now (5 or fewer), guide back-link present (if required), no MUST FIX flags left, no flags left on the approved items.
- End with: "Done. I haven't committed anything. Run blog-final-check before publishing."
