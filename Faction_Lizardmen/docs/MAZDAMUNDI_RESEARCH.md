# Mazdamundi / Hexoatl: vanilla research (2026-12-18)

Read from the game's db.pack, loc and CA scripts. Values are vanilla, before any mod.

## Keys
| What | Key |
|---|---|
| Faction | `wh2_main_lzd_hexoatl` |
| Subtype | `wh2_main_lzd_lord_mazdamundi` (unit `wh2_main_lzd_cha_lord_mazdamundi_0`) |
| Faction effects bundle | `wh2_main_lord_trait_lzd_lord_mazdamundi` (faction_starting_general_effects) |
| Innate skill (lord effects) | `wh2_main_skill_innate_lzd_mazdamundi_venerated` |
| Skill node set | `wh2_main_skill_node_set_lzd_lord_mazdamundi` (54 nodes) |
| Items | `wh2_main_anc_weapon_cobra_mace_of_mazdamundi` (quest, rank 12), `wh2_main_anc_magic_standard_sunburst_standard_of_hexoatl` (quest, rank 7), mount `wh2_main_anc_mount_lzd_lord_mazdamundi_zlaaq` |

## Faction effects
- Construction cost -40% for Star Chamber buildings
- Rite cost -30%
- Diplomatic relations -20 with all non-Lizardmen factions

## Lord effects (innate "Venerated")
- Upkeep -30% for Temple Guard (his army)
- Enemy spellcasters: miscast base chance +25% (province-wide)
- Spell targeting range +50%
- Chance of Winds of Magic increasing when changing +20% (local province)

## Unique skills
- Zlaaq (mount): unlocked at **rank 17**
- Vehement Zealotry: Temple Guard recruitment -1 turn (L1, L2), ward save +5% for Temple Guard in his army (L2)
- The Ruination of Cities (rank 19, Slann line): vortex ability, 2 uses, affects siege equipment
- Slann disciplines lines (reservoir/capacity/Banishment; barrier/resistance/terror/regeneration)
- Spells: a mix of High (Soul Quench, Apotheosis, Arcane Unforging), Heavens (Roiling Skies, Curse of the Midnight
  Wind, Comet of Casandora) and Light (Net of Amyntok), plus generic Slann/lord lines (army buffs, campaign, Renowned
  & Feared, Mentor, Army of Renown)

## Items
- Cobra Mace: melee attack +15, weapon strength +12%, poison, corruption -5, +50% item steal chance
- Sunburst Standard (banner, passive aura 55 m): melee defence +10, missile resistance +10%
- No Hexoatl-specific campaign mechanic: CA scripts mention hexoatl only in intro, victory objectives and quests

## Geomantic Web
- It is CA's provincial-initiative ("commandment") system: one commandment per province, its level = the province's
  web strength (`provincial_initiative_strength_levels_tables`).
- Four Lizardmen commandments (`wh2_main_edict_lzd_alignment_of_{crafting,monuments,order,war}`, subculture
  `wh2_main_sc_lzd_lizardmen`), each with bundles _1.._5.
- Strength 1..10 exist, but strengths 5..10 all use the _5 bundle: the bonus stops at 5.
- Strength comes only from `wh2_main_effect_geomancy_building_dummy` on the Geomantic buildings in province capitals:
  Pylon (energy_3) 3, Spire (energy_4) 4, Locus (energy_5) 5. Stone Marker / Lodestone (energy_1/2, minor settlements)
  give income/recruit capacity but no strength. A node also needs a link to a node of equal or higher strength to
  run at full power (allies' capitals count as stronger links).
  Confirmed in game 2026-12-20: the shown strength is capped by the best linked neighbour (a lone Locus next to weak
  neighbours showed 2). A bonus on one province can't lift it above its best neighbour.
  Confirmed 2026-12-20 (TEST v2, strength 8 shown): web strength from effects ADDS to the buildings' value, both a
  faction bundle (faction_to_province_own) and an army bundle (force_to_province_own, the province the army is in).
  The shown strength goes past 5 (8); what levels 6..10 GIVE is still the _5 commandment bundle.
- Commandment levels 1 -> 5:
  - Crafting: building income +2..+10%, growth +10..+50, rite Spawning Sequence +1..+5%
  - Monuments: research +5..+15, construction time -1..-2, WoM reserve +1..+5/turn, WoM strengthening +10..+70%,
    Lizardmen relations up to +10
  - Order: public order +1..+5, corruption -1..-5, enemy hero success -5..-25%, siege attrition -5..-25%,
    Holy Stela uses +1..+5
  - War: recruit cost -10..-30%, recruit rank +1..+2, leadership +2..+10, weapon strength +3..+15%, Spawning Sequence
    +2..+10/turn, global recruit capacity +1 (4+), Lizardmen relations up to +10
- `provincial_initiatives_to_subculture_junctions_tables` has a `faction` column: a commandment can be given to one
  faction only (possible hook for Hexoatl-only commandments or levels).
