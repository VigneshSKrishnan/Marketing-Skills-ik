# blog-writer

A Claude Code skill that writes or refreshes **one** ImageKit blog post (DAM and media topics) as a Markdown draft that is ready for SEO and AI search (GEO). It follows the rules collected from editor feedback on five DAM post refreshes.

It works in stages, and waits for the editor's approval between them:

| Stage | What happens |
|---|---|
| Research | Pulls Search Console history, Ahrefs keyword data, the live search results (People Also Ask, AI Overview) and the ImageKit facts the post needs, and checks whether other ImageKit posts compete for the same keyword. Presents the data. |
| Plan | Proposes the mode (guide or listicle), how much to change, target keyword, title and meta, gaps to close, AEO/GEO changes, whether to include an FAQ, sources, CTA and word count. **Approval gate.** |
| Outline | Lists every heading, marked new, changed or kept. For listicles, also the locked tool list. **Approval gate.** |
| Draft | Writes `drafts/<slug>.md` (front matter + body, plain Markdown), plus `drafts/<slug>.notes.md` for sources, doubts and publishing notes. Full draft or one section at a time, whichever the editor picks. |
| Handover | Self-review checklist, then runs **blog-final-check** on the draft, then reports. |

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
| Review pace | Asked after the outline; full draft if no preference |
