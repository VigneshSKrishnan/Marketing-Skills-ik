# ImageKit marketing skills

Claude Code skills for the ImageKit marketing team. This repo is also a Claude Code plugin marketplace (`imagekit-marketing-skills`).

| Skill | What it does |
|---|---|
| [blog-writer](blog-writer/README.md) | Researches, plans and writes or refreshes one ImageKit blog post as a Markdown draft, with approval gates for the plan and outline. Never commits or publishes. Needs blog-final-check. |
| [blog-final-check](blog-final-check/README.md) | Checks one ImageKit blog post against the refresh checklist before it is published and gives the writer a report. Report only; never edits the post. |
| [blog-image-maker](blog-image-maker/README.md) | Creates on-brand in-article images for one ImageKit blog post: proposes concepts, builds approved images, uploads them to the media library tagged "Blog image" and inserts them into the post. |
| [dam-interlinking](dam-interlinking/README.md) | Audits the links in one blog post (broken links, internal utm parameters, DAM guide back-link) and picks the best 5 internal links to the 109 DAM posts, with the right anchor for each, guided by a blog-wide link tracker. Applies only the changes the writer approves. |

Install all of them from Claude Code:

```
/plugin marketplace add VigneshSKrishnan/Marketing-Skills-ik
```

Then install a skill, e.g. `/plugin install blog-final-check@imagekit-marketing-skills`. See each skill's README for details and the copy-to-`~/.claude/skills/` alternative.
