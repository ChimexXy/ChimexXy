#!/usr/bin/env python3
"""Rebuild scripts/snake-card-fonts.css (one-off, not run in CI).

Needs: pip install fonttools brotli
Usage: build_snake_fonts.py <geist-variable.woff2> <geist-mono.woff2> <instrument-serif-italic.woff2>
Fonts come from Google Fonts (Geist, Geist Mono, Instrument Serif italic).
"""
import base64
import io
import pathlib
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import snake_card as c  # noqa: E402


def woff2(font: TTFont, text: str) -> str:
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    s = subset.Subsetter(opts)
    s.populate(text=text)
    s.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def face(family, weight, style, data):
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")


def main(geist, mono, serif):
    mono_txt = c.LABEL_NUM + c.LABEL_TXT + c.LESS + c.MORE + c.FOOT
    css = [
        face("Geist", 400, "normal", woff2(instancer.instantiateVariableFont(TTFont(geist), {"wght": 400}), c.SUB)),
        face("Geist", 500, "normal", woff2(instancer.instantiateVariableFont(TTFont(geist), {"wght": 500}), c.TITLE)),
        face("Geist Mono", 400, "normal", woff2(TTFont(mono), mono_txt)),
        face("Instrument Serif", 400, "italic", woff2(TTFont(serif), c.TITLE_EM)),
    ]
    out = pathlib.Path(__file__).resolve().parent / "snake-card-fonts.css"
    out.write_text("".join(css) + "\n")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
