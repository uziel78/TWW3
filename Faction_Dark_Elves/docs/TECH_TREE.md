# Dark Elf tech tree (vanilla)

Node set `def_mil`, shared by every Dark Elf faction (culture-wide; no faction trees). Generated from the game data
2026-11-30 for `Druchii_Tech-Tree_MOD` (builder `build_tech_tree.py`). 54 nodes, 41,500 research points in total.

- **Eras:** 4, each 3 tiers wide. Each later era opens with an **Upgrade** gate (100 RP) that needs the first tech
  of all three branches of the era before. Upgrades: Black Ark growth +3 / +5 / +8, the third also slave income +10%.
- **Branches:** Military (indents 0-2), Beasts & Plunder (3-5), Society (6-8). Keys: `wh2_main_tech_def_<era>_<branch>_<n>`
  (branch 0 = gates, 1 = Military, 2 = Beasts & Plunder, 3 = Society; n = 0 is the branch head of that era).
- **Cult of Pleasure:** two Cult-only nodes in the same places (`_slaanesh`): Festivals of Ruin (for Festivals of
  Khaine) and Endless Debauchery (for Blood & Death), Slaanesh corruption +1 instead of corruption -1.
- Every unit effect is faction-wide (`faction_to_force_own_unseen`), so it reaches every army.

## Era 1 (tiers 0-2)

**Choose or Die!** (400 RP, `0_0_0`): Income from slaves: +3%

### Military

| Tech | RP | Key | Effects |
|---|---|---|---|
| Driven by Vengeance | 400 | `0_1_0` | Melee attack: +4 for Dreadspears, Bleakswords, Black Ark Corsairs and Darkshards units<br>Recruitment cost: -5% for Dreadspears, Darkshards and Bleakswords units |
| Marching to War | 600 | `0_1_1` | Speed: +10% for Dreadspears, Darkshards, Bleakswords and Black Ark Corsairs units |
| Martial Society | 600 | `0_1_2` | Recruit rank: +2 for Dreadspears, Darkshards and Bleakswords units |
| Ascension Through Battle | 600 | `0_1_3` | Leadership: +5 for Dreadspears, Bleakswords, Darkshards, Black Ark Corsairs and Dark Riders units |

### Beasts & Plunder

| Tech | RP | Key | Effects |
|---|---|---|---|
| Battle as Business | 400 | `0_2_0` | Income from post-battle loot: +10%<br>Income from raiding: +15% |
| Chartered Piracy | 600 | `0_2_1` | Upkeep: -5% for Black Ark Corsairs units<br>Income from sacking settlements: +20% |
| Naval Training | 600 | `0_2_2` | Melee attack: +4 when fighting at sea<br>Recruit rank: +2 for Black Ark Corsairs, Shades and Dark Riders units |
| Bloodthirsty Companions | 600 | `0_2_3` | Armour-piercing weapon damage: +2 for Harpies units<br>Melee attack: +5 for Harpies units |

### Society

| Tech | RP | Key | Effects |
|---|---|---|---|
| Founded on Tyranny | 400 | `0_3_0` | Growth: +10 |
| Revel in Suffering | 600 | `0_3_1` | Growth: +15 |
| Continuous Slave Supply | 600 | `0_3_2` | Income from Ports: +5%<br>Casualties captured post-battle: +15% |
| Exploit Feuds | 600 | `0_3_3` | Public order: +1 |

## Era 2 (tiers 3-5)

**Upgrade I** (100 RP, `1_0_0`): Black Ark growth: +3 (cumulative) — needs 0_1_0, 0_2_0, 0_3_0

### Military

| Tech | RP | Key | Effects |
|---|---|---|---|
| Forged to Kill | 600 | `1_1_0` | Missile strength: +10% for Darkshards and Black Ark Corsairs units<br>Weapon strength: +10% for Dreadspears, Darkshards, Bleakswords and Black Ark Corsairs units |
| Bolt Cartridges | 800 | `1_1_1` | Ammunition: +25% for Reaper Bolt Thrower and Scourgerunner Chariot units<br>Missile strength: +10% for Reaper Bolt Thrower and Scourgerunner Chariot units<br>Reload time reduction: +10% for Reaper Bolt Thrower and Scourgerunner Chariot units |
| Hit & Run | 800 | `1_1_2` | Reload time reduction: +10% for Shades and Dark Riders units<br>Speed: +10% for Shades, Dark Riders and Doomfire Warlock units<br>Weapon strength: +10% for Shades, Dark Riders and Doomfire Warlock units |
| Reworked Crossbows | 800 | `1_1_3` | Ammunition: +20% for Darkshards, Black Ark Corsairs, Shades and Dark Riders units<br>Range: +15% for Darkshards, Black Ark Corsairs, Shades and Dark Riders units |

### Beasts & Plunder

| Tech | RP | Key | Effects |
|---|---|---|---|
| Broken by the Lash | 600 | `1_2_0` | Speed: +10% for Cold One Knights, Cold One Dread Knights and Cold One Chariot units |
| Sadistic Handlers | 800 | `1_2_1` | Speed: +10% for Harpies, War Hydra and Kharibdyss units |
| Dominating the Beasts | 800 | `1_2_2` | Recruit rank: +2 for Harpies, War Hydra and Kharibdyss units |
| Daylight Denied | 800 | `1_2_3` | Income from slaves: +3%<br>Income from Iron Mines, Gold Mines and Stone Quarries: +15% |

### Society

| Tech | RP | Key | Effects |
|---|---|---|---|
| Tempered in Blood | 600 | `1_3_0` | Income from slaves: +3% |
| Temple Training Grounds | 800 | `1_3_1` | Recruit rank: +2 for Witch Elves and Sisters of Slaughter units |
| Purge the Weak | 800 | `1_3_2` | Income from Province Capital/Settlement buildings: +10% |
| Festivals of Khaine | 800 | `1_3_3` | Ward save: +5% for Witch Elves and Sisters of Slaughter units<br>Corruption: -1 |
| Festivals of Ruin *(Cult only)* | 600 | `1_3_3_slaanesh` | Ward save: +5% for Witch Elves and Sisters of Slaughter units<br>Slaanesh corruption: +1 |

