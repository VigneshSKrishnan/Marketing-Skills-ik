#!/usr/bin/env python3
"""Generate one photo with the OpenAI Images API (fallback to ImageKit generation).

Usage: python3 openai_image.py "<prompt>" <output.png> [--size 1536x1024] [--quality high] [--transparent]

- Reads the API key from the OPENAI_API_KEY environment variable. Never pass the key on the
  command line, never print it, never write it to a file in the repo.
- Model: OPENAI_IMAGE_MODEL environment variable, default "gpt-image-2".
- Sizes: 1024x1024, 1536x1024 (landscape), 1024x1536 (portrait).
- --transparent: return a PNG with a transparent background (a ready cut-out, no background removal needed).
- Prints the output path, or an error message and a non-zero exit code.
Standard library only.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        return 2
    prompt, out = args[0], args[1]
    size = args[args.index("--size") + 1] if "--size" in args else "1536x1024"
    quality = args[args.index("--quality") + 1] if "--quality" in args else "high"
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        print("ERROR: OPENAI_API_KEY is not set. Ask the writer to set it (see README), or use ImageKit generation.")
        return 3
    body = json.dumps({
        "model": os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-2"),
        "prompt": prompt,
        "size": size,
        "quality": quality,
        "n": 1,
        **({"background": "transparent", "output_format": "png"} if "--transparent" in args else {}),
    }).encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/images/generations",
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        print(f"ERROR: OpenAI API returned {e.code}: {detail}")
        return 1
    except urllib.error.URLError as e:
        print(f"ERROR: could not reach api.openai.com: {e.reason}")
        return 1
    item = (data.get("data") or [{}])[0]
    if item.get("b64_json"):
        img = base64.b64decode(item["b64_json"])
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=120) as r:
            img = r.read()
    else:
        print(f"ERROR: unexpected response: {json.dumps(data)[:300]}")
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(img)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
