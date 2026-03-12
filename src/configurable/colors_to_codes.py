"""
Translate plain English color names to RGB codes.

Loads color_map.yaml and expands palette bucket lists (text_colors, background_colors,
noise_colors) from names like "red" to lists of (r,g,b) tuples.
Each name maps to multiple codes - the generator picks one at random for variation.
"""

from pathlib import Path

import yaml


def load_color_map(color_map_path: str | Path) -> dict[str, list[tuple[int, int, int]]]:
    """Load color_map.yaml and return {name: [(r,g,b), ...]}."""
    with open(color_map_path) as f:
        raw = yaml.safe_load(f) or {}

    result = {}
    for name, codes in raw.items():
        result[name.strip().lower()] = [
            (int(c[0]), int(c[1]), int(c[2])) for c in codes if len(c) >= 3
        ]
    return result


def expand_colors(
    color_names: list[str],
    color_map: dict[str, list[tuple[int, int, int]]],
) -> list[tuple[int, int, int]]:
    """
    Expand a list of plain English color names to a flat list of RGB codes.
    Each name contributes all its mapped codes to the result.
    """
    result = []
    for name in color_names:
        key = str(name).strip().lower()
        if key in color_map:
            result.extend(color_map[key])
        else:
            raise ValueError(f"Unknown color '{name}'. Check color_map.yaml for valid names.")
    return result


def translate_palette(
    palette_path: str | Path,
    color_map_path: str | Path | None = None,
) -> dict[str, list[tuple[int, int, int]]]:
    """
    Load palette (plain English) and color_map, return buckets as RGB code lists.
    Returns: {text_colors: [...], background_colors: [...], noise_colors: [...]}
    """
    palette_path = Path(palette_path)
    if color_map_path is None:
        color_map_path = palette_path.parent / "color_map.yaml"

    with open(palette_path) as f:
        palette = yaml.safe_load(f) or {}

    color_map = load_color_map(color_map_path)

    result = {}
    for key in ("text_colors", "background_colors", "noise_colors"):
        if key in palette and palette[key]:
            result[key] = expand_colors(palette[key], color_map)
        else:
            result[key] = []
    return result


if __name__ == "__main__":
    import sys

    palette = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "palette.yaml"
    buckets = translate_palette(palette)
    for name, codes in buckets.items():
        print(f"{name}: {len(codes)} codes")
