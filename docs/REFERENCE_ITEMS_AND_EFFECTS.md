# Reference: Dark Elf items and WH3-era unit effects

Generated from the game data (db.pack + English loc) on 2026-12-01. Regenerate rather than hand-edit after a game
update. How to grant any of these through effects (techs, skills, items, bundles): `docs/ENGINE_LESSONS.md`,
section "Tech trees" > "Effect recipes".

## 1. Dark Elf exclusive magic items and followers

Exclusive = CA's faction set `anc_set_exclusive_dark_elves`, or usable only by Dark Elf agent subtypes
(`ancillaries_included_agent_subtypes`; the "Only for" column). Mounts left out. Banners carry their effects on the
banner (`provided_banner`), so their effect column is empty.

### Weapons (20)

| Item | Only for | Effects | Key |
|---|---|---|---|
| Blade of Ruin |  | Enables sundering attacks; Armour-piercing weapon damage: +70; Melee attack: +5 | `wh2_main_anc_weapon_blade_of_ruin` |
| Caledor's Bane |  | Bonus vs Large: +16; Charge bonus: +25 | `wh2_main_anc_weapon_caledors_bane` |
| Chillblade |  | Passive ability: "Chillblade"; Enables frostbite attacks; Bonus vs Large: +4; Enables magical attacks; Weapon strength: +5% | `wh2_main_anc_weapon_chillblade` |
| Crimson Death |  | Attribute: Causes Fear; Enables magical attacks; Weapon strength: +20% | `wh2_main_anc_weapon_crimson_death` |
| Dagger of Hotek |  | Armour-piercing weapon damage: +40; Enables magical attacks; Melee attack: +8 | `wh2_main_anc_weapon_dagger_of_hotek` |
| Deathpiercer |  | Bonus vs Infantry: +10; Charge bonus: +20 | `wh2_main_anc_weapon_deathpiercer` |
| Deathsword & The Cursed Blade | wh2_dlc10_def_crone_hellebron | Passive ability: "The Cursed Blade"; Enables magical attacks; Melee attack: +3; Melee defence: +5; Weapon strength: +10% | `wh2_dlc10_anc_weapon_deathsword_and_the_cursed_blade` |
| Destroyer | wh2_main_def_malekith | Passive ability: "Destroyer"; Attacks cause "Discouraged" effect, reducing leadership; Post battle chance of stealing a magic item: +50%; Melee attack: +12; Weapon strength: +12% | `wh2_main_anc_weapon_destroyer` |
| Heartrender & the Darksword | wh2_main_def_morathi | Passive ability: "Heartrender & the Darksword"; Slaanesh corruption: +5; Charge bonus: +30; Enables magical attacks; Melee attack: +10; Melee defence: +5; Weapon strength: +15%; : +5 | `wh2_main_anc_weapon_heartrender_and_the_darksword` |
| Heartseeker |  | Enables "Inevitable End" contact effect (prevents incoming Healing); Enables magical attacks; Melee attack: +6 | `wh2_main_anc_weapon_heartseeker` |
| Hydra Blade |  | Ability: "Hydra Blade"; Melee attack: +7 | `wh2_main_anc_weapon_hydra_blade` |
| Red Blades | wh2_dlc11_def_lokhir | Enables sundering attacks; Melee attack: +10; Weapon strength: +15%; Income from sacking settlements: +20% | `wh2_dlc11_anc_weapon_red_blades` |
| The Dagger of Souls |  | Attacks cause "Spirit Leech" effect, draining hit points | `wh2_dlc14_anc_weapon_malus_dagger_of_souls` |
| The Warpsword of Blood |  | Enables magical attacks; Weapon strength: +25% | `wh2_dlc14_anc_weapon_malus_blood_warpsword` |
| The Warpsword of Death |  | Bonus vs Large: +20; Weapon strength: +15% | `wh2_dlc14_anc_weapon_malus_death_warpsword` |
| The Warpsword of Khaine | wh2_dlc14_def_malus_darkblade | Passive ability: "The Warpsword of Khaine"; Melee attack: +10; Weapon strength: +15%; Ambush defence chance: +40% | `wh2_dlc14_anc_weapon_warpsword_of_khaine` |
| The Warpsword of Slaughter |  | Bonus vs Infantry: +20; Weapon strength: +15% | `wh2_dlc14_anc_weapon_malus_slaugher_warpsword` |
| Venom Sword |  | Attacks cause "Slow Death" effect, draining hit points; Bonus vs Infantry: +6; Weapon strength: +6% | `wh2_main_anc_weapon_venom_sword` |
| Web of Shadows |  | Ability: "Web of Shadows"; Enables magical attacks | `wh2_main_anc_weapon_web_of_shadows` |
| Whip of Agony | wh2_twa03_def_rakarth | Attacks cause "Discouraged" effect, reducing leadership; Ability: "Whip of Agony"; Melee attack: +8; Weapon strength: +12%; Campaign movement range: +10% | `wh2_twa03_anc_weapon_whip_of_agony` |

### Armour (8)

| Item | Only for | Effects | Key |
|---|---|---|---|
| Armour of Darkness |  | Attribute: 360 Missile Block; Armour: +20; Missile block chance: +20% | `wh2_main_anc_armour_armour_of_darkness` |
| Armour of Eternal Servitude |  | Passive ability: "Regeneration"; Battle healing cap: +10%; Armour: +15; Ward save: +10% | `wh2_main_anc_armour_armour_of_eternal_servitude` |
| Armour of Living Death |  | Passive ability: "The Hunger"; Armour: +15; Leadership: -7; Melee defence: +6; Ward save: +10% | `wh2_main_anc_armour_armour_of_living_death` |
| Armour of Midnight | wh2_main_def_malekith | Armour: +12; Melee defence: +6; Physical resistance: 20%; Wound recovery time: -1 turns | `wh2_main_anc_armour_armour_of_midnight` |
| Beast Armour of Karond Kar | wh2_twa03_def_rakarth | Cooldown: -25% to "Whiplash"; Passive ability: "Beast Armour of Karond Kar"; Armour: +15; Leadership aura size: +25% | `wh2_twa03_anc_armour_beast_armour_of_karond_kar` |
| Cloak of Hag Graef |  | Armour: +10; Missile resistance: 10% | `wh2_main_anc_armour_cloak_of_hag_graef` |
| Helm of the Kraken | wh2_dlc11_def_lokhir | Passive ability: "Helm of the Kraken"; Attribute: Causes Terror; Armour: +15 | `wh2_main_anc_armour_helm_of_the_kraken` |
| Shield of Ghrond |  | Passive ability: "Shield of Ghrond"; Armour: +15; Melee defence: +6 | `wh2_main_anc_armour_shield_of_ghrond` |

### Talismans (10)

| Item | Only for | Effects | Key |
|---|---|---|---|
| Amber Amulet | wh2_main_def_morathi | Passive ability: "Regeneration"; Enemy Hero action success chance: -10%; Ward save: +20%; Wound recovery time: -2 turns; Casualty replenishment rate: +3% | `wh2_main_anc_talisman_amber_amulet` |
| Amulet of Dark Fire | wh2_dlc10_def_crone_hellebron | Passive ability: "Amulet of Dark Fire"; Enemy Hero action success chance: -10%; Ward save: +15% | `wh2_dlc10_anc_talisman_amulet_of_dark_fire` |
| Amulet of Defiance |  | Physical resistance: 25% | `wh2_dlc14_anc_talisman_malus_amulet_of_defiance` |
| Crown of Black Iron |  | Character's aura leadership effect: +5; Leadership aura size: +25%; Spell resistance: 10%; Ward save: +5% | `wh2_main_anc_talisman_crown_of_black_iron` |
| Deathmask |  | Attribute: Causes Fear; Attribute: Causes Terror; Physical resistance: 10% | `wh2_main_anc_talisman_deathmask` |
| Idol of Darkness |  | Passive ability: "Idol of Darkness"; Speed: +20% | `wh2_dlc14_anc_talisman_malus_idol_of_darkness` |
| Pearl of Infinite Bleakness |  | Ability: "Pearl of Infinite Bleakness"; Attribute: Contempt; Character's aura leadership effect: +5 | `wh2_main_anc_talisman_pearl_of_infinite_blackness` |
| Ring of Darkness |  | Melee defence: +7; Missile resistance: 15% | `wh2_main_anc_talisman_ring_of_darkness` |
| Ring of Hotek |  | Passive ability: "Ring of Hotek"; Spell resistance: 30% | `wh2_main_anc_talisman_ring_of_hotek` |
| The Black Amulet |  | Melee attack: +8; Physical resistance: 5%; Ward save: +5% | `wh2_main_anc_talisman_the_black_amulet` |

