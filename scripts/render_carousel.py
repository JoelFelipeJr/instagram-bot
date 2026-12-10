#!/usr/bin/env python3
"""Gera os slides PNG (1080x1350) de um carrossel a partir de post.json.

Uso:
    python scripts/render_carousel.py posts/AAAA-MM-DD-HHMM
"""
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
MARGIN = 80
MAX_SLIDES = 10  # limite de itens de carrossel; confirme na documentação da Meta

FONT_CANDIDATES = [
    os.environ.get("FONT_PATH", ""),
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(size):
    for candidate in FONT_CANDIDATES:
        if candidate and Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def wrap(draw, text, font, max_width):
    lines, current = [], ""
    for word in text.split():
        test = f"{current} {word}".strip()
        if draw.textlength(test, font=font) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def render_slide(slide, index, total, theme, out_path):
    bg = theme.get("bg", "#0f172a")
    accent = theme.get("accent", "#38bdf8")
    fg = theme.get("fg", "#f8fafc")

    img = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 14], fill=accent)

    small = load_font(36)
    draw.text((MARGIN, MARGIN), slide.get("tag", "").upper(), font=small, fill=accent)
    draw.text((W - MARGIN, MARGIN), f"{index}/{total}", font=small, fill=fg, anchor="ra")

    title_font = load_font(84)
    y = 260
    for line in wrap(draw, slide["title"], title_font, W - 2 * MARGIN):
        draw.text((MARGIN, y), line, font=title_font, fill=fg)
        y += 100

    body_font = load_font(44)
    y += 40
    for paragraph in slide.get("body", "").split("\n"):
        for line in wrap(draw, paragraph, body_font, W - 2 * MARGIN):
            draw.text((MARGIN, y), line, font=body_font, fill=fg)
            y += 60
        y += 20

    if y > H - 220:
        print(f"AVISO: o texto do slide {index} pode estar cortado (y={y}). Encurte o texto.")

    source = slide.get("source", "")[:90]
    draw.text((MARGIN, H - MARGIN - 20), source, font=load_font(30), fill=accent)
    img.save(out_path, "PNG")


def main():
    if len(sys.argv) != 2:
        sys.exit("Uso: python scripts/render_carousel.py <pasta-do-post>")
    folder = Path(sys.argv[1])
    post = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    slides = post["slides"]
    if not 2 <= len(slides) <= MAX_SLIDES:
        sys.exit(f"O carrossel precisa de 2 a {MAX_SLIDES} slides; recebeu {len(slides)}.")
    theme = post.get("theme", {})
    for i, slide in enumerate(slides, 1):
        render_slide(slide, i, len(slides), theme, folder / f"slide-{i:02d}.png")
    print(f"{len(slides)} slides gerados em {folder}")


if __name__ == "__main__":
    main()
