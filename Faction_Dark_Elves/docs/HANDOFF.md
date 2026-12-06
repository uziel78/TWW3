# Handoff: Faction_Dark_Elves

Last updated: 2026-12-06. Rewrite this file at the end of every session; history goes in
[MOD_HISTORY.md](MOD_HISTORY.md).

## State

- **Druchii_Tech-Tree_MOD v53** (v53: Arenas of Naggaroth also covers the Bloodwrack Shrine). Eras 1-4 reworked (tables in [TECH_TREE.md](TECH_TREE.md)); gate **Upgrade IV**
  (tier 12, 25,000 gold, needs Dread Majesty, Arenas of Naggaroth, Cult of Khaine Ascends; Black Ark growth +10 as a
  placeholder). v52: Bewitch Dragon Eggs renamed **Pit-Blooded** (vanilla effects and lore text kept; it also unlocks
  the Royal Hydra cap, a row in the Units pack). Open Era 4 slots: Placeholder 4, Black Arks, Outlaws 2 (no effects),
  Placeholder 3 (Khainite leadership only). 40 ideas for the Beasts & Plunder slots are in TECH_TREE.md.
- **Druchii_Units_MOD (2026-12-06):**
  - **Monster caps** (same mechanism as Shades): Black Dragons 4, War Hydras 6, Kharibdysses 6 per faction.
  - **Shades caps** 4 / 4 / 4 (Shades, Dual Weapons, Greatswords) per faction: `main_units.campaign_cap`, three
    vanilla rows overridden and re-copied each build. Counts every army (Black Arks too); the Cult uses the same units.
  - **Royal Hydra** (`royal_hydra.py`): War Hydra clone, model and body +20% (scale 1.44; size confirmed fine
    in game 2026-12-06), mass +50% (7,500), health +10%, melee and Fiery
    Breath damage +5% (own weapon, ability, projectile, explosion), armour +20, cost/upkeep +25% (2000 / 500). Cap 0 until
    Pit-Blooded, then 3 per faction. Recruited at the Dragon Hatchery, the Black Arks' Dragon Towers (Lokhir's too) and
    the Cult's Preyton's Pen. Joins the War Hydra's vanilla unit sets, the Dark Elf rosters, the Cult roster and the
    Names of Power beasts set. Card and description are the War Hydra's; only the name is new.
- **Druchii_Buildings_MOD (new, 2026-12-06, untested):** the Dark Elf building overhaul (`build_buildings.py`; vanilla
  rows overridden and re-copied each build). Dread Manse (`wh2_main_def_coldones_1`): settlement tier 4 -> 3, public order
  +3 -> +2, recruitment slot +1 overridden to 0 (check whether the tooltip shows "+0"). v2: Tower of Dark Sorcery tier 4; Towers of
  the Black Guard upkeep -10%; Harpy Roost renamed Manticore Caves (recruits Feral Manticores); Harpies moved to
  Torture Posts / Fighting Pits / Arena (vanilla rows re-pointed by key: check they are gone from the beasts chain).
  Must be ticked in the launcher.