### Enchanted items (8)

| Item | Only for | Effects | Key |
|---|---|---|---|
| Black Dragon Egg |  | Ability: "Black Dragon Egg"; Melee attack: +7; Weapon strength: +15% | `wh2_main_anc_enchanted_item_black_dragon_egg` |
| Cloak of Twilight |  | Attribute: Stalk; Bonus vs Infantry: +10; Charge bonus: +20; Spell resistance: 15%; Missile resistance: 15% | `wh2_main_anc_enchanted_item_cloak_of_twilight` |
| Octagonal Medallion |  | Spell resistance: 20%; Ward save: +10% | `wh2_dlc14_anc_enchanted_item_malus_octagon_medallion` |
| Rubric of Dark Dimensions |  | Bound spell: "Rubric of Dark Dimensions"; Physical resistance: 5% | `wh2_main_anc_enchanted_item_rubric_of_dark_dimensions` |
| Supreme Spellshield | wh2_main_def_malekith | Passive ability: "Supreme Spellshield"; Winds of Magic cost: -2 for "Doombolt"; Winds of Magic cost: -2 for "Doombolt Upgraded"; Enemy Hero action success chance: -10%; Spell resistance: 20%; Melee defence: +8 | `wh2_main_anc_enchanted_item_supreme_spellshield` |
| The Guiding Eye |  | Ability: "The Guiding Eye"; Ambush success chance: +10% | `wh2_main_anc_enchanted_item_the_guiding_eye` |
| Warp-Gem |  | Cooldown: -20% to spells; Miscast base chance: -25% | `wh2_dlc14_anc_enchanted_item_malus_warp_gem` |
| Whip of Misery |  | Bound spell: "Whip of Misery"; Melee attack: +5 | `wh2_main_anc_enchanted_item_whip_of_agony` |

### Arcane items (6)

| Item | Only for | Effects | Key |
|---|---|---|---|
| Black Staff |  | Bound spell: "Black Staff"; Spell intensity: +10% | `wh2_main_anc_arcane_item_black_staff` |
| Circlet of Iron | wh2_main_def_malekith | Passive ability: "Circlet of Iron"; Spell number of uses: +2 for "Power of Darkness"; Winds of Magic cost: -2 for "Power of Darkness"; Corruption: -5; Magic item drop chance from battle: +5%; Armour: +5 | `wh2_main_anc_arcane_item_circlet_of_iron` |
| Darkstar Cloak |  | Passive ability: "Darkstar Cloak"; Attribute: Stalk | `wh2_main_anc_arcane_item_darkstar_cloak` |
| Scroll of Black Horror |  | Bound spell: "Arnzipal's Black Horror"; Attribute: Causes Fear; Attribute: Causes Terror | `wh2_dlc10_anc_arcane_item_scroll_of_arnizipals_black_horror` |
| Tome of Furion |  | Bound spell: "Tome of Furion"; Targeting range: +10% for spells | `wh2_main_anc_arcane_item_tome_of_furion` |
| Wand of the Kharaidon | wh2_main_def_morathi | Cooldown: -15% to spells; Bound spell: "Wand of the Kharaidon"; Winds of Magic cost: -2 for "Soulstealer"; Winds of Magic power reserve capacity: +10; Magic item drop chance from battle: +5% | `wh2_main_anc_arcane_item_wand_of_the_kharaidon` |

### Banners (6)

| Item | Only for | Effects | Key |
|---|---|---|---|
| Banner of Murder |  |  | `wh2_main_anc_magic_standard_banner_of_murder` |
| Dread Banner |  |  | `wh2_main_anc_magic_standard_dread_banner` |
| Hydra Banner |  |  | `wh2_main_anc_magic_standard_hydra_banner` |
| Sea Serpent Standard |  |  | `wh2_main_anc_magic_standard_sea_serpent_standard` |
| Standard of Hag Graef |  |  | `wh2_main_anc_magic_standard_standard_of_hag_graef` |
| The Blood Banner |  |  | `wh2_main_anc_magic_standard_the_blood_banner` |

### Followers (37)

| Item | Only for | Effects | Key |
|---|---|---|---|
| Arleth Vann |  | Melee attack: +8 during ambushes; Campaign line of sight: +15%; Ambush success chance: +15% | `wh2_dlc14_anc_follower_malus_arleth_vann` |
| Assassin's Apprentice |  | action: Additional 8% success chance | `wh2_main_anc_follower_def_apprentice_assassin` |
| Balneth Bale |  | Black Ark growth: +5 (cumulative); Melee attack: +8 when fighting at sea; Income from post-battle loot: +10% | `wh2_dlc14_anc_follower_malus_balneth_bale` |
| Black Ark Privateer |  | Slaves gained Post-battle: +50%; Income from slaves: +10%; Casualties captured post-battle: +40%; Income from post-battle loot: +25% | `wh3_dlc29_anc_follower_def_ruthless_captor` |
| Bodyguard |  | Enemy Hero action success chance: -10% | `wh2_main_anc_follower_def_bodyguard` |
| Bruglir |  |  | `wh2_dlc14_anc_follower_malus_bruglir` |
| Daemon Whisperer |  | Hero action success chance: +10% for Sorceresses; Slaanesh corruption: +5 | `wh2_main_anc_follower_def_daemon_whisperer` |
| Dark Prince's Envoy |  | Chaos Undivided corruption: +5; Campaign line of sight: +15% | `wh2_main_anc_follower_def_diplomat_slaanesh` |
| Degenerate Kettle Drummer |  | : +2 | `wh2_main_anc_follower_def_musician_drum` |
| Deviant Flautist |  | : +4 | `wh2_main_anc_follower_def_musician_flute` |
| Eldire |  | Wound recovery time: -2 turns; Leadership: +5 | `wh2_dlc14_anc_follower_malus_edlire` |
| Elfservant |  | On turn start, Lords in this character's region have a chance to gain 1 loyalty | `wh2_main_anc_follower_def_servant` |
| Engvin |  | Income from slaves: +5%; Income from raiding: +25% | `wh2_dlc14_anc_follower_malus_engvin` |
| Envoy |  | Diplomatic relations: +10 with all factions | `wh2_main_anc_follower_def_diplomat` |
| Eunuch |  | On turn start, Lords in this character's region have a chance to gain 1 loyalty | `wh2_main_anc_follower_def_harem_attendant` |
| Evil Choirmaster |  | : +6 | `wh2_main_anc_follower_def_musician_choirmaster` |
| Factor |  | Income from trade tariffs: +5% | `wh2_main_anc_follower_def_merchant` |
| Fimir Balefiend |  | Hero action success chance: +10% for Sorceresses; Post battle chance of stealing a magic item: +10% | `wh2_main_anc_follower_def_fimir_balefiend` |
| Gravedigger |  | Income from post-battle loot: +10% | `wh2_main_anc_follower_def_gravedigger` |
| Harem Keeper |  | : +4 | `wh2_main_anc_follower_def_harem_keeper` |
| Hauclir |  | Armour: +20 when defending; Melee defence: +8 when defending | `wh2_dlc14_anc_follower_malus_hauclir` |
| High Elf Slave |  | Weapon strength: +10% when fighting against High Elves; Income from all buildings: +10% | `wh2_main_anc_follower_def_slave` |
| Isilvar |  | Chaos Undivided corruption: +2; Attrition: -30% casualties suffered from all attrition; Physical resistance: 8% | `wh2_dlc14_anc_follower_malus_isilvar` |
| Nagaira |  | Winds of Magic cost: -10% for all spells | `wh2_dlc14_anc_follower_malus_nagaira` |
| Organ Merchant |  | Income from trade tariffs: +5% | `wh2_main_anc_follower_def_organ_merchant` |
| Overseer |  | Income from all buildings: +10%; Casualties captured post-battle: +15% | `wh2_main_anc_follower_def_overseer` |
| Pleasure Cultist |  | Character's aura leadership effect: +5 | `wh2_main_anc_follower_def_cultist` |
| Rhetorician |  | : +1 | `wh2_main_anc_follower_def_propagandist` |
| Silar |  |  | `wh2_dlc14_anc_follower_malus_silar` |
| Slaver |  | Slaves: 10 per turn; Casualties captured post-battle: +15% | `wh2_main_anc_follower_def_slave_trader` |
| Spirit of Hathan Gul |  |  | `wh2_dlc14_anc_follower_malus_hathan_gul` |
| Spirit of Lhunara |  |  | `wh2_dlc14_anc_follower_malus_lhunara` |
| Spirit of Lurhan |  | Enemy leadership: -10 | `wh2_dlc14_anc_follower_malus_lurhan` |
| Urial |  | Corruption: -5; Construction cost: -30% for all buildings; : +4 | `wh2_dlc14_anc_follower_malus_urial` |
| Wyrmhunter |  | Recruit rank: +1 for war beast units | `wh2_main_anc_follower_def_beastmaster` |
| Yasmir |  | On turn start, Lords in this character's region have a chance to gain 1 loyalty; Local recruitment capacity: +2 | `wh2_dlc14_anc_follower_malus_yasmir` |
| Zealot |  | Attribute: Causes Fear when fighting against High Elves | `wh2_main_anc_follower_def_fanatic` |

