# Handoff: Faction_Slaanesh

Last updated: 2026-12-26

## State
- Slaanesh_Seducers_MOD (2026-12-18): scripts only (campaign + frontend), built, refcheck 0, copied into the game's
  data folder. Masters: <MASTERS>/warhammer_3/Slaanesh_Seducers_MOD (+ .pack).
- Slaanesh_NKari_MOD (2026-12-18): Expendable (DB) + Corruptor (DB text line, 6 popups, script
  script/campaign/mod/slaanesh_nkari_mod.lua). Built, refcheck 0, copied into data. Corruptor CONFIRMED in game
  (author 2026-12-18): Marauder swaps, the fallback to other mortal units (Hellstriders, Devotees) and allied units
  becoming N'Kari's own Spawn all work. Decided (author): AI N'Kari keeps Corruptor; popups only for a human
  N'Kari, and only on a turn a unit is converted. Expendable: author "pretty sure" it showed (2026-12-18); scope not yet checked.
  DEBUG_LOG is false in slaanesh_nkari_mod.lua (2026-12-18): no slaanesh_nkari_mod_log.txt; set it true to debug.

- Workshop: Slaanesh_NKari_MOD is on the Steam Workshop as "N'Kari - The Corruptor", item 3858242256 (first upload
  2026-12-18, public; pack name NKari_The_Corruptor.pack, byte-identical to Slaanesh_NKari_MOD.pack). Upload files live in the
  masters' _workshop/nkari folder (not in this repo).
- 2026-12-26 clean-install test (author's laptop): the Workshop item shows in the mod manager and its script loads. N'Kari
  had his vanilla starting army there: the added Spawn is in Slaanesh_Seducers_MOD, which is local only (not on the
  Workshop).

## Pending in-game tests
- Slaanesh_NKari_MOD Expendable: the attribute shows in his army (author, "pretty sure"). Still to check when
  convenient: Daemonettes and Fiends in his army don't get it; units in other Slaanesh armies don't get it.
- Slaanesh_Seducers_MOD (enable it in the launcher): new N'Kari campaign, IE and Realm of Chaos. Expect a Spawn of
  Slaanesh in N'Kari's army on turn 1 and on the faction screen (with Mixu's Unlocker). slaanesh_seducers_mod_log.txt
  lists the army before the change and "starting army updated".

## Open questions for the author
## Pick up here
- Next N'Kari upload = BOTH Slaanesh mods in one pack (author 2026-12-26). NOT uploaded yet. Steps:
  1. Copy _build_scripts/build_slaanesh_workshop.py from this repo to the masters' _build_scripts (written on the
     laptop, which has no masters).
  2. Test the starting army in a new N'Kari campaign (see Pending in-game tests).
  3. Build with build_slaanesh_workshop.py (command in CLAUDE.md) into the masters' _workshop/nkari upload folder,
     replacing the old NKari_The_Corruptor.pack. Never upload Slaanesh_NKari_MOD.pack on its own.
  4. Mention the starting Spawn in the Workshop description and change note (new campaigns only). Keep the `mod` tag.
  5. Afterwards remove local Slaanesh_* packs from data, so tests run the Workshop version.
