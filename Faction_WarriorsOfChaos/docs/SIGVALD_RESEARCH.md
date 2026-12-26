# Sigvald / The Decadent Host: vanilla research (2026-12-26)

Read from the game's db.pack, loc, CA scripts and the Immortal Empires startpos (game 9.0). Values are vanilla, before
any mod.

## Keys
| What | Key |
|---|---|
| Faction | `wh3_dlc20_chs_sigvald` ("The Decadent Host"), subculture `wh_main_sc_chs_chaos` |
| Subtype | `wh_dlc01_chs_prince_sigvald` (unit `wh_dlc01_chs_cha_prince_sigvald_the_magnificent`) |
| Faction effects bundle | `wh_main_lord_trait_chs_prince_sigvald_the_magnificent` (faction_starting_general_effects; his only) |
| Innate skill (lord effects) | `wh_main_skill_innate_chs_prince_sigvald_the_magnificent`, "Supreme Vanity" |
| Innate node | `wh_main_skill_node_chs_sigvald_innate_01` (the only node with that skill) |
| Skill node set | `wh_main_skill_node_set_chs_sigvald` (51 nodes) |
| Items | `wh_main_anc_armour_auric_armour`, `wh_main_anc_weapon_sliverslash` (both quest battles) |
| Campaign feature group | `wh3_dlc20_feature_sigvald` |
| DLC | subtype owned through `wh1_chaos` |

Immortal Empires only: he has no army in the Realm of Chaos startpos.

## Starting army
Chaos Warriors x4, Chaos Marauders x2, Chaos Chariot, Hellstriders of Slaanesh (Hellscourges), Spawn of Slaanesh.
The infantry and the chariot are the plain versions, without the Mark of Slaanesh.

## Faction effects
- Can Seduce units; applies and benefits from Seductive Influence and Gifts of Slaanesh
- Maximum active gifts +1 and Souls cost -25% for Gifts of Slaanesh
- Vassals gain Immune to Psychology and spread Slaanesh corruption
- Army ability Sweet Sorrow

Several of the effect keys are CA's Azazel ones (`..._azazel_..._dummy`): Sigvald largely shares Azazel's kit.

## Lord effects (innate "Supreme Vanity")
- Speed +15% for Marauders, Chaos Warriors and Chosen of Slaanesh in his army
- Army ability Sweet Sorrow
- Slaanesh corruption +4 in the province

## Unique skills
| Skill | Effects |
|---|---|
| Favoured Son (rank 7) | Marked mortal infantry: armour-piercing damage +4, melee attack +5; Soporific Musk attacks for him |
| Marked by Slaanesh (rank 11) | Marked mortal infantry: melee defence +5; Slaanesh Authority +1; relations +40 with Slaaneshi factions |
| Egomaniacal (rank 11) | Vassal tribute +50% |
| Self-Obsessed | His melee attack +6, melee defence +6, missile block +15% |
| Stylish | Army melee defence +6, physical resistance 5% |
| Driven by Lust | Slaanesh units' experience +15%; post-battle loot and razing income +15% |
| Born to Serve | Expendable for all non-character units; army ability Fascination; hero cost -10%, success +10% |
| Unworthy | Daemonic (20) for him; Slaanesh Authority +2; Fiendish Musk |

The rest of the tree is shared with other Chaos lords. He has no mount skill.

## Items and stats
- Auric Armour: armour +6, healing cap +50%, Immune to Contact Effects, Slaanesh Authority +1, its own passive
- Sliverslash: melee attack +8, weapon strength +8%, magical attacks, Slaanesh corruption +5, post-battle loot +10%,
  Slaanesh Authority +1, its own ability
- On foot: melee attack 70, melee defence 60, charge bonus 45, armour 110, leadership 100, weapon damage 340 + 180
  armour-piercing. Abilities: Paragon of Excess, Mortal Blow, Slippery.

## CA scripts
- `victory_objectives_config.lua`: short victory = Sliverslash battle, seduce 20 units, 5,000 Souls to Slaanesh, 2
  vassals, a tier 4 Dark Fortress; long = 8 Dark Fortresses, 15,000 Souls, 50 seduced units, 4 vassals.
- `wh3_dlc20_campaign_chs_eye_of_the_gods.lua`: own Eye of the Gods entry (Slaanesh).
- `wh3_main_legendary_characters.lua`: he can get Styrkaar.
- `wh3_dlc29_archaon_subjugation.lua`: he can be subjugated by Archaon.

## Notes for the design
- **His lord effects miss his own starting infantry.** The speed bonus, and the infantry lines of Favoured Son and Marked
  by Slaanesh, only reach units with the Mark of Slaanesh; he starts with none of those.
  (Chaos_Decadent-Host_MOD v1 changes this.)
- The marked Warriors, Marauders and Chariots (`wh3_dlc20_chs_*_msla`) belong to Champions of Chaos
  (`wh3_dlc20_champions`), but `wh3_dlc20_chs_inf_chaos_warriors_msla_hellscourges` is core Warriors of Chaos content.
  `wh3_dlc27_chs_inf_chaos_warriors_msla_hellscourges` is Norsca's copy and not in his roster.
- Units shared with N'Kari (Faction_Slaanesh) are CA's own; a change to them would reach both factions.

## Ideas (NOT decided; for the author)
1. Starting army with the Mark of Slaanesh: DONE (Chaos_Decadent-Host_MOD v1, 2026-12-26).
2. Sigvald: a stronger identity than Azazel's, around vanity (duelling, mirrors, adoration).
3. Faction: vassals as his admirers, building on the existing vassal and seduction effects.

## Gifts of Chaos: Sigvald vs Azazel (checked 2026-12-26, game 9.0.5)
The author reported that Sigvald could not get some gift units (Daemonettes) that Azazel gets. No difference found in the
game data; not tested in game.
- Gifts are faction initiatives. `faction_initiative_sets_tables` gives both factions the same two sets,
  `wh3_dlc20_faction_initiative_set_chs_slaanesh` and `..._undivided` (12 gifts each, 24 in total).
- Unit gifts pay into `wh3_dlc20_coc_faction_pool` (`campaign_payload_to_initiative_junctions` ->
  `campaign_payload_unit_components` -> `mercenary_unit_groups` -> `mercenary_pool_to_groups_junctions`). All 13 gift
  units are in both factions' pools, and both use the military group `wh3_dlc20_group_chs_azazel`.
- The startpos stores the pools too: same entries and values for both, in CA's and in Mixu's startpos.
- Same gift slots (faction bundle +1 Slaanesh slot, same technologies). Sigvald's Slaanesh gifts cost 25% less.
- Daemonettes: gift "Joyous Degradation", tier 1, 1 unit every 3 turns, pool cap 4.