## 2. Unit effects added after the Dark Elves (WH3 and its DLCs)

"New" = an attribute no WH1/WH2 unit has and no WH1/WH2 effect grants, or a `wh3_`-keyed contact effect / ability.

### Attributes

| Attribute | Key | CA effect that enables it (template) | Description |
|---|---|---|---|
| Always Flying | `always_flying` | none (no CA effect yet) | This unit is always flying and cannot land. |
| Ballistic Plating | `ballistic_plating` | `wh3_dlc25_effect_attribute_enable_ballistic_plating_steam_tank` | Clad in heavy plates designed specifically to protect against projectiles, this unit is capable of deflecting even direct cannon fire! |
| Boar Cavalry | `boar_cavalry` | `wh3_dlc26_effect_attribute_grn_boars` | This unit counts as Boar Cavalry for ability targeting |
| Bound Fire Daemon | `bound_fire_daemon` | none (no CA effect yet) | Bound Fire Daemons cannot be routed, but they take damage when their is broken. Bound Fire Daemons also have: Physical Resistance Fire Resistance Fear and Terror Immunity Bound Fire Daemons are also Unbreakable whilst most of their hit points are remaining. |
| Cannot Die | `cannot_die` | none (no CA effect yet) | Entities in this unit take damage, but cannot die. |
| Contempt | `contempt` | `wh3_main_effect_attribute_enable_contempt` | Witnessing other friendly units rout will only affect this unit's leadership if they also have the Contempt attribute. |
| Disciplined | `disciplined` | none (no CA effect yet) | This unit does not suffer a leadership penalty when the Lord dies. It can also rally after routing more often. - NOT WH |
| Elemental | `elemental` | none (no CA effect yet) | Elementals cannot be routed, but take damage when their is broken. Elementals also have: Physical Resistance Fear and Terror Immunity |
| Executioner | `executor` | `wh3_dlc29_effect_attribute_executor_vlad` | A unit with Executioner will execute units in combat below a 20% hit points threshold. |
| Fanatic | `fanatic` | `wh3_dlc26_effect_attribute_grn_fanatics` | This unit counts as a Fanatic for ability targeting |
| Strong Vigour | `fatigue_res` | none (no CA effect yet) | This unit's vigour is less affected by fatiguing actions, such as combat. |
| Rally | `force_rally` | none (no CA effect yet) | Motivates units to rally immediately |
| Formation Attack | `formed_attack` | `wh3_main_effect_enable_attribute_formed_attack_tomb_guard` | The unit will try to stay in formation when in melee. Melee defence will be slightly increased. |
| Goblin Infantry | `goblin_infantry` | `wh3_dlc26_effect_attribute_grn_goblin_infantry` | This unit counts as Goblin Infantry for ability targeting |
| Gorger | `gorger` | none (no CA effect yet) | This unit counts as a Gorger for ability targeting |
| Gunship | `gunship` | none (no CA effect yet) | This unit relies entirely on missile attacks to deal damage and has no melee capabilities. Gunship-type units also: Attack ground targets from directly above Attack flying targets from range Have certain riders with infinite Ammunition |
| Hell-Forged | `hellforged` | `wh3_dlc23_effect_attribute_enable_hellforged_chd_bull_centaur` | This unit can be restored in battle by the Daemonsmith's Reforge ability. |
| Ignores damage, healing and stats from allied contact effects | `ignore_imbue_contact_effects_ally` | none (no CA effect yet) |  |
| Invulnerable to allied damaging effects | `invulnerable_to_effects_ally` | none (no CA effect yet) |  |
| Invulnerable to enemy damaging effect | `invulnerable_to_effects_enemy` | none (no CA effect yet) |  |
| Cannot melee | `melee_disabled` | none (no CA effect yet) |  |
| Must Resist | `must_resist` | none (no CA effect yet) | Gives the effected unit Rampage if their Leadership drops below 50%. |
| Nasty Skulker | `nasty_skulker` | `wh3_dlc26_effect_attribute_grn_nasty_skulkers` | This unit counts as a Nasty Skulker for ability targeting |
| Night Goblin Archer | `night_goblin_archer` | `wh3_dlc26_effect_attribute_grn_night_goblin_archers` | This unit counts as a Night Goblin Archer for ability targeting |
| Ogre Charge | `ogre_charge` | `wh3_dlc20_effect_attribute_enable_ogre_charge_skullcrushers_knights_mkho` | When attacking braced charge defenders, this unit only loses half of its charge bonus. |
| Immense Ogre Charge | `ogre_charge_upgraded` | `wh3_dlc26_effect_attribute_enable_ogre_charge_upgraded` | When attacking braced charge defenders, this unit only loses a quarter of its charge bonus. |
| Orc Infantry | `orc_infantry` | `wh3_dlc26_effect_attribute_grn_orc_infantry` | This unit counts as Orc Infantry for ability targeting |
| Scrolls of Sorcery | `randomises_spells_on_cast` | none (no CA effect yet) | When this unit casts a spell, all of their spells will be randomly replaced by another spell. |
| Revealed | `revealed` | `wh3_main_effect_attribute_enable_revealed_low_prio` | This unit is permanently visible to the enemy, regardless of line of sight. Revealed units are not affected by the following attributes: Hide Forest Stalk Unspottable |
| Cannot Shoot | `shoot_disabled` | none (no CA effect yet) |  |
| Shrouded | `shrouded` | none (no CA effect yet) | This unit is untargetable by spells |
| Silenced | `silenced` | `wh3_dlc27_effect_attribute_enable_silenced_enemy` | This unit is unable to activate abilities or cast spells. |
| Mastery of Elemental Winds | `spell_mastery` | `wh3_dlc24_effect_attribute_mastery_of_the_winds_jade_lions` | When two or more units in the same army share this attribute, intensity increases the power of spells cast. |
| Spider | `spider` | `wh3_dlc26_effect_attribute_grn_spiders` | This unit counts as a Spider for ability targeting |
| Squig Herd | `squig_herd` | `wh3_dlc26_effect_attribute_grn_squig_herds` | This unit counts as a Squig Herd for ability targeting |
| Tiger Warrior | `tiger_warrior` | none (no CA effect yet) | A Tiger Warrior unit has: Increased Speed Increased Charge Bonus Ferocious Ambush ability |
| Tomb King | `tomb_king` | none (no CA effect yet) | This unit counts as a Tomb King for ability targeting |
| Troll | `troll` | `wh3_dlc26_effect_attribute_grn_trolls` | This unit counts as a Troll for ability targeting |
| Underground | `underground` | none (no CA effect yet) | The Dread Maw is underground. It cannot be attacked but neither can it attack in turn. |
| Unyielding Assault | `unyielding_assault` | `wh3_cp1_cth_bundle_tiger_court_kamau_units_3` | This unit can never have its Melee Attack reduced during battle. |
| Vampire | `vampire` | none (no CA effect yet) | This unit counts as a Vampire for ability targeting |
| Yang | `yang` | `wh3_cp1_cth_bundle_tiger_court_thousand_gods_faction_4` | This unit counts as a Yang unit for the purpose of Battle Harmony proximity |
| Yin | `yin` | `wh3_cp1_cth_bundle_tiger_court_thousand_gods_faction_4` | This unit counts as a Yin unit for the purpose of Battle Harmony proximity. |

