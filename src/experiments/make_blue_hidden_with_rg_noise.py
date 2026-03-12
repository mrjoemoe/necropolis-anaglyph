#!/usr/bin/env python3
"""
make_blue_hidden_with_rg_noise_photo.py

Hide a photo so it reveals with a BLUE filter.
- Flood R/G with strong noise
- Blue channel holds the hidden image signal (as a modulation), plus blue camouflage noise
- Optional: use edges instead of full brightness for less detectability

Install:
  pip install pillow numpy
"""

from __future__ import annotations
from PIL import Image, ImageFilter
import numpy as np
import argparse
from pathlib import Path

# Rec.709 luma weights (approx)
W_R, W_G, W_B = 0.2126, 0.7152, 0.0722


def make_textured_noise(rng: np.random.Generator, h: int, w: int, blur: float, contrast: float) -> np.ndarray:
    n = rng.normal(loc=127, scale=55, size=(h, w)).astype(np.float32)
    n = np.clip(n, 0, 255).astype(np.uint8)
    if blur > 0:
        n_img = Image.fromarray(n, mode="L").filter(ImageFilter.GaussianBlur(radius=blur))
        n = np.array(n_img, dtype=np.uint8)
    nf = n.astype(np.float32)
    nf = (nf - 127.0) * contrast + 127.0
    return np.clip(nf, 0, 255).astype(np.float32)


def load_hidden_signal(path: str, w: int, h: int, mode: str, edge_blur: float) -> np.ndarray:
    """
    Returns a float signal in 0..1.
    mode="brightness": use grayscale brightness directly (silhouette/full-photo reveal)
    mode="edges": use high-pass edges (usually less detectable)
    """
    img = Image.open(path).convert("L").resize((w, h), Image.LANCZOS)
    arr = np.array(img, dtype=np.float32) / 255.0

    if mode == "brightness":
        sig = arr
    else:
        # high-pass / edge-ish signal
        blur = Image.fromarray((arr * 255).astype(np.uint8), "L").filter(
            ImageFilter.GaussianBlur(radius=edge_blur)
        )
        blur_arr = np.array(blur, dtype=np.float32) / 255.0
        hp = arr - blur_arr  # -1..1-ish
        # normalize to 0..1
        m = np.max(np.abs(hp)) + 1e-6
        sig = (hp / m) * 0.5 + 0.5

    # Optional: boost contrast a bit (makes reveal stronger)
    sig = np.clip((sig - 0.5) * 1.3 + 0.5, 0.0, 1.0)
    return sig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--hidden", required=True, help="Path to image to hide")
    ap.add_argument("--w", type=int, default=1400)
    ap.add_argument("--h", type=int, default=900)
    ap.add_argument("--seed", type=int, default=1)

    # RG noise settings
    ap.add_argument("--rg_strength", type=float, default=0.99, help="0..1 how strong RG noise is")
    ap.add_argument("--rg_blur", type=float, default=1.6)
    ap.add_argument("--rg_contrast", type=float, default=2.3)

    # Blue channel base & camouflage
    ap.add_argument("--blue_base", type=int, default=40)
    ap.add_argument("--blue_camouflage", type=float, default=0.65, help="0..1")
    ap.add_argument("--blue_blur", type=float, default=1.6)

    # Encoding / concealment
    ap.add_argument("--encode_amp", type=float, default=90.0, help="Strength of hidden signal in blue")
    ap.add_argument("--luma_comp", type=float, default=1.0, help="0..1 compensate luma by reducing R/G")
    ap.add_argument("--comp_mix", choices=["green", "rg"], default="green")

    # Hidden signal mode
    ap.add_argument("--signal", choices=["brightness", "edges"], default="edges")
    ap.add_argument("--edge_blur", type=float, default=4.0, help="Only used for --signal edges")

    # Preview
    ap.add_argument("--preview_blue", action="store_true")
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    h, w = args.h, args.w

    # 1) Build RG background textures
    tex_r = make_textured_noise(rng, h, w, blur=args.rg_blur, contrast=args.rg_contrast)
    tex_g = make_textured_noise(rng, h, w, blur=args.rg_blur * 0.9, contrast=args.rg_contrast)

    def mix_mid(tex: np.ndarray, strength: float) -> np.ndarray:
        return np.clip((1.0 - strength) * 127.0 + strength * tex, 0, 255)

    R = mix_mid(tex_r, args.rg_strength)
    G = mix_mid(tex_g, args.rg_strength)

    # 2) Blue base + camouflage texture
    B = np.full((h, w), float(args.blue_base), dtype=np.float32)
    if args.blue_camouflage > 0:
        blue_tex = make_textured_noise(rng, h, w, blur=args.blue_blur, contrast=1.25)
        blue_tex = (blue_tex - 127.0) * 0.65 + float(args.blue_base)
        B = (1.0 - args.blue_camouflage) * B + args.blue_camouflage * blue_tex

    # 3) Load hidden signal as 0..1
    sig01 = load_hidden_signal(args.hidden, w, h, mode=args.signal, edge_blur=args.edge_blur)
    # Convert to centered signal in [-1, 1] so it can modulate up/down
    sig = (sig01 - 0.5) * 2.0

    # 4) Encode into blue
    B0 = B.copy()
    B = B + sig * float(args.encode_amp)

    # 5) Luminance compensation: offset added blue by reducing R/G
    if args.luma_comp > 0:
        delta_B = (B - B0)
        delta_luma = W_B * delta_B
        comp = float(args.luma_comp) * delta_luma

        if args.comp_mix == "green":
            G = G - comp / max(W_G, 1e-6)
        else:
            total = W_R + W_G
            R = R - (W_R / total) * (comp / max(W_R, 1e-6))
            G = G - (W_G / total) * (comp / max(W_G, 1e-6))

    # Clip + save
    R8 = np.clip(R, 0, 255).astype(np.uint8)
    G8 = np.clip(G, 0, 255).astype(np.uint8)
    B8 = np.clip(B, 0, 255).astype(np.uint8)

    rgb = np.dstack([R8, G8, B8])
    out_path = Path(args.out).expanduser().resolve()
    Image.fromarray(rgb, mode="RGB").save(out_path)
    print(f"Saved: {out_path}")

    if args.preview_blue:
        prev = np.dstack([np.zeros_like(R8), np.zeros_like(G8), B8])
        prev_path = out_path.with_name(out_path.stem + "_preview_blue.png")
        Image.fromarray(prev, mode="RGB").save(prev_path)
        print(f"Saved: {prev_path}")


if __name__ == "__main__":
    main()


# /Users/mrjoemoe/Downloads