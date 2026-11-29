# Handoff: Faction_Dark_Elves

Last updated: 2026-11-29. Rewrite this file at the end of every session; history goes in
[MOD_HISTORY.md](MOD_HISTORY.md).

## State

- **Druchii_Cult-of-Pleasure_MOD v50.** The script is four files (`druchii_cult_core/events/recruitment/start.lua`,
  sharing one environment table; Lua allows only 200 locals per file). Confirmed in game: the split works as v39, the
  Banner of Ghrond, the game's own caps on the Cult unit copies, no doubled vanilla cards (own roster group).
  New and untested:
  - Convent Black Staff: the rite's gift (up to 6), and the corruption sorcery for non-Morathi Supreme Sorceresses
    carrying one (20% of the region's Slaanesh corruption);
  - the Banner of Ghrond's range / reload effects (v48); the Summoned Daemon Prince's armour, Perfect Vigour and card
    lines;
  - no per-army daemon limit any more (author's choice; faction caps only).
- **Druchii_Cult-Characters_MOD v32.** The Cult's **Slavemaster** (engineer tab "Slavemaster"): tree, followers,
  support-hero stats, Khaitan (v32). The Cultist is back on CA's Gates; the Cult has no High Beastmaster (disabled in
  the Cult pack).
- **Druchii_Units_MOD.** Unit attributes, plus the **vanilla Slavemaster** for every Dark Elf faction except the Cult
  (derived from the built characters pack, so build that pack first). The Bleakswords sword and the Dark Riders agility
  were removed.
- **Druchii_Morathi_MOD v16**, unchanged. **Druchii_Cult-TEST_MOD**: temporary tier 5 Quintex start (now with a Slave
  Market); remove it when the author says "remove TEST script" (ask before deleting).
- **Script rule:** no character reads or changes during turn 1 except the first-tick setup itself. New character
  features start on turn 2 (or at PendingBattle).
- Tools: `tools/refcheck.py` on every pack (all four: 0 missing; the Units pack also on its own). Builders need
  `tools/pylib` and `tools/schemas`. Build order: Cult pack, characters pack, Units pack.

## Pending in-game tests

- Slavemaster (the Cult and another Dark Elf faction): tab, Slave Pens / Slave Market recruitment, stats, Net (rank 4,
  1/2/3 uses), Khaitan aura, the Slave Pens line, the three captive followers from his skills, Ward of Khaine on the
  vanilla one.
- Convent Black Staff from the rite; its bonus on a Supreme Sorceress in a corrupted region (the "Convent Black Staff"
  bundle and log line).
- Older: Names of Power dilemmas and titles, Cult of Excess start, High Temptress, Offer to the Dark Prince log.

## Open questions / known gaps

- The Pleasure Cult temples keep CA's unused Death Hag lines (a chain copy would break the Cult's victory objective).
- Followers mostly come from CA's triggers for lords; the Slavemaster gets the Dark Elf ones by hand-over.
- Spawnmother uses physical resistance instead of health. The Dark Elf Raze is regrouped for every Dark Elf faction
  except the Cult (a Dark Elf faction added by another mod would lose Raze).

## Pick up here

Get the results of the Slavemaster and Convent Black Staff tests; adjust numbers and texts as the author asks.
