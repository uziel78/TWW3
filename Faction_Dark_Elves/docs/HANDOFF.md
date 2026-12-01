# Handoff: Faction_Dark_Elves

Last updated: 2026-12-01. Rewrite this file at the end of every session; history goes in
[MOD_HISTORY.md](MOD_HISTORY.md).

## State

- **Druchii_Cult-of-Pleasure_MOD v56.** The script is four files (`druchii_cult_core/events/recruitment/start.lua`,
  sharing one environment table; Lua allows only 200 locals per file). Confirmed in game: the Ghrond Minor Cult (v54),
  the Banner of Ghrond, no crash at turn 3 after v56.
  - Convent Black Staff (v56): flat item effects (spell intensity +25, spell targeting range +25%, barrier +200, bound
    Black Staff); the corruption-scaled script bonus is gone (CRASH 10). The rite still gives it (up to 6).
  - `STEP_LOG = true` in `druchii_cult_events.lua` still writes step lines for Morathi's Will at the Cult's turn start;
    switch it off once the author is happy the turn-3 crash is gone for good.
- **Druchii_Cult-Characters_MOD.** The Cult's **Slavemaster** (engineer tab) and the **Depraved Noble** (the Cult's
  own Master, champion tab still named "Master" by the author's choice; vanilla Master disabled for the Cult). The
  Noble's tree is in `build_cult_characters.py` sections 3d/3e; author-confirmed in game.
- **Druchii_Units_MOD.** Unit attributes, plus the **vanilla Slavemaster** for every Dark Elf faction except the Cult
  (derived from the built characters pack, so build that pack first). Not rebuilt after the characters pack's
  `copy_character` mount fix: a rebuild would also copy the Cult Slavemaster's unused Manticore skill/item rows.
- **Druchii_Naggarond_MOD:** the Scourge of Khaine starts as Naggarond's vassal (`naggarond_faction_mod.lua` section 4,
  data from `build_naggarond_vassals.py`): relations +75 both ways, trade agreement, Allegiance +66 both ways,
  Nocrusith -1 Corsairs (Handbows) / +1 Black Guard / +2 Darkshards (Shields), level 6, his units rank 1-4, Phoenix Gate
  at tier 2. Every step confirmed in the log on a new campaign; in-game values not yet looked at.
- **Druchii_Hanil-Khar_MOD v1** (new): vassal tribute for human Dark Elf players; untested (a human Naggarond now has
  a vassal from turn 1, so it pays out).
- **Druchii_Tech-Tree_MOD v15:** the Dark Elf tech tree (one culture-wide tree, so it also reaches the Cult until
  the Cult gets its own). Eras 1 and 2 reworked (see `docs/TECH_TREE.md`); Eras 3-4 still vanilla. Builder
  `build_tech_tree.py` (`CHANGES`: 'set' adds or changes effects on the vanilla tech, 'replace' puts a new tech on the
  node and remaps gates that need it; 'set' on a remapped gate goes onto its copy; `TECH_BUILDING_EFFECTS` for
  tech-gated building effects). The script `druchii_tech_tree.lua` does Battle as Business and City Guard.
- **Convent Black Staff (Cult v57 + characters pack):** Morathi can't carry it (whitelist of Sorceress / Supreme
  Sorceress types via `ancillaries_included_agent_subtypes`); the rite gift goes to the Cult's item pool.
- **Druchii_Morathi_MOD v16**, unchanged. **Druchii_Cult-TEST_MOD v2**: any faction; the Cult's Quintex gets the Halls
  of Ravaging (Depraved Noble). Remove it when the author says "remove TEST script" (ask before deleting).
- **Script rule:** no character reads or changes during turn 1 except the first-tick setup itself. New character
  features start on turn 2 (or at PendingBattle).
- Tools: `tools/refcheck.py` on every pack. Builders need `tools/pylib` and `tools/schemas` (run from the masters with
  `PYTHONPATH` and `TWPACK_SCHEMA` pointing there). Build order: Cult pack, characters pack, Units pack.

## Pending in-game tests

- Tech tree Eras 1-2 (new campaign): Upgrade I and II unlock; Battle as Business raiding slaves line and the Black
  Ark "Flesh is Coin" bundle; City Guard when defending a settlement (log lines in `druchii_tech_tree_log.txt`;
  the garrison-army interface calls are untested); Endless Toil construction cost; Corsairs Vanguard; Shades
  Snipe; Executioner on Har Ganeth Executioners; diktats cost; Hushalta.
- Convent Black Staff: not equippable on Morathi; rite gift appears in the Cult's items.
- Depraved Noble's new backgrounds (Lothern Renegade, Prolific Fiend, Masochist): about 19% of Nobles roll one.
- Hanil-Khar tribute (turn 4 and every 4 turns, a Dark Elf player with a vassal).
- Convent Black Staff tooltip (+25% on both lines) on a Supreme Sorceress.
- Older: Names of Power dilemmas and titles, Cult of Excess start, High Temptress, Offer to the Dark Prince log.

## Open questions / known gaps

- CRASH 10's root cause is unknown: the crashing calls had succeeded on the same character one log line earlier.
  Avoiding the code path fixed it.
- The Depraved Noble's line 0 (mounts, Favour, Immortality, Mentor) was not reviewed.
- The Pleasure Cult temples keep CA's unused Death Hag lines (a chain copy would break the Cult's victory objective).
- Spawnmother uses physical resistance instead of health. The Dark Elf Raze is regrouped for every Dark Elf faction
  except the Cult (a Dark Elf faction added by another mod would lose Raze).

## Pick up here

Ask the author what's next for the Cult; optional: review the Depraved Noble's line 0, turn `STEP_LOG` off.
