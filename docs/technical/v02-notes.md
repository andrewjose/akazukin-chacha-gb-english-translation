# v0.2 technical notes

Base: v0.1 (MD5 ecf356b1e722b5ee32e5b3860153eb3a). Result CRC32 FB5F3B1C, MD5 2746852267fe4c56f57811e3a5b28286.
Scripts: tools/v02 (`build_release.py` runs `patch_v02.py` + `compose_bps.py`; `steps.py`, `steps_extra.py`, `common.py`).
3633 bytes differ from v0.1 including checksums 0x14E-0x14F.

| file offset (bank:addr) | change |
|---|---|
| 0021CC (00:21CC) | spell 1, 12 indexes into 00:22A3: `12 04 02 11 04 13 0C 00 19 04 38 38` = SECRETMAZE!!. Grid tile codes typed: `12 04 02 11 04 13 0C 00 19 04 71 71`. Sets C94D=1 |
| 0021F2 (00:21F2) | spell 2: `11 04 03 07 00 08 11 0C 00 06 08 02` = REDHAIRMAGIC. Plays dlg_3BD |
| 0441C2 (11:41C2) | dlg_15C re-worded, within its old 90 bytes |
| 04A934 (12:6934) | dlg_3C1: source `<SCROLL>` removed, re-worded to 3 rows at widest names |
| 052000 (14:6000) | dlg_1BD relocated (was `CALL dlg_1DD` + heart; the callee ends in NL, as in the Japanese). Pointer 10:437A, bank byte 10:4C6F |
| 03BA2F (0E:7A2F) | banner stream, 1267 of 1360 bytes. Record 0B:7ED6, tilemap 0E:7F82. Cleared x 65-143, rows 0-7; VWF regular "Great Work Party!" (73 px) at x=68 |
| 036E18 (0D:6E18) | laughter stream, 1000 of 1101 bytes. Record 0B:7E61, tilemap 0D:7268. Tile AF (4 cells) = hand-drawn 3x7 "HA"; cleared x 62-83, y 8-18; bold "Haa!" at (64,9) |
| 036920 (0D:6920) | shaking scene stream, 1048 of 1147 bytes. Record 0B:7E4C (only user of the stream and tilemap). Bold VWF text turned 90 degrees clockwise: "Rascaal!" (40 px) at x 128-135, y 8-47; "Shake!" (32 px) at x 16-23, y 16-47. Second old word cleared at x 24-27, y 36-47; hair strand x 27 redrawn y 35-37 (colour 3) and y 38 (colour 1) |
| 036DB1, 036DC5, 036DCA, 036E06, 036E13, 036E14 | shaking scene tilemap (0D:6D9E + 2-byte header), (row,col): (0,17) D9->FF, (1,17) DB->FF, (2,2) FF->D9, (5,2) FF->DB, (5,15) B5->FF, (5,16) FF->B5 |
| 067B70 (19:7B70) | title logo tiles (16x3): columns 2-70 shifted left 2; fill of "Akazukin" now ends at logo x 63 = screen x 79 (SGB attribute boundary x 80) |

Picture pixel coordinates are relative to the 160x48 area at screen row 6. Streams do not depend on earlier VRAM.

## Encoder check
The v0.1 layout code (tools/engine/build.py) reproduces all 1,228 non-CALL messages byte for byte from
translation/en.json, so re-encoded messages use identical rules. translation/en.json is left at v0.1; the new strings are in
tools/v02/steps.py.

## BPS without the source
Each v0.1 action is kept. Output bytes that changed become TargetRead literals (TargetCopy bytes are checked
against the new target). Checked: every SourceRead/SourceCopy byte is one whose value the v0.1 patch fixes, and
applying to two sources with all other bytes random gives the v0.2 ROM both times. Applied to a clean real ROM on 2026-12-30: result matches.

## Verification
Forced on-screen sweep of all 1,369 message IDs: 0 garbage tiles, 0 missing text; only 15C, 1BD, 3C1 render
differently from v0.1. Endings quest 0, 1, 6 (lead 0); both hidden spells typed with key presses; wrong-spell error
and redraw; title in mGBA SGB mode. EXIT sign, BOOM!, falls sign and world map: data unchanged from v0.1, looked
at as decompressed art only. Dead end: the first test codes are grid tile codes (`!` = 0x71), not table indexes (0x38).

Shaking scene added after that: rebuilt with the same scripts, only 036920-036E14 and the global checksum differ from
the previous v0.2-test (MD5 e253f11a9cec107fe4d60de6448ee43a). Quest 0 ending viewed for all six leads; full sweep repeated.
The first plan had 32 px "Rascaal!" / 26 px "Shake!" (regular weight); bold is 40 / 32 px and fits by moving tile B5 to (5,16).

## Open
Nothing Japanese known to be left. Not tested: real hardware, the secret maze on foot.
