"""
Faithful Python port of secret_anaglyph_message.js
Per author transcript (secret_anaglyph_message.md):
- Message: only DARK colors behind the filter
- Area around message: only LIGHT colors behind the filter - so message stands out
- Rest of background: colors from BOTH groups randomly - rainbow that hides the message

Filter color wheel (HSB hue 0-255):
- RED filter: Light=red, Dark=cyan.
- BLUE filter: Dark=red/pink/purple. Light=cyan/blue/white. Greens/yellows end up same (neutral).
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def hsb_to_rgb(h: float, s: float, b: float) -> tuple[int, int, int]:
    """Convert HSB (0-255 each) to RGB (0-255 each)."""
    import colorsys
    h_norm = (h / 255) % 1.0
    s_norm = s / 255
    v_norm = b / 255
    r, g, b_val = colorsys.hsv_to_rgb(h_norm, s_norm, v_norm)
    return int(r * 255), int(g * 255), int(b_val * 255)


def build_message_blocks(
    message: str,
    pixel: int,
    padding: int,
    grid_cols: int,
    grid_rows: int,
) -> set[tuple[int, int]]:
    """Build set of (col, row) block coordinates that form the message.
    Uses PIL to render text, then maps pixels to blocks."""
    # Render text at high res (1:1 with blocks for simplicity)
    block_w, block_h = grid_cols, grid_rows
    img = Image.new("RGBA", (block_w, block_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font_size = max(6, min(14, block_w // 8))
    try:
        font = ImageFont.truetype("Arial.ttf", font_size)
    except OSError:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except OSError:
            font = ImageFont.load_default()
    draw.text((padding, padding), message.upper(), fill=(255, 255, 255, 255), font=font)
    data = list(img.getdata())
    blocks = set()
    for i, (_, _, _, a) in enumerate(data):
        if a > 0:
            col, row = i % block_w, i // block_w
            blocks.add((col, row))
    return blocks


def generate(
    message: str = "HELLO",
    pixel: int = 5,
    padding: int = 14,
    difficulty: int = 0,
    width: int = 400,
    filter_color: str = "red",
    seed: int | None = None,
    output_path: str | Path = "anaglyph_simple_output.png",
) -> Path:
    """
    Generate image with hidden message.
    filter_color: "red" or "blue" - which filter reveals the message.
    difficulty: 0=easy, 4=balanced, 10=difficult, 20=impossible, 50=random
    """
    if seed is not None:
        random.seed(seed)

    filter_color = filter_color.lower()
    if filter_color not in ("red", "blue"):
        raise ValueError("filter_color must be 'red' or 'blue'")

    # Match JS: square canvas, grid in block units
    height = width
    grid_cols = width // pixel
    grid_rows = height // pixel

    message_blocks = build_message_blocks(message, pixel, padding, grid_cols, grid_rows)

    # Area around message (halo): 1-2 block border of yellow/light green
    halo_radius = 3
    halo_blocks: set[tuple[int, int]] = set()
    for mc, mr in message_blocks:
        for dc in range(-halo_radius, halo_radius + 1):
            for dr in range(-halo_radius, halo_radius + 1):
                if dc == 0 and dr == 0:
                    continue
                nc, nr = mc + dc, mr + dr
                if 0 <= nc < grid_cols and 0 <= nr < grid_rows and (nc, nr) not in message_blocks:
                    halo_blocks.add((nc, nr))

    # Color families per filter (HSB hue 0-255):
    # RED filter: passes R. Light=red (low sat), Dark=cyan (full sat).
    # BLUE filter: passes B. Light=blue/cyan (low sat), Dark=yellow/orange (full sat).
    if filter_color == "red":
        def select_light() -> tuple[float, float]:
            odstin = random.random() * 255
            while 55 < odstin < 200:
                odstin = random.random() * 255
            satur = random.random() * 8
            if satur > 1:
                satur = 255
            return odstin, satur

        def select_dark() -> tuple[float, float]:
            odstin = random.random() * 255
            while odstin < 75 or odstin > 190:
                odstin = random.random() * 255
            return odstin, 255.0

        def select_rainbow() -> tuple[float, float]:
            odstin = random.uniform(0, 255)
            satur = random.uniform(150, 255)
            return odstin, satur
    else:
        # Blue filter: Background=green/yellow (light, neutral). Message=cyan/blue/white (light) with red (dark) sparingly peppered in.
        def select_halo_yellow_green() -> tuple[float, float]:
            odstin = random.uniform(50, 95)
            satur = random.uniform(200, 255)
            return odstin, satur

        def select_message_cyan() -> tuple[float, float]:
            odstin = random.uniform(128, 150)
            satur = random.uniform(180, 255)
            return odstin, satur

        def select_message_light_blue() -> tuple[float, float]:
            odstin = random.uniform(150, 170)
            satur = random.uniform(180, 255)
            return odstin, satur

        def select_message_light() -> tuple[float, float]:
            if random.random() < 0.5:
                return select_message_cyan()
            return select_message_light_blue()

        def select_message_red_pepper() -> tuple[float, float]:
            if random.random() < 0.5:
                odstin = random.uniform(0, 30)
            else:
                odstin = random.uniform(200, 255)
            return odstin, 255.0

        def select_rainbow() -> tuple[float, float]:
            odstin = random.uniform(0, 255)
            satur = random.uniform(150, 255)
            return odstin, satur

    def is_message(col: int, row: int) -> bool:
        return (col, row) in message_blocks

    def is_halo(col: int, row: int) -> bool:
        return (col, row) in halo_blocks

    img = Image.new("RGB", (width, height), (0, 0, 0))
    pixels = img.load()

    for row in range(grid_rows):
        for col in range(grid_cols):
            pom = random.random() * 100

            if is_message(col, row):
                if filter_color == "blue":
                    if random.random() < 0.08:
                        odstin, satur = select_message_red_pepper()
                    else:
                        odstin, satur = select_message_light()
                else:
                    if pom > difficulty:
                        odstin, satur = select_dark()
                    else:
                        odstin, satur = select_light()
            elif is_halo(col, row):
                if filter_color == "blue":
                    odstin, satur = select_halo_yellow_green()
                else:
                    odstin, satur = select_light()
            else:
                odstin, satur = select_rainbow()

            r, g, b = hsb_to_rgb(odstin, satur, 255)

            for dy in range(pixel):
                for dx in range(pixel):
                    px = col * pixel + dx
                    py = row * pixel + dy
                    if px < width and py < height:
                        pixels[px, py] = (r, g, b)

    out_path = Path(output_path)
    img.save(out_path)
    return out_path


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Generate anaglyph image with hidden message (red or blue filter)")
    parser.add_argument("message", nargs="?", default="HELLO", help="Message to hide")
    parser.add_argument("-o", "--output", default="out/anaglyph_simple_output.png", help="Output path")
    parser.add_argument("-f", "--filter", choices=["red", "blue"], default="red", help="Filter that reveals message")
    parser.add_argument("-p", "--pixel", type=int, default=5, help="Block size (default 5)")
    parser.add_argument("-d", "--difficulty", type=int, default=0, help="0=easy, 4=balanced, 10=hard")
    parser.add_argument("-w", "--width", type=int, default=400, help="Image size (square)")
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    args = parser.parse_args()
    path = generate(
        message=args.message,
        pixel=args.pixel,
        difficulty=args.difficulty,
        width=args.width,
        filter_color=args.filter,
        seed=args.seed,
        output_path=args.output,
    )
    print(f"Generated: {path.resolve()}")


if __name__ == "__main__":
    main()
