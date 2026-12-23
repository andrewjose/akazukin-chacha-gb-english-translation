# tools/v02: v0.2 as a direct patch of the v0.1 ROM

The Japanese ROM was not on hand, so v0.2 is not rebuilt from source: it is the v0.1 ROM plus byte edits.
Needs Python 3 + Pillow and the DejaVu fonts only (no rgbds, no emulator, no network).

    python3 -I tools/v02/build_release.py --rom build/chacha_en.gb --bps build/chacha_en.bps   # -> build/v02/

| file | what |
|---|---|
| `patch_v02.py` | v0.1 -> v0.2; checks the input MD5, fixes header/global checksums; `--none` reproduces v0.1 |
| `steps.py` | spells, hint + re-breaks, party banner, laughter, title logo |
| `steps_extra.py` | shaking scene in the Holy Cup ending; picked up automatically by `patch_v02.py` |
| `common.py` | `Patch` (checked writes), `Picture` (ending picture: decompress, edit pixels/tilemap, recompress in slot), `Dialogue` (same line breaker/encoder as the v0.1 build) |
| `compose_bps.py` | JP -> v0.2 BPS from the v0.1 BPS, no Japanese ROM needed |

## Editing another ending picture
`Picture(p,record_addr)` gives `P.img[y][x]` (0..3, None = blank cell) and `P.set_cell(row,col,tile)`; `P.save(label)`
asserts that shared tiles stay consistent and the stream fits its slot. See `steps_extra.py` for an example.
After a rebuild, update the MD5/CRC32 in `build_release.py`, the README and docs/technical/v02-notes.md.
Expected result: CRC32 FB5F3B1C, MD5 2746852267fe4c56f57811e3a5b28286.

## Notes
- A future full rebuild from the Japanese ROM (engine + UI) must apply these changes too; `translation/en.json` was
  deliberately left as v0.1 so that rebuild + `patch_v02.py` still works.
- BPS method: every v0.1 BPS action is kept; bytes it would now get wrong become literals. The script proves each
  source byte the new patch reads is one whose value the v0.1 patch fixes, and applies it to two sources with all
  other bytes random. It has not been applied to the real Japanese ROM.
