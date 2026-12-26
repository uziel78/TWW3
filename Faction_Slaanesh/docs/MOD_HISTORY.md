# Faction_Slaanesh mod history

Dated log per mod: what changed, why, and what the author confirmed in game.

## Slaanesh_NKari_MOD
- 2026-12-18 (author: attribute showed, "pretty sure"; scope unchecked) New. N'Kari's innate skill (wh3_main_skill_innate_sla_nkari) gets one added row: Attribute:
  Expendable for the non-daemonic units in his own army (scope general_to_force_own). Units: CA's set
  wh3_dlc27_sla_non_daemonic (29 units, the set CA's Mortal Acolytes tech uses), not copied. Same pattern as CA's
  Sigvald skill (wh3_dlc20_effect_expendable_all_non_characters) and Druchii_Malekith_MOD's Formation Attack. CA's rows
  untouched, so no script. Builder: build_slaanesh_nkari.py.
- 2026-12-18 (confirmed in game, author) Corruptor (author). From turn 2, at FactionTurnStart (after the turn's recruitment), a chance
  of floor(Slaanesh corruption in his province / 2) percent that one random Devoted Marauder unit in his army
  (wh3_main_sla_inf_marauders_0/1/2; the RoR is left out) becomes wh3_main_sla_mon_spawn_of_slaanesh_0: removed by CQI,
  Spawn granted at full health and unranked (author). At sea: no chance. AI N'Kari too; popups for humans only: one of 4
  large incidents (Kouran pattern, payload-less). Text-only line on the innate skill. Corruption checker copied from
  Morathi's (druchii_cult_events.lua). Script: script/campaign/mod/slaanesh_nkari_mod.lua (new, hand-written).
- 2026-12-18 (confirmed in game, author: allied units become N'Kari's own Spawn) Corruptor, second pass (author): 6 popups (+ The Endless Dance, A Passing Glance), all ending
  "One of his mortal units...". With no Devoted Marauders in the army, one random other mortal unit is picked: CA's set
  wh3_dlc27_sla_non_daemonic minus Marauders, Spawn, RoRs and the quest-reward Preyton (18 keys, in the script).
  Allied units can be picked (author): the Spawn is always granted as N'Kari's own wh3_main_sla_mon_spawn_of_slaanesh_0
  (Slaanesh roster), never Norsca's wh3_dlc27 altar copy.

## Slaanesh_Seducers_MOD
- 2026-12-18 (untested) New. N'Kari's starting army (wh3_main_sla_seducers_of_slaanesh) gets 1 Spawn of Slaanesh
  (wh3_main_sla_mon_spawn_of_slaanesh_0, the core unit) on the first tick of a new campaign, Immortal Empires and Realm
  of Chaos; nothing removed. Frontend script shows the army on the faction screen through Mixu's
  mixer_add_starting_unit_list_for_faction (full list: the hook replaces it). Same structure as
  Druchii_Naggarond_MOD's Malekith army. Log: slaanesh_seducers_mod_log.txt.
- 2026-12-26 (author; not uploaded, untested in game) Now part of the N'Kari Workshop release: the first upload held only
  Slaanesh_NKari_MOD, so subscribers had the vanilla starting army. New build_slaanesh_workshop.py packs both mods into
  NKari_The_Corruptor.pack with DEBUG_LOG off. Test build checked: the released pack's 7 files unchanged + 2 scripts.
