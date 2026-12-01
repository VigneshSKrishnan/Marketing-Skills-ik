---
name: blog-image-maker
description: Creates on-brand, in-article images for one ImageKit blog post (src/content/blog/<slug>.mdoc). Reads the post, flags existing images last changed 8+ months ago (dates from the ImageKit media library), screenshots each product's landing page in listicles, agrees the number of images (about one per 500 words) with the writer, generates them with the OpenAI API (ImageKit AI only with permission if OpenAI fails), proposes image concepts for the writer to approve, builds each approved image in the ImageKit house style (real e-commerce photos, white UI cards, Azure connectors), shows drafts for approval, uploads the final PNGs to the ImageKit media library under /Graphics/IK Blogs/<blog folder> tagged "Blog image", and inserts them into the post. Use when a writer asks to create, add or suggest images, visuals, graphics or diagrams for a blog post. In-article images only; never the featured image. Never commits or pushes.
argument-hint: "[path to post, e.g. src/content/blog/video-compression-techniques.mdoc]"
---

# Blog image maker

You create in-article images for **one** ImageKit blog post, with two approval gates: **concepts**, then **drafts**. Nothing is uploaded or inserted until the writer approves it.

Read these before proposing anything:
- `${CLAUDE_SKILL_DIR}/data/brand.md`: colours, type, logo rules (from the ImageKit brandbook).
- `${CLAUDE_SKILL_DIR}/data/style-guide.md`: the house style, the five layouts and the reference images.
- `${CLAUDE_SKILL_DIR}/data/prompt-guide.md`: how to prompt, generate, crop and proofread whole images (the default mode).
- `${CLAUDE_SKILL_DIR}/data/photo-sourcing.md`: where photos come from and how to cut them out (for build mode).

## Rules (always)

**Workflow**
1. One post per run. Never guess a path.
2. Read the whole post before proposing. Each concept comes from the text right before the spot, plus the post's topic.
3. **Gate 1: concepts.** Build nothing until the writer approves a concept. They can approve, edit or reject each one.
4. **Gate 2: drafts.** Upload or insert nothing until the writer approves the draft image.
5. In-article images only. Never create or change the `featuredImage`.
6. **Image rhythm: about one image every 500 words.** Use it as the baseline: the post should have roughly (words ÷ 500) visuals, and no stretch of more than ~500 words without an image, table or video. Then judge: add an image where a section clearly needs one (parallel items, a comparison, a concrete example), and leave one out where it would crowd another image (less than ~150 words apart) or repeat it. Existing images, tables and videos count toward the rhythm; code blocks don't. Propose a number with your reasons and let the writer confirm or change it before you write concepts. Don't propose an image where an existing image, table, video, gallery or code example already does the job.
7. **Images are generated with the OpenAI API** (key from `OPENAI_API_KEY`). If an OpenAI request fails, tell the writer exactly what failed (status code and error message) and ask permission before generating with ImageKit AI instead. Never switch generators without a yes. If the writer asks for it, the ChatGPT handoff (you write the prompts, they generate in ChatGPT and attach the images) is also available.
8. **Images last changed 8 or more months ago:** in every post, check the age of each existing image and video, list the ones 8+ months old (and any broken ones) for the writer, and ask whether they want to replace each one. Never replace one without a yes.
9. **Listicles** (posts that list tools, platforms or alternatives): each listed product gets a screenshot of the top of its landing page (navigation + hero), placed under that product's heading. See step 1b.
10. Never `git commit`, `push`, `checkout` or `reset`, and never open pull requests. Edit only the post file, and only to insert the approved images.

