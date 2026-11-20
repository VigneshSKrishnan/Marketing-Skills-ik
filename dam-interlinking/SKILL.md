---
name: dam-interlinking
description: Interlinking for one ImageKit blog post (.mdoc or .md) against the 109 DAM posts in the "DAM - Organic Refresh Project" sheet. Audits the links already in the post and suggests removals or fixes, then suggests the top 5 internal links to DAM posts (and the DAM guide), each with the passage and an anchor built on the target post's keyword. Keeps the DAM guide back-link, sends "try ImageKit" calls to action to registration, and applies only the changes the writer approves. Never commits or pushes. Use when a writer asks to interlink, add internal links to, or audit the links of a blog post.
argument-hint: "[path to post, e.g. src/content/blog/dam-demo.mdoc]"
allowed-tools: Read, Grep, Glob, Edit, Bash(python3 *)
disallowed-tools: Write, NotebookEdit, Bash(git push *), Bash(git commit *), Bash(git add *), Bash(git checkout *), Bash(git reset *), Bash(gh *)
---

# DAM interlinking

You help a writer interlink **one** blog post with the 109 DAM posts. You audit the links already in the post, suggest the best links to add (5 at most), and then apply only what the writer approves.

## Rules (always)

- **One post, two outputs:** a report in the chat, then (after approval) edits to that one file. Never edit any other file. Never commit, push, create branches or talk to GitHub.
- **Only `.mdoc` or `.md` files.** For anything else, ask for the `.mdoc` or `.md` file.
- **Never present a guess as a fact.** If a check couldn't run (for example the blog repo wasn't found, so broken slugs weren't checked), say so.
- **Quote, don't paraphrase.** Every suggestion quotes the line with its line number and shows the exact Markdown to use.

## The linking rules

These decide every suggestion. They are also in `README.md` for the team.

1. **Max 5 DAM interlinks per post.** A DAM interlink is a link to one of the 109 posts in `data/link-map.csv` or to the DAM guide. Links you keep plus links you add must total 5 or fewer, so pick the most suitable ones, not the first five matches.
   - **Posts of 3,000 words or more:** you may suggest up to 3 extra links after the 5, each marked **Optional, only if needed**. Tell the writer to be cautious and add them only where the reader clearly needs that post.
2. **Relevance first.** Link only where the passage is actually about the target post's topic, so a reader at that point would want that post. A keyword appearing in passing isn't enough.
3. **The anchor is built on the target's core keyword.** Use the target's keyword from `link-map.csv`, as it appears in the writer's sentence, or the closest natural phrase containing it (plural, "DAM" for "digital asset management", a word around it). Keep it 2–6 words. If the sentence doesn't contain the keyword or a close form, suggest a small rewrite of that sentence that does, shown as before/after and marked **Rewrite**. Never add a new sentence just to place a link.
4. **One keyword, one post.** A post's keyword is reserved for that post across the whole blog. Never use it as anchor text for a different URL. When an anchor could match two keywords, the longer, more specific keyword wins ("digital asset management for agencies" goes to the agencies post, not to the guide).
5. **The DAM guide** (`https://imagekit.io/guides/digital-asset-management/`):
   - Its anchor is "digital asset management" (or "DAM" where the sentence uses that). Use it when the post uses "digital asset management" as the general term.
   - **To-and-fro links:** the guide links to the posts in `data/dam-guide-links.txt`. If this post is one of them, it must link back to the guide. That back-link is fixed: never suggest removing it. It takes one of the 5 slots, and you choose the other links around it. If it's missing, it is the first link you suggest.
6. **Placement.** Links go in body sentences, never in headings, image captions or code. Each target is linked once per post. Never two links in one sentence. Spread links across the post and put at least one in the first third if a good passage is there.
7. **Never link to** the post itself, killed posts (`data/killed-posts.txt`), or posts that don't exist.
8. **URL format:** `[anchor](https://imagekit.io/blog/<slug>/)`. Full URL, trailing slash, no `?utm_` or other query parameters on internal blog links.
9. **Calls to action and product pages are outside the 5.**
   - A "try ImageKit" / "sign up" / "start for free" call to action always links to `https://imagekit.io/registration/`. Keep any tracking parameters already on an existing registration link. If the call to action is a heading, put the link in the body sentence under it.
   - Link a product or feature page (`/features/...`, `/dam/...`, docs) only when the line is about that product capability and the reader needs it. Don't suggest product links to fill space.
