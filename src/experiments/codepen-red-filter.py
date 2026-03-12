import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def get_random_int_inclusive(min_val: int, max_val: int) -> int:
    return random.randint(min_val, max_val)


def generate(
    text: str,
    width: int = 400,
    height: int = 100,
    radius: int = 1,
    visibility: float = 0.5,
) -> Path:
    """
    Rough Python equivalent of the original canvas effect.
    Renders the text to an image, then fills text pixels and background pixels
    with different randomly-colored squares.
    """
    # First render the text into an RGBA image so we can inspect alpha.
    # Use transparent background so only text pixels have alpha > 0.
    base_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    base_draw = ImageDraw.Draw(base_img)

    # Try a few common fonts; fall back to default if none are available
    font = None
    for font_name in ["Tahoma.ttf", "Arial.ttf", "DejaVuSans.ttf"]:
        try:
            font = ImageFont.truetype(font_name, 24)
            break
        except OSError:
            continue
    if font is None:
        font = ImageFont.load_default()

    # Left-justify, vertically center the text (nudge up a bit)
    bbox = base_draw.textbbox((0, 0), text.upper(), font=font)
    text_height = bbox[3] - bbox[1]
    y = (height - text_height) // 2 - bbox[1] - 32
    base_draw.text((0, y), text.upper(), fill=(255, 255, 255, 255), font=font)

    data = list(base_img.getdata())

    filler = []      # pixels where alpha > 0 (text)
    filter_fill = []  # pixels where alpha == 0 (background)

    for i, (_, _, _, a) in enumerate(data):
        x = (i % width) * radius * 2 + radius
        y = (i // width) * radius * 2 + radius
        if a > 0:
            filler.append((x, y, radius))
        else:
            filter_fill.append((x, y, radius))

    # Now draw the colored squares similar to the canvas code
    out_img = Image.new("RGB", (width, height), (0, 0, 0))
    draw = ImageDraw.Draw(out_img)

    # Draw background first so text renders on top
    # Use 2x2 rects (no overlap) to avoid bold-looking text
    for x, y, r in filter_fill:
        left = x - 1 + r
        top = y - 1 + r
        right = left + r + 1
        bottom = top + r + 1
        hue = random.choice(["blue", "green", "yellow"])
        if hue == "blue":
            fill = (0, get_random_int_inclusive(50, 255), 255)
        elif hue == "green":
            fill = (0, 255, get_random_int_inclusive(50, 255))
        else:
            fill = (255, 255, get_random_int_inclusive(50, 255))
        draw.rectangle([left, top, right, bottom], fill=fill)

    # Text: same blue/green/yellow as background but with a red tint.
    # visibility: 0=hard to see through red filter, 1=easy (0–1)
    red_min = int(180 * visibility)
    red_max = int(60 + 195 * visibility)
    for x, y, r in filler:
        left = x - 1 + r
        top = y - 1 + r
        right = left + r + 1
        bottom = top + r + 1
        hue = random.choice(["blue", "green", "yellow"])
        red_tint = get_random_int_inclusive(red_min, red_max)
        if hue == "blue":
            fill = (red_tint, get_random_int_inclusive(80, 255), 255)
        elif hue == "green":
            fill = (red_tint, 255, get_random_int_inclusive(80, 255))
        else:
            fill = (red_tint, 255, get_random_int_inclusive(80, 255))
        draw.rectangle([left, top, right, bottom], fill=fill)

    output_path = Path("codepen_output.png")
    out_img.save(output_path)
    return output_path


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Generate anaglyph-style hidden text image")
    parser.add_argument("text", nargs="?", default="HELLO", help="Text to encode")
    parser.add_argument(
        "-v",
        "--visibility",
        type=float,
        default=0.5,
        help="How easy to see with red filter (0=hard, 1=easy, default 0.5)",
    )
    args = parser.parse_args()
    output_path = generate(args.text, visibility=args.visibility)
    print(f"Generated image: {output_path.resolve()}")


if __name__ == "__main__":
    main()

