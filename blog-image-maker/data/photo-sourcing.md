# Getting e-commerce photos

Every image needs at least one real e-commerce photo: fashion, footwear, eyewear, bags, jewellery, watches, beauty, home decor or furniture products on clean backgrounds, or a person (thinking, deciding, working). Try free stock first, then AI generation with the generator the writer chose. Name the chosen source on the concept card.

**Always look at every photo** (Read the downloaded file) before using it. Reject photos with:
- visible brand logos or branded packaging (common in stock: Nike, Hermès, Yeezy…)
- distorted faces, hands or products, text, watermarks
- busy backgrounds when the layout needs a cut-out

## 1. Free stock: Pexels (preferred stock source)

[Pexels License](https://www.pexels.com/license/): free for commercial use, no attribution required.

1. Search with `WebSearch`, `allowed_domains: ["pexels.com"]`, e.g. `pexels photo tan leather handbag white background`. Result URLs look like `https://www.pexels.com/photo/<slug>-<ID>/`.
2. Take the numeric ID from the end of the URL and download the image directly (don't fetch pexels.com pages; they block automated clients):
   ```bash
   curl -sS -o "$WORKDIR/photos/<name>.jpg" "https://images.pexels.com/photos/<ID>/pexels-photo-<ID>.jpeg?auto=compress&cs=tinysrgb&w=2000"
   ```
3. Look at it. Search results are text only, so expect to try two or three photos.
4. Record the photo page URL for the report.

**Unsplash** ([Unsplash License](https://unsplash.com/license)) is also allowed, but unsplash.com pages and download links sit behind a bot check. Use an Unsplash photo only when you already have its direct `https://images.unsplash.com/photo-…` URL; never try to get around the check.

Never use Google Images, Pinterest, brand sites, Shutterstock, Getty, Adobe Stock, "Unsplash+" or any source whose licence you haven't checked.

## 2. Generate with AI

Two generators are available. **Ask the writer which one to use** (SKILL.md, step 3) and use only that one for the run, unless it fails.

| Generator | When | How |
|---|---|---|
| **ImageKit** (default) | Logo-free studio product shots and portraits; no key needed; dogfoods ImageKit | Section 2a below |
| **OpenAI** (fallback) | If the writer picks it, or ImageKit generation fails or keeps producing poor results | Section 2b below; needs `OPENAI_API_KEY` set on the writer's machine |

If the chosen generator fails, tell the writer and ask before switching to the other one.

### 2a. ImageKit

Use ImageKit's text-to-image URL on the `ikmedia` account. Give every image a unique file name; a reused path returns the earlier image.

```
https://ik.imagekit.io/ikmedia/ik-genimg-prompt-<url-encoded prompt>/blog-gen/<slug>-<short-name>-<4 random chars>.jpg
```

- The first request often returns the text `The asset is currently being prepared`. Poll every 10 seconds (up to ~3 minutes) until the response is a JPEG:
  ```bash
  until curl -sS -o "$WORKDIR/photos/<name>.jpg" "<URL>" && file -b "$WORKDIR/photos/<name>.jpg" | grep -q JPEG; do sleep 10; done
  ```
- Product prompt: `professional e-commerce studio product photo of <product, colour, material>, no logo, plain light grey background, soft shadow, photorealistic, high detail`
- Person prompt: `photorealistic studio portrait of a <age> <man/woman> with <details>, <pose: hand on chin, looking thoughtful>, waist up, plain light grey background`
- Output is 1536 × 1536. Look at it; regenerate with a new file name if anything is off.
- Generation uses ImageKit extension units, so generate only what the approved concepts need.

### 2b. OpenAI (fallback)

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/openai_image.py" "<prompt>" "$WORKDIR/photos/<name>.png" --size 1536x1024
```

- The script reads the key from the `OPENAI_API_KEY` environment variable. Never put the key in a command, a file or the chat. If the variable isn't set, the script says so: tell the writer to set it (README, "OpenAI fallback") or switch back to ImageKit.
- Model: `gpt-image-2` unless the writer sets `OPENAI_IMAGE_MODEL`.
- Sizes: `1024x1024`, `1536x1024` (landscape, for products in a scene) or `1024x1536` (portrait, for people).
- Use the same prompt patterns as above. Look at the result before using it.
- OpenAI charges per image, so generate only what the approved concepts need.
- For a cut-out (person layout, product annotation), add `--transparent`: OpenAI returns a PNG with a transparent background, so no background removal is needed. Look at the edges; if they're poor, regenerate.

## 3. Cut out the background with ImageKit

Product-annotation and person layouts need transparent PNGs. OpenAI photos generated with `--transparent` already are; this section is for ImageKit-generated and stock photos.

- **Generated photo:** add the transformation to the same URL: `<genimg URL>?tr=e-bgremove,f-png` (poll the same way; the response is a PNG).
- **Stock photo:** upload it to `/Graphics/IK Blogs/<blog folder>/sources/` (tag `Blog image source`, same signed upload as SKILL.md step 6), then download `<file URL>?tr=e-bgremove,f-png`.
- Use `e-removedotbg` instead of `e-bgremove` only if the edges are poor.
