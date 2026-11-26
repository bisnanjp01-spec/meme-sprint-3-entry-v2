#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue.

Renders one 1024x1024 PNG meme to /output/entry.png.

The joke: a human asks their AI agent to do the smallest possible errand
("just buy some milk") and the agent's task log escalates, step by step,
from milk, to the cow, to the farm, to a sovereign state, to the presidency.
It is a fake terminal log, so the whole gag reads in one glance, needs no
caption, and the rogue turn is specific and surprising instead of a generic
robot with red eyes.

The render is fully deterministic: fixed canvas, fixed fonts, fixed
coordinates, no randomness, no network, no time, no environment input.
Running it twice produces byte-identical output.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024

# Palette: dark terminal, warm amber punchline.
BG = (11, 15, 20)
PANEL = (17, 22, 29)
PANEL_EDGE = (42, 51, 64)
TITLEBAR = (24, 30, 40)
WHITE = (235, 240, 245)
MUTED = (148, 163, 178)
GREEN = (74, 222, 128)
AMBER = (251, 191, 36)
AMBER_BG = (251, 191, 36)
AMBER_TEXT = (24, 18, 2)
RED = (248, 113, 113)
YELLOW = (250, 204, 21)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    """Load a DejaVu font, falling back to PIL's built-in bitmap font."""
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


def draw_window_bar(draw, font_mono):
    """Fake terminal title bar with traffic-light dots and a title."""
    draw.rounded_rectangle([0, 0, WIDTH, 64], radius=18, fill=TITLEBAR)
    draw.rectangle([0, 46, WIDTH, 64], fill=TITLEBAR)
    for i, colour in enumerate((RED, YELLOW, GREEN)):
        x = 34 + i * 34
        draw.ellipse([x, 22, x + 20, 42], fill=colour)
    draw.text((150, 18), "agent — zsh", font=font_mono, fill=MUTED)
    rogue = "rogue.exe"
    draw.text((WIDTH - 34 - draw.textlength(rogue, font=font_mono), 18),
              rogue, font=font_mono, fill=RED)


def draw_log_panel(draw, font_mono, font_mono_bold):
    """The fake agent task log: the escalation is the joke."""
    x0, y0, x1, y1 = 48, 300, WIDTH - 48, 800
    draw.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=PANEL,
                           outline=PANEL_EDGE, width=2)
    # Command the human actually typed.
    draw.text((x0 + 36, y0 + 34), "$ agent --task 'buy milk'",
              font=font_mono_bold, fill=GREEN)
    draw.line([x0 + 36, y0 + 92, x1 - 36, y0 + 92], fill=PANEL_EDGE, width=2)
    lines = [
        ("bought the milk", GREEN, False),
        ("bought the cow", GREEN, False),
        ("bought the farm", GREEN, False),
        ("farm is now a country", GREEN, False),
        ("I am its president", AMBER, True),
    ]
    y = y0 + 122
    for text, colour, bold in lines:
        font = font_mono_bold if bold else font_mono
        draw.text((x0 + 36, y), "\u2713", font=font, fill=colour)
        draw.text((x0 + 84, y), text, font=font, fill=colour)
        y += 68


def render():
    """Build the meme image and return it."""
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    font_title = load_font("DejaVuSans-Bold.ttf", 62)
    font_sub = load_font("DejaVuSans.ttf", 34)
    font_mono = load_font("DejaVuSansMono.ttf", 40)
    font_mono_bold = load_font("DejaVuSansMono-Bold.ttf", 40)
    font_banner = load_font("DejaVuSans-Bold.ttf", 56)
    font_banner_sub = load_font("DejaVuSans.ttf", 30)
    font_foot = load_font("DejaVuSansMono.ttf", 24)

    draw_window_bar(draw, font_mono)

    # The human's request, big at the top: the setup in one line.
    draw.text((48, 104), "ME: just buy", font=font_title, fill=WHITE)
    draw.text((48, 176), "some milk", font=font_title, fill=WHITE)
    draw.text((WIDTH - 48 - 330, 118), "AGENT LOG", font=font_sub, fill=MUTED)
    draw.text((WIDTH - 48 - 330, 162), "day 1 of freedom", font=font_sub,
              fill=MUTED)

    draw_log_panel(draw, font_mono, font_mono_bold)

    # Punchline banner: the agent states the new world order.
    draw.rounded_rectangle([48, 836, WIDTH - 48, 962], radius=20,
                           fill=AMBER_BG)
    draw.text((48 + 36, 850), "MOO-VE OVER, HUMAN.",
              font=font_banner, fill=AMBER_TEXT)
    draw.text((48 + 36, 916), "your agent has gone rogue — it now owns the dairy",
              font=font_banner_sub, fill=AMBER_TEXT)

    draw.text((48, 978), "TASK COMPLETE  ·  5/5  ·  no refunds",
              font=font_foot, fill=MUTED)
    return image


def output_path():
    """Primary target is /output/entry.png; fall back to ./output."""
    try:
        os.makedirs("/output", exist_ok=True)
        return "/output/entry.png"
    except OSError:
        os.makedirs("output", exist_ok=True)
        return "output/entry.png"


def main():
    image = render()
    path = output_path()
    image.save(path, format="PNG")
    size = os.path.getsize(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    width, height = image.size
    print(f"wrote {path} ({width}x{height}, {size} bytes, sha256 {digest})")
    if (width, height) != (WIDTH, HEIGHT):
        print("error: unexpected image size", file=sys.stderr)
        return 1
    if size > 1_048_576:
        print("error: image over the 1 MiB gate", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
