# blog-writer

A Claude Code skill that writes or refreshes **one** ImageKit blog post (DAM and media topics) as a Markdown draft that is ready for SEO and AI search (GEO). It follows the rules collected from editor feedback on five DAM post refreshes.

It works in three stages, and waits for the editor's explicit yes between them:

| Stage | What happens |
|---|---|
| 1. Research | Starts with an evidence check line. Pulls Search Console history and Ahrefs keyword data; takes the top 10 from Ahrefs for today and two earlier dates in the last 3 months and **reads every one of those pages in full**; checks ImageKit docs and cannibalisation. Shows the SERP history table and the gap table, built only from pages read. Ends with "Build the outline?" |
| 2. Outline with plan | Mode, scale, keyword, title and meta with character counts, FAQ decision, CTA, word count, then **every heading as it will appear, labelled H1/H2/H3**, tagged new/changed/kept, with what each covers. Ends with "Approve the outline? Full draft or one section at a time?" |
| 3. Draft | Writes `drafts/<slug>.md` (front matter + body, plain Markdown) and `drafts/<slug>.notes.md`, and **sends the .md file in the chat** after every change with the exact edits quoted. Then the self-review checklist and **blog-final-check**. |

**Hard rules** (in `SKILL.md`): no assumptions anywhere; no table cell without a source read in the session; titles, snippets and memory are never sources; nothing is pushed to any repo until the editor says so.

It never edits `src/content/blog/`, commits, pushes or publishes.

## Files

```
blog-writer/
  SKILL.md                      # the workflow Claude follows
  references/research.md        # what data to pull and how to present it
  references/writing-rules.md   # rules for every post + self-review checklist
  references/guide-mode.md      # guides, how-tos, pricing posts, X vs Y
  references/listicle-mode.md   # best-of, free, alternatives, tool comparisons
  references/templates.md       # plan, outline, draft, notes and handover formats
  .claude-plugin/plugin.json
```

## Requirements

- The **blog-final-check** plugin from this marketplace. blog-writer reads its `data/positioning.md`, `data/keywords.csv` and `data/killed-posts.txt`, so those stay in one place, and runs it before handover.
- A local clone of `imagekit-internal/imagekit-blog` for refreshes.
- Recommended connectors: Ahrefs (keyword data and Search Console) and ImageKit DevTools (docs search). Without them the skill asks for exports or says which data is missing.

## Install

Same as blog-final-check (see [its README](../blog-final-check/README.md#install)), then:

```bash
claude plugin install blog-writer@imagekit-marketing-skills --scope user
```

```bash
claude plugin install blog-final-check@imagekit-marketing-skills --scope user
```

The command is **`/blog-writer:blog-writer`**, for example:

```
/blog-writer:blog-writer src/content/blog/dam-demo.mdoc
```

## Decisions baked in

| Topic | Default |
|---|---|
| FAQ | Only if most top results have one; otherwise questions are answered in H2s and H3s |
| Third-party sources | Neutral sources (analysts, G2, Capterra, Vendr, Reddit) only with the editor's approval, named in the sentence; never competitors' blogs |
| Draft format | Plain Markdown; no new Markdoc tags; conversion listed in the notes |
| ImageKit limits | Neutral availability notes only where accuracy needs them; never framed as a weakness; none in the conclusion pitch |
| CTA | "Sign up for ImageKit's Agentic DAM" for DAM topics, "Try ImageKit for free" otherwise |
| Review pace | Asked with the outline; full draft if no preference |
| Sharing | Research and outline in the chat; the draft as a .md file in the chat; nothing pushed until the editor says so |
