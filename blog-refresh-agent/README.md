# blog-refresh-agent

A Claude Code agent (`blog-refresher`) that runs a whole ImageKit blog post refresh by following the three skills in this marketplace, in order, and stops at every approval gate they define:

| Stage | Skill | Gate |
|---|---|---|
| Research | blog-writer | "Build the outline?" |
| Outline | blog-writer | "Approve the outline? Full draft or one section at a time?" |
| Draft + revisions | blog-writer | editor reviews `drafts/<slug>.md` |
| Images | blog-image-maker (on the draft, not the live post) | image plan → concepts → each draft image |
| Self-review + final check | blog-writer step 6, blog-final-check | the manual yes/no questions |
| Handover | all three reports | — |

The agent adds no rules of its own: it reads the skills' files at the start of each stage and follows them. Nothing is committed, pushed or published.

## Requirements

Install the three skills it runs, plus this plugin:

```bash
claude plugin install blog-writer@imagekit-marketing-skills --scope user
claude plugin install blog-image-maker@imagekit-marketing-skills --scope user
claude plugin install blog-final-check@imagekit-marketing-skills --scope user
claude plugin install blog-refresh-agent@imagekit-marketing-skills --scope user
```

Connectors: Ahrefs (Search Console, keywords, SERP history), ImageKit DevTools (docs) and ImageKit DAM (uploads). `OPENAI_API_KEY` for images.

## Use

Run it as the main agent, from a clone of `imagekit-internal/imagekit-blog`, so it can ask you at each gate directly:

```bash
claude --agent blog-refresh-agent:blog-refresher "Refresh https://imagekit.io/blog/digital-asset-management-taxonomy/"
```

Or from a normal session: "Use the blog-refresher agent to refresh src/content/blog/<slug>.mdoc". Run as a subagent, it finishes each stage, saves the gate message to `drafts/<slug>.stage-<n>.md`, and returns it with a State block; the session relays your answer and resumes it.