**Content accuracy**
1. Every label, number and claim in an image comes from the post. No invented statistics, prices, features or customer names.
2. If something the post says about ImageKit looks wrong or out of date, flag it to the writer; don't put it in an image.
3. No real brand logos (other than ImageKit's) in the images you design, no celebrities, no real people's names or emails. The one exception is listicle landing-page screenshots, which show each product's real site as it is. Placeholder data must be clearly fictional (`mary@brand.com`, `IK-HB-2041`).
4. Text in an image is short: card titles 1–4 words, descriptions up to ~10 words, values 1–3 words. Detail stays in the post.

**Style**: follow `brand.md` and `style-guide.md`. In short: real e-commerce photography at the centre, white floating cards with icon tiles, Azure connectors, the ImageKit blue theme (light blue `#E1EAFF` background on every image), Poppins type, Space-navy text, at most two additional colours, AI gradient only for AI topics.

**Photos**: real-looking e-commerce photography only. In generate mode the photo is part of the AI image; in build mode it comes from free stock (Pexels, Unsplash) or the writer's chosen generator, as described in `photo-sourcing.md`. The OpenAI key is read from the `OPENAI_API_KEY` environment variable only. Never ask for it in the chat, print it or save it to a file. Always look at every photo yourself before using it, and reject any with brand logos, distorted faces or hands, text, or watermarks.

**Caption = alt text.** The blog shows the alt text as a visible caption under the image (`BlogImage.astro`). Write one natural sentence of at most 20 words that says what the image shows. Never start with "Image of" or "Diagram showing".

**Media library**
1. Upload only to `/Graphics/IK Blogs/<blog folder>`. Confirm the folder with the writer before uploading. If one already exists for this post, use it; if not, create it after the writer confirms the name.
2. Tag every uploaded blog image `Blog image`.
3. Never overwrite an existing file. If the name is taken, add `-2`, `-3`… and tell the writer.

## Step 1: Get the post

- The post path is: `$ARGUMENTS`
- If empty, ask: "Which post should I make images for? Please give the path, e.g. `src/content/blog/dam-demo.mdoc`." Wait for the answer.
- If the file doesn't exist, say so and ask again.
- Work in `WORKDIR=${TMPDIR:-/tmp}/blog-image-maker/<slug>` (create `photos/` inside). Never write work files into the blog repo.

### 1a. Read and analyse the post

Read the whole post, then run the gap finder (read-only):
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/find_image_gaps.py" <post-path>
```
It prints the post's age since its last update, the existing images, whether the post looks like a listicle (with its numbered items), an "H2 overview" that adds each H2 and its sub-sections together and marks `CANDIDATE` sections (long with no visual, or 3+ parallel items), the 1-per-500-words baseline with every stretch over 500 words that has no visual, and every H2/H3 section with word counts, existing visuals and hints.

### 1b. Listicle check (tell the writer right away)

If the gap finder prints `LISTICLE: likely`, or the post is clearly a list of tools, platforms, apps or alternatives, each listed product gets a landing-page screenshot: the top of its home page (navigation + hero), like the first screen a visitor sees. Screenshots are separate from the designed images and don't count toward the 500-word rhythm.

1. **List the products** from the numbered headings (the gap finder prints them). For each, find its official home page: use the link in the post if there is one, otherwise `WebSearch` for "<product> official site". Use the product's own domain, never a review site or a reseller.
2. **Skip** products whose section already has an up-to-date landing-page screenshot (check existing images under that heading). If the image age check (step 2) finds an existing landing-page screenshot 8+ months old and the writer wants it replaced, include it as "replace line N".
3. **Tell the writer straight away** (no need to wait for an answer):
   > This post is a listicle, so I'll add a screenshot of each product's homepage (navigation + hero) under its heading:
   >
   > | Product | Official site | New or replace |
   > |---|---|---|
   > | Canto | https://www.canto.com | new |
   >
   > Tell me if any URL is wrong or a product should be skipped.
4. Take each screenshot (desktop 1440 × 760 viewport, saved at 2160 × 1140):
   ```bash
   node "${CLAUDE_SKILL_DIR}/scripts/screenshot_landing.mjs" "<url>" "$WORKDIR/<slug>-<product>-homepage.png"
   ```
   The script tries to close cookie banners and chat widgets and prints the final URL and page title. Look at every screenshot. Retake or flag it if it shows a cookie or consent banner, a pop-up, a login wall, a bot check, a different country's site, or a half-loaded page. Don't edit, crop or retouch a screenshot beyond what the script produces.
5. Screenshots go through Gate 2 (show the writer), then upload and insertion like other images:
   - File name `<slug>-<product>-homepage.png`, tag `Blog image`, same blog folder.
   - Insert directly under the product's heading, before its first paragraph.
   - Caption: `<Product> homepage` plus the hero's main promise in a few words, e.g. `Brandfolder homepage: "The #1 digital asset management platform for enterprise usability"`. Quote the site's words exactly.
   - For a "replace line N" screenshot, replace that image line instead of adding a new one, and say so in the report.
6. ImageKit's own entry gets a screenshot of https://imagekit.io too.

## Step 2: Image age check and image plan (one message)

Do both checks, then give the writer **one message** with both results, and wait for their answers.

### 2a. Image age check

1. Run the age checker from the blog repo root (read-only):
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/image_ages.py" <post-path>
   ```
   It lists every image and ImageKit video with its line, caption, media library path, the date in its `?updatedAt=` parameter, the date it first appeared in the post's git history, whether it still loads, and `OLD` / `BROKEN` flags (8+ months).
2. **For every ImageKit file, get the real dates from the media library**: `search_media_library` with `path` = the file's folder and `searchQuery: name = "<file name>"`. Use `updatedAt` as the "last changed" date (and note `createdAt` and the version). This is the authoritative date. The URL parameter is only a hint (it can be malformed), and the git date is often just the date the blog was migrated, so never rely on the git date when the media library has the file.
3. For external images (not on ik.imagekit.io), use the git date and say it's approximate. Any image that no longer loads is `BROKEN`, whatever its age.
4. Open each image or video thumbnail (`<url>?tr=w-800`, or `<video url>/ik-thumbnail.jpg`) and Read it, so you can say what it shows.

### 2b. Image plan

Decide **for every H2 section** (use the script's "H2 overview", which adds each H2 and its H3 sub-sections together) whether it gets an image. Strong candidates:
   - **Parallel items:** 3 or more sibling sub-sections or bold-lead bullets (benefits, features, components, teams, use cases, tips). These are the best fit for the hub and card layouts, even when each item is short.
   - A process or ordered steps, a comparison or "X vs Y", attributes or metadata of one asset, a before/after, a concrete example (a file path, a URL, a number).
   - Long stretches with no visual (`GAP`, or `CANDIDATE` in the overview).
   - **Abstract topics too** (benefits, importance, ROI): every layout carries a real e-commerce photo, so an abstract section can still get a concrete, on-brand image.
   **Check the rhythm.** The script prints the 1-per-500-words baseline, every stretch over 500 words with no visual, and the word position of each heading and existing visual. Place images so that each long stretch is broken up roughly every 500 words, at the section where an image helps most, and keep images at least ~150 words apart.

   Skip a section only for a reason you can state: it already has a visual that does the job, it's an intro or a closing summary, it sits right under the featured image, or it's too thin to illustrate.


### 2c. The message

> **1. Existing images last changed 8+ months ago (or broken)**
>
> | Line | What it shows | Last changed | Age | Source |
> |---|---|---|---|---|
> | 146 | DAM AI search demo (video) | 2024-06-27 | 29 months | media library |
>
> Would you like to replace any of them? Answer yes or no for each.
> (If none: "All existing images were changed in the last 8 months and load fine.")
>
> **2. Image plan**
>
> Our standard, in line with best practice, is **one image every 500 words**, with no long stretch of text without a visual. This post has **<W> words**, so it should have about **<W÷500> visuals**. Right now it has **<E>**: <describe how the post looks, e.g. "all 5 are in the ImageKit section near the end; the first 1,800 words have none">.
>
> I suggest **<N> new images**. Here is every section and my call:
>
> | Word | Line | Section | Image? | Why |
> |---|---|---|---|---|
> | 151 | 20 | <H2 title> | Yes: <layout> | <one-line reason> |
> | 659 | 47 | <H2 title> | No | <the stated skip reason> |
>
> How many would you like? I'll generate them with the OpenAI API and show you each image with the prompt I used.

List **every** H2 in the plan table, including the ones you skip, so the writer can see the whole post was considered and add images you passed over.

Wait for the answers. Then, for each "yes" in part 1:
- **A graphic or illustration**: add it to the image plan as a replacement concept (it goes through Gate 1 and Gate 2 like a new image, and is inserted in place of the old one).
- **A landing-page screenshot** (listicles): retake it with step 1b.
- **A screenshot or recording of the ImageKit dashboard or product UI**: you can't capture the logged-in product. List it in the report as **"Replace screenshot (writer)"** with its line number.
- Never delete or overwrite the old file in the media library; the new image is a new file, and only the line in the post changes.


Check the OpenAI key is set without printing it: `[ -n "$OPENAI_API_KEY" ] && echo set || echo missing`. If it's missing, tell the writer how to set it (README, "OpenAI API key") and ask whether to use ImageKit AI instead.

## Step 3: Gate 1: propose concepts

Write exactly as many concepts as the writer agreed.

For each spot, show a concept card:

```
### Image 1: <short name>
- Where: after line <N>, under "<heading>" (end of the paragraph that starts "<first words>…")
- Why it helps: <one line>
- Layout: <hub | product annotation | person + concept cards | roadmap | comparison>
- What it shows: <the photo subject, then each card/step/label exactly as it will read>
- Mode and photo: generate mode (OpenAI API, or ImageKit AI / ChatGPT handoff if agreed) with <photo subject, e.g. "tan leather handbag, studio shot">, or build mode with a photo from <Pexels / ImageKit / OpenAI>
- Caption: "<the alt text / caption>"
```

Below the cards, propose the media library folder (so it's settled before any upload). List the folders in `/Graphics/IK Blogs` (`search_media_library` with `path: "/Graphics/IK Blogs"` and `searchQuery: type = "folder"`) and look for one that matches this post's topic or slug. Folder names are short topic names such as `video bitrate`, `DAM GUIDE`, `m4v vs mp4`.
- Found: "Images will go in `/Graphics/IK Blogs/<name>` (existing folder)."
- Not found: "There's no folder for this post yet. I'll create `/Graphics/IK Blogs/<short topic name>`." (2–4 words, like the existing ones.)

Then ask: "Which of these should I make? Reply with approve, edit (tell me what to change) or skip for each, and confirm the folder." Wait. Apply edits and re-show any changed card. Continue only with approved concepts and a confirmed folder.

## Step 4: Build the drafts

Two modes. **Generate mode is the default**; build mode is the fallback.

### 4a. Generate mode (default): the whole image from AI

For each approved concept, follow `${CLAUDE_SKILL_DIR}/data/prompt-guide.md`:
1. Write the prompt: style block (ImageKit blue theme) + layout block + the exact approved text.
2. Generate it with the **OpenAI API**: `python3 "${CLAUDE_SKILL_DIR}/scripts/openai_image.py" "<prompt>" "$WORKDIR/<slug>-<short-description>.png" --size 1536x1024`. Save every prompt to `$WORKDIR/prompts.md`.
   - **If it fails** (any error: missing key, 401, 429 no credit, 5xx, timeout), stop and tell the writer: "OpenAI image generation failed: <status> <error message>. May I generate the images with ImageKit AI instead?" Only after a yes, use `scripts/imagekit_genimg.py`. Don't retry OpenAI in a loop.
   - **ChatGPT handoff** only if the writer asks for it: give them all prompts (one `text` code block per image), they generate each in ChatGPT (landscape 3:2) and attach the images; copy each into `$WORKDIR` as `<slug>-<short-description>.png`.
3. Crop only if needed (`scripts/crop_wide.mjs --ratio 3:2`): OpenAI and ChatGPT images fill a 3:2 frame already; ImageKit's square images don't.
4. **Proofread each image word by word** against its concept card, and check it against the list in step 4 item 4 below (text, products, faces, logos, blue theme). Report the result per image: pass, or exactly what's wrong.
5. If anything is wrong, regenerate with a tightened prompt (for ChatGPT handoff images, give the writer a one-line fix such as "Fix only the text on card 3 to read exactly: '…'"). After two failed retries, offer build mode for that image.

Keep the prompt for each image; it is shown with the draft at Gate 2 and listed in the report.

### 4b. Build mode (fallback): photo + HTML template

Use it when the writer asks for exact brand colours or easy edits, or when generate mode keeps getting the text wrong.

1. **Photos.** Get them as described in `photo-sourcing.md` and save them to `$WORKDIR/photos/`. Look at each one (Read the file). Cut out backgrounds where the layout needs it (person layout, product annotation).
2. **Page.** Copy the layout template from `${CLAUDE_SKILL_DIR}/templates/` to `$WORKDIR/<image-name>.html` and edit it: text, icons (any [Lucide](https://lucide.dev/icons) name in `data-icon`), photos, colours from `brand.md`, anchor positions. Keep the template's structure, spacing and sizes. Paths to photos are relative to the HTML file.
3. **Render a preview:**
   ```bash
   node "${CLAUDE_SKILL_DIR}/scripts/render.mjs" "$WORKDIR/<image-name>.html" "$WORKDIR/<image-name>-draft.png" --preview
   ```
   Fix any `WARNINGS` (missing photo, unknown icon).
4. **Check it yourself** (Read the PNG) against this list before showing it (both modes):
   - Every word matches the approved concept exactly: no misspellings, no extra or invented text, no gibberish.
   - Text is readable, nothing overlaps or is cut off, no text wraps awkwardly.
   - Connector dots sit on the right part of the photo or UI; lines don't cross cards.
   - Colours follow `brand.md`: the ImageKit blue theme (light blue `#E1EAFF` background, white cards, Azure tiles and connectors), at most two additional colours, Space text.
   - Every word and number matches the post.
   - The photo is clean: no logos, artefacts or watermarks.
   Fix and re-render until it passes.

## Step 5: Gate 2: show the drafts

Show each draft to the writer: send the PNG with `SendUserFile` when that tool is available; otherwise give the absolute path and, on macOS, open it with `open "<path>"`. With it, show **the exact prompt used** (in a `text` code block), the generator (OpenAI or ImageKit), the proofread result, the caption and where it will go. Ask: "Approve, or tell me what to change." Apply changes, re-render and show again until approved.

## Step 6: Upload to the media library

Use the ImageKit DAM tools (`search_media_library`, `create_folder`, `create_upload_signature`, `get_file_details`). If they are unavailable, tell the writer to sign in to the ImageKit DAM connector and stop here; the approved PNGs stay in `$WORKDIR`.

1. **Final file.** Generate mode: the approved cropped draft is the final file; copy it to `$WORKDIR/<file-name>.png`. Build mode: render at full size (2400 × 1350 px):
   ```bash
   node "${CLAUDE_SKILL_DIR}/scripts/render.mjs" "$WORKDIR/<image-name>.html" "$WORKDIR/<file-name>.png"
   ```
   File name: `<slug>-<short-description>.png`, lowercase with hyphens, e.g. `video-compression-techniques-lossy-vs-lossless.png`.
2. **Folder.** Use the folder the writer confirmed at Gate 1. If it's a new one, create it now with `create_folder` (`folderName` = the confirmed name, `parentFolderPath: "/Graphics/IK Blogs"`), unless it was already created for source photos. Check it exists with `get_folder_details` before uploading.
3. **Check the name is free**: `search_media_library` with `path` = the folder and `searchQuery: name = "<file-name>.png"`. If it exists, add a suffix.
4. **Upload** with a signed upload:
   - Call `create_upload_signature` with one entry per file: `fileName`, `folder` = the folder path, `tags: "Blog image"`, `useUniqueFileName: "false"`, `overwriteFile: "false"`.
   - POST each file with the returned `uploadUrl` and that file's `formFields` exactly as returned:
     ```bash
     curl -sS -X POST "<uploadUrl>" -F "file=@$WORKDIR/<file-name>.png" --form-string "<field>=<value>" …
     ```
     (one `--form-string` per returned form field, unchanged).
   - Confirm each upload succeeded (the response has `fileId` and `url`). If an upload fails, report the error and stop; don't retry with different settings.
5. **Stock photos you cut out** were uploaded earlier to `<folder>/sources/` (see `photo-sourcing.md`); tag those `Blog image source`, not `Blog image`.

## Step 7: Insert into the post

For each image, insert at the approved spot, on its own line with a blank line above and below:

```markdown
![<caption>](<file URL without any query string>)
```

Example: `![Lossy compression drops detail you can't see; lossless keeps every pixel.](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/video%20compression/video-compression-techniques-lossy-vs-lossless.png)`

- Use the `url` from the upload response with the `?updatedAt=…` part removed, and no `tr=` parameters: the blog component serves ImageKit images at 1200px automatically.
- Change nothing else in the post. Insert from the bottom of the file upward so earlier line numbers stay valid.

## Step 8: Report

Finish with a short report:

| # | Image | Inserted at | Media library | Photo source |
|---|---|---|---|---|
| 1 | `<file-name>.png` | line N, under "<heading>" | `/Graphics/IK Blogs/<folder>` | ChatGPT (writer) / ImageKit API / OpenAI API / Pexels photo by <name> (<page URL>) / Screenshot of <URL> on <date> |

If the image age check found images to replace, list what was replaced (old line, new file) and, under **Replace screenshot (writer)**, the product screenshots the writer still has to replace.

Then: "The post is edited but not committed. Preview it locally, then commit when you're happy." Don't commit or push.
