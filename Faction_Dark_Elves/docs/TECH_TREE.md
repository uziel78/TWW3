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

## Druchii_Tech-Tree_MOD: changes so far (Era 1)

Builder `_build_scripts/build_tech_tree.py`; the Battle as Business script parts are in
`Druchii_Tech-Tree_MOD/script/campaign/mod/druchii_tech_tree.lua`. Changes in **bold**. "Replaced" techs are new
technologies on the same node (`druchii_tech_def_*`), so test them on a new campaign. The Upgrade I gate was copied
automatically because it needs the replaced Battle as Business. Regiments of Renown follow their unit type
(The Hellebronai, The Bolt-fiends, Raven Heralds).

| Branch | Tech | RP | Effects |
|---|---|---|---|
| Gate | Choose or Die! | 400 | Slave income +3%<br>**Hushalta ("Mother's Milk"): casualty replenishment rate +2%** |
| Military | Driven by Vengeance | 400 | Melee attack +4 (core infantry, Corsairs), recruitment cost -5% (core infantry)<br>**Bleakswords Bonus vs Infantry +8** |
| | **Northern Watchtower Duty** (replaced Marching to War) | 600 | **Leadership +5 (Bleakswords, Dreadspears, Darkshards, Dark Riders, Reaper Bolt Throwers)**<br>**Bleakswords melee defence +3**<br>**Dreadspears Expert Charge Defence, Bonus vs Large +4**<br>**Darkshards range +10%**<br>**Dark Riders speed +10%; Dark Riders (Repeater Crossbows) reload time -10%** |
| | **Legacy of Nagarythe** (replaced Martial Society) | 600 | **Recruit rank +2, experience gain +20%, vigour loss reduction +15% (Dreadspears, Darkshards, Bleakswords, Black Ark Corsairs)** |
| | Ascension Through Battle | 600 | Vanilla |
| Beasts & Plunder | **Battle as Business** (replaced) | 400 | Post-battle loot +10%<br>**Flesh is Coin: casualties captured +10% for Black Ark armies (script bundle)**<br>**Slaves gained from raiding +25% (script; replaces raiding income +15%)** |
| | Chartered Piracy | 600 | Vanilla + **Corsairs armour-piercing missile damage +10%** |
| | Naval Training | 600 | Vanilla + **Seasoned Raiders: Corsairs Vanguard Deployment** |
| | **Beast-Pens of the Arks** (replaced Bloodthirsty Companions) | 600 | Harpies melee attack +5, armour-piercing +2<br>**Upkeep -10% for Harpies and Kharibdyss** |
| Society | Founded on Tyranny | 400 | Growth +10<br>**Public order +1** |
| | Revel in Suffering | 600 | Growth +15<br>**Diktats cost -5%** |
| | Continuous Slave Supply | 600 | Vanilla |
| | **Vigil of the Witch King** (replaced Exploit Feuds) | 600 | **Corruption -1 per turn: Chaos Undivided, Khorne, Nurgle, Tzeentch, Skaven (Slaanesh untouched)** |

Engine notes found on the way: Vanguard is the unit attribute `guerrilla_deploy`; no unit-group bonus for acceleration
exists; no tech scope reaches only Black Ark armies (`force_to_force_own_black_ark` works only from the Ark's own
buildings), and no effect changes raiding slaves by a percentage, so those two are scripted.
