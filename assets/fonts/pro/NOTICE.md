# Fonts used by the horror short

These TTFs are converted from the official Fontsource packages of open-source
fonts, so the renderer can draw text offline with ffmpeg/PIL:

| File | Font | License |
|---|---|---|
| `anton-latin-400-normal.ttf` | Anton (Vernon Adams) | SIL Open Font License 1.1 |
| `inter-latin-wght-normal.ttf` | Inter (Rasmus Andersson) | SIL Open Font License 1.1 |
| `jetbrains-mono-latin-400-normal.ttf` | JetBrains Mono | SIL Open Font License 1.1 |

Conversion: downloaded `@fontsource/*` WOFF2, decompressed to TTF with
`fontTools` (`font.flavor = None`). No glyphs were modified.
OFL text: https://openfontlicense.org