### Contact effects (applied by hits)

Granted to a unit set (`unit_set_special_ability_phase_junctions`, bonus `active`), directly to a character
(`effect_bonus_value_special_ability_phase_record_junctions`), or built into a weapon (`melee_weapons.contact_phase`).
"Weapons" = how many CA melee weapons carry it.

| Contact effect | Key | Duration | What it does | Weapons | CA effect (template) |
|---|---|---|---|---|---|
| Brutal Wounds! | `wh3_cp1_unit_contact_brutal_wounds` | 10s | melee_defence -6, damage 32 |  |  |
| Euphoric! | `wh3_dlc20_contact_effect_euphoria` | 10s | removes rampage |  | `wh3_dlc27_effect_enable_contact_effect_euphoria_all_units` |
| Corroded Armour | `wh3_dlc20_unit_contact_corrosion` | 10s | armour -30 | 1 |  |
| Armour Destruction | `wh3_dlc23_contact_armour_destruction` | 10s | armour -30, missile_block_chance -30 |  | `wh3_dlc27_effect_character_stat_enable_armour_destruction_contact` |
| Ruptured! | `wh3_dlc23_item_contact_daemon_flask_of_ashak` | 10s | melee_attack -16 |  |  |
| Blinded! | `wh3_dlc23_unit_contact_blinded` | 26s | speed +0.5 (x), melee_attack -24, melee_defence -24, missile_block_chance -25 |  | `wh3_dlc23_effect_contact_phase_blinded_chd_deathshrieker` |
| Backjabber Poison Damage over time | `wh3_dlc23_unit_contact_gorduz_poison` | 10s | missile_damage_ap +0.85 (x), missile_damage_base +0.85 (x), speed +0.85 (x), melee_damage_ap +0.85 (x), melee_damage_base +0.85 (x), damage 4 |  | `wh3_dlc23_effect_character_stat_enable_gorduz_poison_attacks` |
| Soul Crash! | `wh3_dlc24_contact_soul_crash` | 3s | damage 15 |  |  |
| Windstruck! | `wh3_dlc24_effect_contact_phase_windstruck` | 30s | charge_speed +0.6 (x), entity_acceleration_modifier +0.35 (x), speed +0.6 (x) |  | `wh3_dlc24_effect_contact_phase_windstruck` |
| Witchbroth! | `wh3_dlc24_spell_hags_witchbrew_upgraded_contact` | 7s | removes ignore_imbue_contact_effects_enemy |  |  |
| Dark Blood Tainted | `wh3_dlc24_unit_contact_dark_blood` | 10s | speed +0.9 (x), healing_power +0 (x) | 1 |  |
| Frozen! | `wh3_dlc24_unit_contact_frozen` | 6s |  |  | `wh3_dlc27_effect_contact_phase_frozen_hef_oceanids_sea_elementals` |
| Contagious Lethargy | `wh3_dlc25_unit_contact_contagious_lethargy` | 10s | charge_speed +0.2 (x), speed +0.2 (x) |  |  |
| Cloud of Erosion! | `wh3_dlc25_unit_contact_erosion` | 10s | armour -15 | 1 |  |
| Frostfire | `wh3_dlc25_unit_contact_frostfire` | 10s | speed +0.7 (x), weakness_flame -20 | 1 | `wh3_dlc25_effect_enable_frostfire_attacks` |
| Soulblight | `wh3_dlc25_unit_contact_soulblight` | 18s | armour -30, melee_damage_ap +0.75 (x), melee_damage_base +0.75 (x) |  | `wh3_dlc25_effect_ritual_amethyst_ironsides_upgrade_soulblight` |
| Suffocating! | `wh3_dlc25_unit_contact_suffocating` | 20s | melee_attack -10, reloading -20 |  | `wh3_dlc27_effect_contact_phase_suffocating` |
| Disorganized! | `wh3_dlc26_contact_cohesion_shattered` | 20s | morale -6, removes charge_defense, removes charge_defense_vs_large |  | `wh3_dlc26_effect_contact_phase_cohesion_shattered` |
| Inevitable End! | `wh3_dlc26_contact_phase_inevitable_end` | 10s | healing_power +0 (x) | 1 | `wh3_dlc26_effect_contact_phase_inevitable_end` |
| Disembowelled! | `wh3_dlc26_unit_contact_disemboweled` | 10s | damage 44 |  | `wh3_dlc26_effect_character_stat_enable_disembowled_contact_effect` |
| Sticky Webs! | `wh3_dlc26_unit_contact_sticky_webs` | 10s | speed +0.75 (x) |  |  |
| Stinkee Arrer! Damage over time | `wh3_dlc26_unit_contact_stinkee_arrer` | 10s | damage 4 |  |  |
| Windstruck! | `wh3_dlc27_effect_contact_phase_windstruck_short` | 12s | charge_speed +0.6 (x), entity_acceleration_modifier +0.35 (x), speed +0.6 (x) |  |  |
| Enriched Soporific Musk! | `wh3_dlc27_unit_contact_enriched_soporific_musk` | 10s | melee_attack -7, melee_defence -7, morale -10 |  | `wh3_dlc27_effect_character_stat_enable_enriched_soporific_musk` |
| Eroding Poison Damage over time | `wh3_dlc27_unit_contact_eroding_poison` | 10s | missile_damage_ap +0.85 (x), missile_damage_base +0.85 (x), speed +0.85 (x), melee_damage_ap +0.85 (x), melee_damage_base +0.85 (x), morale -6, damage 4 | 1 | `wh3_dlc27_contact_phase_eroding_poison_marauder_marauder_horsemen_hellstriders_chariot_of_slaanesh` |
| Withering Strikes | `wh3_dlc29_contact_lesser_withering` | 10s | armour -10 |  | `wh3_dlc29_effect_character_stat_enable_nag_lesser_withering_attacks` |
| Soul Feast! | `wh3_dlc29_contact_mortis_blade` | 1s | damage 12 |  |  |
| Legbiter | `wh3_dlc29_contact_phase_legbiter` | 10s | healing_power +0 (x) |  | `wh3_dlc29_effect_contact_phase_legbiter` |
| Soul Feast! | `wh3_dlc29_contact_soul_feast` | 1s | damage 15 |  |  |
| ! | `wh3_dlc29_mount_contact_bilespurt` | 20s | charge_speed +0.9 (x), speed +0.9 (x), armour -40, melee_damage_ap +0.9 (x), melee_damage_base +0.9 (x) | 1 |  |
| Blight Venom! | `wh3_dlc29_unit_contact_blight_venom` | 15s | charge_speed +0.7 (x), speed +0.7 (x), melee_defence -6, damage 5 | 1 |  |
| Shadowblood! | `wh3_dlc29_unit_contact_shadowblood` | 30s | resistance_physical -20 |  |  |
| Unravelling Existence! | `wh3_main_contact_unmake` | 5s | damage 5 |  | `wh3_main_effect_contact_phase_unravelling_existence` |
| Disorientated! | `wh3_main_unit_contact_disorientated` | 22s | speed +0.7 (x), melee_attack -6, melee_defence -4 | 1 | `wh3_cp1_cth_bundle_tiger_court_thousand_gods_units_4` |
| Soporific Musk! | `wh3_main_unit_contact_soporific_musk` | 10s | melee_attack -5, melee_defence -5 | 14 | `wh3_dlc20_effect_enable_soporific_musk_aspiring_champions` |
| Warpflame! | `wh3_main_unit_contact_warpflame` | 10s | armour -10, weakness_flame -10 | 6 | `wh3_dlc20_effect_warpflame_aspiring_champions` |
| Wounded Prey! | `wh3_pro12_unit_contact_wounded_prey` | 10s | melee_defence -5 | 2 |  |
| Rampage! | `wh3_twa06_unit_contact_rampage` | 15s | removes rampage |  |  |

### Unit abilities that effects can enable

130 unit-level WH3-era abilities (passive or active) with a CA `enable` effect; Druchii-fitting ones in bold
and first. About 940 such abilities exist in all; the rest are single-character spells and abilities.

