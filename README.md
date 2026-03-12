# Anaglyph

Tools for creating images with hidden messages that appear only when viewed through red, green, or blue color filters. The image looks like colorful noise to the naked eye, but reveals text when you hold the correct filter over it.

## How It Works

Color filters transmit their own wavelength and block others. A **red filter** passes red light and blocks green/blue—so pixels with high red appear bright, and pixels with low red (cyan, blue, green) appear dark. The generators encode the message in colors that are dark through the filter, and the halo/background in colors that are light through the filter. See `anaglyph_filter_analysis.md` for details.

## Setup

```bash
pip install -r requirements.txt
```

Requires: Python 3.10+, Pillow, PyYAML.

## Generators

Each generator lives in its own folder under `src/`.

### Configurable (recommended)

Plain English color palette with full control over message, layout, font, and print-safe muting.

```bash
python3 src/configurable/anaglyph_configurable.py -c src/configurable/config.yaml
```

**Config options:**
- `palette_file` — `palette_red.yaml`, `palette_green.yaml`, or `palette_blue.yaml`
- `message` — string or list of lines
- `font_size`, `font_path` — text styling (Luminari, Trattatello for blackletter)
- `text_offset_x`, `text_offset_y`, `line_spacing` — position and spacing
- `mute_colors` — 0–1, blend toward gray for print (0.4–0.5 recommended for physical output)
- `width`, `height` — e.g. 595×840 for A4

**Editing colors:** Edit `palette_*.yaml` (text, background, noise buckets) and `color_map.yaml` (plain names → RGB codes).

Example configs: `config-1.yaml`, `config-2.yaml`, `config-3.yaml`, `config-4.yaml`.

### Simple

Original HSB-based generator. Red or blue filter.

```bash
python3 src/simple/anaglyph_simple.py HELLO -o out/simple_red.png -f red --seed 42
```

### Rainbow

Multi-channel, complementary colors. Generates separate images per RGB filter.

```bash
python3 src/rainbow/anaglyph_rainbow.py -c src/rainbow/anaglyph_rainbow_config.yaml
```

### Codepen

Multi-channel with gothic fonts and post-processing (blur, gamma, contrast).

```bash
python3 src/codepen/codepen.py -c src/codepen/codepen_config.yaml
```

### Experiments

`src/experiments/` — `make_blue_hidden_with_rg_noise.py`, `make_hidden_text_rgb.py`, `codepen-red-filter.py`.

## Project Structure

```
anaglyph/
├── README.md
├── requirements.txt
├── anaglyph_filter_analysis.md   # Filter behavior reference
├── out/                          # Default output directory
├── out-finals/                   # Final outputs
└── src/
    ├── configurable/             # Main configurable generator
    │   ├── anaglyph_configurable.py
    │   ├── colors_to_codes.py
    │   ├── color_map.yaml        # Plain names → RGB codes
    │   ├── palette_red.yaml      # Red filter buckets
    │   ├── palette_green.yaml
    │   ├── palette_blue.yaml
    │   └── config*.yaml          # Message configs
    ├── simple/
    ├── rainbow/
    ├── codepen/
    └── experiments/
```

## Printing Tips

On screen, saturated colors can hide the message well. Printed colors are often more muted, which can make the text visible without a filter. To improve print stealth:

1. **mute_colors** — Set 0.4–0.6 in config to blend colors toward gray.
2. **Printer settings** — Lower Intensity, lower Contrast, try Normal or Dark brightness.

## License

See repository for license details.
