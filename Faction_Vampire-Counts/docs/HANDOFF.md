# Handoff: Faction_Vampire-Counts

Last updated: 2026-12-26

## Pick up here
- The author has more changes coming for Mannfred and his faction, and may do other lords later.
- Lord changes go in Vampires_Mannfred_MOD; starting army and faction effects in
  Vampires_Drakenhof-Conclave_MOD.
- Made on the laptop, which has no masters. On the main PC: `git pull`, then copy both mods (folders and .pack files) to
  `<MASTERS>/warhammer_3/` and `build_vampires_*.py` to its `_build_scripts/`.

## State
Both mods are UNTESTED in game. Both packs are copied into data on the laptop. Neither is on the Workshop (the author
publishes from the main PC).
- Vampires_Drakenhof-Conclave_MOD v2: starting army and faction-screen preview, script only (no tables).
- Vampires_Mannfred_MOD v1: his speed and upkeep lines also cover Drakenhof Templars.
- The Templars change (both mods) is one commit of its own, so it can be reverted alone.
- refcheck on the Mannfred mod reports 2 missing `campaign_bonus_value_ids_unit_sets_tables` keys (`upkeep_mod`,
  `mod_land_movement_battle`): the known false alarm; CA's own rows use the same two values.
- Research: [MANNFRED_RESEARCH.md](MANNFRED_RESEARCH.md).

## Pending in-game tests (new Mannfred campaign)
- Faction screen (with Mixu's Unlocker) and turn 1, with the Nagash DLC: Grave Guard x2, Skeleton Warriors, Skeleton
  Spearmen, Drakenhof Templars, Dire Wolves, Black Coach. Without the DLC: Black Knights x2 instead of the Templars.
- Lord effects: the speed and upkeep lines read "Grave Guard, Black Knights and Drakenhof Templars", each appears once, and
  the Templars' speed is 77 instead of 70. The Winds reserve +15 and Master of the Black Arts are still there.
- vampires_drakenhof_conclave_log.txt lists each swap, the DLC check and his starting hero (note the hero in
  MANNFRED_RESEARCH.md); vampires_mannfred_log.txt says "mod's innate skill true".

## Open questions for the author
- What should change for Mannfred? Ideas at the end of MANNFRED_RESEARCH.md.
