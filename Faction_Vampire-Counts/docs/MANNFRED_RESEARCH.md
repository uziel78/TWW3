# Mannfred / The Drakenhof Conclave: vanilla research (2026-12-26)

Read from the game's db.pack, loc, CA scripts and the Immortal Empires startpos (game 9.0.5). Values are vanilla, before
any mod.

## Keys
| What | Key |
|---|---|
| Faction | `wh_main_vmp_vampire_counts` ("The Drakenhof Conclave"), subculture `wh_main_sc_vmp_vampire_counts` |
| Subtype | `wh_main_vmp_mannfred_von_carstein` (unit `wh_main_vmp_cha_mannfred_von_carstein_0`) |
| Faction effects bundle | `wh_main_lord_trait_vmp_mannfred_von_carstein` (faction_starting_general_effects; his only) |
| Innate skill (lord effects) | `wh_main_skill_innate_vmp_mannfred_von_carstein`, "Dark Acolyte" |
| Innate node | `wh_main_skill_node_vmp_mannfred_innate_01` (the only node with that skill) |
| Skill node set | `wh_main_skill_node_set_vmp_mannfred` (79 nodes) |
| Items | `wh_main_anc_armour_armour_of_templehof`, `wh_main_anc_weapon_sword_of_unholy_power` |
| Mounts | Barded Nightmare `..._4`, Hellsteed `..._2`, Zombie Dragon `..._3`, Dread Abyssal `wh3_dlc29_vmp_cha_mannfred_von_carstein_dread_abyssal` |

Playable in Immortal Empires. The faction also exists in the Realm of Chaos campaign, not playable there.

## Starting army
Grave Guard x2, Skeleton Warriors, Zombies x2, Black Knights x2, Dire Wolves, Vargheists. The same in CA's and Mixu's
startpos. He also starts with one hero of type `champion`; vampires_drakenhof_conclave_log.txt shows which. A second
force of 13 units in the startpos belongs to the third character, type `colonel` (looks like the garrison, not checked).

(Vampires_Drakenhof-Conclave_MOD changes the army.)

## Faction effects
- Can collect the Books of Nagash
- Unique building in Drakenhof that grows with the number of Books collected
- Faction leader is a Legendary Vampire
- Research rate +20
- Diplomatic relations +20 with Vampiric factions and Followers of Nagash

## Lord effects (innate "Dark Acolyte")
- Speed +10% for Grave Guard and Black Knights in his army
- Upkeep -25% for Grave Guard and Black Knights in his army
- Winds of Magic power reserve capacity +15
- Ability Master of the Black Arts

The speed set `wh3_dlc29_vmp_black_knights_grave_guards` holds every Grave Guard and Black Knights version, the Sternsmen
Regiment of Renown and the summoned Grave Guard. The upkeep line uses two other sets (`vmp_graveguard`,
`vmp_skeletal_cav`): the same units without the summoned Grave Guard, plus Verek's Reavers. Neither line covers Drakenhof
Templars (`wh3_dlc29_vmp_cav_drakenhof_templars`, Nagash DLC); Vampires_Mannfred_MOD adds them.

## Skills
- Only his: Loremaster, Lore of Death (rank 8): Soulblight, Fate of Bjuna and Purple Sun upgraded cost 2 Winds less, Lore
  of Death cooldown -25%; and the four mount skills.
- Shared with other vampires: Loremaster, Lore of Vampires (also Vlad's); Grave Ward (missile resistance 10%; also the
  bloodline lords'). Changing those skills in place would reach them too: use a clean copy.
- He has far fewer unique skills than Sigvald or Malekith.

## Items and stats
- Armour of Templehof: armour +10, melee defence +6, physical resistance 10%, ward save 10%, Regenerating Flesh, enemy
  hero success -10%, wound recovery -1 turn
- Sword of Unholy Power: melee attack +6, weapon strength +10%, magical attacks, its own passive, Vampiric corruption +5,
  post-battle loot +10%
- On foot: melee attack 70, melee defence 50, charge bonus 25, armour 90, leadership 80, weapon damage 310 + 170
  armour-piercing. Abilities: The Hunger, Arcane Conduit.

## CA scripts
- `victory_objectives_config.lua`: short victory = 4 Books of Nagash, 3 Bloodline Lords, the Vault of Nagash landmark, 4
  provinces turned into Vampiric Wasteland, and Khemri, the Cult of Sigmar, the Chevaliers de Lyonesse and the Host of
  Nagash destroyed; long = 9 Books, 6 Bloodline Lords, 8 provinces, Castle Drakenhof with the Malevolent Museum, and
  Sylvania (Vlad and Isabella) destroyed.
- `wh2_dlc09_books_of_nagash.lua`: one of the factions that take part in the hunt for the Books.
- `wh3_dlc29_vampire_*.lua`: bloodlines, corpses, lairs and technology, mostly shared by the whole race.
- `wh3_dlc29_nag_mortarchs.lua`: Nagash can subjugate him as a Mortarch; he then serves in Nagash's faction with the same
  subtype. Neferata and other vampires can confederate him.

## Notes for the design
- His lord effects already fit his starting army (Grave Guard x2, Black Knights x2).
- A change to his subtype or innate skill follows him if he joins Nagash or is confederated; a change to the faction
  bundle does not.

## Ideas (NOT decided; for the author)
1. More of his own skills: he has only one besides the mounts.
2. Lord effects that lean on necromancy as well as on Grave Guard and Black Knights.
3. Faction effects that grow with the Books of Nagash collected.
