import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


def get_random_int_inclusive(min_val: int, max_val: int) -> int:
    return random.randint(min_val, max_val)


def _render_text_mask(w: int, h: int, font, text: str, scale: int = 1, align_top: bool = True) -> set[int]:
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


def _add_noise(val: int, amount: int = 10) -> int:
    """Add random noise to a channel value, clamped to 0-255."""
    return max(0, min(255, val + get_random_int_inclusive(-amount, amount)))


def _load_font(font_size: int, font_path: str | None = None) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load font, preferring gothic/blackletter style for occult aesthetic."""
    gothic_paths = [
        "/System/Library/Fonts/Supplemental/Luminari.ttf",  # medieval Uncial, full Latin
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


def _apply_filters(img: Image.Image, blur: float = 0, gamma: float = 1, contrast: float = 1, saturation: float = 1) -> Image.Image:
    """Apply optional post-processing filters. 0 or 1 = no change."""
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=min(blur, 10)))
    if gamma != 1:
        img = ImageEnhance.Brightness(img).enhance(gamma)
    if contrast != 1:
        img = ImageEnhance.Contrast(img).enhance(contrast)
    if saturation != 1:
        img = ImageEnhance.Color(img).enhance(saturation)
    return img


def generate_one(
    channel: str,
    text: str,
    width: int = 400,
    height: int = 100,
    radius: int = 1,
    scale: int = 3,
    visibility: float = 0.5,
    font_size: int | None = None,
    font_path: str | None = None,
    noise: float = 1,
    blur: float = 0,
    gamma: float = 1,
    contrast: float = 1,
    saturation: float = 1,
    seed: int | None = None,
    output_path: str | Path = "codepen_output.png",
) -> Path | None:
    """
    Generate one image for a single filter channel (red, blue, or yellow).
    Returns output path, or None if text is empty (no image written).
    """
    if not (text or "").strip():
        return None
    if seed is not None:
        random.seed(seed)
    text = text or ""  # preserve leading and trailing spaces for rendering
    w, h = width * scale, height * scale
    size = font_size if font_size is not None else 48 * scale
    font = _load_font(size, font_path)
    mask = _render_text_mask(w, h, font, text, scale, align_top=True)
    n = lambda amt: max(0, int(amt * noise))  # noise multiplier; 0 = off
    # Red channel uses codepen-red-filter style visibility range
    red_min = int(180 * visibility)
    red_max = int(60 + 195 * visibility)
    lo, span = 25, min(120, int(visibility * 95))
    boost_lo, boost_hi = lo, lo + span

    out_img = Image.new("RGB", (w, h), (0, 0, 0))
    draw = ImageDraw.Draw(out_img)

    for i in range(w * h):
        px, py = i % w, i // w
        x = px * radius * 2 + radius
        y_pos = py * radius * 2 + radius
        left = x - 1 + radius
        top = y_pos - 1 + radius
        right = left + radius + 1
        bottom = top + radius + 1

        in_text = i in mask
        # Channel-specific backgrounds so each image can obscure its message without the filter
        if channel == "red":
            # Match codepen-red-filter.py: background = blue/green/yellow (R=0 or 255); text = same hues + red tint
            hue = random.choice(["blue", "green", "yellow"])
            if in_text:
                red_tint = get_random_int_inclusive(red_min, red_max)
                if hue == "blue":
                    R, G, B = red_tint, get_random_int_inclusive(80, 255), 255
                elif hue == "green":
                    R, G, B = red_tint, 255, get_random_int_inclusive(80, 255)
                else:
                    R, G, B = red_tint, 255, get_random_int_inclusive(80, 255)
            else:
                if hue == "blue":
                    R, G, B = 0, get_random_int_inclusive(50, 255), 255
                elif hue == "green":
                    R, G, B = 0, 255, get_random_int_inclusive(50, 255)
                else:
                    R, G, B = 255, 255, get_random_int_inclusive(50, 255)
            R, G, B = _add_noise(R, n(8)), _add_noise(G, n(8)), _add_noise(B, n(8))
        elif channel == "green":
            # Magenta base with G variation; requires GREEN filter (passes G). Standard RGB.
            hue = random.choice(["blue", "green", "yellow"])
            red_tint = get_random_int_inclusive(80, 200)
            red_shift = 70
            if hue == "blue":
                base_R, base_B = 0, 255
            elif hue == "green":
                base_R, base_B = 0, get_random_int_inclusive(50, 255)
            else:
                base_R, base_B = 255, get_random_int_inclusive(50, 255)
            base_noise = 6 if scale <= 2 else 10 if scale <= 3 else 14
            if scale <= 2:
                g_lo_bg, g_hi_bg = 65, 85
                g_lo_txt, g_hi_txt = 90, 95 + int(visibility * 22)
            else:
                g_lo_bg, g_hi_bg = 72, 98
                g_lo_txt, g_hi_txt = 78, 95 + int(visibility * 22)
            R = _add_noise(min(255, base_R + red_tint + red_shift), n(base_noise))
            B = _add_noise(base_B, n(max(4, base_noise - 2)))
            if in_text:
                G = _add_noise(get_random_int_inclusive(g_lo_txt, min(255, g_hi_txt)), n(base_noise))
            else:
                G = _add_noise(get_random_int_inclusive(g_lo_bg, g_hi_bg), n(base_noise))
        elif channel == "blue":
            # Yellow/red base with B variation; requires BLUE filter (passes B). Standard RGB.
            base_R = get_random_int_inclusive(180, 255)
            base_G = get_random_int_inclusive(150, 255)
            b_lo_bg, b_hi_bg = 0, 90
            b_lo_txt, b_hi_txt = 60 + int(visibility * 30), 130 + int(visibility * 50)
            R = _add_noise(base_R, n(8))
            G = _add_noise(base_G, n(8))
            if in_text:
                B = _add_noise(get_random_int_inclusive(b_lo_txt, min(255, b_hi_txt)), n(10))
            else:
                B = _add_noise(get_random_int_inclusive(b_lo_bg, b_hi_bg), n(10))

        if channel == "red":
            pass
        elif channel == "green":
            pass
        elif channel == "blue":
            pass

        draw.rectangle([left, top, right, bottom], fill=(R, G, B))

    out_img = out_img.resize((width, height), Image.LANCZOS)
    out_img = _apply_filters(out_img, blur=blur, gamma=gamma, contrast=contrast, saturation=saturation)
    out_path = Path(output_path)
    out_img.save(out_path)
    return out_path


def generate(
    channel_configs: dict[str, dict],
    output_path: str | Path = "codepen_output.png",
) -> list[Path]:
    """
    Generate images from per-channel config. Skips a channel if its message is empty.
    Channels: red (red filter), green (green filter), blue (blue filter). Standard RGB.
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
            radius=int(cfg.get("radius", 1)),
            scale=int(cfg.get("scale", 3)),
            visibility=float(cfg.get("visibility", 0.5)),
            font_size=int(cfg["font_size"]) if "font_size" in cfg else None,
            font_path=cfg.get("font_path") or None,
            noise=float(cfg.get("noise", 1)),
            blur=float(cfg.get("blur", 0)),
            gamma=float(cfg.get("gamma", 1)),
            contrast=float(cfg.get("contrast", 1)),
            saturation=float(cfg.get("saturation", 1)),
            seed=int(cfg["seed"]) if "seed" in cfg else None,
            output_path=f"{base}_{channel_name}.png",
        )
        if p:
            out_paths.append(p)
    if not out_paths:
        # Fallback: generate HELLO for red with defaults
        p = generate_one("red", "HELLO", output_path=f"{base}_red.png")
        if p:
            out_paths.append(p)
    return out_paths


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(
        description="Generate image with messages visible through red/green/blue filters (config via YAML)",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=str,
        default="codepen_config.yaml",
        help="Path to YAML config (default: codepen_config.yaml in same dir)",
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
        print("PyYAML required for config. Install with: pip install pyyaml", file=sys.stderr)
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
    output_base = args.output or cfg.get("output", "out/codepen_output")
    if output_base.lower().endswith(".png"):
        output_base = output_base[:-4]

    paths = generate(channel_configs=channel_configs, output_path=output_base)
    for p in paths:
        print(f"Generated: {p.resolve()}")


if __name__ == "__main__":
    main()

