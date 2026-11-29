# Findings

What this tool's rules rest on, each with how it was measured. Saves read for these were read only; none is in this repo.

## The container (game 2.5, measured 28 Nov 2026)

- `sav.dat` starts `VASC`, then uint32 save version (277 for game 2.5; 269 for 2.31), uint32 game version (2500), 13 bytes that
  vary per save, then `FZLC` at offset 25, a uint32 chunk count and per chunk (file offset, compressed size including the 8-byte
  header, decompressed size).
- Every chunk is 0x40000 bytes decompressed except the last; the chunks are contiguous (each starts where the one before ends), the
  first at file offset 6177 on every save seen, and the last ends exactly where the `EDON` node table starts.
- The file ends with the node table's offset and `ENOD`. The node table re-creates byte for byte from its parsed nodes.
- On 75 local saves (39 of version 277, 36 of 269) a rebuild with nothing changed gave identical data and node table.

## The torso groups (`CharacetrCustomization_Appearances`, third list of sections)

| Save | `FPP_Body` options | Seen |
|---|---|---|
| healthy female | `fpp_body_color`, `fpp_body_color_censored`, then optional `body_tattoo_NN`, `body_scars_NN`, then `underpants` | 28 local saves (24 of version 277); most were patched by the earlier script or written by the game after loading a patched save; the ones the game wrote untouched are `01_ca_pale` with no tattoo or scars |
| broken female, shape 1 | `underpants` | 1 |
| broken female, shape 2 | `body_scars_02`, `underpants` | 3 |
| broken female, shape 3 | a copy of `TPP_Body`: `body_color`, `body_color_censored`, `body_tattoo_06`, `body_scars_02`, `underpants` | 12 |
| healthy male | a copy of `TPP_Body`: `body_color`, `body_color_censored`, `body_scars_01`, `underpants` | 47 |

- **A healthy male V looks like broken female shape 3.** Its `FPP_Body` holds `body_color` (`t0_000_pma_base__<tone>`, hash
  c09462753272511b) and `body_color_censored` (`t0_000_pma_fpp__<tone>`, hash fa87785195e2e894, the hash the female
  `fpp_body_color_censored` entry has). So the entry hash does not follow the option name alone, and a fixer that replaced
  `body_color` entries in `FPP_Body` would damage every healthy male save. Male saves are refused (by entry names and by the
  metadata's `bodyGender`) until a broken male save is seen.
- The female first-person pair is `t0_000_pwa_fpp__<tone>` with hashes cf10e7ea3b92f2b8 and fa87785195e2e894, flags
  `0100000001000000` and `0100000000000000`, the same in the three skin tones seen (`01_ca_pale`, `01_ca_pale_00_warm_ivory`,
  `04_ca_almond_00_umber`). Only `01_ca_pale` was seen in a save the game wrote untouched; the other two rest on patched saves that
  loaded with the torso back.
- Adding the pair beside a third-person torso (both in `FPP_Body`) gave a save that crashed the game on load
  (`Cyberpunk2077.exe+0x328c1c`): the fix replaces the third-person entries, and that doubled shape is refused.

## The fix compared with the earlier script

The 16 broken originals from the first playthrough were fixed by this tool (read only, output to a scratch folder) and compared
with the copies the earlier in-place script made: all 16 `sav.dat` files are byte-identical (28 Nov 2026). Both use the same
restore and rebuild code, so this shows the hardening changed no output byte; it is not independent proof. The independent
evidence is in game: the patched saves of shapes 1 and 3 loaded with the torso back, and on 29 Nov 2026 a shape 2 original
(scars and underpants) fixed by the release exe into a new manual save loaded with the torso back too (T4). All three known
broken shapes have now been seen working after the fix.

## Not known yet

- A broken male save; other body mods than the one this was found with; other game versions than 2.5.
- Whether a mismatched metadata `fileSize` matters to the game: such saves are refused, conservatively. Three seen, all renamed
  copies from elsewhere.