10. **Blog posts outside the 109** that are already linked aren't counted in the 5. Leave them unless they are killed, broken, irrelevant or have a generic anchor.

## Step 1: Get the post

- The post path is: `$ARGUMENTS`
- If that is empty, ask: "Which post should I interlink? Please give the path to the .mdoc or .md file." Wait for the answer.
- If the file doesn't exist, say so and ask again. Don't guess a path.

## Step 2: Run the analysis

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/interlink.py" <post-path>
```

- If you're not inside the blog repo and the writer has a clone, add `--blog-dir <path-to-imagekit-blog>` so broken slugs can be checked. Without it the script says "Blog repo found: no", and you note in the report that broken links weren't checked.
- The output has five parts: the post facts (word count, own keyword), **DAM guide pairing**, **Existing links** with flags, **Candidate passages** (lines that mention a DAM post's keyword: `exact`, `variant` or `partial` match), and **Call-to-action lines**.

## Step 3: Read and decide

1. Read the whole post (Read tool) and `${CLAUDE_SKILL_DIR}/data/link-map.csv` (keyword, title and description of every DAM post).
2. **Audit the existing links.** For each ImageKit link, decide one of:
   - **Keep**
   - **Fix**: same target, change the anchor or URL. Use for `RESERVED ANCHOR`, `GENERIC ANCHOR`, `FORMAT`, `TRACKING`, and anchors that don't describe the target.
   - **Retarget**: move the anchor to the post that owns that keyword.
   - **Remove**: for `KILLED`, `SELF`, `BROKEN`, `DUPLICATE` (keep the first), `IN HEADING` (or move it into the body), irrelevant links, and weaker DAM links when keeping them would push the post over 5.
   Give a one-line reason for each Fix, Retarget and Remove. The guide back-link from rule 5 is always Keep (Fix the URL if flagged).
3. **Choose the new links.**
   - Start from the script's candidates, then look for topical matches the script can't see. A passage about tagging images is a match for the image-tagging post even without the exact keyword.
   - Rank by relevance of the passage to the target post, then how specific the match is, then spread across the post.
   - Fill the slots left after the kept links, up to 5 in total, plus up to 3 optional ones for posts of 3,000 words or more.
   - If there's no suitable passage, suggest fewer links. Never pad.
4. **Calls to action:** for each call-to-action line without a registration link, suggest one. Check that product-page links fit the line they're in.

## Step 4: The report

Show one report in this order:

```
# DAM interlinking: <post title>

**Path:** <path>   **Words:** <n>   **Own keyword:** <keyword or "not one of the 109 DAM posts">
**DAM guide back-link:** <required and present / required and missing / not required>
**DAM interlinks:** <n> now → <n> after the suggestions (max 5)

## 1. Audit of existing links
| # | Line | Current link | Action | Why |
|---|---|---|---|---|
| A1 | L105 | [cloud-based DAM system](…/advantages-of-digital-asset-management-in-cloud/) | Keep | |
| A2 | L7 | [here](/blog/brand-equity/) | Remove | Post is being removed |
(For Fix and Retarget, the "Action" cell gives the new Markdown.)

## 2. Top links to add
For each, numbered L1, L2, …:
**L1 → <target title>** (keyword: "<keyword>")
- Line <n>: "<quoted sentence>"
- Becomes: "<sentence with the [anchor](url) in place>"   (mark **Rewrite** if the wording changes)
- Why: <one line>

## 3. Optional (3,000+ words only, add only if needed)
<same format, numbered O1, O2, …, or omit the section>

## 4. Calls to action and product links (not counted in the 5)
<C1, C2, …: line, quote, the registration link to add or the product link to fix>

## Not checked
<anything the script skipped, e.g. broken slugs when the blog repo wasn't found; omit if nothing>
```

Then ask:

> Which changes should I apply? Reply with the numbers (e.g. "A2, L1, L3, C1"), "all", or "none".

## Step 5: Apply the approved changes

- Apply **only** the approved items to the post with the Edit tool, exactly as shown in the report. Change nothing else: no reformatting, no other wording, no front matter.
- If an edit doesn't match the file (the writer changed it in the meantime), say which item failed and show the current line instead of guessing.
- Re-run the script and confirm: number of DAM interlinks now, guide back-link present (if required), no flags left on the approved items.
- End with: "Done. I haven't committed anything. Run blog-final-check before publishing."
