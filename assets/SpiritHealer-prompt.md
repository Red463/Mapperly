# Spirit healer marker

Approved direction: **A, Winged spirit**, selected by Mosswick on 30 November 2026 from the comparison mockup. Generated with the built-in ImageGen tool with `transparent_background=true`, using that board as the reference. The original transparent output is preserved in `assets/SpiritHealer.png`.

## Final artwork prompt

Finalize only concept A as a standalone production map icon. Front-facing symmetrical faceless hooded spirit; ivory hood with subtle warm-gold trim; dark navy face with two luminous cyan eyes; short tapered ivory robe ending in an icy cyan pointed hem; two broad ivory wings curved upward with chunky simplified feather lobes and soft blue shading. Preserve the approved friendly, mysterious expression, compact silhouette, hand-painted classic fantasy UI style, strong dark outline and modest blue edge accents. No text, map, circle frame, badge, lantern, skull, gravestone or particles. True transparent alpha, clear padding, no opaque backdrop or painted checkerboard. Broad shapes, minimal glow and no large bloom; suitable for downsampling to 128, 64 and 32 px.

## Game textures

- `Media/Markers/SpiritHealer.tga`: 128 px.
- `Media/Markers/Medium/SpiritHealer.tga`: 64 px.
- `Media/Markers/Small/SpiritHealer.tga`: 32 px.

Uncompressed RGBA TGA with transparent padding, produced with the existing marker encoder. Rebuild only this marker from the repository root:

```powershell
python tools/build_markers.py SpiritHealer
```

`python tests/run.py` validates all marker textures, including the new icon. The `spirithealer` map category now uses this artwork; `python tests/spirit_healers_map.py` verifies the catalogue, native pin projection and saved Show/Continents toggles.
