# Handoff: Faction_Dark_Elves

Last updated: 2026-12-02. Rewrite this file at the end of every session; history goes in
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
- **Druchii_Units_MOD.** Unit attributes and base-unit changes (2026-12-02: Doomfire Warlocks and Slaanesh's
  Harvesters get Stalk; Bleakswords' shields 55% -> 65% missile block, which the Cult's Bleakswords copy picks up),
  plus the **vanilla Slavemaster** for every Dark Elf faction except the Cult (derived from the built characters pack,
  so build that pack first). Rebuilt 2026-12-02.
- **Slavemaster (both versions, 2026-12-02):** Hunter's Trap (copy of Wulfhart's: ground-targeted, every enemy within
  35 m held in place for 22 s; 1 use, +1 at skill levels 2 and 3) replaces Slaver's Net (keys still say slavers_net);
  Feasting on Fear (CA's Keeper of Secrets passive) at line 3, tier 10.
- **Druchii_Naggarond_MOD:** the Scourge of Khaine starts as Naggarond's vassal (`naggarond_faction_mod.lua` section 4,
  data from `build_naggarond_vassals.py`): relations +75 both ways, trade agreement, Allegiance +66 both ways,
  Nocrusith -1 Corsairs (Handbows) / +1 Black Guard / +2 Darkshards (Shields), level 6, his units rank 1-4, Phoenix Gate
  at tier 2. Every step confirmed in the log on a new campaign; in-game values not yet looked at.
- **Druchii_Hanil-Khar_MOD v1** (new): vassal tribute for human Dark Elf players; untested (a human Naggarond now has
  a vassal from turn 1, so it pays out).
- **Druchii_Tech-Tree_MOD v40:** the Dark Elf tech tree (one culture-wide tree, so it also reaches the Cult until
  the Cult gets its own). Eras 1-3 reworked and many techs renamed (see `docs/TECH_TREE.md`); Era 4 started (Society: three empty
  placeholders; Military and Beasts & Plunder vanilla). New effect kind `ability_enable` (CA abilities per unit set).
  Builder `build_tech_tree.py`: unit GROUPS of small disjoint per-type sets (one portrait per unit in the tooltip),
  effect kinds set / attribute / phase (poison) / ability_disable / agent / context / basic / text, `LORE` quotes
  (short descriptions), `MOUNT_BUNDLES` for mounted characters. Script `druchii_tech_tree.lua`: Druchii Slave Raids,
  City Guard, Supremacy & Treachery (Black Ark sight), Frontier Punishment Duty (Dreadlord armies' upkeep,
  watchtower sight), mounted characters. Rules for any future tech tree: `docs/ENGINE_LESSONS.md` "Tech trees";
  check builds with `tools/techcheck.py`.
- **Druchii_Magic-Items_MOD v1** (new, 2026-12-02): the author's pack for items of non-named Dark Elves. CA's **Black
  Staff** is upgraded there (spell intensity +25%, range +25%, barrier +200, rare, Sorceresses and Supreme Sorceresses
  only: not Morathi or Malekith) and is the Cult rite's gift again. The Cult's old "Convent Black Staff" copy stays in
  the Cult pack only for old saves (renamed "Black Staff"). The characters pack needs this pack installed.
- **Druchii_Malekith_MOD v8:** Destroyer keeps CA's Discouraged and adds "Unmade!" hits (magical attacks removed,
  ward save -15%, 15 s after the last hit); Armour of Midnight: physical resistance 35% on the item (shown in its
  tooltip), wound recovery +3 turns, passive "The Burning King" (15% melee damage reflected); his first combat skill is
  "Hotek's Armoury", his own copy of the Sea Dragon Cloak (armour +5).
- **Druchii_Morathi_MOD v16**, unchanged. **Druchii_Cult-TEST_MOD v2**: any faction, every tech researched; the Cult's Quintex gets the
  Halls of Ravaging (Depraved Noble). Remove it when the author says "remove TEST script" (ask before deleting).
- **Script rule:** no character reads or changes during turn 1 except the first-tick setup itself. New character
  features start on turn 2 (or at PendingBattle).
- Tools: `tools/refcheck.py` on every pack. Builders need `tools/pylib` and `tools/schemas` (run from the masters with
  `PYTHONPATH` and `TWPACK_SCHEMA` pointing there). Build order: Magic-Items pack, Cult pack, characters pack, Units pack (then the Cult pack again if a Units
  land-unit change must reach the Cult's unit copies).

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
- Malekith: "Unmade!" on enemies Destroyer hits (magical attacks gone); "The Burning King" reflection; armour
  tooltip 35%; Hotek's Armoury in his tree (new campaign).
- Slavemaster: Hunter's Trap and Feasting on Fear (both versions); Black Staff from the Cult rite, not usable by
  Morathi; Bleakswords 65% shield on the unit card; Warlocks Stalk; Dreadspears Defensive Stance; Soul Hunters.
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
