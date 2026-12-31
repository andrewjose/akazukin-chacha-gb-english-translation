# Changelog
## v0.2 (2026-12-30) - hidden spells and ending art
Same ROM as the v0.2-test build of 2026-12-22.
- The two hidden Diary Spells are now typeable English: SECRETMAZE!! and REDHAIRMAGIC (they were still Japanese
  values, so nobody could have worked them out). The maze rumour now words it "a SECRET MAZE!!".
- Party banner in the secret maze ending: "Great Work Party!".
- Laughter in the Fly Shroom ending: "Haa!" and "HAHAHAHA".
- Title logo: "Akazukin" moved 2 px left so the whole word takes one colour on Super Game Boy.
- Re-broke two messages (a monster line that broke early; a heart alone on its own line).
- Built by patching the v0.1 ROM (`tools/v02`).
- Holy Cup ending (added later the same day, same version): the vertical lettering is now "Shake!" and "Rascaal!".
## v0.1 (2026-11-22) - first full translation
- All 1,316 dialogue messages + 163 names/UI strings translated; one editor pass for names, speakers and voices.
- Variable-width font in all dialogue; per-box canvas so two-box ending scenes keep both texts.
- English word tiles for HUD, report card, exam results, title menu, game over; item names in battle hand slots.
- Diary Spell (password) screen and display in English letters; passwords verified to round-trip.
- Graphics: title logo, rank stamps, EXIT signs, BOOM! burst, ending sound effects, Holy Falls sign, SGB border.
- Original-game bug fixed: Riiya's reply to Shiine (dlg_172) plays instead of a teacher's line.
- ROM expanded to 512 KB.
