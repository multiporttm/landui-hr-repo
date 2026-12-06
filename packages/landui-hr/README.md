# Fontsource Landui Hr

Self-host the **Landui Hr** handwriting font (Regular, 400) in a [Fontsource](https://fontsource.org)-style package.

## Install

```sh
npm install @fontsource/landui-hr
```

## Usage

```js
import "@fontsource/landui-hr"; // weight 400, latin
```

```css
body {
  font-family: "Landui Hr", cursive;
}
```

## Files

| File | Format |
| --- | --- |
| `files/landui-hr-latin-400-normal.woff2` | WOFF2 (generated from the OTF) |
| `files/landui-hr-latin-400-normal.woff` | WOFF (generated from the OTF) |
| `files/landui-hr-latin-400-normal.otf` | Full font, Version 001.002 |
| `source/LanduiHr-Calligraphr-001.001.otf` | Original Calligraphr export (Version 001.001) |
| `tools/add_glyphs.py` | Script that builds the full font from the Calligraphr export |

## Character set

The font covers all of printable ASCII (95 characters) plus curly quotes (‘ ’ “ ”).

Version 001.001 is the Calligraphr export, with 79 characters. Version 001.002 adds the 23 symbols it was missing:

```
! " # $ ' * < > @ [ \ ] ^ _ ` { | } ~ ‘ ’ “ ”
```

They're drawn in the font's style, with round strokes as thick as the hand-drawn letters. The curly quotes are built from the font's own comma, `!` uses its period, `\` is its slash mirrored, and `$` is its S with a stroke through it.

To rebuild the font after a new Calligraphr export, run these from `packages/landui-hr`:

```sh
pip install fonttools shapely brotli
python3 tools/add_glyphs.py source/LanduiHr-Calligraphr-001.001.otf files/landui-hr-latin-400-normal.otf
```

Then regenerate the WOFF and WOFF2 files from the OTF.

## License

Landui Hr is licensed under the [SIL Open Font License 1.1](LICENSE).
