#!/usr/bin/env python3
"""Generate an image from a text prompt with ImageKit (ik-genimg) and download it.

Usage: python3 imagekit_genimg.py "<prompt>" <output.jpg|.png> --name <slug-short-name> [--cutout]

- Builds https://ik.imagekit.io/ikmedia/ik-genimg-prompt-<encoded prompt>/blog-gen/<name>-<random>.jpg
  (a fresh random suffix every call, so a cached earlier image is never reused).
- --cutout: add e-bgremove and save a transparent PNG.
- Polls every 10 s for up to 4 minutes while ImageKit prepares the image.
- Prints the generation URL (keep it for the report) and the output path.
- Avoid "/" in prompts (it would split the URL path); write "or" instead.
Standard library only. Generation uses ImageKit extension units.
"""
import os
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 2 or "--name" not in args:
        print(__doc__)
        return 2
    prompt, out = args[0], args[1]
    name = args[args.index("--name") + 1]
    cutout = "--cutout" in args
    prompt = prompt.replace("/", " or ")
    url = ("https://ik.imagekit.io/ikmedia/ik-genimg-prompt-" + urllib.parse.quote(prompt, safe="")
           + f"/blog-gen/{name}-{secrets.token_hex(3)}.jpg")
    fetch = url + ("?tr=e-bgremove,f-png" if cutout else "")
    print(f"Generation URL: {url}")
    deadline = time.time() + 240
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request(fetch, headers={"User-Agent": "blog-image-maker"}), timeout=120) as r:
                data, ctype = r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            data, ctype = e.read(), "error"
        if ctype.startswith("image/"):
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            with open(out, "wb") as fh:
                fh.write(data)
            print(out)
            return 0
        if time.time() > deadline:
            print(f"ERROR: image not ready after 4 minutes. Last response: {data[:200]!r}")
            return 1
        time.sleep(10)


if __name__ == "__main__":
    sys.exit(main())
