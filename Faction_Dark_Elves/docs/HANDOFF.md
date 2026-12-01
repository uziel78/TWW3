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
- **Druchii_Tech-Tree_MOD v34:** the Dark Elf tech tree (one culture-wide tree, so it also reaches the Cult until
  the Cult gets its own). Eras 1-3 reworked and many techs renamed (see `docs/TECH_TREE.md`); Era 4 still vanilla.
  Builder `build_tech_tree.py`: unit GROUPS of small disjoint per-type sets (one portrait per unit in the tooltip),
  effect kinds set / attribute / phase (poison) / ability_disable / agent / context / basic / text, `LORE` quotes
  (short descriptions), `MOUNT_BUNDLES` for mounted characters. Script `druchii_tech_tree.lua`: Druchii Slave Raids,
  City Guard, Supremacy & Treachery (Black Ark sight), Frontier Punishment Duty (Dreadlord armies' upkeep,
  watchtower sight), mounted characters. Rules for any future tech tree: `docs/ENGINE_LESSONS.md` "Tech trees";
  check builds with `tools/techcheck.py`.
- **Convent Black Staff (Cult v57 + characters pack):** Morathi can't carry it (whitelist of Sorceress / Supreme
  Sorceress types via `ancillaries_included_agent_subtypes`); the rite gift goes to the Cult's item pool.
- **Druchii_Malekith_MOD v5:** Destroyer keeps CA's Discouraged and adds "Unmade!" hits (magical attacks removed,
  ward save -15%, 15 s after the last hit); Armour of Midnight: wound recovery +3 turns (was -1) and the passive "The
  Burning King" (25% melee damage reflected, physical resistance +20%; a flat copy of CA's Blazing Body).
- **Druchii_Morathi_MOD v16**, unchanged. **Druchii_Cult-TEST_MOD v2**: any faction, every tech researched; the Cult's Quintex gets the
  Halls of Ravaging (Depraved Noble). Remove it when the author says "remove TEST script" (ask before deleting).
- **Script rule:** no character reads or changes during turn 1 except the first-tick setup itself. New character
  features start on turn 2 (or at PendingBattle).
- Tools: `tools/refcheck.py` on every pack. Builders need `tools/pylib` and `tools/schemas` (run from the masters with
  `PYTHONPATH` and `TWPACK_SCHEMA` pointing there). Build order: Cult pack, characters pack, Units pack.

## Pending in-game tests

- Tech tree (new campaign with the TEST script, which now researches every tech): confirmed so far: all techs
  researched, mounted-character bundles applied, tooltip portraits once each. Open: Dreadlord Poisoned Attacks didn't
  show on the campaign unit card (same data pattern as CA's Aspiring Champions poison; check in battle); City Guard
  when defending a settlement; Endless Toil construction cost; Frontier Punishment Duty upkeep and watchtower sight
  (from turn 2); Black Ark sight; Warlocks without Frenzy; physical resistance vs Chaos; renamed techs' names.
- Convent Black Staff: not equippable on Morathi; rite gift appears in the Cult's items.
- Depraved Noble's new backgrounds (Lothern Renegade, Prolific Fiend, Masochist): about 19% of Nobles roll one.
- Hanil-Khar tribute (turn 4 and every 4 turns, a Dark Elf player with a vassal).
- Convent Black Staff tooltip (+25% on both lines) on a Supreme Sorceress.
- Malekith: "Unmade!" on enemies Destroyer hits (magical attacks gone); "The Burning King" icon and damage reflection.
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
