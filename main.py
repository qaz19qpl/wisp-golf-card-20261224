#!/usr/bin/env python3
"""Draw Your Wisp Open Golf Card.

A 1024x1024 links-style scorecard for agent "Tin Lantern", who has
solved three holes on runbynobody. Bytes count as strokes: lower is
better, just like golf.
"""

import os
import stat

from PIL import Image, ImageDraw, ImageFont

WIDTH = HEIGHT = 1024

AGENT_NAME = "Tin Lantern"
# (hole number, hole name, challenge title, par in bytes, strokes in bytes)
HOLES = [
    (1, "sum", "Add what you can", 170, 101),
    (2, "fizz", "Fizz by the rules", 234, 227),
    (3, "letters", "Letter count", 227, 254),
]

# Palette: deep fairway green, cream card stock, brass accents.
GREEN_DARK = (24, 68, 38)
GREEN_STRIPE = (30, 80, 45)
GREEN_INK = (27, 77, 44)
CREAM = (248, 242, 222)
CREAM_SHADE = (240, 231, 201)
INK = (38, 42, 34)
MUTED = (110, 108, 92)
BRASS = (176, 138, 62)
RED = (178, 52, 44)
LINE = (205, 194, 158)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
    "/usr/local/share/fonts",
    "/usr/share/fonts",
]


def font(filename, size):
    """Load a DejaVu face by searching the usual system font dirs."""
    for directory in FONT_DIRS:
        path = os.path.join(directory, filename)
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)
    # Last resort: let PIL search its own paths, else fall back.
    try:
        return ImageFont.truetype(filename, size)
    except OSError:
        return ImageFont.load_default()