## Era 3 (tiers 6-8)

**Upgrade II** (100 RP, `2_0_0`): Black Ark growth: +5 (cumulative) — needs 1_1_0, 1_2_0, 1_3_0

### Military

| Tech | RP | Key | Effects |
|---|---|---|---|
| An Instrument of War | 800 | `2_1_0` | Recruit rank: +2 for Black Guard of Naggarond units<br>Recruit rank: +2 for Har Ganeth Executioners units |
| Black Iron Armour | 1000 | `2_1_1` | Armour: +10 for Dreadspears, Darkshards and Bleaksword units |
| Exotic Beast Hide Armour | 1000 | `2_1_2` | Armour: +10 for Black Ark Corsairs, Shades, Dark Riders, Doomfire Warlocks and Scourgerunner Chariot units |
| Walking in Darkness | 1000 | `2_1_3` | Speed: +10% for Witch Elves, Black Guard, Har Ganeth Executioners and Sisters of Slaughter units<br>Campaign movement range: +10% |

### Beasts & Plunder

| Tech | RP | Key | Effects |
|---|---|---|---|
| Pressed into Servitude | 800 | `2_2_0` | Local recruitment capacity: +1 |
| Recruit Convicts | 1000 | `2_2_1` | Recruitment cost: -5% for Dreadspears, Darkshards and Bleakswords units<br>Upkeep: -5% for Dreadspears, Darkshards and Bleakswords units |
| Hunt Outlaws | 1000 | `2_2_2` | Recruitment cost: -5% for Shades, Dark Riders, Doomfire Warlocks and Scourgerunner Chariot units<br>Upkeep: -5% for Shades, Dark Riders, Doomfire Warlocks and Scourgerunner Chariot units |
| Spoils of War | 1000 | `2_2_3` | Recruitment cost: -5% for Harpies, War Hydra, Bloodwrack Medusa, Kharibdyss, Black Dragon and Feral units<br>Upkeep: -5% for Harpies, War Hydra, Bloodwrack Medusa, Kharibdyss, Black Dragon and Feral units |

### Society

| Tech | RP | Key | Effects |
|---|---|---|---|
| Consumed by Rivalry | 800 | `2_3_0` | Loyalty: +2 for new recruits<br>Public order: +1 |
| Hardship & Cruelty | 1000 | `2_3_1` | Melee defence: +5 for Doomfire Warlocks units<br>Hero recruit rank: +2 for Death Hags<br>Hero recruit rank: +2 for Khainite Assassins<br>Melee defence: +5 for Lords and embedded Heroes |
| Divide & Conquer | 1000 | `2_3_2` | Diplomatic relations: +10 with Dark Elves<br>Diplomatic relations: +10 with High Elves |
| Masters of Murder | 1000 | `2_3_3` | Melee attack: +5 for Doomfire Warlocks units<br>Assassinate action: Additional 5% success chance<br>Melee attack: +5 for Lords and embedded Heroes |

## Era 4 (tiers 9-11)

**Upgrade III** (100 RP, `3_0_0`): Income from slaves: +10%; Black Ark growth: +8 (cumulative) — needs 2_1_0, 2_2_0, 2_3_0

### Military

| Tech | RP | Key | Effects |
|---|---|---|---|
| No Signs of Weakness | 1000 | `3_1_0` | Leadership: +5 for Shades, Witch Elves, Har Ganeth Executioners, Black Guard of Naggarond and Sisters of Slaughter units |
| Bloodforged Platemail | 1200 | `3_1_1` | Armour: +5 for Cold One Knights, Cold One Dread Knights and Cold One Chariot units<br>Armour: +10 for Har Ganeth Executioners and Black Guard of Naggarond units |
| Ceremonial Weapons | 1200 | `3_1_2` | Melee attack: +5 for Witch Elves, Har Ganeth Executioners and Sisters of Slaughter units<br>Weapon strength: +5% for Witch Elves, Har Ganeth Executioners and Sisters of Slaughter units |
| Serrated Blades | 1200 | `3_1_3` | Melee defence: +5 for Black Guard of Naggarond units<br>Melee defence: +5 for Cold One Knights, Cold One Dread Knights and Cold One Chariot units<br>Weapon strength: +5% for Black Guard of Naggarond units<br>Weapon strength: +5% for Cold One Knights, Cold One Dread Knights and Cold One Chariot units |

### Beasts & Plunder

| Tech | RP | Key | Effects |
|---|---|---|---|
| Under the Yoke | 1000 | `3_2_0` | Leadership: +5 for Harpies, War Hydra, Bloodwrack Medusa, Kharibdyss, Black Dragon and Feral units<br>Leadership: +5 for Cold One Knights, Cold One Dread Knights and Cold One Chariot units |
| Bewitch Dragon Eggs | 1200 | `3_2_1` | Armour: +5 for Black Dragon units<br>Weapon strength: +10% for Black Dragon units |
| Harnessed Fury | 1200 | `3_2_2` | Melee attack: +5 for War Hydra and Kharibdyss units<br>Melee defence: +5 for War Hydra and Kharibdyss units |
| Bred in Captivity | 1200 | `3_2_3` | Recruit rank: +2 for Cold One Knights, Cold One Dread Knights and Cold One Chariot units |

### Society

| Tech | RP | Key | Effects |
|---|---|---|---|
| A Life of Dread | 1000 | `3_3_0` | Income from slaves: +3%<br>Ambush success chance: +5% |
| Deadly Accountability | 1200 | `3_3_1` | Leadership: +10 for Lords and embedded Heroes<br>Lord recruit rank: +2 |
| Blood & Death | 1200 | `3_3_2` | Corruption: -1<br>Income from Province Capital/Settlement buildings: +15% |
| Endless Debauchery *(Cult only)* | 1200 | `3_3_2_slaanesh` | Slaanesh corruption: +1<br>Income from Province Capital/Settlement buildings: +15% |
| Study the Chaos Wastes | 1200 | `3_3_3` | Ward save: +10% for Doomfire Warlocks and Bloodwrack Medusa units<br>Recruit rank: +2 for Doomfire Warlocks and Bloodwrack Medusa units<br>Hero recruit rank: +2 for Sorceresses |