- **Coven Assassin (2026-12-06, confirmed in game by the author):** the Cult's own assassin (`druchii_cult_coven_assassin`, characters pack
  section 3f; the Khainite Assassin stays permitted (start position, CRASH 12) but nothing the Cult builds unlocks him) recruited from the **Veiled Sanctum** (the Cult's House of
  Assassins copy, now tier 3; Executioner's Hall no longer buildable). One starts near Ghrond. Tree = vanilla assassin's
  (with Favour), to be reworked. Check: Cult's Eyes in place of Bound by Contract (+25 line of sight, +20 movement); Mark of Slaanesh shown, no Snipe; melee 64/36; spy tab reads "Assassins" (all Dark Elf factions); recruitment shows the Coven, not the
  Khainite one; building texts; the starting one near Ghrond. Cult-only tech changes wait for the Cult's own tree.
- **Druchii_Malekith_MOD:** Slaves to the Throne is now slave income +5% in every region while Malekith is on the map
  (scope `character_to_region_own_when_on_map`; was +15% in his province). Eternal Hatred given free (confirmed).
  Script v-latest also logs/removes CA's lord bundle if it sits on Malekith himself (`lord bundle on Malekith` lines).
- **Faction effects check:** Naggarond and Cult scripts log on load which faction bundle is present (`faction effects:`
  lines) and swap CA's out if present. Test (2026-12-06): Naggarond has only `naggarond_mod_faction_effects`.
- Earlier, unchanged: Cult-Characters (Envenomed Blades / Watchtower Veteran, Slavemaster), Har-Ganeth (Tullaris,
  Hellebron's army), Hag-Graef (Malus rite Slavemaster), Magic-Items v2, Naggarond (army, Slavemaster, Scourge).
- **Druchii_Cult-TEST_MOD:** still in. Remove only when the author says "remove TEST script" (ask first). 2026-12-06: it also unlocks every rite, counts the legendary quests as done and hides the RoR popups (untested).
- **Script rule:** no character reads or changes during turn 1 except first-tick setup patterns that already work.
- **Build order:** Magic-Items, Cult, characters, Units, then Cult (and characters) again when the Units pack changes:
  the Cult reads its land units and asserts the Royal Hydra is in it. Cult and Characters packs need the Units pack
  enabled (Royal Hydra references).
- Tools: `tools/refcheck.py`, `tools/techcheck.py`, `tools/startpos_armies.py`. `twpack.py` cannot read some files in
  `variants.pack` (newer compression: "Corrupt input data"); use RPFM for model/texture files.
- Not committed to git this session: run `bash tools/sync_from_masters.sh`, review, commit (repo masters are in sync).

## Pending in-game tests

- Royal Hydra: locked before Pit-Blooded, then x/3 on the card; +20% size visible; stats, cost 2000 / upkeep 500;
  offered at the Dragon Hatchery / Dragon Tower / Preyton's Pen; War Hydra skill and tech bonuses reach it.
- Monster caps 4 / 6 / 6 (Black Dragon, War Hydra, Kharibdyss); Arenas lines on the Bloodwrack Shrine.
- Shades caps 4 / 4 / 4 (Naggarond and the Cult); Pit-Blooded's name in the tree.
- Malekith: slave income +5% in every region, gone while wounded.
- Logs after a load: `lord bundle on Malekith` (druchii_malekith_log.txt), `faction effects:` (Cult log).
- Older: Tullaris re-equip; Hellebron's army and preview; Upgrade IV row and unlock; Arenas lines on Medusas and
  Dragons; Dreadspears' Defensive Stance off away from lords/heroes; Envenomed Blades / Watchtower Veteran; Eyes of the
  Dark Convent relations; Cold Ones upkeep -10%; City Guard, Endless Toil, Frontier Punishment Duty, Black Ark sight,
  Hanil-Khar tribute, Depraved Noble backgrounds, Names of Power dilemmas.

## Open questions / known gaps

- **Malekith's "+50% Allegiance" text** still shows on his character panel in game (author: the effect is gone, the
  text remains). Only source: CA's `wh2_main_lord_trait_malekith`; the faction doesn't have it, no mod/script applies
  it, startpos files don't bake it. Not the background-skill tooltip, not the unit-card panel's lists. Next: a screenshot
  (which panel element), then hide it (copy of CA's panel twui, masters only) or neutralise the vanilla bundle's rows.
- **Royal Hydra recolour** (red head scales): needs a recoloured copy of `def_war_hydra_01_base_colour.dds`, own
  material + wsmodel + variantmeshdefinition, and the variant row pointed at it (CA's Chill of Sontar does the same).
  Check first whether the `_mask` texture tints those scales. CA-asset copies stay in the masters, not in the repo.
- Era 4: effects for Placeholder 4, Black Arks, Outlaws 2, Upgrade IV; Placeholder 3 name.
- Dreadlord sword upgrade (Armour Destruction suggested), not built. The First Draich's icon may be missing.
- Kouran legendary hero: on hold. CRASH 10's root cause is still unknown (avoided).

## Pick up here

Test the Royal Hydra, Shades caps and Malekith on a new campaign; get the screenshot of the "+50% Allegiance" text; then
the author picks Era 4 Beasts & Plunder effects from TECH_TREE.md.
