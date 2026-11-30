<!-- Written by a reverse-engineering agent on 30 Nov 2026 from this repo's saves (read only); playthrough ids and the
mods of the user's install are replaced by placeholders. Its scripts and caches stayed in a scratch folder. -->

# Save-node format findings (read only, local saves; 83 saves: 3 clean 2.5, 44 modded 2.5, 36 of 2.31)

Scripts: all in scratchpad/agents/re/ (common.py, hdr.py, hdr2.py, weather*.py, gen.py, sticky.py, tok.py, modcls*.py, idcheck.py, idscan*.py ...).
Prior art read via gh: WolvenKit/CyberCAT (MIT) `GenericUnknownStructParser.cs`; conclusions resting on it are marked [CyberCAT].

## Q1 Payload encoding
- MEASURED (11004 nodes in 16 saves, 0 exceptions): the first u32 of every node's bytes equals the node's own index in the node table. Not a type tag, not weather state. (idcheck.py)
- MEASURED: a "generic" RTTI-described layout exists in godModeSystem, scanningController, StatPoolsSystem, StatsSystem, ScriptableSystemsContainer, MovingPlatformSystem, RenderGameplayEffectsManagerSystem. Layout (matches [CyberCAT] GenericUnknownStructParser, checked on godModeSystem bytes):
  u32 id | u32 totalLength | 4 bytes (04 00 06 00) | u32 (1) | 4 bytes | u32 stringListOff | u32 dataIndexListOff | u32 dataListOff | [if u32@16 >1: u32 n + n x u64 CName hashes]
  then name index list (n x {u24 offset, u8 length}, offsets relative to the list start), NUL-terminated names (class names, field names, type names like `array:gameGodModeSaveEntityData`, `Uint64`, `CName`, enum names/values like `Immortal`, and CName *values* like quest names), then data index list (8-byte pairs), then class entries: u16 fieldCount, fieldCount x {u16 nameIdx, u16 typeIdx, u32 offset}, then values. Trailing: u32 n + n x u64 hashes.
  Example godModeSystem: names[0]=gameGodModeSaveData, [1]=gods, [2]=array:gameGodModeSaveEntityData ... [17]=Immortal, [18]=mq025_fistfight_tutorial. Class entry "02 00 | 03 00 04 00 12000000 | 07 00 08 00 24000000" = 2 fields entityId:entEntityID, data:gameGodModeEntityData. Entity hash values are small sequential u64 (0x896234, 0x896235 ...), not TweakDBIDs.
- MEASURED: game records (TweakDBID) are stored as u64 = CRC32(name) + length byte + 3 zero bytes. `Items.money`: 5-byte and 8-byte forms hit identical counts in ContainerManager (78 saves), inventory/itemData (181), ScriptableSystemsContainer (83), so the 3 zero bytes are always there. Search with 8 bytes to cut false hits.
- MEASURED: TypeDatabase_v2 (117 KB) is a sorted table of hashes with 20-byte-ish entries, no names; not decoded.
- Other small nodes: `DelaySystem/"Core"` = id + u32 (counter, 0x0b3163..0x0249a905, grows with play); `UniqueItemCounter` = id + u16 (grows: 0x0c12, 0x1143, 0x1d6e); `LootManager_PlaythroughSeed` = id + u32 constant per playthrough (differs between the clean and the local saves; likely a seed, guess); `TimeSystem/"Core"` = id + u32 + u32 + u32 + f64?/two floats, grows with play (likely).
- Confidence: layout of generic nodes measured; field meaning of the small nodes likely/guess.

## Using the NativeDB 2.5 dump (classes.json: entry {a: parent, b: name, e: props {a: type, b: name, d: offset}}) [dump]
- MEASURED match: node `godModeSystem` names table = gameGodModeSaveData{gods: array<gameGodModeSaveEntityData>}, entityId:entEntityID, data:gameGodModeEntityData (overrides, base, source, type belong to gameGodModeEntityData). `StatPoolsSystem` = gameStatPoolsSystemSave{mapping: array<gameStatsObjectID>, statPools: array<gameStatPoolData>} (node strings: gameStatPoolsSystemSave, mapping, array:gameStatsObjectID). So the generic nodes ARE serialised reflection classes and the dump names them. Dump offsets are memory offsets, not file offsets.
- The dump has NO class for WeatherWorldState, TimeSystem etc. (custom, non-reflected serialisers).

## Q2 "modded" tag (container + nodes)
- MEASURED: header bytes 12..24: bytes 12, 17, 20-24 constant on all 83 saves (clean/modded, 2.5/2.31); bytes 13-16 and 18-19 vary per save with the same ranges in modded and unmodded classes, so no header byte separates isModded. (hdr2.py)
- MEASURED: no fixed-size node, node presence or node size is constant-and-different between 2.5 clean (3) and 2.5 modded (47), nor between 2.31 unmodded (17) and 2.31 modded (19) (sticky.py prints nothing). Only version-linked differences exist (PhotoMode_BugFixing, PhotoMode_PresetsBugFixing, a few sizes).
- MEASURED, strongest result: isModded == "ScriptableSystemsContainer holds class names of a mod namespace" on 83/83 saves (63 true, with prefixes such as EquipmentEx, <mod one>.*, <mod two>.*; 17 + 3 false with none). (modcls.py, modcls2.py)
- MEASURED: in 2.31 the tag is NOT sticky: playthrough B goes false (a save), true (a save), false (a save), true (a save), and the mod classes appear and disappear in step.
- NOT FOUND: a hidden sticky flag in 2.5. All 44 modded 2.5 saves still contain mod classes, so there is no 2.5 save made after mods were removed; the claim cannot be tested here. Tried: header bytes, fixed-size node bytes, node presence, token sets of all nodes except PersistencySystem2 and CommunitySystem (7.8 MB, not examined byte-exact).
- What would confirm: a 2.5 save made by the game after all mods were removed from a modded playthrough, diffed against the save before it.
- Confidence: correlation measured; "no flag in header or fixed nodes" measured; existence of a sticky flag unknown.