## Research costs (v71, author 2026-12-07)

One pass at the end of build_tech_tree.py (`HEAD_TIERS`, `CHILD_BONUS`); the RP columns in the tables below are older.
Branch heads cost half; Era 3 children +300, Era 4 children +500 (v73; the Cult's Endless Debauchery included); gates and
gold unchanged. v74 (author 2026-12-08): the three heads each gate needs (Eras 1-4) +100 more (`GATE_HEAD_BONUS`).
The Cult's Festivals of Ruin stays at CA's 600 (its Dark Elf twin Cauldrons of Blood is 800).

| Era | Gate (RP + gold) | Head | Child | Era total RP | Vanilla era total |
|---|---|---|---|---|---|
| 1 | 400 | 300 | 600 | 6,700 | 7,000 |
| 2 | 100 + 2,000 | 400 | 800 | 8,500 | 9,100 |
| 3 | 100 + 5,000 | 500 | 1,300 | 13,300 | 11,500 |
| 4 | 100 + 12,500 | 600 | 1,700 | 17,200 | 13,900 |
| 5 (TBA) | 100 + 25,000 | 600 | 2,000 (v73) | 19,900 | - |

Eras 1-4: 45,700 RP + 19,500 gold (vanilla 41,500 + 19,500).

## Cult of Pleasure's own tree (draft, author 2026-12-10)

The Cult keeps CA's tree (a faction's tree is baked into the startpos), so its techs are Cult-only nodes on the generic
nodes' spots (`faction_key` = the Cult, CA's pattern for Festivals of Ruin and Endless Debauchery). Since 2026-12-10
every Era 1-4 tech has a Cult version with its own name, quote and effects: `_build_scripts/cult_tech_tree.py`
(first draft: sorcery, luxuries and trade, heroes and diplomacy over a standing army; no Black Arks). Kept as they
are: Pit-Blooded (Druchii_Units_MOD keys the Royal Hydra cap on its key) and CA's Endless Debauchery; CA's Festivals
of Ruin keeps its values, with the ward save on the Cult's Blade Maidens and Sisters instead of CA's Witch Elves set.
Branches: indent 0-2 The Faithful, 3-5 Indulgence & Trade, 6-8 The Coven. The script features keyed on
generic techs (Druchii Slave Raids, City Guard, Frontier Punishment Duty, The Exiles, Death Night) don't run for the
Cult. Upgrade IV is copied only for its requirements. Unit lines use own sets of the Cult's units (its copies and the
Depraved Cultists, filled by the Cult pack), so the tooltips show no vanilla Witch Elves or Dreadspears cards.

