"""
Configurable anaglyph secret message generator.

Uses plain English color names in palette.yaml. Each name maps to multiple RGB codes
via color_map.yaml - when "red" is picked, one of its codes is chosen at random.

Buckets:
- text_colors: Message pixels (dark through red filter)
- background_colors: Halo around message (light through red filter)
- noise_colors: Rest of image (random mix)

Run: python3 src/configurable/anaglyph_configurable.py -c src/configurable/config.yaml
"""

import random
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

# Allow running as script: python3 anaglyph_configurable.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
from colors_to_codes import translate_palette


def load_config(config_path: str | Path) -> dict:
    """Load config and expand plain English palette to RGB codes."""
    config_path = Path(config_path)
    with open(config_path) as f:
        cfg = yaml.safe_load(f) or {}

    # Resolve paths relative to config
    config_dir = config_path.parent
    palette_file = cfg.get("palette_file", "palette.yaml")
    palette_path = config_dir / palette_file

    if palette_path.exists():
        buckets = translate_palette(palette_path, config_dir / "color_map.yaml")
        cfg["text_colors"] = buckets["text_colors"]
        cfg["background_colors"] = buckets["background_colors"]
        cfg["noise_colors"] = buckets["noise_colors"]

    return cfg


def _load_font(font_size: int, font_path: str | None = None) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load font, preferring font_path or gothic/blackletter style."""
    paths_to_try = []
    if font_path and Path(font_path).is_file():
        paths_to_try.append(font_path)
    paths_to_try.extend([
        "/System/Library/Fonts/Supplemental/Luminari.ttf",
        "/System/Library/Fonts/Supplemental/Trattatello.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "Arial.ttf",
    ])
    for path in paths_to_try:
        try:
            return ImageFont.truetype(path, font_size)
        except (OSError, TypeError):
            continue
    return ImageFont.load_default()


def build_message_blocks(
    message: str,
    grid_cols: int,
    grid_rows: int,
    padding: int,
    text_offset_x: int = 0,
    text_offset_y: int = 0,
    line_spacing: int = 0,
    pixel: int = 5,
    width: int = 400,
    height: int = 400,
    font_size: int | None = None,
    font_path: str | None = None,
) -> set[tuple[int, int]]:
    """Build set of (col, row) block coordinates that form the message."""
    # Render at full resolution so long text fits, then map to blocks
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if font_size is None:
        font_size = max(8, min(36, width // 25))
    font = _load_font(font_size, font_path)
    padding_px = padding * pixel
    x_pos = max(0, padding_px + text_offset_x)
    y_pos = max(0, padding_px + text_offset_y)
    lines = message.upper().split("\n")
    if line_spacing and len(lines) > 1:
        # Draw each line with extra spacing between
        bbox = draw.textbbox((0, 0), "Ay", font=font)
        line_height = bbox[3] - bbox[1]
        for line in lines:
            draw.text((x_pos, y_pos), line, fill=(255, 255, 255, 255), font=font)
            y_pos += line_height + line_spacing
    else:
        draw.text((x_pos, y_pos), message.upper(), fill=(255, 255, 255, 255), font=font)
    data = list(img.getdata())
    blocks = set()
    for i, (_, _, _, a) in enumerate(data):
        if a > 0:
            px, py = i % width, i // width
            col, row = px // pixel, py // pixel
            if 0 <= col < grid_cols and 0 <= row < grid_rows:
                blocks.add((col, row))
    return blocks


def generate(
    config_path: str | Path,
    message: str | None = None,
    pixel: int | None = None,
    padding: int | None = None,
    halo_radius: int | None = None,
    width: int | None = None,
    height: int | None = None,
    output_path: str | Path | None = None,
    seed: int | None = None,
) -> Path:
    """Generate anaglyph image from config."""
    cfg = load_config(config_path)

    raw_message = message or cfg.get("message", "HELLO")
    message = "\n".join(raw_message) if isinstance(raw_message, list) else str(raw_message)
    pixel = pixel if pixel is not None else cfg.get("pixel", 5)
    padding = padding if padding is not None else cfg.get("padding", 14)
    text_offset_x = cfg.get("text_offset_x", 0)  # pixels: negative = left, positive = right
    text_offset_y = cfg.get("text_offset_y", 0)  # pixels: negative = up, positive = down
    line_spacing = cfg.get("line_spacing", 0)  # extra pixels between lines
    font_size = cfg.get("font_size")
    font_path = cfg.get("font_path")
    if font_path and not Path(font_path).is_absolute():
        font_path = str(Path(config_path).parent / font_path)
    halo_radius = halo_radius if halo_radius is not None else cfg.get("halo_radius", 3)
    width = width if width is not None else cfg.get("width", 400)
    height = height if height is not None else cfg.get("height", width)
    output_path = output_path or cfg.get("output", "out/anaglyph_configurable_output.png")

    text_colors = cfg.get("text_colors", [])
    background_colors = cfg.get("background_colors", [])
    noise_colors = cfg.get("noise_colors", [])

    if not text_colors:
        raise ValueError("config must define text_colors (edit palette.yaml)")
    if not background_colors:
        raise ValueError("config must define background_colors (edit palette.yaml)")
    if not noise_colors:
        raise ValueError("config must define noise_colors (edit palette.yaml)")

    # Mute colors for print: blend toward gray so they look more similar without filter
    mute_colors = max(0, min(1, cfg.get("mute_colors", 0)))
    if mute_colors > 0:
        mid = 128
        text_colors = [
            tuple(int(c * (1 - mute_colors) + mid * mute_colors) for c in rgb)
            for rgb in text_colors
        ]
        background_colors = [
            tuple(int(c * (1 - mute_colors) + mid * mute_colors) for c in rgb)
            for rgb in background_colors
        ]
        noise_colors = [
            tuple(int(c * (1 - mute_colors) + mid * mute_colors) for c in rgb)
            for rgb in noise_colors
        ]

    if seed is not None:
        random.seed(seed)

    grid_cols = width // pixel
    grid_rows = height // pixel

    message_blocks = build_message_blocks(
        message, grid_cols, grid_rows, padding,
        text_offset_x=text_offset_x, text_offset_y=text_offset_y,
        line_spacing=line_spacing, pixel=pixel,
        width=width, height=height,
        font_size=font_size, font_path=font_path,
    )

    halo_blocks: set[tuple[int, int]] = set()
    for mc, mr in message_blocks:
        for dc in range(-halo_radius, halo_radius + 1):
            for dr in range(-halo_radius, halo_radius + 1):
                if dc == 0 and dr == 0:
                    continue
                nc, nr = mc + dc, mr + dr
                if 0 <= nc < grid_cols and 0 <= nr < grid_rows and (nc, nr) not in message_blocks:
                    halo_blocks.add((nc, nr))

    img = Image.new("RGB", (width, height), (0, 0, 0))
    pixels = img.load()

    for row in range(grid_rows):
        for col in range(grid_cols):
            if (col, row) in message_blocks:
                color = random.choice(text_colors)
            elif (col, row) in halo_blocks:
                color = random.choice(background_colors)
            else:
                color = random.choice(noise_colors)

            for dy in range(pixel):
                for dx in range(pixel):
                    px = col * pixel + dx
                    py = row * pixel + dy
                    if px < width and py < height:
                        pixels[px, py] = color

    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return out_path


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate anaglyph image with plain English color palette"
    )
    parser.add_argument(
        "-c",
        "--config",
        default=None,
        help="Config YAML path (default: same dir as script)",
    )
    parser.add_argument("message", nargs="?", default=None, help="Override message")
    parser.add_argument("-o", "--output", default=None, help="Output path")
    parser.add_argument("-p", "--pixel", type=int, default=None, help="Block size")
    parser.add_argument("-w", "--width", type=int, default=None, help="Image size")
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    args = parser.parse_args()

    config_path = args.config or Path(__file__).parent / "config.yaml"
    path = generate(
        config_path=config_path,
        message=args.message,
        pixel=args.pixel,
        width=args.width,
        output_path=args.output,
        seed=args.seed,
    )
    print(f"Generated: {path.resolve()}")


if __name__ == "__main__":
    main()
