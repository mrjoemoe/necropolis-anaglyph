"""
Anaglyph hidden messages using a rainbow/complementary-color approach.

Learnings from secret_anaglyph_message.js:
- Use COMPLEMENTARY color pairs for maximum filter contrast (red vs cyan, etc.)
- Fill the image with a "rainbow" of varied pixels within each color family
- Message pixels use one hue family; background uses the opposite
- Red filter passes R → message=high R, background=low R (cyan family)
- Green filter passes G → message=high G, background=low G (magenta family)
- Blue filter passes B → message=high B, background=low B (yellow family)

Usage: python anaglyph_rainbow.py -c codepen_config.yaml
"""

import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def get_random_int_inclusive(min_val: int, max_val: int) -> int:
    return random.randint(min_val, max_val)


def _render_text_mask(
    w: int, h: int, font, text: str, scale: int = 1, align_top: bool = True
) -> set[int]:
    """Render text into a temp image; return set of pixel indices where alpha > 0."""
    if not text.strip():
        return set()
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    bbox = draw.textbbox((0, 0), text.upper(), font=font)
    top_padding = 16 * scale
    y = -bbox[1] + top_padding if align_top else (h - (bbox[3] - bbox[1])) // 2 - bbox[1] - 32 * scale
    draw.text((0, y), text.upper(), fill=(255, 255, 255, 255), font=font)
    data = list(img.getdata())
    return {i for i, (_, _, _, a) in enumerate(data) if a > 0}