| Era | Tier/indent | Cult tech | Cost | Effects |
|---|---|---|---|---|
| 1 | 0/4 | The Cult Settles | 400 | Growth: +5 |
| 1 | 1/1 | Dark Coven's Allure | 300 | Recruitment cost: -10% for Devotees of Slaanesh, Depraved Cultists, Bleakswords, Darkshards and Coven Guard units<br>Leadership: +4 for the same units (levies added 2026-12-12) |
| 1 | 1/4 | Merchants of Flesh | 300 | Income from slaves: +5%<br>Income from trade tariffs: +5% |
| 1 | 1/7 | Rites of Indulgence | 300 | Growth: +15 (was +10; swapped with Whispers in the Dark 2026-12-12)<br>Public order: +1 |
| 1 | 2/0 | Draughts of Delirious Delights | 600 | Vigour loss reduction: -15% (2026-12-12: was +15, a red penalty; CA writes it negative) for Devotees of Slaanesh, Depraved Cultists, Anointed Blade Maidens and Brides of Ecstasy units<br>Physical resistance: +6% for the same units (was leadership +5, 2026-12-12)<br>Attribute: Vanguard Deployment for Depraved Cultists units |
| 1 | 2/1 | Initiates of the Coven | 600 | Recruit rank: +2 for Devotees of Slaanesh and Depraved Cultists units<br>Speed: +6% for Devotees of Slaanesh and Depraved Cultists units (2026-12-12, was experience gain +20%)<br>Leadership: +5 for Devotees of Slaanesh and Depraved Cultists units (2026-12-12) |
| 1 | 2/2 | Levies of Ghrond | 600 | Recruitment cost: -10% for Bleakswords, Darkshards and Coven Guard units<br>Upkeep: -10% for Bleakswords, Darkshards and Coven Guard units<br>Speed: +10% for Bleakswords, Darkshards and Coven Guard units (2026-12-14) |
| 1 | 2/3 | Silks and Perfumes | 600 | Income from Resource and Crafting buildings: +10%<br>Construction cost: -10% for resource-producing buildings |
| 1 | 2/4 | Caravans of Excess | 600 | Income from trade tariffs: +10%<br>Income from Ports: +5% |
| 1 | 2/5 | Sorcerous Experiments (was Feeding the Roost) | 600 | Upkeep: -10% for Chaos Furies and Spawn of Slaanesh units<br>Recruitment cost: -5% for Chaos Furies and Spawn of Slaanesh units |
| 1 | 2/6 | Whispers in the Dark | 600 | Hero action success chance: +5%<br>Slaanesh corruption in adjacent provinces: +1 (2026-12-14; CA's `wh3_main_effect_corruption_slaanesh_adjacent_provinces`, was Slaanesh corruption +1) |
| 1 | 2/7 | The Sorceress's Pupils | 600 | Hero recruit rank: +2 for Cultists of Slaanesh<br>Ward save: +6% for Cultists of Slaanesh (first variant on the tech, `druchii_tech_set_cult_cultist_hero`; the second variant through the mount bundle `druchii_tech_bundle_mounts_cult_def_0_3_2`, 2026-12-14, so the picture shows once)<br>Slaanesh corruption: +1 from each Sorceress and Supreme Sorceress (Lore of Slaanesh): script character bundle `druchii_tech_bundle_cult_pupils_corruption` (2026-12-12; was Sorceress recruit rank +2, Winds of Magic reserve +5) |
| 1 | 2/8 | Chains of Velvet (replaced Velvet Diplomacy 2026-12-12) | 600 | Casualties captured post-battle: +10% (other Druchii: +15% Continuous Slave Supply)<br>Slaves gained from raiding: +50% (script, raiding factor; other Druchii +25% from Battle as Business) |
| 2 | 3/4 | The Verdant Covens (was The Coven Spreads) | 100 + 2000 gold | Growth: +15 (2026-12-14: +10 instead of the hero capacity +1)<br>**Coven garrisons** (2026-12-12, script, no tooltip line yet): up to +1 Depraved Cultists per settlement tier in every Cult settlement's garrison, only where the garrison has room under 20 (build_cult.py 43b)<br>**Jungle climate: no penalties** (2026-12-12, script region bundle `druchii_cult_jungle_acclimatised` cancelling CA's unsuitable-jungle bundle, build_cult.py 43c) |
| 2 | 4/1 | Blades of Ecstasy | 400 | Melee attack: +4 for Devotees of Slaanesh, Depraved Cultists, Anointed Blade Maidens and Brides of Ecstasy units<br>Weapon strength: +10% for Anointed Blade Maidens and Brides of Ecstasy units<br>Speed: +6% for Anointed Blade Maidens and Brides of Ecstasy units (2026-12-14: melee attack widened, weapon strength 5 -> 10, speed new) |
| 2 | 4/4 | Pleasure Markets | 400 | Income from Resource and Crafting buildings: +10%<br>Income from Iron, Gem and Gold Mines: +10%<br>Hero recruit rank: +2 for Depraved Nobles<br>Hero recruit rank: +2 for Slavemasters (2026-12-14) |
| 2 | 4/7 | Secrets of the Convent | 400 | Hero capacity: +1 for Cultist of Slaanesh and Druchii Anointed<br>Research rate: +12% for each Book of Nagash held by the Cult's armies (script: faction bundles `druchii_tech_bundle_cult_books_1`-`_9`, count from CA's Books of Nagash script) (2026-12-14; was Winds of Magic cost -10%, spellcaster experience +20%) |
| 2 | 5/0 | Bolts Dipped in Nectar | 800 | Ammunition: +20% for Devotees of Slaanesh (Crossbows) and Darkshards units<br>Missile strength: +10% for Devotees of Slaanesh (Crossbows) and Darkshards units |
| 2 | 5/1 | Agents of the Mother (was Masked Revellers) | 800 | Reload time reduction: +10% for Shades and Dark Riders units (CA's effect; reload 10% faster)<br>Speed: +10% for Shades and Dark Riders units (2026-12-14) |
| 2 | 5/2 | Frenzied Throng | 800 | Charge bonus: +15% for Devotees of Slaanesh and Depraved Cultists units<br>Speed: +5% for Devotees of Slaanesh and Depraved Cultists units |
| 2 | 5/3 | Daemonic Courtesans | 800 | Upkeep: -10% for Daemonettes units<br>Leadership: +5 for Daemonettes units |
| 2 | 5/4 | Sorcerous Alterations (was Spectacles of the Arena) | 800 | Melee damage reflection: +10% for Spawn of Slaanesh units (CA's Pusbags effect; 10% as CA's Thousand Claws passive)<br>Spell resistance: +25% for War Hydra units, not the Royal Hydra (2026-12-14) |
| 2 | 5/5 | Thralls of Desire | 800 | Income from slaves: +5%<br>Growth: +10 |
| 2 | 5/6 | Silken Daggers | 800 | Hero recruit rank: +2 for Coven Assassins<br>Assassinate action: Additional %n% success chance |
| 2 | 5/7 | Gilded Invitations | 800 | Diplomatic relations: +10 with High Elves<br>Income from trade tariffs: +10% |
| 2 | 5/8 | Festivals of Ruin | 600 | Ward save: +5% for Anointed Blade Maidens and Brides of Ecstasy units<br>Slaanesh corruption: +1 |
| 3 | 6/4 | The Coven Ascendant | 100 + 5000 gold | Hero capacity: +1 for Sorceresses<br>Winds of Magic power reserve capacity: +10 |
| 3 | 7/1 | Processions of Pleasure | 500 | Campaign movement range: +10%<br>Upkeep: -5% for Devotees of Slaanesh and Depraved Cultists units |
| 3 | 7/4 | Trade Princes | 500 | Income from trade tariffs: +10%<br>Income from all buildings: +5% |
| 3 | 7/7 | Seductive Diplomacy | 500 | Diplomatic relations: +5 with all factions<br>Loyalty: +1 for new recruits |
| 3 | 8/0 | Ecstatic Numbness | 1300 | Physical resistance: +5% for Devotees of Slaanesh and Depraved Cultists units<br>Melee defence: +4 for Anointed Blade Maidens and Brides of Ecstasy units |
| 3 | 8/1 | Chaos-Touched Champions | 1300 | Upkeep: -10% for Chaos Warriors of Slaanesh units<br>Leadership: +5 for Chaos Warriors of Slaanesh units |
| 3 | 8/2 | The Depraved Court | 1300 | Hero recruit rank: +2 for Depraved Nobles<br>Leadership: +5 for Lords and embedded Heroes |
| 3 | 8/3 | Eyes Among Partners | 1300 | All regions owned by factions that you have trade agreements with are visible<br>Diplomatic relations: +5 with all factions |
| 3 | 8/4 | Seekers' Chase | 1300 | Upkeep: -10% for Seekers of Slaanesh and Pleasureseekers units<br>Speed: +5% for Seekers of Slaanesh and Pleasureseekers units |
| 3 | 8/5 | Gifts for the Pens | 1300 | Upkeep: -10% for War Hydra units<br>Recruitment cost: -10% for War Hydra units (Preyton gone 2026-12-14) |
| 3 | 8/6 | Whisperers in Every Court | 1300 | Hero action success chance: +10%<br>Hero recruitment cost: -15% |
| 3 | 8/7 | Cultists of Desire | 1300 | Hero recruit rank: +2 for Cultists of Slaanesh<br>Spread Corruption action: Slaanesh corruption is increased by an additional %n<br>Slaanesh corruption: +1 |
| 3 | 8/8 | Bloodwrack Visions | 1300 | Ward save: +10% for Bloodwrack Medusa and Bloodwrack Shrine units<br>Upkeep: -10% for Bloodwrack Medusa and Bloodwrack Shrine units |
| 4 | 9/4 | Empire of Pleasure | 100 + 12500 gold | Income from all buildings: +10%<br>Slaanesh corruption: +1<br>Growth: +10 |
| 4 | 10/1 | The Anointed Host | 600 | Leadership: +5 for Devotees of Slaanesh, Depraved Cultists, Anointed Blade Maidens and Brides of Ecstasy units<br>Recruit rank: +2 for Anointed Blade Maidens and Brides of Ecstasy units |
| 4 | 10/4 | Palaces of Indulgence | 600 | Income from Resource and Crafting buildings: +15%<br>Public order: +2 |
| 4 | 10/7 | Morathi's Favour | 600 | Diplomatic relations: +15 with Dark Elves and Slaanesh<br>Hero capacity: +1 for all Heroes |
| 4 | 11/0 | Mistresses of the Convent | 1700 | Winds of Magic power reserve: +3 per turn<br>Cooldown: -10% to Lores of Slaanesh and Shadow spells<br>Winds of Magic cost: %n for Lore of Shadows and Lore of Dark Magic |
| 4 | 11/1 | Perfect Excess | 1700 | Weapon strength: +10% for Devotees of Slaanesh and Depraved Cultists units<br>Melee attack: +4 for Anointed Blade Maidens and Brides of Ecstasy units |
| 4 | 11/2 | Supreme Indulgence | 1700 | Hero recruit rank: +2<br>Melee attack: +5 for Lords and embedded Heroes<br>Melee defence: +5 for Lords and embedded Heroes |
| 4 | 11/3 | Pit-Blooded | 1700 | Armour: +5 for Black Dragon units<br>Weapon strength: +10% for Black Dragon units<br>Physical resistance: +5% for Black Dragon units<br>Recruit rank: +2 for High Beastmasters |
| 4 | 11/4 | Wealth Beyond Measure | 1700 | Income from trade tariffs: +15%<br>Income from Ports: +10% |
| 4 | 11/5 | Daemonic Hosts | 1700 | Recruit rank: +2 for Daemonettes and Seekers of Slaanesh units<br>Leadership: +5 for Daemonettes and Seekers of Slaanesh units |
| 4 | 11/6 | Sorcerous Supremacy | 1700 | Cooldown: -10% to all spells<br>Winds of Magic power reserve capacity: +10 |
| 4 | 11/7 | Endless Debauchery | 1700 | Slaanesh corruption: +1<br>Income from Province Capital/Settlement buildings: +15% |
| 4 | 11/8 | Night of a Thousand Pleasures | 1700 | Hero action success chance: +10%<br>Slaanesh corruption: +1<br>Diplomatic relations: +10 with Warriors of Chaos, Daemons of Chaos and Norsca |
| 5 | 12/4 | TBA | 100 + 25000 gold |  |

## Druchii_Tech-Tree_MOD: changes so far (Eras 1-4, v51)

Builder `_build_scripts/build_tech_tree.py`; script parts in `Druchii_Tech-Tree_MOD/script/campaign/mod/druchii_tech_tree.lua`
(Druchii Slave Raids, City Guard, Supremacy & Treachery, Frontier Punishment Duty, mounted characters). Changes in
**bold**; "(was X)" = renamed. Techs marked (replaced) are new technologies on the same node (`druchii_tech_def_*`), so
test them on a new campaign; the three era gates are copied automatically because they need replaced branch heads.
Renamed techs that keep their vanilla key get the new name through a loc override. Every changed tech has a new
tooltip quote (the short description; see `LORE` in the builder). Regiments of Renown follow their unit type.

### Era 1

| Branch | Tech | RP | Effects |
|---|---|---|---|
| Gate | **Nagarythe Reborn!** (was Choose or Die!) | 400 | Slave income +3% |
| Military | **For Nagarythe!** (was Driven by Vengeance) | 400 | Melee attack +4 (core infantry, Corsairs), recruitment cost -5% (core infantry)<br>**Bleakswords Bonus vs Infantry +8** |
| | **Northern Watchtower Rotation** (replaced Marching to War) | 600 | **Leadership +5 (Bleakswords, Dreadspears, Darkshards, Dark Riders, Reaper Bolt Throwers)**<br>**Dreadspears Defensive Stance** (CA's Jade Warrior passive: standing still, bracing up to x1.25 and armour +10; v37 replaced Expert Charge Defence and dropped the Bleakswords' melee defence +3; v49: only while a friendly lord or hero is within 40 m)<br>**Darkshards reload time -10%, ammunition +10%**<br>**Dark Riders charge +15%; Dark Riders (Repeater Crossbows) reload time -10%** |
| | **Legacy of Nagarythe** (replaced Martial Society) | 600 | **Recruit rank +2, experience gain +20%, vigour loss reduction -15% (2026-12-14: was +15, a penalty shown red; Dreadspears, Darkshards, Bleakswords, Black Ark Corsairs)** |
| | **Blooded in Battle** (was Ascension Through Battle) | 600 | Leadership +5 (core infantry, Corsairs, Dark Riders)<br>**Speed +10% (same units)** |
| Beasts & Plunder | **Druchii Slave Raids** (replaced Battle as Business) | 400 | Post-battle loot +10%<br>**Flesh is Coin: casualties captured +10% for Black Ark armies (script bundle)**<br>**Slaves gained from raiding +25% (script; replaces raiding income +15%)** |
| | **Seasoned Raiders** (was Chartered Piracy) | 600 | Vanilla + **Corsairs armour-piercing missile damage +10%** |
| | **Hakseer Cruise** (was Naval Training) | 600 | Vanilla + **Corsairs Vanguard Deployment** |
| | **Beast-Pens of the Arks** (replaced Bloodthirsty Companions) | 600 | Harpies melee attack +5, armour-piercing +2<br>**Upkeep -10% for Harpies and Kharibdyss** |
| Society | **The Witch King's Domain** (was Founded on Tyranny) | 400 | Growth +10 (vanilla) |
| | **Agony Feeds the Soul** (was Revel in Suffering) | 600 | Growth +15<br>**Diktats cost -5%** |
| | Continuous Slave Supply | 600 | Vanilla + **hero recruit rank +2 for Slavemasters** (engineer slot; the Slavemaster is in the characters pack / vanilla Dark Elf build) |
| | **Vigil of the Witch King** (replaced Exploit Feuds) | 600 | **Corruption -1 per turn: Chaos Undivided, Khorne, Nurgle, Tzeentch, Skaven (Slaanesh untouched)**<br>**Public order +1** |

### Era 2

| Branch | Tech | RP | Effects |
|---|---|---|---|
| Gate | **The Land of Chill** (was Upgrade I; copied gate) | 100 | Black Ark growth +3<br>**Hushalta ("Mother's Milk"): casualty replenishment +3%** |
| Military | **Shields and Spears!** (replaced Forged to Kill) | 600 | Missile strength +10% (Darkshards, Corsairs), weapon strength +10% (core infantry, Corsairs)<br>**Melee defence +5 (Dreadspears, Bleakswords, Darkshards (Shields))** |
| | Bolt Cartridges | 800 | Vanilla + **Reaper Bolt Throwers range +10%, recruit rank +2** |
| | **Shadows of Naggaroth** (replaced Hit & Run) | 800 | **Reload time -10% (Shades only)**; weapon strength +10% (Shades, Dark Riders, Doomfire Warlocks)<br>**Speed +10% (Shades, Doomfire Warlocks)**<br>**Shades Snipe; Doomfire Warlocks Devastating Flanker** |
| | **Rain of Death** (replaced Reworked Crossbows) | 800 | Crossbow ammo +20%, range +15%<br>**Reload time -10% (Corsairs (Handbows), Shades)** |
| Beasts & Plunder | **Har Ganeth's Finest** (replaced Broken by the Lash) | 600 | Cold Ones speed +10%<br>**Cold Ones unit mass +10%, charge bonus +15%** |
| | **Goaded Without Rest** (replaced Sadistic Handlers) | 800 | Harpies, War Hydra, Kharibdyss speed +10%<br>**Casualty replenishment +10% (War Hydra, Kharibdyss)** |
| | **Arena Trained** (replaced Dominating the Beasts) | 800 | Recruit rank +2 (Harpies, War Hydra, Kharibdyss)<br>**Experience gain +20% (same units)** |
| | **Endless Toil** (replaced Daylight Denied) | 800 | Slave income +3%, mines +15%<br>**Construction cost -5% per iron mine, marble quarry or timber mill in the province (tech-gated building effect, stacks)** |
| Society | Tempered in Blood | 600 | Slave income +3%<br>**Diktats cost -5%** |
| | **Death Night Sacrifices** (replaced Temple Training Grounds) | 800 | Recruit rank +2 (Witch Elves, Sisters)<br>**Executioner for Har Ganeth Executioners** |
| | **Culling the Unworthy** (replaced Purge the Weak) | 800 | Settlement income +10%<br>**Recruitment cost -5% (core infantry)** |
| | **Cauldrons of Blood** (replaced Festivals of Khaine) | 800 | Ward save +5% (Witch Elves, Sisters)<br>**Melee attack +4 (Witch Elves, Sisters)**; vanilla corruption -1 removed. The Cult keeps vanilla Festivals of Ruin. |
| Gate | **Dread Citadels** (was Upgrade II; copied gate) | 100 | Black Ark growth +5<br>**City Guard, when defending a settlement (script bundle): Formation Attack for Bleakswords, Darkshards, Dreadspears; ammunition +20% for Darkshards and Reaper Bolt Throwers** |

### Era 3

| Branch | Tech | RP | Effects |
|---|---|---|---|
| Military | **Druchii Warfare** (replaced An Instrument of War) | 800 | **Campaign movement range +10%, ambush success chance +5%** (vanilla Instrument of War effects moved to Towers of the Black Guard) |
| | Black Iron Armour | 1000 | Armour +10 (core infantry)<br>**Armour +5 (Cold One units, Dreadlords, Masters)** |
| | Exotic Beast Hide Armour | 1000 | **Armour +5 (was +10; Corsairs, Shades, Dark Riders)**<br>**Missile resistance +10% (Corsairs, Shades, Dark Riders, Doomfire Warlocks, Scourgerunner Chariots)** |
| | **Towers of the Black Guard** (replaced Walking in Darkness) | 1000 | **Black Guard recruit rank +2, physical resistance +5%, Unyielding Assault**<br>**Masters hero recruit rank +2** |
| Beasts & Plunder | **War Mobilization** (replaced Pressed into Servitude) | 800 | Recruitment points +1<br>**Core infantry recruitment cost -5%, upkeep -10%** |
| | **Supremacy & Treachery** (replaced Recruit Convicts) | 1000 | **Relations +10 with Dark Elves, +5 with High Elves**<br>**Black Ark armies: campaign line of sight +25% (script bundle)** |
| | **Outlaw Bounties** (replaced Hunt Outlaws) | 1000 | Shades and Dark Riders recruitment cost -5%, upkeep -5%<br>**Dark Riders recruitment cost a further -5%** |
| | **Claws of Khaine** (replaced Spoils of War) | 1000 | **Recruitment cost -5%, upkeep -5% for Harpies, War Hydra and Kharibdyss only** (vanilla also covered Black Dragons, Bloodwrack Medusas and feral monsters)<br>**War Hydra Contempt** |
| Society | **Ruthless Ambitions** (replaced Consumed by Rivalry) | 800 | **Loyalty +1** (vanilla +2, public order dropped)<br>**Melee attack +5, melee defence +5 for lords and embedded heroes** (v49: Dreadlord poison moved to the female Dreadlord skill tree, Druchii_Cult-Characters_MOD) |
| | **Frontier Punishment Duty** (replaced Hardship & Cruelty) | 1000 | **Leadership +10 for Dreadlords and embedded Masters**<br>**Physical resistance +5% against Warriors of Chaos, Daemons of Chaos (all four gods) and Norsca**<br>**Upkeep -5% for armies led by a Dreadlord (script bundle)**<br>**Campaign line of sight +50% for the northern watchtowers Dargoth, Kauark, Nagrar and Shagrath while held by the player or a vassal (script, human Dark Elf players only)** |
| | **Khainite Fervour** (replaced Divide & Conquer) | 1000 | **Recruit rank +2 for Death Hags, Khainite Assassins and Har Ganeth Executioners** (Witch Elves and Sisters already get it in Era 2)<br>**Speed +10% for the same units** |
| | **Soul Harvesters** (replaced Masters of Murder) | 1000 | **Doomfire Warlocks melee attack +5, melee defence +5**<br>**Soul Hunters** (CA's Hellstrider passive: grows with kills up to charge +10, leadership +16, ward save +10%). Vanilla Frenzy kept; Stalk is now a base attribute (Druchii_Units_MOD) |
| Gate | **Empire of Chains** (was Upgrade III; copied gate) | 100 | Slave income +10%, Black Ark growth +8 (vanilla)<br>**Settlement income +15% (moved from Blood & Death)** |

### Era 4 (v41-v51, author 2026-12-02/03)

| Branch | Tech | RP | Effects |
|---|---|---|---|
| Military | **Dread Majesty** (replaced No Signs of Weakness) | 1000 | **Leadership +5 for Shades, Black Guard and Cold One units** (one line)<br>**Cold Ones recruit rank +2** (from Bred in Captivity)<br>**Upkeep -10% for Cold One Knights, Dread Knights and Chariots** |
| | **Eyes of the Dark Convent** (replaced Bloodforged Platemail's node; vanilla Study the Chaos Wastes effects) | 1200 | Doomfire Warlocks ward save +10%, recruit rank +2; Sorceress recruit rank +2<br>**Diplomatic relations +5 with Warriors of Chaos, Daemons of Chaos (all four gods) and Norsca** (`effect_bonus_value_subculture_junctions`, `diplomatic_mod_tech`) |
| | **The Witch King's Guard** (replaced Ceremonial Weapons) | 1200 | **"The Witch King's Malice"** (own passive: Black Guard melee attack +8 while their general stands)<br>**Black Guard armour +10, melee defence +5, weapon strength +5** |
| | **Dreadlords Harnessing for War** (replaced Serrated Blades) | 1200 | Cold Ones melee defence +5, weapon strength +5, **armour +5**<br>**Recruit rank +2 for Dreadlords and Masters** (one line, `effect_bonus_value_agent_subtype_junctions`) |
| Beasts & Plunder | **Arenas of Naggaroth** (replaced Under the Yoke) | 1000 | Beasts leadership +5 (**+ own line for the Bloodwrack Shrine**, v53)<br>**Melee attack +5, melee defence +5 for War Hydra, Kharibdyss, Bloodwrack Medusas, Bloodwrack Shrine (v53) and Black Dragons** (Harnessed Fury's Hydra effects, widened) |
| | **Pit-Blooded** (Bewitch Dragon Eggs renamed, v52) | 1200 | Vanilla effects (Black Dragon armour +5, weapon strength +10%)<br>**Black Dragon physical resistance +5%** (v54)<br>**High Beastmaster recruit rank +2** (v54)<br>Unlocks the Royal Hydra cap (Units pack) |
| | **The Exiles** (replaced Harnessed Fury; v56) | 1200 | **Per Dark Riders unit in an army: campaign line of sight +5%, ambush defence +5%**<br>**Per Shades unit: ambush success +3%** (script: custom force bundle `druchii_tech_bundle_exiles`, values follow the unit count)<br>**Shades recruit rank +2** |
| | **Supremacy of the Seas** (replaced Bred in Captivity; v51 Black Arks, renamed v56; effects v57) | 1200 | **Fleetmaster recruit rank +2** (both Black Ark lord subtypes)<br>**Corsairs recruit rank +2, melee attack +5**<br>**Kharibdyss unit capacity +1 per Black Ark in the faction** (script: custom faction bundle `druchii_tech_bundle_supremacy_of_the_seas`, value = Black Arks; a lost Ark counts from the next turn start) |
| Society | **Cult of Khaine Ascends** (replaced A Life of Dread) | 1000 | Executioners melee attack +5, weapon strength +5<br>**Khainite units leadership +5** (v66, back from Placeholder 3)<br>(v74: slave cost -33% and other rites +5 cooldown moved to Death Night Cometh!) |
| | **Bloodforged Platemail** (replaced Deadly Accountability's node) | 1200 | **Executioners armour +10**<br>**Executioners Perfect Vigour** (v59; replaced speed +10% from v58)<br>**Executioners missile resistance +15%** (v58) |
| | **Brides of Khaine** (v68; was Placeholder 3, replaced Blood & Death) | 1200 | Death Hags recruit rank +2 (v67, CA's effects)<br>**While Sacrifice to Khaine is active** (script bundle `druchii_tech_bundle_khaine_rite_charge`, same mechanism as Death Night Cometh!): charge bonus +20% and armour-piercing weapon damage +20% (v69, AP part only) for Witch Elves, Sisters of Slaughter, every Death Hag and every Crone Hellebron (mounted too) (v66: the Khainite leadership went to Cult of Khaine Ascends). The Cult's Endless Debauchery node stays vanilla. |
| | **Death Night Cometh!** (v64; was Outlaws 2, Study the Chaos Wastes' node) | 1200 | Khainite Assassins recruit rank +2 (CA's effects, as Khainite Fervour)<br>**While Sacrifice to Khaine is active** (script bundle `druchii_tech_bundle_death_night_cometh`, on while CA's rite bundle `wh2_main_ritual_def_khaine` is on; checked at turn start, after any rite, after the research): Khainite Assassin hero action success chance +20% (CA's effect, all the faction's spies), Stalk for Witch Elves (CA set `def_witchelves`: Witch Elves + Sisters of the Singing Doom), the on-foot Death Hag and the on-foot Crone Hellebron (v65)<br>**Sacrifice to Khaine slave cost -33%** (v58, own effect key so it adds to Hellebron's and other CA cost effects) and **every other rite +5 turns cooldown** (`effect_bonus_value_ritual_junctions`): v74 (author 2026-12-08), moved here from Cult of Khaine Ascends |
| Gate | **Era 5 (placeholder)** (was Upgrade IV; node `druchii_tech_def_4_0_0`, tier 12) | 100 + 25,000 gold | **No effects yet** (v60: Black Ark growth +10 placeholder removed)<br>Needs Dread Majesty, Arenas of Naggaroth, Cult of Khaine Ascends<br>**Locked by script unless the faction holds Lothern** (capital of Eataine; `cm:lock_technology`, red lock reason; checked at first tick, turn start and when Lothern changes hands; stays researched if Lothern is lost later) |

### Era 5 (v61, placeholders)

**v63 (author 2026-12-07): every Era 5 name and text is "TBA", and the gate is locked for every faction**; v72: all
twelve techs below it are locked too, each with the same lock reason (lock reason
"TBA: not available yet"; `ERA5_CLOSED = true` in druchii_tech_tree.lua; set it to false to bring back the Lothern lock).

Three branches of four techs under the Lothern gate, laid out as Era 4 three tiers lower (heads tier 13 at indents
1/4/7, children tier 14 at indents 0-8; arrows gate -> heads -> children). Icons copied from the matching Era 4 tech.
Names and lore are placeholders, **no effects**. Only the gate is script-locked: once researched, losing Lothern does
not lock the branches.

| Branch | Head (1,200 RP) | Children (1,400 RP each) |
|---|---|---|
| Military | `druchii_tech_def_4_1_0` | `druchii_tech_def_4_1_1` .. `_4_1_3` |
| Beasts & Plunder | `druchii_tech_def_4_2_0` | `druchii_tech_def_4_2_1` .. `_4_2_3` |
| Society | `druchii_tech_def_4_3_0` | `druchii_tech_def_4_3_1` .. `_4_3_3` |

Ideas offered for the open slots (2026-12-03, not built): Bewitch Dragon Eggs + High Beastmaster rank, "Gaze of the
Bloodwrack" (Medusas/Shrine), "Spoils of the Black Arks" (sack/raid income, Black Ark upkeep), "Death Night" (Witch
Elves/Sisters charge, Death Hag rank), "The Unseen Blade" (Khainite Assassins).

Ideas for Era 4 Beasts & Plunder (offered 2026-12-06, author to pick; not built):
- *Arenas of Naggaroth (additions):* Pit-Blooded XP gain for monsters; Kharibdyss Causes Terror; Hydra/Kharibdyss/Medusa
  upkeep -10%; Blood-Maddened passive (melee attack below 50% health); monster health +5%; High Beastmaster rank +2;
  charge +10 for Cold Ones and monsters; slaves after battles won with monsters; monster recruit cost -10%; Crowd's
  Fury (melee attack +10% for 3 turns after a won battle).
- *Pit-Blooded (ex Bewitch Dragon Eggs):* Black Dragon health +10%; breath damage/cooldown; Dragonfear aura; Black
  Dragon rank +2; upkeep -15%; lords/heroes on Black Dragons leadership + ward (mount bundles); armour-piercing +15%;
  Dragon + Harpy speed +10%; Black Dragons one building tier earlier; gold when a Black Dragon unit wins.
- *Placeholder 4 (plunder):* sacking income +20%; item drop chance; Gaze of the Bloodwrack (Medusa ward/petrify,
  Shrine rank); Harpy line of sight; Flesh is Coin for all armies; loot +10% in coastal/sea battles; slaves from
  occupying; monster building cost -15%; gold for wounded enemy lords/heroes; excess-slave order penalty lower.
- *Black Arks:* Black Ark growth +5; Corsairs rank +2 and melee attack +5; Fleetmaster rank +2; sea movement +10%;
  +1 recruit slot for Black Arks; casualties captured +10% (Black Arks); Black Ark upkeep -10%; bombardment cooldown
  -20%; replenishment +10% at sea/coast; raiding income for Black Arks.

**Mounted characters:** tech effects on Dreadlords, Masters and Death Hags name only the variant on foot (one card per
character in the tooltip). The other mounts get the same bonus from a force bundle (`druchii_tech_bundle_mounts_<tech>`)
that the script puts on every army of a faction with the tech (Frontier Punishment Duty, Khainite Fervour, Black Iron
Armour), at turn start and (v48) on every army raised during the turn.

### Engine notes found on the way

General tech-tree rules (tooltip portraits, lore text, effect recipes, what needs a script) are in
`docs/ENGINE_LESSONS.md`, section "Tech trees"; check every build with `tools/techcheck.py <mod folder>`.

- Vanguard is the unit attribute `guerrilla_deploy`; no unit-group bonus for acceleration exists.
- No tech scope reaches only Black Ark armies (`force_to_force_own_black_ark` works only from the Ark's own buildings),
  and no effect changes raiding slaves by a percentage: both scripted.
- Building effects can be gated on a researched tech with a `building_effect_context_expressions` row
  `Owner.IsTechnologyResearched("<tech>")` (CA: HasCHDLogisticsTech). Use an own effect key when the building already
  has the same effect and scope (marble quarries' vanilla construction cost).
- Battle contexts (`battle_context_unit_attribute/ability_junctions`) have no unit-group dimension: a context-gated
  attribute hits every unit of the force. "Defending a settlement" is `fighting_force_status_theirs_besieging`. City
  Guard is therefore scripted: a force bundle applied at PendingBattle to the defending garrison and armies, then
  `cm:update_pending_battle()`, removed on BattleCompleted.
- An ability with any `enable` bonus-value junction is off until enabled (CA's Guardian has none).
- Table files get a new GUID header on every build, so git shows every rebuilt table as modified even when its rows
  are unchanged.
