# Faction_WarriorsOfChaos mod history

Dated log per mod: what changed, why, and what the author confirmed in game.

## Chaos_Decadent-Host_MOD
- 2026-12-26 (untested) New, foundation only: builder with key checks, starting-army script with an empty swap list
  (Druchii_Hag-Graef_MOD's pattern), faction-screen preview through Mixu (off until the army changes).
- 2026-12-26 (untested) v1, starting army (author): Chaos Warriors x4 -> of Slaanesh x2 + of Slaanesh (Hellscourges) x2;
  Marauders x2 -> of Slaanesh; Chaos Chariots -> of Slaanesh; Hellstriders (Hellscourges) -> regular; Spawn kept. AI
  Sigvald too. A human player without Champions of Chaos keeps CA's units for the plain Warriors, Marauders and Chariots
  (the Hellscourge Warriors, wh3_dlc20_..., are core content). Preview list on. Mock-run OK with and without the DLC.
- 2026-12-26 (untested) A plain Chaos Spawn would become a Spawn of Slaanesh (author). Safety only: CA's and Mixu's
  startpos both already give him the Spawn of Slaanesh.
- 2026-12-26 CONFIRMED in game by the author: the starting army shows up correctly.
- 2026-12-26 (untested) v2, starting hero (author): the Chaos Sorcerer (Lore of Shadows) becomes a Chaos Sorcerer of
  Slaanesh with the Lore of Slaanesh (`wh3_dlc20_chs_sorcerer_slaanesh_msla`), as Naggarond's Sorceress -> Slavemaster.
  AI Sigvald too; a human player without Champions of Chaos keeps the old one. Mock-run OK (6 cases, incl. failed create).
- 2026-12-26 CONFIRMED in game by the author: the Sorcerer has the Lore of Slaanesh and can move on turn 1. Not checked
  yet: hovering the turn-1 World Events.

## Chaos_Sigvald_MOD
- 2026-12-26 (untested) New, foundation only: builder with key checks, script that logs his rank, innate skill and faction
  bundle.
- 2026-12-26 (untested) v1, lord effects (author). Own copy of Supreme Vanity (clean-copy method, as Mazdamundi): CA's
  speed +15% for marked infantry -> Speed +6 for every non-daemonic Slaanesh unit of his roster (21 units, no lords or
  heroes, Mirror Guard included); campaign movement range +10% added; Sweet Sorrow and corruption +4 kept. The game has
  no flat speed bonus, so nine hidden effects give each base-speed group the whole percentage that comes to +6 (6..18%),
  behind one text line. refcheck: only campaign_bonus_value_ids_unit_sets, a table the game doesn't ship.
- 2026-12-26 CONFIRMED in game by the author: no extra lines on the faction screen. The log shows the mod's innate skill.
- 2026-12-26 (untested) Campaign movement line: scope general_to_force_own (was ..._unseen), so it ends in "(Lord's army)".
  CONFIRMED in game by the author the same day.
