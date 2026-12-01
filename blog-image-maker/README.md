# blog-image-maker

A Claude Code skill that creates **on-brand in-article images** for one ImageKit blog post.

It reads the post, finds the places where a picture would help the reader, and proposes image concepts. It generates the ones you approve with AI (ImageKit or OpenAI) in the ImageKit house style: real e-commerce photos, white UI cards, Azure connectors, Poppins-style type. It proofreads every word, and falls back to coded HTML templates (build mode) when exact colours or edits matter or the AI keeps getting text wrong. You approve each draft. Then it uploads the final PNGs to the ImageKit media library and inserts them into the post.

- **Two approval gates:** nothing is built before you approve the concept, and nothing is uploaded or inserted before you approve the draft.
- **In-article images only.** It never touches the featured image.
- **Media library:** images go to `/Graphics/IK Blogs/<blog folder>` and are tagged `Blog image`. It reuses the post's folder if one exists; otherwise it creates one after you confirm the name. It never overwrites a file.
- **Post edits:** it inserts `![caption](url)` lines at the approved spots and changes nothing else. It never commits or pushes.

## Image layouts

| Layout | For text that… | Reference |
|---|---|---|
| Hub | lists features, benefits or steps around one system | DAM_features, DAM benefits |
| Product annotation | describes attributes, metadata or tags of one asset | Metadata in DAM |
| Person + concept cards | weighs options, costs or questions | DAM pricing, DAM comparison |
| Roadmap | walks through ordered steps (4–8) | DAM implementation |
| Comparison | contrasts two things: before/after, A vs B | |

References live in `/Graphics/IK Blogs/DAM GUIDE`. See `data/style-guide.md`.

## Files

```
blog-image-maker/
  SKILL.md                     # instructions Claude follows when the skill runs
  data/brand.md                # colours, type and logo rules from the ImageKit brandbook
  data/style-guide.md          # the house style, layouts and reference images
  data/prompt-guide.md         # prompts for whole-image generation (default mode), crop and proofread
  data/photo-sourcing.md       # photos for build mode: free stock, ImageKit/OpenAI generation, background removal
  templates/*.html             # one template per layout
  templates/base.css           # brand colours, cards, windows, product-UI mock
  templates/helpers.js         # icons and connector lines
  templates/vendor/            # Lucide icons (ISC licence)
  fonts/                       # Poppins and Inter (SIL Open Font License)
  scripts/find_image_gaps.py   # lists sections that need a visual (read-only)
  scripts/imagekit_genimg.py   # whole-image or photo generation with ImageKit
  scripts/crop_wide.mjs        # crops a generated square image to 16:9
  scripts/render.mjs           # renders a template to PNG with Playwright (build mode)
  scripts/screenshot_landing.mjs  # landing-page (nav + hero) screenshots for listicles
  scripts/image_ages.py        # age and status of every image in a post (8+ months = consider replacing)
  scripts/openai_image.py      # OpenAI image generation (fallback; key from OPENAI_API_KEY)
  .claude-plugin/plugin.json
```

## Requirements

- [Claude Code](https://code.claude.com/docs), started in a local clone of `imagekit-internal/imagekit-blog`
- Python 3.9+ (standard library only)
- Node.js 18+ and Playwright with Chromium:

  ```bash
  npm install -g playwright
  ```

  ```bash
  npx playwright install chromium
  ```

- The **ImageKit DAM** connector, signed in with an account that can write to `/Graphics/IK Blogs` (used to search, create the folder and upload)
- Internet access to `images.pexels.com` and `ik.imagekit.io`

## OpenAI API key

Images are generated with the OpenAI API (ImageKit AI is the fallback, only with your permission). Set your key as an environment variable before starting Claude Code. Add it to your shell profile, never to this repo:

```bash
echo 'export OPENAI_API_KEY="<your key>"' >> ~/.zshrc
```

```bash
source ~/.zshrc
```

Optional: `export OPENAI_IMAGE_MODEL="<model>"` to use a different OpenAI image model (default `gpt-image-2`). Never paste the key into the Claude chat or commit it.

## Install

### Option A: plugin marketplace (recommended)

```
/plugin marketplace add VigneshSKrishnan/Marketing-Skills-ik
```

```
/plugin install blog-image-maker@imagekit-marketing-skills
```

Run `/reload-plugins`. The command is **`/blog-image-maker:blog-image-maker`**. To update later:

```bash
claude plugin marketplace update imagekit-marketing-skills
```

```bash
claude plugin update blog-image-maker@imagekit-marketing-skills
```

### Option B: copy into your personal skills folder

```bash
git clone https://github.com/VigneshSKrishnan/Marketing-Skills-ik.git
```

```bash
mkdir -p ~/.claude/skills && cp -R Marketing-Skills-ik/blog-image-maker ~/.claude/skills/
```

Restart Claude Code. The command is **`/blog-image-maker`**.

## Run it

From your blog clone:

```
/blog-image-maker:blog-image-maker src/content/blog/video-compression-techniques.mdoc
```

Or just ask: "Make images for src/content/blog/video-compression-techniques.mdoc."

1. Claude reads the post and runs `find_image_gaps.py`. If the post is a listicle (tools, platforms, alternatives), it tells you straight away that it will screenshot each product's homepage (navigation + hero) and lists the official sites; correct any URL if needed.
2. In one message, Claude shows you (a) every existing image or video last changed 8+ months ago or broken, with dates from the ImageKit media library, so you can say yes or no to replacing each; and (b) the image plan: our standard is one image every 500 words, how the post looks today, and a table of every section with its decision. You confirm the number.
3. Claude proposes concept cards (where, why, layout, exact text, caption) and the media library folder. You approve, edit or skip each.
4. Claude generates each image with the OpenAI API and proofreads every word and the blue theme. If OpenAI fails, it tells you why and asks before using ImageKit AI. (ChatGPT handoff on request.)
5. You see each image with the exact prompt used, and approve it or ask for changes.
6. Claude uploads approved images to `/Graphics/IK Blogs/<folder>` tagged `Blog image`, inserts them into the post and reports what went where.
7. Preview the post locally and commit when you're happy. Claude never commits or pushes.

### Use the scripts on their own

```bash
python3 path/to/blog-image-maker/scripts/find_image_gaps.py src/content/blog/<slug>.mdoc
```

```bash
node path/to/blog-image-maker/scripts/render.mjs my-image.html my-image.png --preview
```

`render.mjs` serves the skill's CSS, icons and fonts from `https://skill.local/…`, so a template copied anywhere still renders. Photo paths are relative to the HTML file. `--preview` renders at 1600 × 900; the default renders at 1.5x (2400 × 1350).

## Changing the style

- Colours, type and logo rules: `data/brand.md` and the variables at the top of `templates/base.css`.
- Layout rules and reference images: `data/style-guide.md`. When the team makes new reference images, add them to the table there.
