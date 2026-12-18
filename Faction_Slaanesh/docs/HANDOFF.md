# Handoff: Faction_Slaanesh

Last updated: 2026-12-18

## State
- Slaanesh_Seducers_MOD (2026-12-18): scripts only (campaign + frontend), built, refcheck 0, copied into the game's
  data folder. Masters: <MASTERS>/warhammer_3/Slaanesh_Seducers_MOD (+ .pack).
- Slaanesh_NKari_MOD (2026-12-18): Expendable (DB) + Corruptor (DB text line, 4 popups, script
  script/campaign/mod/slaanesh_nkari_mod.lua). Built, refcheck 0, mock-tested with lupa, copied into data.

## Pending in-game tests
- Slaanesh_NKari_MOD (enable it in the launcher; works on existing saves too): N'Kari's innate skill shows "Attribute:
  Expendable for non-daemonic units" (also on the faction screen); in his army Marauders, Hellstriders, the Spawn etc.
  show the Expendable attribute, Daemonettes and Fiends don't; units in other Slaanesh armies don't get it.
- Slaanesh_NKari_MOD Corruptor: from turn 2, with N'Kari's army in a Slaanesh-corrupted province, some turns one
  Devoted Marauder unit (base, Spears or Hellscourges; never Princes of Perfection) becomes a Spawn of Slaanesh, and
  one of six popups shows. With no Devoted Marauders in his army, another
  mortal unit (Hellstriders, Devotees, Slaangors, Mark-of-Slaanesh Chaos units...; no RoR or Spawn; allied units may be
  picked, the Spawn is always N'Kari's own) is
  picked instead. slaanesh_nkari_mod_log.txt logs every roll (corruption, chance, roll) and each swap. Check:
  the Spawn starts at full health and unranked (author); the popup picture (sla/decadence or sla/faction) and text; the faction-screen line.
- Slaanesh_Seducers_MOD (enable it in the launcher): new N'Kari campaign, IE and Realm of Chaos. Expect a Spawn of
  Slaanesh in N'Kari's army on turn 1 and on the faction screen (with Mixu's Unlocker). slaanesh_seducers_mod_log.txt
  lists the army before the change and "starting army updated".

## Open questions for the author
- Corruptor applies to an AI N'Kari too (it is his lord effect); only the popups are human-only. Fine?
## Pick up here
- Test Slaanesh_Seducers_MOD, then the next small Slaanesh or Lizardmen change.