| Ability | Type | Key | CA enable effect (template) | Tooltip |
|---|---|---|---|---|
| **Backstabbers** | passive | `wh3_dlc23_unit_passive_backstabbers` | `wh3_dlc26_effect_ability_enable_backstabbers_gnoblars` | Hobgoblins are just horrid: devious, ultra-tricksy, untrustworthy killers. They're also cowards, unsurprisingly – so don't turn your back on |
| **Crush the Weak** | passive | `wh3_dlc29_unit_passive_crush_the_weak` | `wh3_dlc29_effect_ability_enable_crush_the_weak` | To an Ulrican, an enemy's stuttering step and fear-glazed eyes are no different than those of the wild beasts they hunt. |
| **Defensive Stance** | passive | `wh3_main_unit_passive_defensive_stance` | `wh3_main_effect_ability_enable_defensive_stance` | Become like the mountain: immovable, stronger over time, and nigh-on impossible to assail. |
| **Entice** | active | `wh3_dlc29_unit_abilities_entice` | `wh3_dlc29_effect_ability_enable_entice` | A fleeting moment is all she needs – those who draw close find their will slipping away beneath her allure. |
| **Extra Reload** | passive | `wh3_dlc23_unit_passive_extra_reload` | `wh3_dlc25_effect_ability_enable_extra_reload` | Imagine if your extra ammo clip had an extra ammo clip! I know -- wild, huh?! |
| **Feasting on Fear** | passive | `wh3_main_lord_passive_feasting_on_fear` | `wh3_main_effect_ability_enable_feasting_on_fear` | Others' fear is meat and drink to the Perfect Prince's Feasters of Pain. |
| **Feeding Frenzy** | passive | `wh3_dlc25_unit_passive_feeding_frenzy` | `wh3_dlc25_effect_ability_enable_feeding_frenzy_army` | The forest must feed! |
| **Gorefeast** | passive | `wh3_main_unit_passive_gorefeast` | `wh3_main_effect_ability_enable_gorefeast` | When the bloodlust and frenzy are at their utmost levels, minor wounds are healed by the Blood God's towering, unassailable will. |
| **Hag's Denial** | active | `wh3_dlc24_unit_abilities_hags_denial` | `wh3_dlc24_effect_ability_enable_hags_denial` | It is not so easy to kill a witch – only fools find out the hard way. |
| **Hellblade** | passive | `wh3_main_unit_passive_hellblade` | `wh3_daemon_prince_weapon_hellblade` | The shrieking swords of the Horned Ones become more effective the longer the battle rages and the greater the number of piteous souls they h |
| **Hungering Blades** | passive | `wh3_twa06_unit_passive_hungering_blades` | `wh3_dlc23_effect_ability_enable_hungering_blades` | Quench the soil in blood; every drop is but murderous motivation! |
| **Hushed Cast** | passive | `wh3_dlc24_unit_passive_hushed_cast` | `wh3_dlc24_effect_ability_enable_hushed_cast` | Withered by the efforts of their own spellcasting, enemies find themselves bereft of arcane power. |
| **Immovable Bulwark** | active | `wh3_dlc26_unit_abilities_immovable_bulwark` | `wh3_dlc26_effect_ability_enable_immovable_bulwark` | "Nuffin' ain't gettin' past us." |
| **Implacable Spirit** | passive | `wh3_cp1_unit_passive_implacable_spirit` | `wh3_cp1_effect_ability_enable_implacable_spirit` | Those who fight alongside a sure and steadfast mind benefit from a calm presence amidst the storm of war raging around them. |
| **Iron Resolve** | passive | `wh3_dlc25_unit_passive_iron_resolve` | `wh3_dlc25_effect_ability_enable_iron_resolve_amethyst_ironsides` | As their hearts beat in unison, soldiers bound by blood are resolved to fight and die as one. |
| **Lead by Example** | passive | `wh3_main_unit_passive_lead_by_example` | `wh3_dlc27_effect_ability_lead_by_example` | Shoulder to shoulder – what better way to fight and die for your comrades? |
| **Murderous Charge** | passive | `wh3_dlc20_unit_passive_murderous_charge` | `wh3_dlc23_effect_ability_enable_murderous_charge` | All in the path of this murderous rampage will have little chance to react before being trampled into a fine red mist. |
| **Murderous Euphoria** | passive | `wh3_dlc27_unit_passive_murderous_euphoria` | `wh3_dlc27_effect_enable_murderous_euphoria` | Reaching the seabed of their silent obsession, the Druchii straddle the peaks of euphoria. The journey down is tiring but impossible to aban |
| **Negate Magic** | passive | `wh3_cp1_unit_passive_absorb_magic` | `wh3_cp1_effect_unit_ability_enable_absorb_magic` | Skeins of magic, however potent, can still be torn to shreds by forces equally opposing them. |
| **Oath of Contempt** | passive | `wh3_dlc23_unit_passive_oath_of_contempt` | `wh3_dlc23_effect_ability_enable_oath_of_contempt` | The disdain the Chaos Dwarfs feel for their adversaries, weaponised so attacks against this mortal servant of Hashut can be further resisted |
| **Obliterate the Weak** | passive | `wh3_dlc29_unit_passive_obliterate_the_weak` | `wh3_dlc29_effect_ability_enable_obliterate_the_weak` |  |
| **Pack Hunters** | passive | `wh3_cp1_unit_passive_pack_hunters` | `wh3_cp1_cth_bundle_tiger_court_white_tiger_units_4` | A lone Tiger Warrior’s sufferance for war is what makes them the battlefield’s incomparable elite. Buoyed by the pack, only giants compare. |
| **Pack Trap** | active | `wh3_dlc24_unit_abilities_pack_trap` | `wh3_main_effect_enable_pack_trap` | Every woven strand of net bears a powerful hex, draining every ounce of pace from the prey caught in its binds. |
| **Pleasure Through Pain** | passive | `wh3_dlc27_unit_passive_pleasure_through_pain` | `wh3_dlc27_effect_ability_enable_pleasure_through_pain_all_units` | Pain is not a private thing for the followers of Slaanesh. They take pleasure in sharing its gift, hoarding it within themselves to grace wh |
| **Predatory Fighter** | passive | `wh3_dlc24_unit_passive_predatory_fighter` | `wh3_dlc26_effect_ability_enable_predatory_fighter` | Ferocious predator-warriors are so single-minded in their duties and their heightened senses drive them to pursue their quarry. |
| **Rampaging Behemoth** | passive | `wh3_dlc25_unit_passive_rampaging_behemoth` | `wh3_dlc25_effect_ability_enable_rampaging_behemoth_army` | Blinded by its own rage, this monstrous beast no longer registers pain and is focusing purely on crushing its foes to mush. |
| **Redirecting Aura** | passive | `wh3_twa08_unit_passive_redirecting_aura` | `wh3_dlc25_effet_ability_enable_redirecting_aura` | This little bit of fiendish battle magick rains missiles straight back to the attacker, which, with a bit of luck, ought to put paid to furt |
| **Relish the Pain** | passive | `wh3_dlc27_unit_passive_relish_the_pain` | `wh3_dlc27_effect_ability_enable_relish_the_pain_all_infantry` | Blindness to danger may be death for some, but the blindness of utter self-assurance is its own species of seeing. What is bodily pain in th |
| **Shadow Banner** | passive | `wh3_dlc29_unit_passive_provide_aoe_stalk` | `wh3_dlc29_effect_aoe_ability_stalk_shadow_walkers` | Hide nearby allied units |
| **Shadowblood Fragrance** | passive | `wh3_dlc29_unit_passive_shadowblood_fragrance` | `wh3_dlc29_effect_ability_enable_shadowblood_fragrance` | Those whose gazes linger become enthralled by a sister's spell. Those who fail to escape receive her knife between their ribs. |
| **Soul Hunters** | passive | `wh3_main_unit_passive_soul_hunters` | `wh3_dlc20_effect_ability_soulhunters_aspiring_champtions` | The exquisite carnage sets the Hellstriders' souls on fire, girding and driving them further for the slaughter. |
| **Supreme Vanity** | passive | `wh3_dlc20_unit_passive_supreme_vanity` | `wh3_dlc27_effect_ability_enable_supreme_vanity_characters` | What could spur one to greater heights of glory than the sight of one's own exquisite visage, reflected in mirrored shields. |
| **Unburdened Step** | passive | `wh3_dlc24_unit_passive_unburdened_step` | `wh3_dlc24_effect_ability_enable_unburdened_step` | Only a fool meets their enemy face to face – stabbing them in the back is much more fun, anyway! |
| **Undying Will** | passive | `wh3_dlc23_unit_passive_undying_will` | `wh3_dlc26_effect_ability_enable_undying_will` | Unshakeable, unassailable strength of will can hold back anything, even death itself. |
| **Wall Veteran** | passive | `wh3_cp1_unit_passive_defensive_tactician` | `wh3_cp1_effect_ability_enable_defensive_tactician` | The many years spent by Gate Masters thwarting invaders and observing enemy movements from atop the Bastion have forged Cathay’s most wily v |
| A Respectable Distance | passive | `wh3_dlc29_unit_passive_mistify` | `wh3_dlc29_effect_ability_enable_mistify` | "You must come closer, little mortal, to harm a single hair on my head!" |
| Accomplished Fighter | passive | `wh3_dlc27_unit_passive_accomplished_fighter` | `wh3_dlc27_effect_tech_accomplished_fighter_lorem_hef` | By binding abstruse arcana with the stern pragmatism of war-magic, the spellcasters of Saphery attain a ubiquitous form of their sorcerous c |
| Adaptive Tactics | passive | `wh3_twa06_unit_passive_adaptive_tactics` | `wh3_dlc27_effect_ability_enable_adaptive_tactics_all_infantry` | The best plans are born at the brink of defeat, turning the tide when things seem most dire. |
| Ancient Vengeance | passive | `wh3_dlc29_unit_passive_faster_than_man` | `wh3_dlc29_effect_ability_enable_faster_than_man` | All those taught by Neferata inherit her refined taste for revenge. |
| Arcane Mirth | passive | `wh3_main_unit_passive_arcane_mirth` | `wh3_main_effect_ability_enable_arcane_mirth` | When not fighting, Squealers can be put to good use conjuring up a fresh batch of magical mischief to lay the enemy low. |
| Astromantic Warding | passive | `wh3_cp1_unit_passive_astromantic_warding` | `wh3_cp1_effect_ability_enable_astromantic_warding_cth_terracotta_sentinal_jade_jet_lions` | When marching into battle alongside Cathay’s mightiest constructs, more prudent Astromancers may weave into them special protective wards to |
| Aura of Immolation | passive | `wh3_main_unit_passive_aura_of_immolation` | `wh3_main_effect_ability_enabled_aura_of_immolation` | War is the crucible that melts all things. |
| Aura of Madness | passive | `wh3_dlc25_unit_passive_aura_of_madness` | `wh3_dlc25_effect_ability_enable_aura_of_madness` | When the red mist is all around him, Khargan's savage bloodlust even causes some warriors to fight their friends to the death to get away. |
| Aura of Mutation | passive | `wh3_main_unit_passive_aura_of_mutation` | `wh3_dlc20_effect_ability_enable_aura_of_mutation` | Change isn't always welcome… or survivable, for that matter. |
| Awe-Inspiring Sight | passive | `wh3_dlc25_unit_passive_awe_inspiring_sight` | `wh3_dlc25_sog_effect_enable_awe_inspiring_sight` | The near-suicidal valour of one's compatriots stirs the embattled heart onwards, with full hope of victory and the desire to kill. |
| Banished! | passive | `wh3_main_unit_passive_daemonic_instability_daemon_ii` | `wh3_dlc20_effect_daemonic_undivided` | Once the Daemon's courage has failed them, they will fall back through the portal to the Chaos Realm whence they belong. |
| Battlefield Indemnity | passive | `wh3_main_unit_passive_battlefield_indemnity` | `wh3_main_effect_ability_enable_battlefield_indemnity` | As compatriots fall, righteous anger overtakes those who have fought and bled by their sides. |
| Bear's Bulwark | passive | `wh3_dlc24_unit_passive_bears_bulwark` | `wh3_dlc24_effect_ability_enable_bears_bulwark` | Neither man nor beast could withstand the charge of one imbued with the power of Ursun. |
| Black Nimbus Upgraded | passive | `wh3_dlc29_unit_abilities_black_nimbus_upgraded` | `wh3_dlc29_effect_ability_enable_black_nimbus_upgraded` |  |
| Blackpowder Discipline | passive | `wh3_dlc25_unit_passive_blackpowder_discipline` | `wh3_dlc25_effect_ability_enable_blackpowder_discipline` | Distance provides no safety; no matter how far the enemy runs, a sharpshooter's bullet will always find them. |
| Blazing Body | passive | `wh3_dlc23_unit_passive_blazing_body` | `wh3_dlc27_effect_ability_enable_blazing_body` | Birthed in the boiling blood of Hashut's burning sacrifices, this one radiates molten heat that weakens any foe close enough to attack. |
| Blisterback | passive | `wh3_twa10_unit_passive_blisterback` | `wh3_dlc29_effect_ability_enable_blisterback_nur_guo` | Blisters bubble up from bulbous flesh, so assailants risk being doused in festering filth with every strike. |
| Blockerz | passive | `wh3_dlc26_unit_passive_blockerz` | `wh3_dlc26_effect_ability_enable_block_and_smash_orc` | "Keep dem gitz away from da big ugly fing, ya hear!" |
| By Our Blood | passive | `wh3_dlc23_unit_passive_by_our_blood` | `wh3_dlc23_effect_ability_enable_by_our_blood` | Kislevite warriors are inherently stronger than weak-hearted Empire-men, who know nothing of the hardship and strife of lives lived on the u |
| Celestial Radiation | passive | `wh3_cp1_unit_passive_celestial_radiation` | `wh3_cp1_effect_ability_enable_celestial_radiation_cth_celestial_machines` | The more one fights a being saturated in magic, the more that magic fights back to both sustain its vessel and shatter that of the foe. |
| Charge of the Tempest | passive | `wh3_cp1_unit_passive_ferocious_charge` | `wh3_cp1_effect_ability_enable_passive_ferocious_charge_cth_celestial_lion` | The final surge to glory must be as unstoppable as the storm that moves unopposed over immovable mountains – and just as deadly. |
| Chosen of the Plaguefather | passive | `wh3_dlc29_unit_passive_chosen_of_the_plaguefather` | `wh3_dlc29_effect_ability_enable_chosen_of_the_plaguefather_nur_non_daemonic` | Only fools dare try to best those who bear the Plaguefather’s mark, most of whom lose their hope, sanity, and life trying to do so. |
| Cloud of Flies | passive | `wh3_main_unit_passive_cloud_of_flies` | `wh3_main_effect_ability_enable_cloud_of_flies` | Through His endless pestilent blessings, the Plague Lord's followers thrive and surge forward when others would simply wither and die. |
| Craven Scent | passive | `wh3_dlc24_unit_passive_craven_scent` | `wh3_dlc24_effect_ability_enable_craven_scent` | It is impossible to shirk the stink of cowardice, once it seeps into the skin for all to see. |
| Cremation Engine | passive | `wh3_dlc25_unit_passive_ashes_and_steam` | `wh3_dlc25_effect_ability_enable_ahes_and_steam_amethyst_landship` | From the Land Ship pours a deathly cloud of ash and magic, choking all consumed by its fog. |
| Daemon Crusher | passive | `wh3_main_unit_passive_daemon_crusher` | `wh3_main_unit_enable_ability_daemon_crusher` |  |
| Daemonic Instability | passive | `wh3_main_unit_passive_daemonic_instability_daemon` | `wh3_dlc20_effect_daemonic_undivided` | As the Daemon's courage falters, their mortal form crumbles and fades from this reality. |
| Daemonic Rebirth | passive | `wh3_dlc23_unit_passive_daemonic_rebirth` | `wh3_dlc23_effect_ability_enable_daemonic_rebirth_kdaai_fireborn` | On the very brink of death, the K'daai have a single chance to heal one another, ensuring their storm of fire and burning death continues un |
| Deadeye's Sting | passive | `wh3_dlc24_unit_passive_deadeyes_sting` | `wh3_dlc24_effect_ability_enable_deadeyes_sting` | No foe is safe, no matter the distance; with such a keen eye, no target is out of reach. |
| Defiling Deluge | active | `wh3_twa08_unit_abilities_defiling_deluge` | `wh3_dlc27_effect_bound_ability_defiling_deluge` | By which the Great Unclean One calls down a disgusting shower of putrid yuck to heal themselves and harm those foes unfortunate enough to be |
| Dig In! Upgraded | passive | `wh3_dlc23_unit_passive_dig_in_long_range_upgraded` | `wh3_dlc23_effect_ability_enable_dig_in_long_range_upgraded` | When you've scouted an advantageous position from which to pepper the enemy with missile fire, dig in, rain death and repeat until done. |
| Dig in! | passive | `wh3_dlc23_unit_passive_dig_in` | `wh3_dlc23_effect_ability_enable_dig_in` | When you've scouted an advantageous position from which to pepper the enemy with missile fire, dig in, rain death, and repeat until done. |
| Doom & Despair | passive | `wh3_dlc25_unit_passive_doom_and_despair` | `wh3_dlc25_effect_ritual_amethyst_land_ship_upgrade_doom_and_despair` | The Amethyst Wizards on deck channel a constant aura of doom around the ship, undermining the authority of even the greatest of enemy leader |
| Dragon Scale Armor | passive | `wh3_cp1_unit_passive_dragon_scale_armour` | `wh3_cp1_effect_unit_ability_enable_dragon_scale_armour` | Armor made to resemble the scales of the Iron Dragon. Not built for sturdiness, but to remind everyone what they are fighting for. |
| Ember Dread | passive | `wh3_dlc24_unit_passive_ember_dread` | `wh3_dlc24_effect_ability_enable_ember_dread` | A fire burns within, scorching earth and enemy alike as all succumb to this flaming embrace. |
| Embrace the Pain | army | `wh3_cp1_unit_passive_embrace_the_pain` | `wh3_cp1_effect_passive_ability_enable_embrace_the_pain` | Obsessive focus keeps thoughts of failure and death at bay. They may come with time – but now is not the time. |
| Emergency Repairs | passive | `wh3_dlc25_unit_passive_emergency_repairs` | `wh3_dlc25_effect_ability_enable_emergency_repairs_dwf_thunderbarge` | Emergency repairs are a mandatory part of training for any battlefield engineer. |
| Endless Whirlwind of Death Upgraded | active | `wh3_dlc25_unit_abilities_whirlwind_of_death_ror_upgraded` | `wh3_dlc25_effect_ability_whirlwind_of_death_upgraded_doomseekers` |  |
| Enhanced Spawn-Kin | passive | `wh3_dlc24_unit_passive_spawn_kin_kroxigors_upgraded` | `wh3_main_effect_ability_enable_spawn_kin_kroxigors_upgraded` | Skinks tend to swarm around Kroxigor, encouraged by their awesome power. Kroxigor are likewise attracted to masses of Skinks, whose energeti |
| Entropous | passive | `wh3_dlc24_unit_passive_entropous` | `wh3_dlc24_effect_ability_enable_entropous` | Draining magic from a foe's very veins, every spell is as likely to simmer and die as it is to hit its mark. |
| Feral Rage I | passive | `wh3_dlc24_unit_passive_feral_rage_i` | `wh3_dlc24_effect_ability_enable_feral_rage` | The smell and taste of blood intensifies the rage of most wild creatures, reverting them to their feral instincts. |
| Feral Rage II | passive | `wh3_dlc24_unit_passive_feral_rage_ii` | `wh3_dlc24_effect_ability_enable_feral_rage` | The smell and taste of blood intensifies the rage of most wild creatures, reverting them to their feral instincts. |
| Feral Rage – Nemesis Crown | passive | `wh3_dlc25_unit_passive_feral_rage_crown` | `wh3_dlc25_effect_ability_enable_feral_rage_crown` |  |
| Fire Bombs | active | `wh3_dlc25_unit_abilities_gyrobomber_fire_bomb` | `wh3_dlc25_effect_ability_enable_fire_bombs_dwf_gyrobombers` | These bombs bear the traces of a special concoction that soaks the ground upon impact, igniting a burning swathe of flames in its wake. |
| Flaming Breath | active | `wh3_dlc23_unit_abilities_flaming_breath` | `wh3_dlc23_effect_enable_bound_spell_flaming_breath_chd_great_taurus` | Use wisely, because just one careless puff will turn the Chaos Dwarfs' own ranks to cinders! |
| Fragmentii | passive | `wh3_dlc24_unit_passive_fragmentii` | `wh3_dlc24_effect_ability_enable_fragmentii` | Once the frail bonds of flesh and sinew have been weakened, any creature is liable to crumble into dust and bone. |
| Frostwyvern's Toil | passive | `wh3_dlc24_unit_passive_frostwyverns_toil` | `wh3_dlc24_effect_ability_enable_frostwyverns_toil` | Standing firm and resolute, nothing shall break through this bulwark of ice and snow. |
| Gait of Thorns | passive | `wh3_dlc24_unit_passive_gait_of_thorns` | `wh3_dlc24_effect_ability_enable_gait_of_thorns` | Gripped in a devastating embrace of thorns, every movement sparks a torrent of paralysing agony. |
| Gift of Chaos | passive | `wh3_dlc20_unit_passive_gift_of_chaos` | `wh3_dlc20_effect_ability_gift_of_chaos_aspiring_champions` | This 'gift' from the Dark Gods causes the unit to spontaneously die and mutate into Chaos Spawn, surprising everyone – themselves included! |
| Giver of Abundant Glory | passive | `wh3_dlc20_unit_passive_giver_of_abundant_glory` | `wh3_dlc27_effect_ability_enable_giver_of_abundant_glory` | Where bodies fall, life springs once more, healing the wounded among the warriors of Nurgle. |
| Giver of Arcane Glory | passive | `wh3_dlc20_unit_passive_giver_of_arcane_glory` | `wh3_dlc20_effect_ability_enable_giver_of_arcane_glory` | Death is but a source of power, where the lifeblood of one may fuel the arcane wizardry of another. |
| Giver of Furious Glory | passive | `wh3_dlc20_unit_passive_giver_of_furious_glory` | `wh3_dlc27_effect_ability_enable_giver_of_furious_glory` | Khorne blesses his warriors for every enemy slain, feasting on their suffering and screams. |
| Giver of Glory | passive | `wh3_dlc20_unit_passive_giver_of_glory` | `wh3_dlc20_effect_ability_enable_giver_of_glory` | The shrinemaster implores the fickle Chaos Gods for their aid, bestowing their dark blessings upon nearby champions. |
| Gorbad's Boyz! | passive | `wh3_dlc26_unit_passive_gorbads_boyz` | `wh3_dlc26_effect_ability_enable_gorbads_boyz` | Gorbad's boyz respect him because he is older, bigger and stronger. A chain of logic consisting of a single link is one that even Orcs can f |
| Gorgefeast | passive | `wh3_dlc26_unit_passive_gorgefeast` | `wh3_dlc26_effect_ability_gorgefeast_gorgers` | Food does little to sustain a Gorger. At most, it staves off their wasting. They lack the mind to understand their own desperation, but more |
| Gust of the Grave | army | `wh3_dlc29_unit_abilities_lesser_tomb_swarm` | `wh3_dlc29_effect_ability_enable_gust_of_the_grave` | The source of Unlife which sustains a deathless sorcerer is a bane to all others. |
| Gyrocopter Bomb (Trollhammer) | active | `wh3_dlc25_unit_abilities_gyrocopter_bomb_anti_large` | `wh3_dlc25_effect_ability_enable_gyrocopter_bomb_anti_large` |  |
| Heavenly Bonds | passive | `wh3_cp1_unit_passive_heavenly_bonds` | `wh3_cp1_effect_ability_enable_heavenly_bonds_cth_celestial_beasts` | Those whose hearts are closely attuned to the Cathayan homeland as well as the heavens can share their inner strength with celestial beasts. |
| Hellbound | passive | `wh3_dlc23_unit_passive_hellbound` | `wh3_dlc23_effect_ability_enable_hellbound_chd_warmachines_arty` | Some war machines have Daemons of fury and destruction bound to their very frame and bolt, creating something even more bloodthirsty than th |
| Heralds of the Accursed One | passive | `wh3_dlc29_unit_passive_heralds_of_the_accursed_one` | `wh3_dlc29_effect_ability_enable_heralds_of_the_accursed_one_morghast` | As Morghasts soar above the battlefield, each powerful wing-beat invigorates the dark magic commanding the unliving troops below. |
| Icon of the Great Cities Upgraded | passive | `wh3_cp1_unit_passive_icon_of_the_great_cities_upgraded` | `wh3_cp1_effect_ability_enable_upgraded_zhangu_war_drum_rank7` |  |
| Incarnate's Wrath | passive | `wh3_dlc24_unit_passive_incarnates_wrath` | `wh3_dlc24_effect_ability_enable_incarnates_wrath` | Waves of violent rage provoke supernatural strength, imbuing the affected with a bestial bloodlust. |
| Inversus | passive | `wh3_dlc24_unit_passive_inversus` | `wh3_dlc24_effect_ability_enable_inversus` | An enemy beleaguered by weakness is no real threat, when their every attack is stunted by lethargy. |
| Journey's End Upgraded | army | `wh3_dlc25_unit_passive_journeys_end_upgraded` | `wh3_dlc25_effect_ability_enable_journeys_end_upgraded` |  |
| Land Mine | active | `wh3_dlc25_unit_abilities_marienburg_land_mines` | `wh3_dlc25_effect_ritual_gunnery_school_land_ship_mines` | Despite its name, more of a clockwork steam bomb than an actual land mine, deployed by the Land Ship to engulf enemies in a fiery blast radi |
| Last Rites | passive | `wh3_dlc25_unit_passive_last_rites` | `wh3_dlc25_effect_ability_enable_last_rites` | If prayers are your thing, now is probably the time to say them, for a veritable storm of magic has been called forth against you. |
| Leshy's Embrace | passive | `wh3_dlc24_unit_passive_leshys_embrace` | `wh3_dlc24_effect_ability_enable_leshys_embrace` | In times of great need, magic weaves through the skin, stemming the flow of blood and sewing the most grievous of wounds. |
| Malign Authority | passive | `wh3_dlc23_unit_passive_malign_authority` | `wh3_dlc23_effect_ability_enable_malign_authority` | "Best not step out of line. Heard a Labourer ask for more gruel the other day, and they put him in the pot!" |
| Mantle of Immolation | passive | `wh3_twa07_unit_passive_mantle_of_immolation` | `wh3_main_effect_enable_ability_mantle_of_immolation` | Few can tolerate the scorching heat of Khorne's rage, leaving them vulnerable to the fiery winds that sweep from His realm. |
| More Power! | active | `wh3_dlc23_unit_abilities_more_power` | `wh3_dlc25_effect_ritual_gunnery_school_steamtank_more_power` | ""Wait and see," he said. "We'll have a roaring fire, just when we want it!" He was right…" |
| Permafrost Wards | passive | `wh3_main_unit_passive_permafrost_wards` | `wh3_main_effect_ability_enable_permafrost_wards` | Just as a blow would strike true, a repelling burst of deadly ice responds, much to the dismay of the attacker. |
| Protection of Ulric | passive | `wh3_dlc29_unit_passive_protection_of_ulric` | `wh3_dlc29_effect_ability_enable_protection_of_ulric` | Ulric blesses all who follow him with devotion. |
| Rat's Grit | passive | `wh3_dlc24_unit_passive_rats_grit` | `wh3_dlc24_effect_ability_enable_rats_grit` | Size is inconsequential – all that matters is the will to fight. |
| Relentless Hunters | army | `wh3_cp1_unit_passive_relentless_hunters` | `wh3_cp1_cth_bundle_tiger_court_kamau_units_4` | Only the Tiger Warrior who is truly dedicated to their prey can push themselves to supernatural feats worthy of Kamau himself. |
| Sky-Junk Bomb | active | `wh3_main_unit_abilities_sky_junk_bomb` | `wh3_cp1_effect_unit_ability_enable_sky_junk_bombs` | Control the skies above the battlefield and you can be assured of success upon on the ground below – gravity is your ally, remember. |
| Slime Trail | passive | `wh3_main_unit_passive_slime_trail` | `wh3_main_effect_ability_enable_slime_trail` | Attacking the Fly Lord's most faithful servants is made all the more difficult by the magical slime that slows enemy warriors and restricts  |
| Smasherz | passive | `wh3_dlc26_unit_passive_smasherz` | `wh3_dlc26_effect_ability_enable_block_and_smash_troll` | "Hey, big ugliez, time to... Nevah mind, yer at it already. Good ugliez!" |
| Sorcerous Miasma | passive | `wh3_dlc23_unit_passive_sorcerous_miasma` | `wh3_dlc27_effect_ability_enable_sorcerous_miasma` | Those within sniffing distance of this enchanted pong find their own magical weapons practically useless while they remain there. |
| Soulscent | passive | `wh3_main_unit_passive_soulscent` | `wh3_dlc27_effect_passive_ability_soulscent` | "Mmmm... meat... I can smell innocence at fifty yards!" |
| Spearports | passive | `wh3_dlc25_unit_passive_spearports` | `wh3_dlc25_effect_ritual_gunnery_school_land_ship_spearports` | A series of small portholes with manned spears line the base of the ship, ready to thrust with deadly intent as infantry strike the bow. |
| Standard of Zharr | passive | `wh3_dlc23_unit_passive_standard_of_zharr` | `wh3_dlc23_effect_ability_enable_standard_of_zharr` | They who stand behind this Chaos Dwarf symbol find their defensive capabilities improved and their will to fight on unshakeable, even in the |
| Storm Rage | active | `wh3_dlc20_unit_abilities_storm_rage` | `wh3_dlc20_effect_ability_enable_storm_rage_chs_dragon_ogres` | Call upon the elemental rage of the storm, letting lightning strike and empower its summoner through an electrifying charge. |
| The Wasting Sickness | passive | `wh3_twa07_unit_passive_wasting_sickness` | `wh3_dlc25_effect_ability_enable_wasting_sickness` | Once the dreaded Wasting Sickness sets in, the muscles of the infected wither as their bones crumble to dust. |
| Thunderburner Upgraded | active | `wh3_dlc25_unit_abilities_thunderburner_upgraded` | `wh3_dlc25_effect_ability_enable_thunderburner_upgraded` |  |
| Typhlosis | passive | `wh3_dlc24_unit_passive_typhlosis` | `wh3_dlc24_effect_ability_enable_typhlosis` | Robbed of their sight, may the enemies of Kislev forever stumble in the dark! |
| Undeath from Above | active | `wh3_dlc29_unit_abilities_undeath_from_above` | `wh3_main_effect_ability_cst_enable_undeath_from_above` | It’s raining undeath! A deadly rain of skulls comes down with bone-shattering force, sending lethal splinters flying in all directions. |
| Undeathly Will | passive | `wh3_dlc29_unit_passive_undeathly_will` | `wh3_dlc29_effect_ability_enable_undeathly_will_guards_rank7` |  |
| Unstable Alchemy | passive | `wh3_cp1_unit_passive_unstable_alchemy` | `wh3_cp1_effect_ability_enable_unstable_alchemy` | In his experiments, the Iron Dragon serendipitously discovered that the more magic he infused into the Teeth, the more his other enchanted w |
| Unstoppable Choppas | active | `wh3_dlc26_unit_abilities_unstoppable_choppas` | `wh3_dlc26_effect_ability_enable_unstoppable_choppas` | When Orcs are determined to cleave something in half, very few things can stop them from doing so. |
| Vigour Mortis Upgraded | passive | `wh3_dlc29_unit_passive_vigour_mortis_upgraded` | `wh3_dlc29_effect_ability_enable_vigour_mortis_upgraded` | The Corpse Cart hardens shattered spirits and emboldens tattered bodies to ever greater acts of macabre violence. |
| Wards of Grimnir | passive | `wh3_dlc25_unit_passive_wards_of_grimnir` | `wh3_dlc25_effect_ability_enable_wards_of_grimnir` | "Shrug off the petty blows of weaklings! Relish in mighty Grimnir's holy protection!" |
| Weapons of Malice | passive | `wh3_dlc25_unit_passive_weapons_of_malice` | `wh3_dlc25_effect_ability_enable_weapons_of_malice_army` | While Knobber da Bossy Git lives, his followers are saturated by his malice and empowered themselves. |
| Whiff of Madness | passive | `wh3_dlc24_unit_passive_whiff_of_madness` | `wh3_dlc24_effect_ability_enable_whiff_of_madness` | Who can discern between friend and foe when in the grip of insanity? |
| Whirlwind of Death Upgraded | active | `wh3_dlc25_unit_abilities_whirlwind_of_death_upgraded` | `wh3_dlc25_effect_ability_whirlwind_of_death_upgraded_doomseekers` |  |
| Wraith-Sight | passive | `wh3_dlc24_unit_passive_wraith_sight` | `wh3_dlc24_effect_ability_enable_wraith_sight` | A wraith can see beyond the realms of mere mortals, peering out into the endless abyss. |
