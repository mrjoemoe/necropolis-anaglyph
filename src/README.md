# Anaglyph Generators

Each subfolder contains a different anaglyph implementation.

## src/simple/

Original HSB-based generator (port of secret_anaglyph_message.js).
- **Red filter**: Message = dark (cyan), halo = light (red/yellow)
- **Blue filter**: Message = cyan/blue, halo = yellow/green

```bash
python3 src/simple/anaglyph_simple.py HELLO -o out/simple_red.png -f red --seed 42
```

## src/rainbow/

Multi-channel rainbow with complementary colors. Generates separate images per RGB filter.
- Uses `pixel_size`, `mix_ratio`, `visibility`, `noise` params

```bash
python3 src/rainbow/anaglyph_rainbow.py -c src/rainbow/anaglyph_rainbow_config.yaml
```

## src/configurable/

Plain English color palette. Edit `palette.yaml` to add/remove colors from each bucket.
Each color name maps to multiple RGB codes via `color_map.yaml` for natural variation.

- **text_colors**: Message (dark through red filter)
- **background_colors**: Halo (light through red filter)
- **noise_colors**: Rest of image

```bash
python3 src/configurable/anaglyph_configurable.py -c src/configurable/config.yaml
```

## src/codepen/

Codepen-style multi-channel with gothic fonts and post-processing (blur, gamma, contrast).

```bash
python3 src/codepen/codepen.py -c src/codepen/codepen_config.yaml
```

## src/experiments/

Experimental scripts (make_blue_hidden, make_hidden_text_rgb, codepen-red-filter).
