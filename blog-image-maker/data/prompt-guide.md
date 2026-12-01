# Prompts for whole-image generation (default mode)

The default mode generates the **whole image** (photo, cards, text, connectors) in one AI call, then crops it to 16:9. Every prompt has three parts, in this order: **the style block**, **the layout block**, **the exact text**. Write prompts in plain sentences. Never use "/" (it breaks ImageKit URLs; write "or").

## 1. Style block (always include, unchanged)

> A clean, modern marketing illustration for a blog article, wide landscape composition. Flat UI style with generous whitespace, inspired by modern SaaS product marketing. Background: soft light blue (#E1EAFF). Floating white UI cards with soft shadows and large rounded corners. Each card has a small rounded-square icon tile in royal blue (#0450D5) with a simple white line icon. Thin royal blue connector lines with right-angle bends, ending in small blue dots with a white ring. Card titles in a geometric sans-serif like Poppins, semibold, dark navy (#0B1B36); card descriptions smaller, in grey. Photorealistic e-commerce product photography, studio lighting, soft shadows, no brand logos, no watermark. No text anywhere except the card texts listed below.

Never change the background colour: every image uses the ImageKit light blue (#E1EAFF). Only the photo panel inside a browser window may take a soft colour that flatters the product (for example warm yellow behind a red jacket). For AI topics add: "Use a small four-point sparkle icon and a pink-to-purple-to-blue gradient accent on the AI card."

## 2. Layout blocks

**Product annotation**: "In the center, a large white browser window with big rounded corners and three small pastel dots at the top left (pink, yellow, green). Inside it, on a pale rounded panel, a photorealistic studio photo of <product>. <N> cards float around the product, each connected by a line to a dot placed on the part of the product it describes."

**Hub**: "In the center, a simplified digital asset management app window: the wordmark 'imagekit.io' in royal blue italic at the top left, a left sidebar with Home, Assets, Collections, Tags, a search bar, a royal blue '+ New Asset' button, and a grid of product photo thumbnails (<products>) with small green check badges. <N> cards float around the window, three on each side, each connected to the window edge by a line."

**Person + concept cards**: "In the center, a photorealistic waist-up photo of <person, clothing, pose>, cut out on the background, with a soft blurred light circle behind. <N> cards float around the person, three on each side. Small floating white icon tiles and faint dot grids as decoration."

**Roadmap**: "A winding road made of a soft grey band with a thin colored line running along it, in two rows, left to right then right to left. <N> stops on the road, each a white circle with a colored line icon, a small colored number bubble above it (01, 02, …) and a two-line label below it. Colors run from royal blue through purple and pink to orange, yellow, green and blue." (Add a title only if the concept has one.)

**Comparison**: "Two white browser windows side by side, each with a small pill label at the top (red 'Before' and green 'After', or the two option names), a bold title, a photorealistic photo of <product>, and two or three rows of facts underneath with an icon and a value. A round royal blue arrow badge sits between the windows."

## 3. Exact text block

List every piece of text, exactly as approved on the concept card, and close the list:

> Card texts, exactly and nothing else: card 1 title '<title>', description '<description>'. Card 2 title '…', description '…'. … Do not add any other words, numbers, labels or logos.

Rules:
- Keep text short (titles 1–4 words, descriptions up to ~8 words). Short text renders more reliably.
- Use plain hyphens in numbers ("10-20%"); avoid curly quotes and symbols the model may garble.
- Product UI text ("imagekit.io", "+ New Asset", sidebar items) counts as text: include it in the layout block as above, and proofread it.

## 4. Generate, crop, proofread

1. Generate with the **OpenAI API** (default). If it fails, tell the writer the status and error and ask permission before using ImageKit. ChatGPT handoff only if the writer asks:
   - **ChatGPT handoff (on request):** give the writer one prompt per image, each in its own `text` code block, numbered and titled like the concept cards, and save them all to `$WORKDIR/chatgpt-prompts.md`. Tell the writer: "Paste each prompt into a new ChatGPT chat, ask for a landscape (3:2) image, then attach the images here (or give me their file paths), saying which image number each one is." Wait for the images. If ChatGPT misspells a card, the writer can ask it: "Fix only the text on card N to read exactly: '<text>'".
   - ImageKit: `python3 "${CLAUDE_SKILL_DIR}/scripts/imagekit_genimg.py" "<prompt>" "$WORKDIR/<name>-gen.jpg" --name <slug>-<name>`
   - OpenAI: `python3 "${CLAUDE_SKILL_DIR}/scripts/openai_image.py" "<prompt>" "$WORKDIR/<name>-gen.png" --size 1536x1024`
2. **Crop only if needed.** ChatGPT returns 3:2 or 16:9 images that already fill the frame: keep them as they are. Square images (ImageKit) have empty bands; crop them: `node "${CLAUDE_SKILL_DIR}/scripts/crop_wide.mjs" "$WORKDIR/<name>-gen.jpg" "$WORKDIR/<name>-draft.png" --ratio 3:2`. Save every final image as PNG (convert WebP or JPEG from ChatGPT).
3. **Proofread** (Read the image) against the concept card, word by word: every title, description, number and UI label; no extra words, no gibberish, no logos, no distorted hands or faces, products look real. Colors close to the brand (royal blue tiles, navy titles, light background).
   Also check the **blue theme**: light blue `#E1EAFF` outer background, white cards, Azure tiles and connectors. Reject other background colours.
4. If anything is wrong: for ChatGPT images, tell the writer exactly what to fix and give them a corrected prompt or a one-line fix instruction; for API images, regenerate with a new name, tightening the prompt where it failed. After **two failed retries**, tell the writer and offer build mode (the HTML templates) for that image.
