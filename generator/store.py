#!/usr/bin/env python3
"""Build the Chrome Web Store upload of one theme: the same colours, with the store texts.

    python3 generator/store.py --out dist       # dist/lumen-aurora-dark-store(.zip)

It differs from the normal package in these files: the new tab image has no dots, the icons come
from store-icon/ (icon.svg is the source; the 128 px file has the 16 px clear border the store
asks for), and the manifest takes its name and description from _locales (English and German,
so the store offers a listing in both). Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import lumen_chrome as lc  # type: ignore[no-redef]
else:
    from . import lumen_chrome as lc

PRESET, MODE, PATTERN = "aurora", "dark", "none"
NAME = f"lumen-{PRESET}-{MODE}-store"
TEXTS = {
    "en": {
        "name": "Lumen Aurora Dark",
        "description": "Dark violet theme with a soft violet and mint light on the new tab page.",
    },
    "de": {
        "name": "Lumen Aurora Dark",
        "description": "Dunkelviolettes Design mit weichem Licht in Violett und Mint auf der Seite „Neuer Tab“.",
    },
}
ICONS = Path(__file__).resolve().parent / "store-icon"


def build_files(version: str) -> dict[str, bytes]:
    tokens, problems = lc.normalize(json.loads((lc.PRESETS / f"{PRESET}.json").read_text(encoding="utf-8")))
    if problems:
        raise ValueError(f"presets/{PRESET}.json: invalid {', '.join(problems)}")
    files = lc.build_files(tokens, MODE, version, PATTERN)
    manifest = json.loads(files["manifest.json"])
    manifest["name"] = "__MSG_name__"
    manifest["description"] = "__MSG_description__"
    manifest["default_locale"] = "en"
    files["manifest.json"] = lc.manifest_bytes(manifest)
    for size in lc.ICON_SIZES:
        files[f"icons/icon{size}.png"] = (ICONS / f"icon{size}.png").read_bytes()
    for locale, texts in TEXTS.items():
        messages = {key: {"message": text} for key, text in texts.items()}
        files[f"_locales/{locale}/messages.json"] = (
            json.dumps(messages, indent=2, ensure_ascii=False) + "\n").encode()
    return files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True, help="output folder")
    out = Path(ap.parse_args(argv).out)
    files = build_files(lc.read_version())
    lc.write_dir(files, out / NAME)
    lc.write_zip(files, out / f"{NAME}.zip")
    print(f"{NAME}: {len(files)} files -> {out / NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