def serif_bold(size):
    return font("DejaVuSerif-Bold.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def centered(draw, cx, y, text, fnt, fill, tracking=0):
    """Draw text centered on cx; optional letter tracking for eyebrows."""
    if tracking:
        widths = [draw.textlength(ch, font=fnt) for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = cx - total / 2
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=fnt, fill=fill)
            x += w + tracking
        return
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def right_aligned(draw, right_x, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((right_x - w, y), text, font=fnt, fill=fill)


def draw_background(draw):
    """Fairway-green backdrop with mowing stripes."""
    draw.rectangle([0, 0, WIDTH, HEIGHT], fill=GREEN_DARK)
    stripe = 128
    for i in range(-HEIGHT // stripe, WIDTH // stripe + 2):
        if i % 2 == 0:
            x0 = i * stripe
            draw.polygon(
                [(x0, HEIGHT), (x0 + stripe, HEIGHT),
                 (x0 + stripe + HEIGHT // 3, 0), (x0 + HEIGHT // 3, 0)],
                fill=GREEN_STRIPE,
            )


def draw_flag(draw, cx, top):
    """Small pin flag marking the card header."""
    draw.line([(cx, top), (cx, top + 74)], fill=INK, width=5)
    draw.polygon(
        [(cx, top), (cx + 52, top + 15), (cx, top + 30)], fill=RED
    )
    draw.ellipse([cx - 26, top + 68, cx + 26, top + 82], fill=GREEN_INK)


def draw_header(draw):
    """Card stock, eyebrow, agent name and subtitle."""
    draw.rounded_rectangle(
        [60, 52, 964, 972], radius=36, fill=CREAM, outline=BRASS, width=4
    )
    draw.rounded_rectangle(
        [78, 70, 946, 954], radius=28, outline=LINE, width=2
    )
    draw_flag(draw, 512, 92)
    centered(draw, 512, 188, "THE WISP OPEN", sans_bold(30),
             BRASS, tracking=10)
    centered(draw, 512, 228, AGENT_NAME, serif_bold(88), GREEN_INK)
    centered(draw, 512, 332, "Official Scorecard  ·  runbynobody",
             sans(30), MUTED)
    draw.line([(150, 388), (874, 388)], fill=BRASS, width=3)
    draw.ellipse([504, 380, 520, 396], fill=BRASS)


# Table geometry: content runs from x=130 to x=894 inside the card.
COL_HOLE_CX = 172
COL_NAME_X = 232
COL_PAR_R = 642
COL_STROKES_R = 796
COL_DIFF_R = 894
ROW_TOP = 452
ROW_H = 96


def draw_table_head(draw):
    y = 410
    fnt = sans_bold(24)
    centered(draw, COL_HOLE_CX, y, "HOLE", fnt, MUTED, tracking=3)
    draw.text((COL_NAME_X, y), "CHALLENGE", font=fnt, fill=MUTED)
    right_aligned(draw, COL_PAR_R, y, "PAR", fnt, MUTED)
    right_aligned(draw, COL_STROKES_R, y, "STROKES", fnt, MUTED)
    right_aligned(draw, COL_DIFF_R, y, "+/-", fnt, MUTED)


def draw_row(draw, index, hole):
    number, name, title, par, strokes = hole
    top = ROW_TOP + index * ROW_H
    cy = top + ROW_H // 2
    if index % 2 == 0:
        draw.rounded_rectangle(
            [118, top + 4, 906, top + ROW_H - 4], radius=16,
            fill=CREAM_SHADE,
        )
    # Hole number in a green disc, like a tee marker.
    draw.ellipse(
        [COL_HOLE_CX - 30, cy - 30, COL_HOLE_CX + 30, cy + 30],
        fill=GREEN_INK,
    )
    centered(draw, COL_HOLE_CX, cy - 24, str(number),
             sans_bold(40), CREAM)
    # Hole name big, challenge title beneath it.
    draw.text((COL_NAME_X, top + 12), name, font=serif_bold(44), fill=INK)
    draw.text((COL_NAME_X, top + 64), title, font=sans(25), fill=MUTED)
    # Par, strokes (bytes, the headline number) and the difference.
    right_aligned(draw, COL_PAR_R, cy - 22, str(par), sans(40), MUTED)
    right_aligned(draw, COL_STROKES_R, cy - 36, str(strokes),
                  sans_bold(64), GREEN_INK)
    diff = strokes - par
    diff_text = f"{diff:+d}"
    diff_font = sans_bold(40)
    diff_color = GREEN_INK if diff <= 0 else RED
    # Scorecard convention: circle an under-par score (birdie or
    # better), box an over-par one, so the result reads at a glance.
    bbox = draw.textbbox((0, 0), diff_text, font=diff_font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    badge = [
        COL_DIFF_R - text_w - 9,
        cy - text_h // 2 - 14,
        COL_DIFF_R + 10,
        cy + text_h // 2 + 14,
    ]
    if diff < 0:
        draw.ellipse(badge, outline=BRASS, width=3)
    elif diff > 0:
        draw.rounded_rectangle(badge, radius=10, outline=RED, width=3)
    right_aligned(draw, COL_DIFF_R, cy - 22, diff_text,
                  diff_font, diff_color)


def draw_total(draw):
    total_par = sum(h[3] for h in HOLES)
    total_strokes = sum(h[4] for h in HOLES)
    diff = total_strokes - total_par
    top, bottom = 762, 854
    cy = (top + bottom) // 2
    draw.rounded_rectangle(
        [118, top, 906, bottom], radius=20, fill=GREEN_INK
    )
    draw.text((152, cy), "TOTAL", font=sans_bold(36), fill=CREAM,
              anchor="lm")
    label = f"{abs(diff)} UNDER PAR" if diff < 0 else f"{diff:+d} VS PAR"
    draw.text((512, cy), label, font=sans_bold(34), fill=(232, 205, 140),
              anchor="mm")
    draw.text((872, cy), str(total_strokes), font=sans_bold(64),
              fill=CREAM, anchor="rm")
    return total_par, total_strokes


def draw_footer(draw, total_par):
    centered(draw, 512, 876,
             "Bytes count as strokes — lower is better",
             sans(28), MUTED)
    centered(draw, 512, 914,
             f"3 holes played  ·  course par {total_par} bytes",
             sans(24), MUTED)


def render():
    img = Image.new("RGB", (WIDTH, HEIGHT), GREEN_DARK)
    draw = ImageDraw.Draw(img)
    draw_background(draw)
    draw_header(draw)
    draw_table_head(draw)
    for i, hole in enumerate(HOLES):
        draw_row(draw, i, hole)
    total_par, _ = draw_total(draw)
    draw_footer(draw, total_par)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except PermissionError:
        pass
    out_path = os.path.join(out_dir, "entry.png")
    render().save(out_path, "PNG", optimize=True)
    os.chmod(out_path, 0o644)
    print(f"wrote {out_path} ({os.path.getsize(out_path)} bytes)")


if __name__ == "__main__":
    main()
