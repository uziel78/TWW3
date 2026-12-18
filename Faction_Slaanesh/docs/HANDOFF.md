# Handoff: Faction_Slaanesh

Last updated: 2026-12-18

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
  2026-12-18, private until the author makes it public; pack name NKari_The_Corruptor.pack). Upload files live in the
  masters' _workshop/nkari folder (not in this repo).

## Pending in-game tests
- Slaanesh_NKari_MOD Expendable: the attribute shows in his army (author, "pretty sure"). Still to check when
  convenient: Daemonettes and Fiends in his army don't get it; units in other Slaanesh armies don't get it.
- Slaanesh_Seducers_MOD (enable it in the launcher): new N'Kari campaign, IE and Realm of Chaos. Expect a Spawn of
  Slaanesh in N'Kari's army on turn 1 and on the faction screen (with Mixu's Unlocker). slaanesh_seducers_mod_log.txt
  lists the army before the change and "starting army updated".

## Open questions for the author
## Pick up here
- Later, if the faction gets more work (author 2026-12-18): consider bundling Slaanesh_Seducers_MOD (starting-army
  Spawn, local only) into the Workshop item. If so, remove the local Seducers pack from data (double Spawn otherwise).
- Test Slaanesh_Seducers_MOD, then the next small Slaanesh or Lizardmen change.
