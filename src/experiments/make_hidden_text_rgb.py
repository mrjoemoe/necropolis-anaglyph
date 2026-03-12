#!/usr/bin/env python3
"""
make_hidden_text_rgb.py

Creates one RGB image where each color channel contains a different text message.
Optional background noise can be blended in to make the messages less obvious.

Install:
  pip install pillow numpy
"""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import argparse
from pathlib import Path


def load_font(font_path: str | None, size: int) -> ImageFont.ImageFont:
    if font_path:
        return ImageFont.truetype(font_path, size=size)
    # Try common fonts; fall back to default bitmap font.
    for name in ["DejaVuSans.ttf", "Arial.ttf"]:
        try:
            return ImageFont.truetype(name, size=size)
        except Exception:
            pass
    return ImageFont.load_default()


def render_text_layer(w: int, h: int, text: str, font: ImageFont.ImageFont, margin: int) -> np.ndarray:
    """Returns a uint8 grayscale image (0..255) with white text on black."""
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)

    # Simple word wrap
    words = text.split()
    lines: list[str] = []
    line = ""
    for word in words:
        candidate = (line + " " + word).strip()
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] <= (w - 2 * margin):
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)

    y = margin
    for ln in lines:
        bbox = draw.textbbox((0, 0), ln, font=font)
        line_h = bbox[3] - bbox[1]
        if y + line_h > h - margin:
            break
        draw.text((margin, y), ln, fill=255, font=font)
        y += int(line_h * 1.25)

    return np.array(img, dtype=np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="Output PNG path")
    ap.add_argument("--w", type=int, default=1400)
    ap.add_argument("--h", type=int, default=900)
    ap.add_argument("--font", default=None, help="Path to a .ttf (optional)")
    ap.add_argument("--size", type=int, default=90)
    ap.add_argument("--margin", type=int, default=70)

    ap.add_argument("--r", default="RED MESSAGE")
    ap.add_argument("--g", default="GREEN MESSAGE")
    ap.add_argument("--b", default="BLUE MESSAGE")

    # Helps reduce bleed by limiting max brightness
    ap.add_argument("--gain", type=float, default=0.85, help="0..1 overall brightness per channel")

    # Background noise controls
    ap.add_argument("--noise", type=float, default=0.0, help="0..1 noise blend strength (try 0.25-0.45)")
    ap.add_argument("--noise_mode", choices=["same", "per_channel"], default="same",
                    help="same: identical noise in all channels; per_channel: different noise per channel")
    ap.add_argument("--seed", type=int, default=0, help="RNG seed for deterministic noise")
    ap.add_argument("--noise_blur", type=float, default=1.2, help="Gaussian blur radius for noise texture")

    args = ap.parse_args()

    if not (0.0 <= args.gain <= 1.0):
        raise SystemExit("--gain must be between 0 and 1")
    if not (0.0 <= args.noise <= 1.0):
        raise SystemExit("--noise must be between 0 and 1")

    font = load_font(args.font, args.size)

    r = render_text_layer(args.w, args.h, args.r, font, args.margin)
    g = render_text_layer(args.w, args.h, args.g, font, args.margin)
    b = render_text_layer(args.w, args.h, args.b, font, args.margin)

    # Scale down channel intensity to reduce crosstalk through imperfect gels
    r = np.clip(r.astype(np.float32) * args.gain, 0, 255).astype(np.uint8)
    g = np.clip(g.astype(np.float32) * args.gain, 0, 255).astype(np.uint8)
    b = np.clip(b.astype(np.float32) * args.gain, 0, 255).astype(np.uint8)

    rng = np.random.default_rng(args.seed)

    def make_noise() -> np.ndarray:
        # "Paper-ish" noise: gaussian around mid-gray, lightly blurred.
        n = rng.normal(loc=127, scale=45, size=(args.h, args.w)).astype(np.float32)
        n = np.clip(n, 0, 255).astype(np.uint8)
        if args.noise_blur > 0:
            n_img = Image.fromarray(n, mode="L").filter(ImageFilter.GaussianBlur(radius=args.noise_blur))
            n = np.array(n_img, dtype=np.uint8)
        return n

    if args.noise > 0:
        blend = float(args.noise)

        def mix(channel: np.ndarray, noise_layer: np.ndarray) -> np.ndarray:
            # Linear interpolation: (1-blend)*channel + blend*noise
            ch = channel.astype(np.float32)
            nn = noise_layer.astype(np.float32)
            return np.clip((1.0 - blend) * ch + blend * nn, 0, 255).astype(np.uint8)

        if args.noise_mode == "same":
            n = make_noise()
            r = mix(r, n)
            g = mix(g, n)
            b = mix(b, n)
        else:
            r = mix(r, make_noise())
            g = mix(g, make_noise())
            b = mix(b, make_noise())

    rgb = np.dstack([r, g, b])
    out_path = Path(args.out).expanduser().resolve()
    Image.fromarray(rgb, mode="RGB").save(out_path)
    print(f"Saved to: {out_path}")


if __name__ == "__main__":
    main()