def _load_font(font_size: int, font_path: str | None = None) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load font, preferring gothic/blackletter style."""
    gothic_paths = [
        "/System/Library/Fonts/Supplemental/Luminari.ttf",
        "/System/Library/Fonts/Supplemental/NotoSansGothic-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Apple Chancery.ttf",
        "/System/Library/Fonts/Supplemental/Trattatello.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansGothic-Regular.ttf",
    ]
    for path in ([font_path] if font_path else []) + gothic_paths:
        if path and Path(path).is_file():
            try:
                return ImageFont.truetype(path, font_size)
            except OSError:
                continue
    for name in ["Tahoma.ttf", "Arial.ttf", "DejaVuSans.ttf"]:
        try:
            return ImageFont.truetype(name, font_size)
        except OSError:
            continue
    return ImageFont.load_default()


def _add_noise(val: int, amount: int = 10) -> int:
    return max(0, min(255, val + get_random_int_inclusive(-amount, amount)))


# --- Complementary color generators (rainbow variation within each family) ---
# Each returns (R, G, B). Channel of interest is maximized for message, minimized for background.


def _pick_red_family_message(visibility: float, noise: int) -> tuple[int, int, int]:
    """High R (red filter passes). Rainbow: red, orange, magenta. 12% overlap zone for stealth."""
    if random.random() < 0.12:
        R = get_random_int_inclusive(110, 160)
    else:
        r_min = int(160 * visibility + 90 * (1 - visibility))
        R = get_random_int_inclusive(r_min, 255)
    choice = random.choice(["red", "orange", "magenta"])
    if choice == "red":
        G = get_random_int_inclusive(0, 80)
        B = get_random_int_inclusive(0, 80)
    elif choice == "orange":
        G = get_random_int_inclusive(100, 200)
        B = get_random_int_inclusive(0, 100)
    else:  # magenta
        G = get_random_int_inclusive(0, 100)
        B = get_random_int_inclusive(100, 220)
    return (_add_noise(R, noise), _add_noise(G, noise), _add_noise(B, noise))


def _pick_red_family_background(noise: int) -> tuple[int, int, int]:
    """Low R (cyan family). Rainbow: cyan, blue, green. Overlap zone 70-110 for stealth."""
    if random.random() < 0.15:
        R = get_random_int_inclusive(70, 110)
    else:
        R = get_random_int_inclusive(0, 70)
    choice = random.choice(["cyan", "blue", "green"])
    if choice == "cyan":
        G = get_random_int_inclusive(180, 255)
        B = get_random_int_inclusive(180, 255)
    elif choice == "blue":
        G = get_random_int_inclusive(50, 180)
        B = get_random_int_inclusive(180, 255)
    else:  # green
        G = get_random_int_inclusive(180, 255)
        B = get_random_int_inclusive(50, 180)
    return (_add_noise(R, noise), _add_noise(G, noise), _add_noise(B, noise))


def _pick_green_family_message(visibility: float, noise: int) -> tuple[int, int, int]:
    """High G (green filter passes). Rainbow: green, cyan, yellow-green. 12% overlap for stealth."""
    if random.random() < 0.12:
        G = get_random_int_inclusive(110, 160)
    else:
        g_min = int(160 * visibility + 90 * (1 - visibility))
        G = get_random_int_inclusive(g_min, 255)
    choice = random.choice(["green", "cyan", "yellow_green"])
    if choice == "green":
        R = get_random_int_inclusive(0, 80)
        B = get_random_int_inclusive(0, 80)
    elif choice == "cyan":
        R = get_random_int_inclusive(0, 100)
        B = get_random_int_inclusive(100, 220)
    else:  # yellow-green
        R = get_random_int_inclusive(100, 220)
        B = get_random_int_inclusive(0, 100)
    return (_add_noise(R, noise), _add_noise(G, noise), _add_noise(B, noise))


def _pick_green_family_background(noise: int) -> tuple[int, int, int]:
    """Low G (magenta family). Rainbow: magenta, red, blue. Overlap zone for stealth."""
    if random.random() < 0.15:
        G = get_random_int_inclusive(70, 110)
    else:
        G = get_random_int_inclusive(0, 70)
    choice = random.choice(["magenta", "red", "blue"])
    if choice == "magenta":
        R = get_random_int_inclusive(180, 255)
        B = get_random_int_inclusive(180, 255)
    elif choice == "red":
        R = get_random_int_inclusive(180, 255)
        B = get_random_int_inclusive(50, 180)
    else:  # blue
        R = get_random_int_inclusive(50, 180)
        B = get_random_int_inclusive(180, 255)
    return (_add_noise(R, noise), _add_noise(G, noise), _add_noise(B, noise))


def _pick_blue_family_message(visibility: float, noise: int) -> tuple[int, int, int]:
    """High B (blue filter passes). Rainbow: blue, cyan, purple. 12% overlap for stealth."""
    if random.random() < 0.12:
        B = get_random_int_inclusive(110, 160)
    else:
        b_min = int(160 * visibility + 90 * (1 - visibility))
        B = get_random_int_inclusive(b_min, 255)
    choice = random.choice(["blue", "cyan", "purple"])
    if choice == "blue":
        R = get_random_int_inclusive(0, 80)
        G = get_random_int_inclusive(0, 80)
    elif choice == "cyan":
        R = get_random_int_inclusive(0, 100)
        G = get_random_int_inclusive(100, 220)
    else:  # purple
        R = get_random_int_inclusive(100, 220)
        G = get_random_int_inclusive(0, 100)
    return (_add_noise(R, noise), _add_noise(G, noise), _add_noise(B, noise))


def _pick_blue_family_background(noise: int) -> tuple[int, int, int]:
    """Low B (yellow family). Rainbow: yellow, orange, red. Overlap zone for stealth."""
    if random.random() < 0.15:
        B = get_random_int_inclusive(70, 110)
    else:
        B = get_random_int_inclusive(0, 70)
    choice = random.choice(["yellow", "orange", "red"])
    if choice == "yellow":
        R = get_random_int_inclusive(180, 255)
        G = get_random_int_inclusive(180, 255)
    elif choice == "orange":
        R = get_random_int_inclusive(180, 255)
        G = get_random_int_inclusive(100, 200)
    else:  # red
        R = get_random_int_inclusive(180, 255)
        G = get_random_int_inclusive(50, 180)
    return (_add_noise(R, noise), _add_noise(G, noise), _add_noise(B, noise))


def generate_one(
    channel: str,
    text: str,
    width: int = 400,
    height: int = 100,
    pixel_size: int = 5,
    scale: int = 3,
    visibility: float = 0.5,
    difficulty: int = 4,
    mix_ratio: float = 0.62,
    font_size: int | None = None,
    font_path: str | None = None,
    noise: int = 8,
    seed: int | None = None,
    output_path: str | Path = "anaglyph_rainbow_output.png",
) -> Path | None:
    """
    Generate one image for a single filter channel using complementary colors.
    difficulty: 0=easy, 4=balanced, 10=difficult, 20=hard, 50=random (like JS)
    mix_ratio: 0.5-0.7. Fraction of "correct" color per region. Lower = more stealth
    (both regions get both colors; filter reveals the dominant one).
    """
    if not (text or "").strip():
        return None
    if seed is not None:
        random.seed(seed)

    text = text or ""
    w, h = width * scale, height * scale
    size = font_size if font_size is not None else 48 * scale
    font = _load_font(size, font_path)
    mask = _render_text_mask(w, h, font, text, scale, align_top=True)

    n = max(0, noise)
    # Build pixel buffer: each pixel randomly picks message or background color
    # based on mix_ratio. Both regions get BOTH colors, so no visible boundary.
    pixels = bytearray(w * h * 3)

    for py in range(h):
        for px in range(w):
            idx = py * w + px
            in_text = idx in mask
            # Message region: mix_ratio chance of message color
            # Background: (1-mix_ratio) chance of message color
            # Add per-pixel variance to blur boundary (stealth)
            m = mix_ratio + random.uniform(-0.06, 0.06)
            m = max(0.48, min(0.72, m))
            use_message_color = random.random() < (m if in_text else (1 - m))

            if channel == "red":
                if use_message_color:
                    R, G, B = _pick_red_family_message(visibility, n)
                else:
                    R, G, B = _pick_red_family_background(n)
            elif channel == "green":
                if use_message_color:
                    R, G, B = _pick_green_family_message(visibility, n)
                else:
                    R, G, B = _pick_green_family_background(n)
            elif channel == "blue":
                if use_message_color:
                    R, G, B = _pick_blue_family_message(visibility, n)
                else:
                    R, G, B = _pick_blue_family_background(n)
            else:
                raise ValueError(f"Unknown channel: {channel}")

            off = idx * 3
            pixels[off] = R
            pixels[off + 1] = G
            pixels[off + 2] = B

    out_img = Image.frombytes("RGB", (w, h), bytes(pixels))
    out_img = out_img.resize((width, height), Image.LANCZOS)
    out_path = Path(output_path)
    out_img.save(out_path)
    return out_path


def generate(
    channel_configs: dict[str, dict],
    output_path: str | Path = "anaglyph_rainbow_output.png",
) -> list[Path]:
    """
    Generate images from per-channel config. Skips a channel if its message is empty.
    Channels: red, green, blue (standard RGB filters).
    """
    base = str(output_path)
    if base.lower().endswith(".png"):
        base = base[:-4]
    out_paths: list[Path] = []
    for channel_name, cfg in channel_configs.items():
        raw = cfg.get("message")
        if isinstance(raw, list):
            msg = "\n".join(str(line) for line in raw)
        else:
            msg = raw or ""
        if not msg.strip():
            continue
        p = generate_one(
            channel_name,
            msg,
            width=int(cfg.get("width", 400)),
            height=int(cfg.get("height", 100)),
            pixel_size=int(cfg.get("pixel_size", 5)),
            scale=int(cfg.get("scale", 3)),
            visibility=float(cfg.get("visibility", 0.5)),
            difficulty=int(cfg.get("difficulty", 4)),
            mix_ratio=float(cfg.get("mix_ratio", 0.55)),
            font_size=int(cfg["font_size"]) if "font_size" in cfg else None,
            font_path=cfg.get("font_path") or None,
            noise=int(cfg.get("noise", 8)),
            seed=int(cfg["seed"]) if "seed" in cfg else None,
            output_path=f"{base}_{channel_name}.png",
        )
        if p:
            out_paths.append(p)
    if not out_paths:
        p = generate_one("red", "HELLO", output_path=f"{base}_red.png")
        if p:
            out_paths.append(p)
    return out_paths


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate rainbow anaglyph images with messages visible through RGB filters (config via YAML)",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=str,
        default="anaglyph_rainbow_config.yaml",
        help="Path to YAML config (default: anaglyph_rainbow_config.yaml)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Override output file path from config",
    )
    args = parser.parse_args()

    try:
        import yaml
    except ImportError:
        print("PyYAML required. Install with: pip install pyyaml", file=sys.stderr)
        sys.exit(1)

    config_path = Path(args.config)
    if not config_path.is_file():
        config_path = Path(__file__).parent / args.config
    if not config_path.is_file():
        print(f"Config not found: {config_path}", file=sys.stderr)
        sys.exit(1)

    with open(config_path) as f:
        cfg = yaml.safe_load(f) or {}

    channel_configs = cfg.get("channels") or {}
    output_base = args.output or cfg.get("output", "out/anaglyph_rainbow_output")
    if output_base.lower().endswith(".png"):
        output_base = output_base[:-4]

    paths = generate(channel_configs=channel_configs, output_path=output_base)
    for p in paths:
        print(f"Generated: {p.resolve()}")


if __name__ == "__main__":
    main()
