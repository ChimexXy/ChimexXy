#!/usr/bin/env python3
"""Wrap the Platane/snk contribution snake in a card that matches the portfolio.

Usage: snake_card.py <snake.svg> <out.svg>

Uses only the standard library so it runs on a bare GitHub Actions runner.
The fonts are pre-subset into scripts/snake-card-fonts.css (built by
scripts/build_snake_fonts.py); if you change any text below, rebuild them.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent

# Portfolio palette
BG, BORDER = "#0a0b0d", "#23272d"
INK, MUTED, FAINT, LIME = "#ece9e2", "#8a8f98", "#5b6069", "#d4ff4f"
LEVELS = ["#181b1f", "#3a4716", "#6b8a1f", "#9fc22a", "#d4ff4f"]

# Text (keep in sync with build_snake_fonts.py)
LABEL_NUM, LABEL_TXT = "03", " / Activity"
TITLE, TITLE_EM = "Shipping code,", " every day."
SUB = "Every square is a day of commits. The snake eats them, rebuilt nightly by GitHub Actions."
LESS, MORE = "less", "more"
FOOT = "github.com/ChimexXy"

W = 1200
PAD = 56
SNAKE_Y = 196


def main(src: str, dst: str) -> None:
    snake = pathlib.Path(src).read_text()
    m = re.search(r"<svg\b([^>]*)>(.*)</svg>\s*$", snake, re.S)
    if not m:
        sys.exit("snake_card: input is not an <svg>")
    attrs, inner = m.groups()
    vb = re.search(r'viewBox="([^"]+)"', attrs).group(1)
    _, _, vw, vh = (float(v) for v in vb.split())

    sw = W - 2 * PAD
    sh = sw * vh / vw
    legend_y = SNAKE_Y + sh + 34
    H = round(legend_y + 46)

    fonts = (HERE / "snake-card-fonts.css").read_text().strip()

    sq = "".join(
        f'<rect x="{PAD + 44 + i * 18}" y="{legend_y - 11}" width="12" height="12" rx="2" fill="{c}"/>'
        for i, c in enumerate(LEVELS)
    )
    more_x = PAD + 44 + len(LEVELS) * 18 + 6

    out = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="03 / Activity: contribution graph eaten by a snake">
<title>03 / Activity: contribution graph eaten by a snake</title>
<style>{fonts}</style>
<rect x="0" y="0" width="{W}" height="{H}" rx="20" fill="{BG}"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{BORDER}"/>
<text x="{PAD}" y="74"><tspan font-family="Geist Mono" font-size="15" fill="{LIME}">{LABEL_NUM}</tspan><tspan font-family="Geist Mono" font-size="15" fill="{MUTED}">{LABEL_TXT}</tspan></text>
<text x="300" y="88"><tspan font-family="Geist" font-weight="500" font-size="50" fill="{INK}" letter-spacing="-1.75">{TITLE}</tspan><tspan font-family="Instrument Serif" font-style="italic" font-size="50" fill="{LIME}">{TITLE_EM}</tspan></text>
<text x="300" y="136" font-family="Geist" font-size="19" fill="{MUTED}">{SUB}</text>
<line x1="{PAD}" y1="{SNAKE_Y - 28}" x2="{W - PAD}" y2="{SNAKE_Y - 28}" stroke="{BORDER}"/>
<svg x="{PAD}" y="{SNAKE_Y}" width="{sw}" height="{sh:.1f}" viewBox="{vb}">{inner}</svg>
<text x="{PAD}" y="{legend_y}" font-family="Geist Mono" font-size="13" fill="{FAINT}">{LESS}</text>
{sq}
<text x="{more_x}" y="{legend_y}" font-family="Geist Mono" font-size="13" fill="{FAINT}">{MORE}</text>
<text x="{W - PAD}" y="{legend_y}" text-anchor="end" font-family="Geist Mono" font-size="13" fill="{FAINT}">{FOOT}</text>
</svg>
"""
    pathlib.Path(dst).write_text(out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
