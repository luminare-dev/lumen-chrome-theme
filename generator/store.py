#!/usr/bin/env python3
"""Build the Chrome Web Store upload of one theme: the same theme, with the store texts.

    python3 generator/store.py --out dist       # dist/lumen-luminare-dark-store(.zip)

It differs from the normal package in three files: the manifest takes its name and description
from _locales (English and German, so the store offers a listing in both), and the 128 px icon
has the 16 px clear border the store asks for. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import png  # type: ignore[no-redef]
    import lumen_chrome as lc  # type: ignore[no-redef]
else:
    from . import lumen_chrome as lc
    from . import png

PRESET, MODE = "luminare", "dark"
NAME = f"lumen-{PRESET}-{MODE}-store"
TEXTS = {
    "en": {
        "name": "Lumen Luminare Dark",
        "description": "Dark navy theme with cyan and blue accents and a soft light on the new tab page.",
    },
    "de": {
        "name": "Lumen Luminare Dark",
        "description": "Dunkelblaues Design mit Akzenten in Cyan und Blau und einem weichen Licht auf der Seite „Neuer Tab“.",
    },
}
ICON, BORDER = 128, 16


def store_icon(tokens: dict, mode: str) -> bytes:
    """The theme icon at 96 px, centred on a transparent 128 px square."""
    inner = ICON - 2 * BORDER
    side = bytes(4 * BORDER)
    empty = bytes(4 * ICON)
    rows = [side + row + side for row in lc.icon_rows(tokens, mode, inner)]
    return png.encode(ICON, ICON, [empty] * BORDER + rows + [empty] * BORDER, alpha=True)


def build_files(version: str) -> dict[str, bytes]:
    tokens, problems = lc.normalize(json.loads((lc.PRESETS / f"{PRESET}.json").read_text(encoding="utf-8")))
    if problems:
        raise ValueError(f"presets/{PRESET}.json: invalid {', '.join(problems)}")
    files = lc.build_files(tokens, MODE, version)
    manifest = json.loads(files["manifest.json"])
    manifest["name"] = "__MSG_name__"
    manifest["description"] = "__MSG_description__"
    manifest["default_locale"] = "en"
    files["manifest.json"] = lc.manifest_bytes(manifest)
    files[f"icons/icon{ICON}.png"] = store_icon(tokens, MODE)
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