## Q3 Weather: WorldStateSystem/WeatherWorldState (111..144 bytes)
- Layout (consistent on ~80 saves; fields marked guess are not verified):
  u32 node index | f32 t | i32 X | u32 Y | u8 0 | f32 Z | 8 x f32 | u32 k | 2 entries | u32 1 | u32 0/1
  entry = packed-length ASCII name (0x80|len; 0x94 = 20 chars "RuntimeSystemWeather"; quest ones q004_yorinobu_bd, sq026_04_hiromi, ue_metro) + u32 0 + f32 weight (1.0 current, 0.0 previous) + f32 + f32 (5.0 for quest-set entries, 0.16 for the runtime system) + u32 (0,1,2,6,7).
  [dump] The name sits where questPlayEnv_SetWeather has `source` (CName), with blendTime (float) and priority; likely, not verified byte by byte.
- X: signed int, seen -4..17, constant for hours of play, growing with story progress (A: 12, 14, 17; B: 10, 11, 12). Not a fast weather state. guess: an index or count that grows with progress. t: float 0..8.7, moves between saves minutes apart and wraps, not monotonic: unknown. The 8 floats look like positions or vectors: unknown.
- NOT FOUND: a weather-state id. Searched FNV1a64 CNames and CRC32 TweakDBIDs for ~40 guessed names (24h_weather_*, Weather.*) in every WeatherWorldState of 83 saves: 0 hits. The only name strings are the source names above.
- What would confirm: two saves a game-minute apart across a known weather change, node diffed.

## Q4 Status effects
- Not stored as text (grep "effect" hits only QuickHackEffectsApplied, EDeviceStatus, gameRenderGameplayEffectsManagerSaveData).
- Records are u64 TweakDBIDs (see Q1). Tested 33 BaseStatusEffect.* names plus AIQuickHackStatusEffect.HackReveal, 5-byte and 8-byte forms, in every node of 83 saves except PersistencySystem2 and CommunitySystem: 0 hits (control Items.money found).
- In PersistencySystem2 (5.9 MB, per-entity persistent state) of 9 saves: BaseStatusEffect.Cloaked x5 and BaseStatusEffect.Unconscious x37 found as 8-byte ids (chance rate ~5e-6 per name per save, so real). Likely: status effects live inside entity records in PersistencySystem2 (and maybe CommunitySystem), not in StatsSystem, StatPoolsSystem or ScriptableSystemsContainer. Whether the hits are V's or NPCs' is not determined; so a HackReveal removal (Nexus 39327) cannot be placed yet.
- What would confirm: parse PersistencySystem2 (CyberCAT PersistencySystemParser.cs [CyberCAT]), find V's entity hash (godModeSystem entity hashes are small sequential u64), list its effects; or diff a save with a known food/drug effect active against one without.

## Q5 Other findings
- The u32 at offset 0 of every node equals the node's index in the node table: 11004/11004 nodes in 16 saves. A fixer that adds or removes nodes must renumber it.
- All mod footprint (state of redscript mod systems) is in ScriptableSystemsContainer (generic node, class names as text, e.g. <a mod>.PersistenceSystem), plus extra items in ContainerManager and inventory and entity names in DynamicEntityIDSystem. A stale mod state can therefore be located by class name there, and the node parsed with the generic layout (Q1).
- Items (ContainerManager, inventory/itemData, ScriptableSystemsContainer, ItemDropStorage) refer to records as 8-byte TweakDBIDs; an item of a removed mod is an id whose name only a TweakDB name list can resolve (none available here).
- Correction to the brief's assumption: the first u32 of WeatherWorldState (171, 265, ...) is the node index, not weather.

## REA method: what I applied (read from morluto/rea .agents/skills/reverse-engineer-anything/SKILL.md)
- Evidence before conclusion, with counts and denominators (11004/11004, 83/83) and a confidence per claim.
- Limitations and unknowns stated (no 2.5 save after mod removal; PersistencySystem2 not parsed; weather fields unresolved).
- Hypotheses tested against data, with controls (Items.money found; chance rate of 8-byte hits) and cross-checks between own bytes, the CyberCAT parser and the NativeDB names.
- REA was not installed or run and no config changed; its binary tooling does not apply, only the discipline.

## Scripts (scratchpad/agents/re/)
common.py ls.py hdr.py hdr2.py names.py show.py node.py gen.py strs.py grep_all.py cache.py idscan.py idscan_big.py ctx.py weather.py weather2.py wcand.py wx.py sticky.py tok.py modcls.py modcls2.py metals.py metakeys.py timeline2.py small.py ids.py idcheck.py ndb.py. cache.pkl (decompressed nodes of 83 saves) is private, scratch only.
