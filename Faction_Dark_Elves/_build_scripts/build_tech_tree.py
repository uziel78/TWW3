"""Write Druchii_Tech-Tree_MOD's DB tables and loc file into a pack source folder.

The Dark Elf tech tree (author 2026-11-30). CA has ONE tree for the whole culture: node set `def_mil`
(technology_node_sets: culture wh2_main_def_dark_elves, no faction sets), so every change here reaches every Dark
Elf faction, the Cult of Pleasure included (author: fine for now; the Cult gets its own tree later, e.g. with
faction-keyed nodes, CA's own pattern: Endless Debauchery / Festivals of Ruin are Cult-only nodes in this set).

Layout (vanilla): 4 eras x 3 tiers (0-2, 3-5, 6-8, 9-11); branches Military (indent 0-2), Beasts & Plunder (3-5),
Society (6-8); era gates "Upgrade I-III" (indent 4, 100 RP) need the first tech of each branch of the era before
(technology_required_technology_junctions). Overview: docs/TECH_TREE.md in the TWW3 repo.

How a change is made (CHANGES below, keyed on the vanilla technology key):
- 'set': {(effect, scope): value} changes the value of an existing vanilla effect row or adds a row, on the
  vanilla technology itself (same key, so saves, AI and gates are untouched). Vanilla rows can't be deleted: a
  value of 0 still shows "+0", so to remove an effect use 'replace'.
- 'replace': [(effect, scope, value), ...] gives the node a NEW technology (druchii_tech_<vanilla key without the
  wh2_main_ prefix>) with exactly these effects. Gates that require the vanilla technology get a new technology too
  (requirements remapped), otherwise the next era would never unlock.
- 'cost': research points for the node; 'name' / 'description': text (new key for 'replace'; for 'set' the
  vanilla text is kept, since loc overrides of vanilla keys don't always show).

Usage: build_tech_tree.py <pack source folder>   (then build_pack.py; nothing is written while CHANGES is empty)
"""
import os, re, struct, sys, zlib, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Tech-Tree_MOD'
NODE_SET = 'def_mil'

# --------------------------------------------------------------------------
# Unit groups and new effects
# --------------------------------------------------------------------------
# Unit groups: Regiments of Renown of the same type are included (The Hellebronai = Dreadspears, The Bolt-fiends =
# Darkshards (Shields), Raven Heralds = Dark Riders; Bleakswords and Reaper Bolt Throwers have none). The Cult's own
# capped copies (druchii_cult_def_inf_*, Cult pack) are NOT listed: this pack must work without the Cult pack, and a
# set row naming a unit that doesn't exist is an orphan reference. The Cult gets its own tree later (author).
BLEAKSWORDS = ['wh2_main_def_inf_bleakswords_0']
DREADSPEARS = ['wh2_main_def_inf_dreadspears_0', 'wh2_dlc10_def_inf_the_hellebronai_ror_0']
DARKSHARDS = ['wh2_main_def_inf_darkshards_0', 'wh2_main_def_inf_darkshards_1', 'wh2_dlc10_def_inf_the_bolt_fiends_ror_0']
DARK_RIDERS = ['wh2_main_def_cav_dark_riders_0', 'wh2_main_def_cav_dark_riders_1', 'wh2_main_def_cav_dark_riders_2',
               'wh2_dlc10_def_cav_raven_heralds_ror_0']
BOLT_THROWERS = ['wh2_main_def_art_reaper_bolt_thrower']
CORSAIRS = ['wh2_main_def_inf_black_ark_corsairs_0', 'wh2_main_def_inf_black_ark_corsairs_1']
HARPIES_KHARIBDYSS = ['wh2_main_def_inf_harpies', 'wh2_dlc14_def_inf_harpies_ror_0', 'wh2_dlc10_def_mon_kharibdyss_0']
# Generic Dreadlords (male and female, every mount) and the Master hero (every mount)
DREADLORDS = ['wh2_main_def_cha_dreadlord_0', 'wh2_main_def_cha_dreadlord_1', 'wh2_main_def_cha_dreadlord_2',
              'wh2_main_def_cha_dreadlord_4', 'wh2_main_def_cha_dreadlord_5', 'wh2_main_def_cha_dreadlord_female_0',
              'wh2_main_def_cha_dreadlord_female_1', 'wh2_main_def_cha_dreadlord_female_2',
              'wh2_main_def_cha_dreadlord_female_4', 'wh2_main_def_cha_dreadlord_female_5']
MASTERS = ['wh2_dlc14_def_cha_master_0', 'wh2_dlc14_def_cha_master_1', 'wh2_dlc14_def_cha_master_2',
           'wh2_dlc14_def_cha_master_3', 'wh2_dlc14_def_cha_master_4']
S = 'druchii_tech_set_'
# v27 (author: each unit portrait once per tech). The tech tooltip shows unit portraits per unit set, so a unit that
# sits in several sets within one tech showed up several times. Effects now name GROUPS: tuples of small, disjoint
# per-type sets, CA's own where one fits (the same sets CA's vanilla Dark Elf tech effects use, so vanilla and new
# effects in one tech share them), own ones only where no CA set fits. One effect row per set (CA's pattern).
UNIT_SETS = {                                           # own sets (disjoint from each other and from the CA sets)
    S + 'darkshards_shields': ['wh2_main_def_inf_darkshards_1', 'wh2_dlc10_def_inf_the_bolt_fiends_ror_0'],
    S + 'dark_riders_crossbows': ['wh2_main_def_cav_dark_riders_2', 'wh2_dlc10_def_cav_raven_heralds_ror_0'],
    S + 'corsairs_handbows': ['wh2_main_def_inf_black_ark_corsairs_1'],
    # the other halves of those three types, for the techs where a sub-type gets its own bonus
    S + 'darkshards_plain': ['wh2_main_def_inf_darkshards_0'],
    S + 'dark_riders_melee': ['wh2_main_def_cav_dark_riders_0', 'wh2_main_def_cav_dark_riders_1'],
    S + 'corsairs_blades': ['wh2_main_def_inf_black_ark_corsairs_0'],
    # v28: characters share one unit card across their mounts, so the tooltip showed the same card once per mount.
    # The first variant per card is "shown"; the other variants sit in HIDDEN_SETS and get a hidden twin effect.
    # v31: characters share one unit card across their mounts, and the tooltip draws a card per unit record.
    # The visible effect names one variant per card; the other mounts go in HIDDEN_SETS and get a twin effect with
    # an EMPTY description (CA's way of hiding an effect line; v28's "[HIDDEN]" text showed as a line).
    # v29's caste sets (every lord/hero minus exclusions) drew a card for every matching unit, so they are gone.
    S + 'dreadlords': ['wh2_main_def_cha_dreadlord_0', 'wh2_main_def_cha_dreadlord_female_0'],
    S + 'dreadlords_mounted': [u for u in DREADLORDS if u not in ('wh2_main_def_cha_dreadlord_0', 'wh2_main_def_cha_dreadlord_female_0')],
    S + 'masters': ['wh2_dlc14_def_cha_master_0'],
    S + 'masters_mounted': [u for u in MASTERS if u != 'wh2_dlc14_def_cha_master_0'],
    S + 'death_hags': ['wh2_main_def_cha_death_hag_0'],
    S + 'crone_hellebron_foot': ['wh2_dlc10_def_cha_crone_0'],     # v65: on foot only (the _1/_4/_5 are mounted)
    # v67: every version, mounted too (no hidden twin: these sit in a script bundle, not on an army's mount bundle)
    S + 'crone_hellebron_all': ['wh2_dlc10_def_cha_crone_0', 'wh2_dlc10_def_cha_crone_1', 'wh2_dlc10_def_cha_crone_4',
                                'wh2_dlc10_def_cha_crone_5'],
    S + 'death_hags_all': ['wh2_main_def_cha_death_hag_0', 'wh2_main_def_cha_death_hag_1'],
    S + 'death_hags_other': ['wh2_main_def_cha_death_hag_1'],
    S + 'khainite_assassins': ['wh2_main_def_cha_khainite_assassin_0'],
    # v53 (author 2026-12-06): the Bloodwrack Shrine gets the Medusas' Arenas bonuses (CA's medusa sets either leave
    # it out or add more units, and def_beasts lacks it).
    S + 'bloodwrack_shrine': ['wh2_dlc14_def_veh_bloodwrack_shrine_0'],
}
HIDDEN_SETS = {S + 'dreadlords_mounted', S + 'masters_mounted', S + 'death_hags_other'}   # -> hidden twin effect
DL, MS, HAGS = (S + 'dreadlords', S + 'dreadlords_mounted'), (S + 'masters', S + 'masters_mounted'), (S + 'death_hags', S + 'death_hags_other')
SPEAR, SWORD, XBOW, RIDERS = 'def_spearmen', 'def_swordmen', 'def_crossbowmen', 'def_darkriders'
CORS, SHADES, WARLOCKS, BOLTS = 'def_corsairs', 'def_shades', 'def_doomfire_warlocks', 'def_boltthrowers'
HARPIES, HYDRA, KHARIB = 'def_harpies', 'def_hydra', 'def_kharibdyss'
GROUPS = {                                              # group -> its sets (CA: def_*, wh2_dlc14_*; own: S + ...)
    S + 'bleakswords': (SWORD,), S + 'dreadspears': (SPEAR,), S + 'darkshards': (XBOW,), S + 'dark_riders': (RIDERS,),
    S + 'ascension': (SPEAR, SWORD, XBOW, CORS, RIDERS),
    S + 'cold_ones': ('def_coldoneknights', 'def_coldonechariots'),
    S + 'beasts': (HARPIES, HYDRA, KHARIB),             # Harpies, War Hydra, Kharibdyss (+ RoR)
    S + 'hydra_kharibdyss': (HYDRA, KHARIB),
    S + 'arenas': (HYDRA, KHARIB, 'wh2_dlc14_def_bloodwrack_medusa', S + 'bloodwrack_shrine', 'def_dragons'),   # v53: + Shrine
    S + 'bloodwrack_shrine': (S + 'bloodwrack_shrine',),
    S + 'shielded_line': (SPEAR, SWORD, S + 'darkshards_shields'),
    S + 'shades': (SHADES,), S + 'doomfire_warlocks': (WARLOCKS,), S + 'shades_warlocks': (SHADES, WARLOCKS),
    S + 'corsair_handbows_shades': (S + 'corsairs_handbows', SHADES),
    S + 'bolt_throwers': (BOLTS,), S + 'executioners': ('def_executioners',),
    S + 'witch_elves': ('def_witchelves',),            # v64: CA's set, Witch Elves + Sisters of the Singing Doom (RoR)
    # v65 (author 2026-12-07): Death Night Cometh!'s Stalk also for the on-foot Death Hag and the on-foot Crone Hellebron.
    S + 'death_night_stalk': ('def_witchelves', S + 'death_hags', S + 'crone_hellebron_foot'),
    # v70 card-only groups (one card per unit; characters on foot only)
    S + 'cards_death_night': ('def_witchelves', S + 'death_hags', S + 'crone_hellebron_foot', S + 'khainite_assassins'),
    S + 'cards_brides': ('def_witchelves_and_sisters_of_slaughter', S + 'death_hags', S + 'crone_hellebron_foot'),
    S + 'cards_exiles': (RIDERS,),
    S + 'cards_seas': (KHARIB,),
    # v67 (author 2026-12-07): Placeholder 3's rite charge: Witch Elves, Sisters of Slaughter, every Death Hag and Hellebron.
    S + 'khaine_rite_charge': ('def_witchelves_and_sisters_of_slaughter', S + 'death_hags_all', S + 'crone_hellebron_all'),
    S + 'witch_elves_sisters': ('def_witchelves_and_sisters_of_slaughter',),    # the set vanilla Cauldrons uses
    S + 'city_guard': (SWORD, XBOW, SPEAR), S + 'city_guard_ammo': (XBOW, BOLTS),
    S + 'black_guard': ('def_blackguard',), S + 'war_hydra': (HYDRA,),
    S + 'black_iron_extra': ('def_coldoneknights', 'def_coldonechariots') + DL + MS,
    S + 'beast_hide': (CORS, SHADES, RIDERS, WARLOCKS, 'wh2_dlc14_def_scourgerunner_chariots'),
    S + 'dark_riders_crossbows': (S + 'dark_riders_crossbows',),
    S + 'watchtower': (SWORD, SPEAR, XBOW, S + 'dark_riders_melee', S + 'dark_riders_crossbows', BOLTS),   # split riders
    S + 'dark_riders_split': (S + 'dark_riders_melee', S + 'dark_riders_crossbows'),
    S + 'sns_missile': (CORS, S + 'darkshards_plain', S + 'darkshards_shields'),                  # Shields and Spears!
    S + 'sns_melee': (CORS, S + 'darkshards_plain', S + 'darkshards_shields', SPEAR, SWORD),
    S + 'rain': (S + 'corsairs_blades', S + 'corsairs_handbows', XBOW, RIDERS, SHADES),           # Rain of Death
    S + 'nagarythe': (SPEAR, XBOW, SWORD, CORS),
    S + 'corsairs': (CORS,), S + 'harpies_kharibdyss': (HARPIES, KHARIB),
    S + 'dreadlords': DL, S + 'dreadlords_masters': DL + MS,
    S + 'khainite_fervour': HAGS + (S + 'khainite_assassins', 'def_executioners'),
    S + 'shades_black_guard': (SHADES, 'def_blackguard'),                                        # v41: Era 4
    S + 'dread_majesty': (SHADES, 'def_blackguard', 'def_coldoneknights', 'def_coldonechariots'),  # v47: Era 4
    S + 'khainite_elite': ('def_executioners', 'def_witchelves_and_sisters_of_slaughter'),        # v41: Era 4
}
# New abilities (v42, author 2026-12-03): key -> (CA template ability, name, tooltip, [(stat, value, how)], phase whose
# battle display to use). Written before the effects, so 'ability_enable' effects can switch them on.
NEW_ABILITIES = {
    # The Black Guard fight with the Witch King's malice while their general stands (CA's Weapons of Malice timing:
    # switched off when the friendly general is killed or routs); weapon damage +10% instead of its ward save.
    'druchii_tech_passive_black_guard_malice': (
        'wh3_dlc25_unit_passive_weapons_of_malice', "The Witch King's Malice",
        "While their general stands, the Black Guard strike with the Witch King's own malice. Should he fall, they "
        "will simply die where they stand.",
        [('stat_melee_attack', 8.0, 'add')],                        # v44 (author): was weapon damage x1.1
        'wh3_dlc29_unit_passive_crush_the_weak'),
}

# Ability copies (v49, author 2026-12-03): key -> (CA ability, name, tooltip, intercept range, extra auto-deactivate flags).
# The copy uses CA's own phases (all of them, e.g. Defensive Stance's buffer + stance) and keeps CA's deactivate flags.
# 'no_commander_class_allies_in_intercept_range' (CA: Temple Guard's Sacred Duty 55 m, Gorbad's Boyz 35 m) switches the
# passive off while no friendly lord or hero is within the intercept range.
ABILITY_COPIES = {
    'druchii_tech_passive_dreadspears_defensive_stance': (
        'wh3_main_unit_passive_defensive_stance', 'Defensive Stance',
        "Become like the mountain: immovable, stronger over time, and nigh-on impossible to assail. Only while a friendly "
        "lord or hero is within 40m: the Dreadspears hold their ground for their commander, not for themselves.",
        40.0, ['no_commander_class_allies_in_intercept_range']),
}

# New effects: key -> (CA template effect (icon, priority, category), kind, bonus value or attribute, unit set, text).
# kind 'set' = effect_bonus_value_ids_unit_sets; 'attribute' = unit_set_unit_attribute_junctions + enable.
E = 'druchii_tech_effect_'
NEW_EFFECTS = {
    E + 'bleakswords_bonus_vs_infantry': ('wh2_dlc10_effect_force_stat_bonus_vs_infantry_witchelves_executioners', 'set',
                                          'damage_vs_infantry', S + 'bleakswords', 'Bonus vs Infantry: %+n for Bleakswords units'),
    E + 'watchtower_leadership': ('wh2_main_effect_force_stat_leadership_def_militia_corsair_darkrider', 'set', 'morale',
                                  S + 'watchtower', 'Leadership: %+n for Bleakswords, Dreadspears, Darkshards, Dark Riders and Reaper Bolt Thrower units'),
    # v37 (author 2026-12-02): Bleakswords melee defence +3 removed; the Dreadspears' Expert Charge Defence -> CA's
    # Defensive Stance passive (Jade Warriors: standing still, bracing x1.1 then x1.25 and armour +10; off when moving).
    # v49 (author): own copy of the passive, only while a friendly lord or hero is near (ABILITY_COPIES).
    E + 'dreadspears_defensive_stance': ('wh3_main_effect_ability_enable_defensive_stance', 'ability_enable',
                                         'druchii_tech_passive_dreadspears_defensive_stance', S + 'dreadspears',
                                         'Passive ability: "Defensive Stance" for Dreadspears units (only near a friendly '
                                         'lord or hero)'),
    # v6 (author): Darkshards range +10% (was reload); Dark Riders (Repeater Crossbows) + Raven Heralds reload (was charge +15%).
    # v7 (author 2026-12-01): Darkshards reload -10% and ammunition +10% (v6 had range +10%); Dark Riders charge +15%
    # (back) and the crossbow version's reload -10% (speed moved to Ascension Through Battle).
    E + 'darkshards_reload': ('wh2_main_effect_force_stat_reload_time_reduction_def_darkrider_shade', 'set', 'reload',
                              S + 'darkshards', 'Reload time reduction: %+n% for Darkshards units'),
    E + 'darkshards_ammo': ('wh2_main_effect_force_stat_ammunition_def_crossbows_corsair_darkrider_shade', 'set', 'ammo_mod',
                            S + 'darkshards', 'Ammunition: %+n% for Darkshards units'),
    E + 'dark_riders_crossbows_reload': ('wh2_main_effect_force_stat_reload_time_reduction_def_darkrider_shade', 'set', 'reload',
                                         S + 'dark_riders_crossbows', 'Reload time reduction: %+n% for Dark Riders (Repeater Crossbows) units'),
    E + 'dark_riders_charge': ('wh2_dlc12_effect_force_stat_charge_bonus_pct_skv_war_machines', 'set', 'charge_bonus',
                               S + 'dark_riders_split', 'Charge bonus: %+n% for Dark Riders units'),
    E + 'ascension_speed': ('wh2_main_effect_force_stat_speed_def_shades_darkriders', 'set', 'mod_land_movement_battle',
                            S + 'ascension', 'Speed: %+n% for Dreadspears, Bleakswords, Darkshards, Black Ark Corsairs and Dark Riders units'),
    # Legacy of Nagarythe (v3; was Martial Society + missile block in v1/v2).
    E + 'nagarythe_recruit_rank': ('wh2_main_effect_tech_unit_xp_levels_def_militia', 'set', 'unit_xp_mod', S + 'nagarythe',
                                   'Recruit rank: %+n for Dreadspears, Darkshards, Bleakswords and Black Ark Corsairs units'),
    E + 'nagarythe_xp_gain': ('wh3_dlc20_effect_xp_gain_all_units', 'set', 'xp_gain_rate_mod', S + 'nagarythe',
                              'Unit experience gain: %+n% for Dreadspears, Darkshards, Bleakswords and Black Ark Corsairs units'),
    E + 'nagarythe_vigour': ('wh2_dlc10_effect_force_stat_vigour_loss_reduction_hellebron', 'set', 'unit_fatigue_resistance_mod',
                             S + 'nagarythe', 'Vigour loss reduction: %+n% for Dreadspears, Darkshards, Bleakswords and Black Ark Corsairs units'),
    # Era 1 Beasts & Plunder (author 2026-11-30).
    E + 'corsairs_vanguard': ('wh_main_effect_attribute_enable_vanguard_deployment', 'attribute', 'guerrilla_deploy',
                              S + 'corsairs', 'Attribute: Vanguard Deployment for Black Ark Corsairs units'),
    E + 'harpies_kharibdyss_upkeep': ('wh2_main_effect_building_upkeep_reduction_def_harpy_hydra', 'set', 'upkeep_mod',
                                      S + 'harpies_kharibdyss', 'Upkeep: %+n% for Harpies and Kharibdyss units'),
    # Display-only lines (no bonus value): the work is done by script/campaign/mod/druchii_tech_tree.lua.
    E + 'black_ark_captives_display': ('wh_main_effect_force_all_campaign_captives', 'text', None, None,
                                       'Casualties captured post-battle: %+n% for Black Ark armies'),
    E + 'raiding_slaves_display': ('wh2_main_effect_economy_gdp_mod_slaves_def', 'text', None, None,
                                   'Slaves gained from raiding: %+n%'),
    # Era 3 Military (v16, author 2026-12-01).
    E + 'dark_riders_recruit_cost': ('wh2_main_effect_tech_recruitment_cost_reduction_def_shades_darkriders', 'set', 'cost_mod',
                                     S + 'dark_riders', 'Recruitment cost: %+n% for Dark Riders units'),
    E + 'war_hydra_contempt': ('wh3_main_effect_attribute_enable_contempt', 'attribute', 'contempt', S + 'war_hydra',
                               'Attribute: Contempt for War Hydra units'),
    E + 'black_guard_physical_resistance': ('wh2_dlc10_effect_force_stat_physical_resistance_hellebron_witch_elves', 'set',
                                            'unit_damage_resistance_physical_mod', S + 'black_guard',
                                            'Physical resistance: %+n% for Black Guard of Naggarond units'),
    E + 'black_guard_unyielding_assault': ('wh3_cp1_effect_attribute_unyielding_assault_cth_constructs_rank7', 'attribute',
                                           'unyielding_assault', S + 'black_guard',
                                           'Attribute: Unyielding Assault for Black Guard of Naggarond units'),
    E + 'black_iron_extra_armour': ('wh2_main_effect_force_stat_armour_def_militia', 'set', 'armour_mod', S + 'black_iron_extra',
                                    'Armour: %+n for Cold One units, Dreadlords and Masters'),
    E + 'beast_hide_missile_resistance': ('wh2_main_effect_force_stat_missile_resistance_archers_seaguard_boltthrower_sister_shadow_rank7',
                                          'set', 'unit_damage_resistance_missile_mod', S + 'beast_hide',
                                          'Missile resistance: %+n% for Black Ark Corsairs, Shades, Dark Riders, Doomfire Warlocks and Scourgerunner Chariot units'),
    # Era 3 Society (v24, author 2026-12-01).
    # v49 (author): Dreadlord poison left the tech tree; it is a Dreadlord skill now (Druchii_Cult-Characters_MOD).
    # v50 (author): Arenas of Naggaroth's melee lines, Harnessed Fury's Hydra/Kharibdyss effects + Medusas and Dragons.
    E + 'arenas_melee_attack': ('wh2_main_effect_force_stat_melee_attack_hydra', 'set', 'melee_attack_mod', S + 'arenas',
                                'Melee attack: %+n for War Hydra, Kharibdyss, Bloodwrack Medusa, Bloodwrack Shrine and Black Dragon units'),
    E + 'arenas_melee_defence': ('wh2_main_effect_force_stat_melee_defence_def_hydra', 'set', 'melee_defence_mod', S + 'arenas',
                                 'Melee defence: %+n for War Hydra, Kharibdyss, Bloodwrack Medusa, Bloodwrack Shrine and Black Dragon units'),
    E + 'arenas_shrine_leadership': ('wh2_main_effect_force_stat_leadership_def_beasts', 'set', 'morale', S + 'bloodwrack_shrine',
                                     'Leadership: %+n for Bloodwrack Shrine units'),   # v53: CA's beasts line lacks it
    # v35 (author 2026-12-02): Stalk is now a base attribute of the Warlocks (Druchii_Units_MOD), so the tech gives
    # CA's Soul Hunters passive instead (Hellstriders: charge, leadership and ward save that grow with kills).
    E + 'warlocks_soul_hunters': ('wh3_dlc20_effect_ability_soulhunters_seeker_chariots', 'ability_enable',
                                  'wh3_main_unit_passive_soul_hunters', S + 'doomfire_warlocks',
                                  'Passive ability: "Soul Hunters" for Doomfire Warlocks units'),
    E + 'khainite_speed': ('wh2_main_effect_force_stat_speed_def_shades_darkriders', 'set', 'mod_land_movement_battle',
                           S + 'khainite_fervour', 'Speed: %+n% for Death Hags, Khainite Assassins and Har Ganeth Executioners units'),
    E + 'dreadlords_masters_leadership': ('wh2_main_effect_force_stat_leadership_def_militia_corsair_darkrider', 'set', 'morale',
                                          S + 'dreadlords_masters',
                                          'Leadership: %+n for Dreadlords and embedded [[img:icon_hero]][[/img]]Masters'),
    E + 'physical_resistance_vs_chaos': ('wh3_dlc25_effect_force_stat_physical_resist_vs_plagued', 'context',
                                         ('unit_damage_resistance_physical_mod', 'fighting_culture_daemons_chaos_norsca'), None,
                                         'Physical resistance: %+n% when fighting against Warriors of Chaos, Daemons of Chaos '
                                         'and Norsca'),
    E + 'dreadlord_army_upkeep': ('wh3_dlc26_effect_force_all_campaign_upkeep_arbaal_factionwide', 'set', 'upkeep_mod',
                                  'all_units', 'Upkeep: %+n%'),
    E + 'dreadlord_army_upkeep_display': ('wh3_dlc26_effect_force_all_campaign_upkeep_arbaal_factionwide', 'text', None, None,
                                          "Upkeep: %+n% for units in a Dreadlord's army"),
    E + 'watchtowers_sight_display': ('wh2_dlc14_effect_line_of_sight_mod_region', 'text', None, None,
                                      'Campaign line of sight: %+n% for the northern watchtowers (Dargoth, Kauark, Nagrar, '
                                      'Shagrath) when held by you or your vassals (player only)'),
    # v27 (author 2026-12-01): Claws of Khaine without Black Dragons, Bloodwrack Medusas and feral monsters.
    E + 'claws_beasts_cost': ('wh2_main_effect_tech_recruitment_cost_reduction_def_beasts', 'set', 'cost_mod', S + 'beasts',
                              'Recruitment cost: %+n% for Harpies, War Hydra and Kharibdyss units'),
    E + 'claws_beasts_upkeep': ('wh2_main_effect_tech_upkeep_cost_reduction_def_beasts', 'set', 'upkeep_mod', S + 'beasts',
                                'Upkeep: %+n% for Harpies, War Hydra and Kharibdyss units'),
    # v27b: own copies of vanilla effects on split sets (Shields and Spears!, Rain of Death); several bonus values each.
    E + 'sns_missile_strength': ('wh2_main_effect_force_stat_missile_damage_def_darkshard_corsairs', 'set',
                                 ('missile_damage_mod_mult', 'missile_damage_ap_mod_mult'), S + 'sns_missile',
                                 'Missile strength: %+n% for Darkshards and Black Ark Corsairs units'),
    E + 'sns_weapon_strength': ('wh2_main_effect_force_stat_weapon_strength_def_militia_corsairs', 'set',
                                ('melee_damage_mod_mult', 'melee_damage_ap_mod_mult'), S + 'sns_melee',
                                'Weapon strength: %+n% for Dreadspears, Bleakswords, Darkshards and Black Ark Corsairs units'),
    E + 'rain_ammo': ('wh2_main_effect_force_stat_ammunition_def_crossbows_corsair_darkrider_shade', 'set', 'ammo_mod', S + 'rain',
                      'Ammunition: %+n% for Darkshards, Black Ark Corsairs, Dark Riders and Shades units'),
    E + 'rain_range': ('wh2_main_effect_force_stat_range_def_darkshards_shades_darkrider_corsair', 'set', 'range_mod', S + 'rain',
                       'Range: %+n% for Darkshards, Black Ark Corsairs, Dark Riders and Shades units'),
    # v28: the author's Slavemaster hero (engineer slot; the Dark Elves have no other engineer hero)
    E + 'slavemaster_recruit_rank': ('wh2_dlc14_effect_agent_recruitment_xp_def_master', 'agent', ('recruitment_level', 'engineer'),
                                     None, 'Hero recruit rank: %+n for Slavemasters'),
    # Supremacy & Treachery: Black Ark sight (script bundle druchii_tech_bundle_black_ark_sight)
    E + 'black_ark_sight_display': ('wh_main_effect_agent_field_line_of_sight_mod', 'text', None, None,
                                    'Campaign line of sight: %+n% for Black Ark armies'),
    E + 'black_guard_malice': ('wh3_dlc25_effect_ability_enable_weapons_of_malice_army', 'ability_enable',
                               'druchii_tech_passive_black_guard_malice', S + 'black_guard',
                               "Passive ability: \"The Witch King's Malice\" for Black Guard of Naggarond units (melee attack "
                               "+8 while their general stands)"),
    E + 'executioners_armour': ('wh2_main_effect_force_stat_armour_def_militia', 'set', 'armour_mod', S + 'executioners',
                                'Armour: %+n for Har Ganeth Executioners units'),       # v45: Bloodforged Platemail
    E + 'black_guard_armour': ('wh2_main_effect_force_stat_armour_def_militia', 'set', 'armour_mod', S + 'black_guard',
                               'Armour: %+n for Black Guard of Naggarond units'),
    # v47 (author): the Masters' +2 joins the Dreadlords' line (same effect, one tooltip line).
    E + 'dreadlord_recruit_rank': ('wh2_dlc13_faction_trait_wulfhart_recruit', 'agent_subtype',
                                   ('recruitment_level', ['wh2_main_def_dreadlord', 'wh2_main_def_dreadlord_fem',
                                                          'wh2_dlc14_def_master']), None,
                                   'Recruit rank: %+n for Dreadlords and Masters'),
    # v54 Pit-Blooded (author 2026-12-06)
    E + 'black_dragon_physical_resistance': ('wh2_dlc10_effect_force_stat_physical_resistance_hellebron_witch_elves', 'set',
                                             'unit_damage_resistance_physical_mod', 'def_dragons',
                                             'Physical resistance: %+n% for Black Dragon units'),
    E + 'high_beastmaster_recruit_rank': ('wh2_dlc13_faction_trait_wulfhart_recruit', 'agent_subtype',
                                          ('recruitment_level', ['wh2_dlc14_def_high_beastmaster']), None,
                                          'Recruit rank: %+n for High Beastmasters'),
    # v56 The Exiles (author 2026-12-06): display lines for the script's per-unit army bundle, and Shades recruit rank.
    # v57 Supremacy of the Seas (author 2026-12-07)
    E + 'fleetmaster_recruit_rank': ('wh2_dlc13_faction_trait_wulfhart_recruit', 'agent_subtype',
                                     ('recruitment_level', ['wh2_main_def_black_ark', 'wh2_main_def_black_ark_blessed_dread']),
                                     None, 'Recruit rank: %+n for Fleetmasters'),
    E + 'corsairs_recruit_rank': ('wh2_main_effect_tech_unit_xp_levels_def_militia', 'set', 'unit_xp_mod', S + 'corsairs',
                                  'Recruit rank: %+n for Black Ark Corsairs units'),
    E + 'corsairs_melee_attack': ('wh2_main_effect_force_stat_melee_attack_witchelf_blackguard_executioner', 'set',
                                  'melee_attack_mod', S + 'corsairs', 'Melee attack: %+n for Black Ark Corsairs units'),
    E + 'seas_kharibdyss_cap_display': ('wh2_dlc15_effect_unit_cap_mistwalkers_melee', 'text', None, None,
                                        'Unit capacity: %+n for Kharibdyss units per Black Ark in the faction'),
    # v64 Death Night Cometh! (author 2026-12-07). Stalk sits in the script's rite bundle (DEATH_NIGHT_BUNDLE); the two
    # text lines show the rite-only effects on the tech.
    E + 'death_night_witch_elves_stalk': ('wh2_dlc11_effect_attribute_enable_stalk_corsairs', 'attribute', 'stalk',
                                          S + 'death_night_stalk',
                                          'Attribute: Stalk for Witch Elves units, Death Hags and Crone Hellebron (on foot)'),
    # v67 Placeholder 3 (author 2026-12-07): charge +20% while Sacrifice to Khaine is active (script bundle KHAINE_CHARGE_BUNDLE).
    E + 'khaine_rite_charge': ('wh2_dlc12_effect_force_stat_charge_bonus_pct_skv_war_machines', 'set', 'charge_bonus',
                               S + 'khaine_rite_charge', 'Charge bonus: %+n% for Witch Elves and Sisters of Slaughter '
                               'units, Death Hags and Crone Hellebron'),
    E + 'khaine_rite_charge_display': ('wh2_dlc12_effect_force_stat_charge_bonus_pct_skv_war_machines', 'text', None, None,
                                       'Charge bonus: %+n% for Witch Elves and Sisters of Slaughter units, Death Hags and '
                                       'Crone Hellebron while Sacrifice to Khaine is active'),
    # v69 Brides of Khaine (author 2026-12-07): armour-piercing melee damage +20% (AP part only) during the rite, same units.
    E + 'khaine_rite_ap': ('wh2_dlc09_effect_force_stat_weapon_strength_tmb_all_monster_rank7', 'set', 'melee_damage_ap_mod_mult',
                           S + 'khaine_rite_charge', 'Armour-piercing weapon damage: %+n% for Witch Elves and Sisters of '
                           'Slaughter units, Death Hags and Crone Hellebron'),
    E + 'khaine_rite_ap_display': ('wh2_dlc09_effect_force_stat_weapon_strength_tmb_all_monster_rank7', 'text', None, None,
                                   'Armour-piercing weapon damage: %+n% for Witch Elves and Sisters of Slaughter units, '
                                   'Death Hags and Crone Hellebron while Sacrifice to Khaine is active'),
    # v70 (author 2026-12-07): card-only effects. Era 4 techs whose bonuses come from a script bundle had display lines
    # only, so the tooltip drew no unit cards for those units. These draw the cards: empty text (no line, CA's way of
    # hiding an effect) and value 0 on melee attack (no gameplay change).
    E + 'cards_death_night': ('wh2_main_effect_force_stat_melee_attack_witchelf_blackguard_executioner', 'set',
                              'melee_attack_mod', S + 'cards_death_night', ''),
    E + 'cards_brides': ('wh2_main_effect_force_stat_melee_attack_witchelf_blackguard_executioner', 'set',
                         'melee_attack_mod', S + 'cards_brides', ''),
    E + 'cards_exiles': ('wh2_main_effect_force_stat_melee_attack_witchelf_blackguard_executioner', 'set',
                         'melee_attack_mod', S + 'cards_exiles', ''),
    E + 'cards_seas': ('wh2_main_effect_force_stat_melee_attack_witchelf_blackguard_executioner', 'set',
                       'melee_attack_mod', S + 'cards_seas', ''),
    E + 'death_night_assassin_success_display': ('wh2_main_effect_agent_action_success_chance_def_khainite_assassin', 'text',
                                                 None, None, 'Hero action success chance: %+n% for Khainite Assassins '
                                                 'while Sacrifice to Khaine is active'),
    E + 'death_night_stalk_display': ('wh2_dlc11_effect_attribute_enable_stalk_corsairs', 'text', None, None,
                                      'Attribute: Stalk for Witch Elves units, Death Hags and Crone Hellebron (on foot) '
                                      'while Sacrifice to Khaine is active'),
    E + 'exiles_riders_sight_display': ('wh_main_effect_agent_field_line_of_sight_mod', 'text', None, None,
                                        'Campaign line of sight: %+n% for an army per Dark Riders unit in it'),
    E + 'exiles_riders_ambush_defence_display': ('wh_main_effect_force_army_campaign_ambush_defence_success_chance', 'text',
                                                 None, None, 'Ambush defence chance: %+n% for an army per Dark Riders unit in it'),
    E + 'exiles_shades_ambush_display': ('wh_main_effect_force_army_campaign_ambush_attack_success_chance', 'text', None,
                                         None, 'Ambush success chance: %+n% for an army per Shades unit in it'),
    E + 'shades_recruit_rank': ('wh2_main_effect_tech_unit_xp_levels_def_militia', 'set', 'unit_xp_mod', S + 'shades',
                                'Recruit rank: %+n for Shades units'),
    E + 'dread_majesty_leadership': ('wh2_main_effect_force_stat_leadership_def_elite_inf', 'set', 'morale', S + 'dread_majesty',
                                     'Leadership: %+n for Shades, Black Guard of Naggarond and Cold One units'),
    E + 'cold_ones_upkeep': ('wh2_main_effect_building_upkeep_reduction_def_harpy_hydra', 'set', 'upkeep_mod', S + 'cold_ones',
                             'Upkeep: %+n% for Cold One Knights, Cold One Dread Knights and Cold One Chariot units'),
    E + 'chaos_norsca_relations': ('wh2_main_faction_political_diplomacy_mod_technology_dark_elves', 'subculture',
                                   ('diplomatic_mod_tech', ['wh_main_sc_chs_chaos', 'wh3_main_sc_dae_daemons', 'wh3_main_sc_kho_khorne',
                                                            'wh3_main_sc_nur_nurgle', 'wh3_main_sc_sla_slaanesh',
                                                            'wh3_main_sc_tze_tzeentch', 'wh_dlc08_sc_nor_norsca']), None,
                                   'Diplomatic relations: %+n with Warriors of Chaos, Daemons of Chaos and Norsca'),
    E + 'khaine_rite_cooldown': ('wh2_twa03_effect_cooldown_mod_ritual_def_hekarti', 'ritual', ('cooldown_mod', ['wh2_main_ritual_def_khaine']),
                                 None, 'Cooldown: %+n turns for Sacrifice to Khaine'),
    # v58 (author 2026-12-07): replaces the cooldown line in Cult of Khaine Ascends. Its own key, so it adds up with CA's
    # Sacrifice to Khaine cost effects (Hellebron's, Rakarth's, faction rewards) instead of replacing them.
    E + 'khaine_rite_slave_cost': ('wh2_twa03_effect_slave_cost_mod_ritual_def_khaine', 'ritual',
                                   ('percentage_cost_mod', ['wh2_main_ritual_def_khaine']), None,
                                   'Slave cost: %+n% for Sacrifice to Khaine'),
    # v58 Bloodforged Platemail (author 2026-12-07)
    # v59 (author 2026-12-07): Perfect Vigour instead of speed +10% (CA's attribute key fatigue_immune).
    E + 'executioners_perfect_vigour': ('wh2_dlc10_effect_attribute_enable_perfect_vigour', 'attribute', 'fatigue_immune',
                                        S + 'executioners', 'Attribute: Perfect Vigour for Har Ganeth Executioners units'),
    E + 'executioners_missile_resistance': ('wh2_main_effect_force_stat_missile_resistance_archers_seaguard_boltthrower_sister_shadow_rank7',
                                            'set', 'unit_damage_resistance_missile_mod', S + 'executioners',
                                            'Missile resistance: %+n% for Har Ganeth Executioners units'),
    E + 'other_rites_cooldown': ('wh2_twa03_effect_cooldown_mod_ritual_def_hekarti', 'ritual',
                                 ('cooldown_mod', ['wh2_main_ritual_def_atharti', 'wh2_main_ritual_def_hekarti',
                                                   'wh2_main_ritual_def_mathlann', 'wh2_dlc10_ritual_def_drakira',
                                                   'wh2_dlc11_ritual_def_anath_raema', 'wh2_dlc14_ritual_def_warmaster',
                                                   'wh2_dlc14_ritual_def_witch_king', 'wh2_twa03_ritual_def_beasthunt']),
                                 None, 'Cooldown: %+n turns for every other Dark Elf rite'),
    # Era 4 (v41, author 2026-12-03): CA's elite-infantry leadership +5 split in two (same CA sets).
    E + 'elite_leadership_shades_black_guard': ('wh2_main_effect_force_stat_leadership_def_elite_inf', 'set', 'morale',
                                                S + 'shades_black_guard', 'Leadership: %+n for Shades and Black Guard of Naggarond units'),
    E + 'elite_leadership_khainite': ('wh2_main_effect_force_stat_leadership_def_elite_inf', 'set', 'morale', S + 'khainite_elite',
                                      'Leadership: %+n for Witch Elves, Har Ganeth Executioners and Sisters of Slaughter units'),
    # City Guard (v13, author 2026-12-01): in the script-applied bundle below, plus display lines on Upgrade II.
    E + 'city_guard_formed_attack': ('wh3_main_effect_enable_attribute_formed_attack_tomb_guard', 'attribute', 'formed_attack',
                                     S + 'city_guard', 'Attribute: Formation Attack for Bleakswords, Darkshards and Dreadspears units'),
    E + 'city_guard_darkshards_ammo': ('wh2_main_effect_force_stat_ammunition_def_crossbows_corsair_darkrider_shade', 'set', 'ammo_mod',
                                       S + 'city_guard_ammo', 'Ammunition: %+n% for Darkshards and Reaper Bolt Thrower units'),
    E + 'city_guard_display': ('wh3_main_effect_enable_attribute_formed_attack_tomb_guard', 'text', None, None,
                               'City Guard: Formation Attack for Bleakswords, Darkshards and Dreadspears when defending a settlement'),
    E + 'city_guard_ammo_display': ('wh2_main_effect_force_stat_ammunition_def_crossbows_corsair_darkrider_shade', 'text', None, None,
                                    'City Guard: ammunition %+n% for Darkshards and Reaper Bolt Throwers when defending a settlement'),
    # Era 2 Society (v12, author 2026-12-01).
    E + 'executioners_executor': ('wh3_dlc29_effect_attribute_executor_vlad', 'attribute', 'executor', S + 'executioners',
                                  'Attribute: Executioner for Har Ganeth Executioners units'),
    E + 'witch_elves_sisters_melee_attack': ('wh2_main_effect_force_stat_melee_attack_witchelf_blackguard_executioner', 'set',
                                             'melee_attack_mod', S + 'witch_elves_sisters',
                                             'Melee attack: %+n for Witch Elves and Sisters of Slaughter units'),
    # Era 2 Military (v10, author 2026-12-01).
    E + 'shielded_line_melee_defence': ('wh2_main_effect_force_stat_melee_defence_def_blackguard', 'set', 'melee_defence_mod',
                                        S + 'shielded_line', 'Melee defence: %+n for Dreadspears, Bleakswords and Darkshards (Shields) units'),
    E + 'bolt_throwers_range': ('wh2_main_effect_force_stat_range_def_darkshards_shades_darkrider_corsair', 'set', 'range_mod',
                                S + 'bolt_throwers', 'Range: %+n% for Reaper Bolt Thrower units'),
    E + 'bolt_throwers_recruit_rank': ('wh2_main_effect_tech_unit_xp_levels_def_militia', 'set', 'unit_xp_mod', S + 'bolt_throwers',
                                       'Recruit rank: %+n for Reaper Bolt Thrower units'),
    E + 'shades_reload': ('wh2_main_effect_force_stat_reload_time_reduction_def_darkrider_shade', 'set', 'reload',
                          S + 'shades', 'Reload time reduction: %+n% for Shades units'),     # v11: Shades only
    E + 'shades_warlocks_speed': ('wh2_main_effect_force_stat_speed_def_shades_darkriders', 'set', 'mod_land_movement_battle',
                                  S + 'shades_warlocks', 'Speed: %+n% for Shades and Doomfire Warlock units'),
    E + 'shades_snipe': ('wh2_dlc17_effect_enable_attribute_snipe_rangers', 'attribute', 'snipe',
                         S + 'shades', 'Attribute: Snipe for Shades units'),
    E + 'warlocks_devastating_flanker': ('wh3_dlc25_effect_force_ability_devastating_flanker_emp_reiksguard', 'attribute',
                                         'devastating_flanker', S + 'doomfire_warlocks',
                                         'Attribute: Devastating Flanker for Doomfire Warlocks units'),
    E + 'corsairs_shades_reload': ('wh2_main_effect_force_stat_reload_time_reduction_def_darkrider_shade', 'set', 'reload',
                                   S + 'corsair_handbows_shades', 'Reload time reduction: %+n% for Black Ark Corsairs (Handbows) and Shades units'),
    # Era 2 Beasts & Plunder (v8, author 2026-12-01).
    E + 'cold_ones_mass': ('wh3_dlc25_effect_force_stat_mass_nur_cavalry_chariot_warbeast_ground', 'set', 'unit_mass_percentage_mod',
                           S + 'cold_ones', 'Unit mass: %+n% for Cold One Knights, Cold One Dread Knights and Cold One Chariot units'),
    E + 'cold_ones_charge': ('wh2_dlc12_effect_force_stat_charge_bonus_pct_skv_war_machines', 'set', 'charge_bonus',
                             S + 'cold_ones', 'Charge bonus: %+n% for Cold One Knights, Cold One Dread Knights and Cold One Chariot units'),
    E + 'hydra_kharibdyss_replenishment': ('wh2_dlc09_effect_replenishment_tmb_tomb_guard', 'set', 'replenishment_percentage_bonus',
                                           S + 'hydra_kharibdyss', 'Casualty replenishment rate: %+n% for War Hydra and Kharibdyss units'),
    E + 'beasts_xp_gain': ('wh3_dlc20_effect_xp_gain_all_units', 'set', 'xp_gain_rate_mod', S + 'beasts',
                           'Unit experience gain: %+n% for Harpies, War Hydra and Kharibdyss units'),
    E + 'endless_toil_display': ('wh_main_effect_building_construction_cost_mod', 'text', None, None,
                                 'Construction cost: %+n% per iron mine, marble quarry or timber mill in the province'),
    # Endless Toil's real effect: a copy of CA's construction cost effect (own key, so the marble quarries' own vanilla
    # construction cost row isn't overridden), on the Dark Elf resource buildings, active once the tech is researched.
    E + 'endless_toil_construction': ('wh_main_effect_building_construction_cost_mod', 'basic', ('building_cost_mod', 'building_conversion_cost_mod'),
                                      None, 'Construction cost: %+n% for all buildings (Endless Toil)'),
    # Choose or Die! (v6, author): Hushalta, CA's army casualty replenishment under its own name.
    E + 'hushalta_replenishment': ('wh_main_effect_force_all_campaign_replenishment_rate', 'basic', 'replenishment_percentage_bonus',
                                   None, "Hushalta (\"Mother's Milk\"): casualty replenishment rate %+n%"),   # v7: on Upgrade I
}
# The Cult of Pleasure's own tree (author 2026-12-10): its sets, groups and effects (cult_tech_tree.py)
import cult_tech_tree as _cult_tree
assert not set(_cult_tree.CULT_SETS) & set(UNIT_SETS) and not set(_cult_tree.CULT_GROUPS) & set(GROUPS)
assert not set(_cult_tree.CULT_EFFECTS) & set(NEW_EFFECTS)
UNIT_SETS.update(_cult_tree.CULT_SETS)
GROUPS.update(_cult_tree.CULT_GROUPS)
NEW_EFFECTS.update(_cult_tree.CULT_EFFECTS)
HIDDEN_SETS |= _cult_tree.CULT_HIDDEN_SETS            # 2026-12-14: the Cultist's second variant (hidden twin)

# Bundles and slave factor for the script (Battle as Business). The Black Ark bundle is applied by the script to each
# Black Ark army (force type SEA_LOCKED_HORDE, as Naggarond's Glorious Torment) and refreshed every turn.
BLACK_ARK_CAPTIVES_BUNDLE = 'druchii_tech_bundle_black_ark_captives'

# Building effects that switch on with a tech: (building, effect, scope, value, tech). Each tech gets a context
# expression druchii_tech_has_<tech>. Several such buildings in one province stack (one row per building).
TECH_BUILDING_EFFECTS = [
    (f'wh2_main_def_resource_{res}_{lvl}', E + 'endless_toil_construction', 'province_to_region_own', -5.0, 'druchii_tech_def_1_2_3')   # v9 (author): -5% each, stacking
    for res in ('iron', 'marble', 'wood') for lvl in (1, 2, 3)
]
RAIDING_FACTOR = 'druchii_tech_battle_as_business_raiding'
# City Guard (Upgrade II): applied by the script to a Dark Elf faction's defending forces in a settlement battle.
CITY_GUARD_BUNDLE = 'druchii_tech_bundle_city_guard'
# Frontier Punishment Duty (Era 3 Society): applied by the script.
DREADLORD_UPKEEP_BUNDLE = 'druchii_tech_bundle_dreadlord_upkeep'      # force: armies led by a Dreadlord
WATCHTOWER_SIGHT_BUNDLE = 'druchii_tech_bundle_watchtower_sight'      # region: the northern watchtowers
# Supremacy & Treachery (Era 3 Beasts & Plunder): applied by the script to Black Ark armies.
BLACK_ARK_SIGHT_BUNDLE = 'druchii_tech_bundle_black_ark_sight'
# The Exiles (Era 4 Beasts & Plunder, v56): the script builds this bundle per army (custom effect values).
EXILES_BUNDLE = 'druchii_tech_bundle_exiles'
# Supremacy of the Seas (Era 4 Beasts & Plunder, v57): the script builds this faction bundle with the Kharibdyss cap
# effect below, value = the faction's Black Arks.
SEAS_BUNDLE = 'druchii_tech_bundle_supremacy_of_the_seas'
SEAS_KHARIBDYSS_CAP = 'druchii_tech_effect_kharibdyss_cap_per_black_ark'
KHARIBDYSS_UNIT = 'wh2_dlc10_def_mon_kharibdyss_0'
# Death Night Cometh! (Era 4 Society, v64): the script puts this faction bundle on while Sacrifice to Khaine is active.
DEATH_NIGHT_BUNDLE = 'druchii_tech_bundle_death_night_cometh'
# Placeholder 3 (Era 4 Society, v67): likewise, charge +20% while Sacrifice to Khaine is active.
KHAINE_CHARGE_BUNDLE = 'druchii_tech_bundle_khaine_rite_charge'

# --------------------------------------------------------------------------
# The author's changes
# --------------------------------------------------------------------------
FORCE = 'faction_to_force_own_unseen'   # CA's scope for every unit effect in this tree
CHANGES = {
    'wh2_main_tech_def_1_0_0': {                        # Upgrade I (v7): vanilla Black Ark growth +3 + Hushalta +3%
        # Upgrade I is a remapped gate (it needs the replaced Battle as Business): 'set' goes onto its copy.
        'set': {(E + 'hushalta_replenishment', 'faction_to_character_own_unseen'): 3.0},   # CA's tech scope for it
        'name': 'The Land of Chill',                    # v34 (author)
    },
    'wh2_main_tech_def_0_1_3': {                        # Ascension Through Battle (v7): vanilla + speed +10%
        'set': {(E + 'ascension_speed', FORCE): 10.0},
        'name': 'Blooded in Battle',                    # v34 (author): was Ascension Through Battle
    },
    'wh2_main_tech_def_2_0_0': {                        # Upgrade II (v13): vanilla Black Ark growth +5 + City Guard lines
        # Upgrade II is a remapped gate (needs replaced branch heads): 'set' goes onto its copy. The real effect is the
        # script-applied bundle druchii_tech_bundle_city_guard (druchii_tech_tree.lua).
        'set': {(E + 'city_guard_display', 'faction_to_faction_own'): 1.0,
                (E + 'city_guard_ammo_display', 'faction_to_faction_own'): 20.0},
        'name': 'Dread Citadels',                       # v38 (author); v34 The Six Cities Rise
    },
    'wh2_main_tech_def_3_0_0': {                        # Upgrade III -> Empire of Chains (a remapped gate: 'set' goes on its copy)
        'name': 'Empire of Chains',
        # v39 (author): Blood & Death's settlement income +15% moved here (vanilla slaves +10%, Black Ark growth +8 kept).
        'set': {('wh_main_effect_technology_economy_gdp_mod_subsistence_dwarfs', 'faction_to_region_own_unseen'): 15.0},
    },
    # Era 4 (v39, author 2026-12-02): placeholders while the era is reworked.
    'wh2_main_tech_def_3_1_0': {                        # No Signs of Weakness -> The Witch King's Guard (v42): Shades + Black
        'replace': [                                    # Guard leadership, Serrated Blades' Black Guard effects (v41), and
            (E + 'dread_majesty_leadership', FORCE, 5.0),   # v47: Shades + Black Guard + Cold Ones in one line
            ('wh2_main_effect_tech_unit_xp_levels_def_coldones_chariots_global', 'faction_to_character_own_unseen', 2.0),  # v46: from Bred in Captivity
            (E + 'cold_ones_upkeep', FORCE, -10.0),         # v47 (author)
        ],                                              # v44: The Witch King's Malice moved to The Witch King's Guard
        'name': 'Dread Majesty',                        # v43 (author); v42 The Witch King's Guard
        'description': ("When the Witch King's banners ride to war, his warriors fear his displeasure far more than any "
                        "enemy. Shades, Black Guard and the Cold One riders of the noble houses hold where others flee."),
    },
    'wh2_main_tech_def_3_1_1': {                        # Bloodforged Platemail's node -> Study the Chaos Wastes (v44: swapped
        'replace': [                                    # places with Placeholder 2; vanilla Study the Chaos Wastes effects)
            ('wh2_dlc10_effect_force_stat_ward_save_doomfire_warlocks', FORCE, 10.0),
            ('wh2_dlc10_effect_tech_unit_xp_levels_def_doomfire_warlocks', 'faction_to_character_own_unseen', 2.0),
            ('wh2_main_effect_agent_recruitment_xp_def_sorceress', 'faction_to_province_own_unseen', 2.0),
            ('wh2_main_effect_agent_recruitment_xp_def_sorceress_hidden', FORCE, 2.0),
            (E + 'chaos_norsca_relations', 'faction_to_faction_own_unseen', 5.0),   # v47 (author)
        ],
        'name': 'Eyes of the Dark Convent',             # v46 (author): was Study the Chaos Wastes
        'description': ("The Sorceresses of the Dark Convent watch the world for the Witch King, and those who serve him "
                        "best are raised high. Their Doomfire Warlocks ride out protected by the Convent's darkest wards."),
    },
    'wh2_main_tech_def_3_3_3': {                        # Study the Chaos Wastes' node -> Death Night Cometh! (v64)
        # The rite-only lines are display; the script (druchii_tech_tree.lua, "Death Night Cometh!") puts
        # DEATH_NIGHT_BUNDLE on the faction while CA's Sacrifice to Khaine bundle is active.
        'replace': [
            ('wh2_main_effect_agent_recruitment_xp_def_khainite_assassin', 'faction_to_province_own_unseen', 2.0),
            ('wh2_main_effect_agent_recruitment_xp_def_khainite_assassin_hidden', FORCE, 2.0),
            (E + 'death_night_assassin_success_display', 'faction_to_faction_own', 20.0),
            (E + 'death_night_stalk_display', 'faction_to_faction_own', 1.0),
            (E + 'cards_death_night', FORCE, 0.0),          # v70: Witch Elves, Death Hag, Hellebron, Assassin cards
            # v74 (author 2026-12-08): both moved here from Cult of Khaine Ascends
            (E + 'khaine_rite_slave_cost', 'faction_to_faction_own_unseen', -33.0),   # v58 (author): was cooldown -5 (v44)
            (E + 'other_rites_cooldown', 'faction_to_faction_own_unseen', 5.0),       # v44 (author)
        ],
        'name': 'Death Night Cometh!',                  # v64 (author 2026-12-07); v51 Outlaws 2, v44 Placeholder 2
        'description': ("On Death Night no door in Naggaroth stays barred. The Assassins of Khaine move unseen through "
                        "the streets, and the Witch Elves stalk the dark for victims to drag to the Bloody-Handed God. "
                        "Every other rite must wait on Khaine's, and his altars ask ever fewer slaves."),
    },
    'wh2_main_tech_def_3_2_0': {                        # Under the Yoke -> Arenas of Naggaroth (v49, author)
        'replace': [
            ('wh2_main_effect_force_stat_leadership_def_beasts', FORCE, 5.0),   # v43: beasts only
            (E + 'arenas_melee_attack', FORCE, 5.0),        # v49: from Harnessed Fury; v50: + Medusas, Black Dragons
            (E + 'arenas_melee_defence', FORCE, 5.0),       # v49: from Harnessed Fury; v50: + Medusas, Black Dragons
            (E + 'arenas_shrine_leadership', FORCE, 5.0),   # v53: the Shrine gets the beasts' leadership too
        ],
        'name': 'Arenas of Naggaroth',
        'description': ("In the blood-soaked arenas of every Druchii city, beasts are pitted against slaves, captives and one "
                        "another for the delight of the crowds. The Beastmasters take note of what survives, and drive it "
                        "to war."),
    },
    'wh2_main_tech_def_3_2_1': {                        # Bewitch Dragon Eggs -> Pit-Blooded (v52 renamed, author 2026-12-06)
        'set': {                                        # v54 (author): vanilla armour +5, weapon strength +10% kept, plus
            (E + 'black_dragon_physical_resistance', FORCE): 5.0,
            (E + 'high_beastmaster_recruit_rank', 'faction_to_province_own_unseen'): 2.0,   # Wulfhart's scope, as Dreadlords
        },
        'name': 'Pit-Blooded',
    },
    'wh2_main_tech_def_3_2_2': {                        # Harnessed Fury -> The Exiles (v56, author 2026-12-06)
        # Per-unit army bonuses: the lines here are display only; the script (druchii_tech_tree.lua, "The Exiles") puts
        # a custom force bundle (EXILES_BUNDLE) on each army with 5 x its Dark Riders units (line of sight, ambush
        # defence) and 3 x its Shades units (ambush success).
        'replace': [
            (E + 'exiles_riders_sight_display', 'faction_to_faction_own', 5.0),
            (E + 'exiles_riders_ambush_defence_display', 'faction_to_faction_own', 5.0),
            (E + 'exiles_shades_ambush_display', 'faction_to_faction_own', 3.0),
            (E + 'shades_recruit_rank', 'faction_to_character_own_unseen', 2.0),   # CA's scope for recruit rank
            (E + 'cards_exiles', FORCE, 0.0),               # v70: Dark Rider cards (card only)
        ],
        'name': 'The Exiles',
        'description': ("Outcasts, scouts and killers who live beyond the cities' walls, the Shades and Dark Riders know "
                        "every pass and gully of the land. No army that rides with them is ever taken by surprise, and "
                        "few enemies see them coming."),
    },
    'wh2_main_tech_def_3_1_2': {                        # Ceremonial Weapons -> Placeholder 4 (v41: effects moved to Placeholder 1)
        'replace': [                                    # v44 (author)
            (E + 'black_guard_malice', FORCE, 1.0),     # melee attack +8 while their general stands
            (E + 'black_guard_armour', FORCE, 10.0),
            ('wh2_main_effect_force_stat_melee_defence_def_blackguard', FORCE, 5.0),     # v46: from Dread Majesty
            ('wh2_main_effect_force_stat_weapon_strength_def_blackguard', FORCE, 5.0),   # v46: from Dread Majesty
        ],
        'name': "The Witch King's Guard",               # v43 (author): was Placeholder 4
        'description': ("The Black Guard of Naggarond answer to Malekith alone. Clad in the finest black iron of the Tower, "
                        "they fight with all of the Witch King's malice while the general who leads them stands."),
    },
    'wh2_main_tech_def_3_1_3': {                        # Serrated Blades (v41): Cold Ones only (Black Guard effects moved)
        'replace': [
            ('wh2_main_effect_force_stat_melee_defence_def_coldones', FORCE, 5.0),
            ('wh2_main_effect_force_stat_weapon_strength_def_coldones', FORCE, 5.0),
            ('wh2_main_effect_force_stat_armour_coldones', FORCE, 5.0),              # v43: from Bloodforged Platemail
            (E + 'dreadlord_recruit_rank', 'faction_to_province_own_unseen', 2.0),   # v44 (author): Wulfhart's scope
        ],
        'name': 'Dreadlords Harnessing for War',        # v46 (author); v44 Lords of the Cold Ones; vanilla Serrated Blades
        'description': ("The highborn of Naggaroth ride to war on Cold Ones, and the Dreadlords who lead them are raised in "
                        "the saddle from childhood. Barbed harness and serrated blades make the charge of the noble houses "
                        "a thing of terror."),
    },
    'wh2_main_tech_def_3_3_0': {                        # A Life of Dread -> Cult of Khaine Ascends (v46; v40 Placeholder 1)
        'name': 'Cult of Khaine Ascends',               # v46 (author): was Placeholder 1
        'replace': [                                    # v41 (author): Ceremonial Weapons' effects + the Khainite share of
            ('wh2_main_effect_force_stat_melee_attack_executioners', FORCE, 5.0),          # No Signs of Weakness
            ('wh2_main_effect_force_stat_weapon_strength_def_executioners', FORCE, 5.0),
            (E + 'elite_leadership_khainite', FORCE, 5.0),  # v66 (author 2026-12-07): back from Placeholder 3
        ],
        'description': ("The temples of Khaine grow mighty across Naggaroth. Their Brides and Executioners march to war "
                        "in ever greater numbers."),                     # v74: slave-cost clause moved to Death Night Cometh!
    },
    'wh2_main_tech_def_3_2_3': {                        # Bred in Captivity -> Supremacy of the Seas (v57, author 2026-12-07)
        # Kharibdyss cap: the line here is display only; the script (druchii_tech_tree.lua, "Supremacy of the Seas")
        # puts a custom faction bundle (SEAS_BUNDLE) with unit capacity +1 per Black Ark of the faction.
        'replace': [
            (E + 'fleetmaster_recruit_rank', 'faction_to_character_own_unseen', 2.0),   # Dreadlords' line scope
            (E + 'corsairs_recruit_rank', 'faction_to_character_own_unseen', 2.0),
            (E + 'corsairs_melee_attack', FORCE, 5.0),
            (E + 'seas_kharibdyss_cap_display', 'faction_to_faction_own', 1.0),
            (E + 'cards_seas', FORCE, 0.0),                 # v70: Kharibdyss card
        ],
        'name': 'Supremacy of the Seas',              # v56 (author 2026-12-06); v51 Black Arks, was Placeholder 1
        'description': ("The Black Arks rule the oceans of the world. Their captains are chosen from the cruellest of "
                        "reavers, their Corsairs are blooded before they ever set foot on land, and in the flooded "
                        "pens below their decks the Kharibdysses wait to be loosed."),
    },
    'wh2_main_tech_def_3_3_1': {                        # Deadly Accountability's node -> Bloodforged Platemail (v43: swapped
        'replace': [                                    # places with Placeholder 2; Cold Ones armour moved to Serrated Blades)
            (E + 'executioners_armour', FORCE, 10.0),       # v45 (author): Executioners only (was CA's Executioners + Black Guard)
            (E + 'executioners_perfect_vigour', FORCE, 1.0),   # v59 (author 2026-12-07): replaces speed +10% (v58)
            (E + 'executioners_missile_resistance', FORCE, 15.0),   # v58 (author 2026-12-07)
        ],
        'name': 'Bloodforged Platemail',
        'description': ("Black steel, mixed with sacrificial blood and etched with powerful runes, makes the best armour "
                        "produced in Naggarond."),
    },
    'wh2_main_tech_def_3_3_2': {                        # Blood & Death -> Placeholder 3 (income moved to Empire of Chains,
        'replace': [                                    # corruption -1 dropped; v66 (author 2026-12-07): the Khainite
            # v67 (author 2026-12-07): Death Hag recruit rank +2 (CA's effects, as Khainite Fervour) and the rite charge
            # (display; the script puts KHAINE_CHARGE_BUNDLE on while Sacrifice to Khaine is active). Third effect: TBD.
            ('wh2_main_effect_agent_recruitment_xp_def_death_hag', 'faction_to_province_own_unseen', 2.0),
            ('wh2_main_effect_agent_recruitment_xp_def_death_hag_hidden', FORCE, 2.0),
            (E + 'khaine_rite_charge_display', 'faction_to_faction_own', 20.0),
            (E + 'khaine_rite_ap_display', 'faction_to_faction_own', 20.0),     # v69 (author 2026-12-07)
            (E + 'cards_brides', FORCE, 0.0),               # v70: Witch Elves, Sisters, Death Hag, Hellebron cards
        ],
                                                        # leadership went back to Cult of Khaine Ascends. The Cult's own node (Endless
        'name': 'Brides of Khaine',                     # Debauchery, ..._3_3_2_slaanesh) is separate and stays vanilla.
        # v68 (author 2026-12-07): name and lore; was Placeholder 3
        'description': ("The Death Hags lead the Brides of Khaine to war. While the cauldrons boil and the sacrifices go "
                        "on, the brides drink of their god and fall on the enemy in a frenzy no shield can stop."),
    },
    # Era 2 Society (v12, author 2026-12-01)
    'wh2_main_tech_def_1_3_0': {                        # Tempered in Blood: vanilla slaves +3% + diktats cost -5% (option B)
        'set': {('wh3_main_pooled_resource_slave_action_cost_mod', 'faction_to_region_own_unseen'): -5.0},
    },
    'wh2_main_tech_def_1_3_1': {                        # Temple Training Grounds -> Death Night Sacrifices
        'replace': [
            ('wh2_main_effect_building_unit_xp_levels_def_resource_medicine', 'faction_to_character_own_unseen', 2.0),   # vanilla
            (E + 'executioners_executor', FORCE, 1.0),
        ],
        'name': 'Death Night Sacrifices',
        'description': ("On Death Night the temples of Khaine run red. The Executioners of Har Ganeth lead the rites, and "
                        "what they learn at the altar they bring to the battlefield: no wounded foe is left to crawl away."),
    },
    'wh2_main_tech_def_1_3_2': {                        # Purge the Weak -> Culling the Unworthy
        'replace': [
            ('wh_main_effect_technology_economy_gdp_mod_subsistence_dwarfs', 'faction_to_region_own_unseen', 10.0),   # vanilla
            ('wh2_main_effect_tech_recruitment_cost_reduction_def_militia', FORCE, -5.0),
        ],
        'name': 'Culling the Unworthy',
        'description': ("The weak are culled from the cities, sold or sacrificed. Only the strong are drafted, and the "
                        "regiments of Naggaroth cost the Witch King less for it."),
    },
    'wh2_main_tech_def_1_3_3': {                        # Festivals of Khaine -> Cauldrons of Blood (vanilla corruption -1 dropped)
        # The Cult's own node (Festivals of Ruin, ..._1_3_3_slaanesh) is a separate node and stays vanilla.
        'replace': [
            ('wh2_main_effect_force_stat_ward_save_witch_elves', FORCE, 5.0),                                       # vanilla
            (E + 'witch_elves_sisters_melee_attack', FORCE, 4.0),
        ],
        'name': 'Cauldrons of Blood',
        'description': ("Before battle the Brides of Khaine bathe in the Cauldrons of Blood, and rise from them faster, "
                        "fiercer and harder to kill than any mortal warrior."),
    },
    # Era 3 Beasts & Plunder (v18, author 2026-12-01)
    'wh2_main_tech_def_2_2_0': {                        # Pressed into Servitude -> War Mobilization (branch head; gate remapped)
        'replace': [
            ('wh_main_effect_unit_recruitment_points', 'faction_to_province_own', 1.0),                 # vanilla
            ('wh2_main_effect_tech_recruitment_cost_reduction_def_militia', FORCE, -5.0),           # from Recruit Convicts
            ('wh2_main_effect_tech_upkeep_cost_reduction_def_militia', FORCE, -10.0),               # from Recruit Convicts, -5 -> -10
        ],
        'name': 'War Mobilization',
        'description': ("At the Witch King's word every city of Naggaroth turns to war. Barracks fill, levies muster in "
                        "the squares, and the regiments are drilled, armed and fed at the cities' own expense."),
    },
    'wh2_main_tech_def_2_2_2': {                        # Hunt Outlaws -> Outlaw Bounties (v22, author): vanilla + Dark Riders cost -5%
        'replace': [
            ('wh2_main_effect_tech_recruitment_cost_reduction_def_shades_darkriders', FORCE, -5.0),   # vanilla
            ('wh2_main_effect_tech_upkeep_cost_reduction_def_shades_darkriders', FORCE, -5.0),        # vanilla
            (E + 'dark_riders_recruit_cost', FORCE, -5.0),
        ],
        'name': 'Outlaw Bounties',
    },
    'wh2_main_tech_def_2_2_3': {                        # Spoils of War -> Claws of Khaine (v20, author: vanilla effects kept)
        'replace': [
            (E + 'claws_beasts_cost', FORCE, -5.0),         # v27: vanilla's -5% minus Dragons, Medusas, feral monsters
            (E + 'claws_beasts_upkeep', FORCE, -5.0),       # v27: same
            (E + 'war_hydra_contempt', FORCE, 1.0),                                 # v21 (author)
        ],
        'name': 'Claws of Khaine',
    },
    'wh2_main_tech_def_2_2_1': {                        # Recruit Convicts -> Supremacy & Treachery (v27, author)
        'replace': [
            ('wh2_main_faction_political_diplomacy_mod_technology_dark_elves', 'faction_to_faction_own_unseen', 10.0),  # v28
            ('wh2_main_faction_political_diplomacy_mod_technology_high_elves', 'faction_to_faction_own_unseen', 5.0),
            (E + 'black_ark_sight_display', 'faction_to_faction_own', 25.0),       # script bundle on Black Ark armies
        ],
        'name': 'Supremacy & Treachery',
        'description': ("Smile at the Asur, embrace your kin, and watch both from the decks of the Black Arks. Every "
                        "alliance of the Druchii is a knife held behind the back."),
    },
    # Era 3 Society (v24, author 2026-12-01)
    'wh2_main_tech_def_2_3_0': {                        # Consumed by Rivalry -> Ruthless Ambitions (branch head)
        'replace': [
            ('wh2_main_effect_character_mod_loyalty_all', 'faction_to_faction_own_unseen', 1.0),   # vanilla 2 -> 1 (v25)
            ('wh2_main_effect_force_stat_melee_attack_lords_heroes', FORCE, 5.0),
            ('wh2_main_effect_force_stat_melee_defence_lords_heroes', FORCE, 5.0),
        ],
        'name': 'Ruthless Ambitions',
        'description': ("Every Druchii noble schemes against every other, and only the most ruthless survive to command. "
                        "Those who rise are deadly blade-masters, for honour is a weakness of the Asur."),
    },
    'wh2_main_tech_def_2_3_1': {                        # Hardship & Cruelty -> Frontier Punishment Duty
        'replace': [
            (E + 'dreadlords_masters_leadership', FORCE, 10.0),                             # v28: 5 -> 10
            (E + 'physical_resistance_vs_chaos', FORCE, 5.0),                               # v25
            (E + 'dreadlord_army_upkeep_display', 'faction_to_faction_own', -5.0),          # script bundle
            (E + 'watchtowers_sight_display', 'faction_to_faction_own', 50.0),              # script bundle
        ],
        'name': 'Frontier Punishment Duty',
        'description': ("Nobles who fail the Witch King are sent north with their retinues to man the frontier against the "
                        "Chaos Wastes. Those who survive return hardened against the servants of the Dark Gods, used to "
                        "living off scraps, and the watchtowers they kept see far into the Wastes."),
    },
    'wh2_main_tech_def_2_3_2': {                        # Divide & Conquer -> Khainite Fervour
        'replace': [
            ('wh2_main_effect_agent_recruitment_xp_def_death_hag', 'faction_to_province_own_unseen', 2.0),
            ('wh2_main_effect_agent_recruitment_xp_def_death_hag_hidden', FORCE, 2.0),
            ('wh2_main_effect_agent_recruitment_xp_def_khainite_assassin', 'faction_to_province_own_unseen', 2.0),
            ('wh2_main_effect_agent_recruitment_xp_def_khainite_assassin_hidden', FORCE, 2.0),
            ('wh2_main_effect_tech_unit_xp_levels_def_executioners', 'faction_to_character_own_unseen', 2.0),
            (E + 'khainite_speed', FORCE, 10.0),
        ],
        'name': 'Khainite Fervour',
        'description': ("The temples of Khaine send forth their chosen: Death Hags, Assassins and the Executioners of Har "
                        "Ganeth, already steeped in blood and swift to shed more."),
    },
    'wh2_main_tech_def_2_3_3': {                        # Masters of Murder -> Soul Harvesters
        'replace': [
            ('wh2_dlc10_effect_force_stat_melee_attack_doomfire_warlocks', FORCE, 5.0),
            ('wh2_dlc10_effect_force_stat_melee_defence_def_doomfire_warlocks', FORCE, 5.0),
            # v36 (author 2026-12-02): Frenzy kept (vanilla) and no Poisoned Attacks; both lines removed.
            (E + 'warlocks_soul_hunters', FORCE, 1.0),      # v35: was Stalk (now a base attribute)
        ],
        'name': 'Soul Harvesters',
        'description': ("The Doomfire Warlocks have sold their souls to Slaanesh and hunt others to pay the debt. Every "
                        "soul their blades reap drives them on to the next."),
    },
    # Era 3 Military (v16, author 2026-12-01)
    'wh2_main_tech_def_2_1_0': {                        # An Instrument of War -> Druchii Warfare (branch head; Upgrade III remapped)
        'replace': [                                    # vanilla Walking in Darkness effects + its option B (Night March)
            ('wh_main_effect_agent_movement_range_mod', 'faction_to_character_own_unseen', 10.0),
            ('wh_main_effect_force_army_campaign_ambush_attack_success_chance', FORCE, 5.0),   # v27: 10 -> 5, battle speed gone
        ],
        'name': 'Druchii Warfare',
        'description': ("The Druchii make war as they hunt: by night, from ambush and without mercy. Their elite regiments "
                        "march swiftly in the dark and fall on the enemy before the alarm is raised."),
    },
    'wh2_main_tech_def_2_1_1': {                        # Black Iron Armour: vanilla + armour +5 Cold Ones, generic lords, Masters
        'set': {(E + 'black_iron_extra_armour', FORCE): 5.0},
    },
    'wh2_main_tech_def_2_1_2': {                        # Exotic Beast Hide Armour: armour 10 -> 5, + missile resistance +10%
        'set': {('wh2_main_effect_force_stat_armour_corsair_shade_darkrider', FORCE): 5.0,
                (E + 'beast_hide_missile_resistance', FORCE): 10.0},
    },
    'wh2_main_tech_def_2_1_3': {                        # Walking in Darkness -> Towers of the Black Guard
        'replace': [
            ('wh2_main_effect_tech_unit_xp_levels_def_blackguard', 'faction_to_character_own_unseen', 2.0),   # vanilla Instrument of War
            (E + 'black_guard_physical_resistance', FORCE, 5.0),
            (E + 'black_guard_unyielding_assault', FORCE, 1.0),                     # "Unbending Will"
            # v19 (author): Masters recruit rank +2 (CA's effect, champion agent type: also the Cult's Depraved Noble).
            ('wh2_dlc14_effect_agent_recruitment_xp_def_master', 'faction_to_province_own_unseen', 2.0),
        ],
        'name': 'Towers of the Black Guard',
        'description': ("The Black Guard of Naggarond are raised in the Black Tower from childhood, broken and remade as "
                        "the Witch King's own blades. No curse dulls their edge, and few weapons find a way through."),
    },
    # Era 2 Military (v10, author 2026-12-01)
    'wh2_main_tech_def_1_1_0': {                        # Forged to Kill -> Shields and Spears! (branch head; gate remapped)
        'replace': [
            (E + 'sns_missile_strength', FORCE, 10.0),       # vanilla missile strength, own copy on split sets (v27b)
            (E + 'sns_weapon_strength', FORCE, 10.0),        # vanilla weapon strength, own copy on split sets (v27b)
            (E + 'shielded_line_melee_defence', FORCE, 5.0),
        ],
        'name': 'Shields and Spears!',
        'description': ("Shield to shield and spear over shoulder, the city regiments of Naggaroth form a wall of black "
                        "iron that no charge can break and no sword can pass."),
    },
    'wh2_main_tech_def_1_1_1': {                        # Bolt Cartridges: vanilla + Reaper range +10%, recruit rank +2
        'set': {(E + 'bolt_throwers_range', FORCE): 10.0,
                (E + 'bolt_throwers_recruit_rank', 'faction_to_character_own_unseen'): 2.0},
    },
    'wh2_main_tech_def_1_1_2': {                        # Hit & Run -> Shadows of Naggaroth
        'replace': [
            (E + 'shades_reload', FORCE, 10.0),                                     # v11 (author): Shades only, no Dark Riders
            ('wh2_main_effect_force_stat_weapon_strength_def_shades_darkriders', FORCE, 10.0),      # vanilla
            (E + 'shades_warlocks_speed', FORCE, 10.0),                             # vanilla speed minus Dark Riders
            (E + 'shades_snipe', FORCE, 1.0),
            (E + 'warlocks_devastating_flanker', FORCE, 1.0),
        ],
        'name': 'Shadows of Naggaroth',
        'description': ("Shades stalk the enemy unseen, loosing bolts from the dark and never revealing where they hide, "
                        "while the Doomfire Warlocks fall on exposed flanks with blade and hellfire."),
    },
    'wh2_main_tech_def_1_1_3': {                        # Reworked Crossbows -> Rain of Death
        'replace': [
            (E + 'rain_ammo', FORCE, 20.0),                  # vanilla ammunition, own copy on split sets (v27b)
            (E + 'rain_range', FORCE, 15.0),                 # vanilla range, own copy on split sets (v27b)
            (E + 'corsairs_shades_reload', FORCE, 10.0),
        ],
        'name': 'Rain of Death',
        'description': ("Reworked mechanisms let the repeater crossbows of the Druchii spit bolts faster than any enemy "
                        "can raise a shield. The sky darkens, and the dying begins."),
    },
    # Era 2 Beasts & Plunder (v8, author 2026-12-01)
    'wh2_main_tech_def_1_2_0': {                        # Broken by the Lash -> Har Ganeth's Finest Stock (gate Upgrade II remapped)
        'replace': [
            ('wh2_main_effect_force_stat_speed_def_coldones', FORCE, 10.0),         # vanilla
            (E + 'cold_ones_mass', FORCE, 10.0),
            (E + 'cold_ones_charge', FORCE, 15.0),
        ],
        'name': "Har Ganeth's Finest",                  # v38 (author): was Har Ganeth's Finest Stock
        'description': ("The beast-breeders of Har Ganeth raise the heaviest and most vicious Cold Ones in Naggaroth. "
                        "Sold only to the Witch King's favoured, they hit the enemy line like a falling tower."),
    },
    'wh2_main_tech_def_1_2_1': {                        # Sadistic Handlers -> Goaded Without Rest
        'replace': [
            ('wh2_main_effect_force_stat_speed_hydra_harpy', FORCE, 10.0),          # vanilla
            (E + 'hydra_kharibdyss_replenishment', FORCE, 10.0),                    # "Fed in the Pens"
        ],
        'name': 'Goaded Without Rest',
        'description': ("Handlers with hooks and brands drive the beasts on without pause, and between battles the "
                        "Hydras and the Kharibdyss are fed on slave flesh until their wounds close."),
    },
    'wh2_main_tech_def_1_2_2': {                        # Dominating the Beasts -> Arena Trained
        'replace': [
            ('wh2_main_effect_tech_unit_xp_levels_def_harpy_hydra', 'faction_to_character_own_unseen', 2.0),   # vanilla
            (E + 'beasts_xp_gain', FORCE, 20.0),
        ],
        'name': 'Arena Trained',
        'description': ("Before they ever see a battlefield, the beasts of the Druchii are blooded in the arenas of the "
                        "cities, fighting slaves and each other for the crowd's delight."),
    },
    'wh2_main_tech_def_1_2_3': {                        # Daylight Denied -> Endless Toil
        'replace': [
            ('wh3_main_effect_economy_gdp_mod_slaves', 'faction_to_region_own_unseen', 3.0),                    # vanilla
            ('wh_main_effect_technology_economy_gdp_mod_mining_dwarfs', 'faction_to_region_own_unseen', 15.0),  # vanilla
            (E + 'endless_toil_display', 'faction_to_faction_own', -5.0),          # the building effects below
        ],
        'name': 'Endless Toil',
        'description': ("In the mines, quarries and timber camps of Naggaroth the slaves work in shifts that never end. "
                        "Stone, iron and wood pour out, and the Druchii build faster for it."),
    },
    # Era 1 Military (author 2026-11-30)
    'wh2_main_tech_def_0_0_0': {                        # Choose or Die! -> Nagarythe Reborn! (v33: name only)
        'set': {},
        'name': 'Nagarythe Reborn!',
    },
    'wh2_main_tech_def_0_1_0': {                        # Driven by Vengeance -> For Nagarythe! (v33): vanilla + Bleakswords vs Infantry +8
        'set': {(E + 'bleakswords_bonus_vs_infantry', FORCE): 8.0},
        'name': 'For Nagarythe!',
    },
    'wh2_main_tech_def_0_1_1': {                        # Marching to War -> Northern Watchtower Duty
        'replace': [
            (E + 'watchtower_leadership', FORCE, 5.0),
            (E + 'dreadspears_defensive_stance', FORCE, 1.0),      # v37: was Expert Charge Defence; Bleakswords MD +3 gone
            (E + 'darkshards_reload', FORCE, 10.0),
            (E + 'darkshards_ammo', FORCE, 10.0),
            (E + 'dark_riders_charge', FORCE, 15.0),
            (E + 'dark_riders_crossbows_reload', FORCE, 10.0),
        ],
        'name': 'Northern Watchtower Rotation',     # v15 (author): was Northern Watchtower Duty
        'description': ("By decree of the Witch King, every regiment of Naggaroth serves its rotation in the watchtowers of "
                        "the north, holding the frozen frontier against the hordes of Chaos. Those who return have learned to "
                        "hold a line, loose without pause and ride down raiders in the snow; those who do not are not missed."),
    },
    # Era 1 Beasts & Plunder (author 2026-11-30)
    'wh2_main_tech_def_0_2_0': {                        # Battle as Business: raid gold out; Flesh is Coin + raiding slaves
        'replace': [
            ('wh_main_effect_force_all_campaign_post_battle_loot_mod', 'faction_to_character_own_unseen', 10.0),   # vanilla
            (E + 'black_ark_captives_display', 'faction_to_faction_own', 10.0),     # script: bundle on Black Ark armies
            (E + 'raiding_slaves_display', 'faction_to_faction_own', 25.0),         # script: +25% of raided slaves
        ],
        'name': 'Druchii Slave Raids',                  # v33 (author): was Battle as Business
        'description': ("To the Druchii, war is commerce: every battle is fought for its spoils, and the finest spoils "
                        "walk. The Black Arks return from every raid with their holds full of captives."),
    },
    'wh2_main_tech_def_0_2_1': {                        # Chartered Piracy -> Seasoned Raiders (v33): vanilla + Corsairs AP missile +10%
        'set': {('wh2_main_effect_force_stat_ap_missile_damage_black_ark_corsairs', FORCE): 10.0},
        'name': 'Seasoned Raiders',
    },
    'wh2_main_tech_def_0_2_2': {                        # Naval Training -> Hakseer Cruise (v33): vanilla + Corsairs Vanguard
        'set': {(E + 'corsairs_vanguard', FORCE): 1.0},
        'name': 'Hakseer Cruise',
    },
    'wh2_main_tech_def_0_2_3': {                        # Bloodthirsty Companions -> Beast-Pens of the Arks
        'replace': [
            ('wh2_main_effect_force_stat_melee_attack_harpy', FORCE, 5.0),          # vanilla
            ('wh2_dlc11_effect_force_stat_ap_damage_harpies', FORCE, 2.0),          # vanilla
            (E + 'harpies_kharibdyss_upkeep', FORCE, -10.0),
        ],
        'name': 'Beast-Pens of the Arks',
        'description': ("Below the decks of every Black Ark lie the beast-pens, where Harpies roost in the dark and the "
                        "Kharibdyss is fed on the weak. Kept on scraps and fear, the beasts cost the Druchii little."),
    },
    # Era 1 Society (author 2026-11-30)
    'wh2_main_tech_def_0_3_0': {                        # Founded on Tyranny -> The Witch King's Domain (v33: public order +1 dropped)
        'set': {},
        'name': "The Witch King's Domain",
    },
    'wh2_main_tech_def_0_3_1': {                        # Revel in Suffering -> Agony Feeds the Soul (v33): growth +15 + diktats -5%
        'name': 'Agony Feeds the Soul',
        # CA's diktat (slave action) cost effect; its buildings use region scopes, so faction -> own regions here.
        'set': {('wh3_main_pooled_resource_slave_action_cost_mod', 'faction_to_region_own_unseen'): -5.0},
    },
    'wh2_main_tech_def_0_3_2': {                        # Continuous Slave Supply: vanilla + Slavemaster recruit rank +2 (v28)
        'set': {(E + 'slavemaster_recruit_rank', 'faction_to_province_own_unseen'): 2.0},
    },
    'wh2_main_tech_def_0_3_3': {                        # Exploit Feuds -> Vigil of the Witch King
        'replace': [(f'wh3_main_effect_corruption_{god}_technology', 'faction_to_province_own', -1.0)
                    for god in ('chaos', 'khorne', 'nurgle', 'tzeentch', 'skaven')]    # Slaanesh left alone
                   + [('wh_main_effect_public_order_tech', 'faction_to_province_own_unseen', 1.0)],   # v23 (author)
        'name': 'Vigil of the Witch King',
        'description': ("From the watchtowers of the north to the deepest catacombs of the cities, the Witch King's servants "
                        "hunt down the cults of the Ruinous Powers and the ratkin that gnaw beneath. Only the worship of "
                        "Slaanesh, whom many Druchii secretly adore, escapes their notice."),
    },
    'wh2_main_tech_def_0_1_2': {                        # Martial Society -> Legacy of Nagarythe (v3, author)
        'replace': [
            (E + 'nagarythe_recruit_rank', 'faction_to_character_own_unseen', 2.0),   # CA's scope for recruit rank
            (E + 'nagarythe_xp_gain', FORCE, 20.0),
            # 2026-12-14: -15 (CA writes vigour loss reduction negative; +15 showed red and was a penalty, as the
            # Cult's Draughts of Delirious Delights was before its fix)
            (E + 'nagarythe_vigour', FORCE, -15.0),
        ],
        'name': 'Legacy of Nagarythe',
        'description': ("Nagarythe was the warrior-realm of Ulthuan, where every child learned the spear before the plough. "
                        "Its exiles carried that law across the sea: in Naggaroth every Druchii is a soldier from birth, "
                        "and the regiments of the cities march to war already hardened by a lifetime of drill."),
    },
}

assert not set(CHANGES) & set(_cult_tree.CULT_CHANGES)
CHANGES.update(_cult_tree.CULT_CHANGES)                 # the Cult's version of CA's Festivals of Ruin

# Lore lines (v27, author: "a bit evil and twisted"). The tooltip quote is the tech's SHORT description (CA leaves
# the long one empty); written for the tech actually on the node (new key, gate copy or the vanilla key).
LORE = {
    # Era 1
    'wh2_main_tech_def_0_0_0': "Nagarythe fell to Asur treachery. In the frozen north it rises again, and this time it will not kneel.",
    'wh2_main_tech_def_0_1_0': "Every Asur head on a pike is a debt repaid. We have six thousand years of interest left to collect.",
    'wh2_main_tech_def_0_1_1': "Half the garrison comes back from the north. The other half fed the crows, and the crows serve the Witch King too.",
    'wh2_main_tech_def_0_1_2': "Our children hold a spear before they can walk. Those who drop it are not fed.",
    'wh2_main_tech_def_0_1_3': "A regiment is not Druchii until it has bathed in its enemies' blood. The ambitious ones also bathe in their officers'.",
    'wh2_main_tech_def_0_2_0': "A dead elf is worth nothing. A live one in chains is worth his weight in gold, right up until the mines kill him.",
    'wh2_main_tech_def_0_2_1': "The Witch King grants us the sea, and we grant him a tenth of all we take. Mostly.",
    'wh2_main_tech_def_0_2_2': "Over the rail first, the helmsman second, the cargo never. The crew IS the cargo.",
    'wh2_main_tech_def_0_2_3': "Feed the Kharibdyss the slaves who complain. It keeps the beast fat and the rest of them quiet.",
    'wh2_main_tech_def_0_3_0': "Fear is the mortar of every Druchii city. Pour in enough of it and the walls will stand forever.",
    'wh2_main_tech_def_0_3_1': "Hear them screaming in the pens? That is the sound of a prosperous city.",
    'wh2_main_tech_def_0_3_2': "The lash teaches faster than any tutor, and the slavemaster's pupils never graduate.",
    'wh2_main_tech_def_0_3_3': ("Burn the cultists of the Blood God, the Plague God and the Changer. Those of the Dark Prince... we "
                                "shall discuss later. In private."),
    # Era 2
    'wh2_main_tech_def_1_0_0': "Drink up, it is only Mother's Milk. And no, you do not want to know whose mother.",
    'wh2_main_tech_def_1_1_0': "Lock shields. Let the Asur break their pretty swords on black iron, then open the wall and let the spears drink.",
    'wh2_main_tech_def_1_1_1': "One crank, six bolts, one Asur fewer. Repeat until the Phoenix King runs out of sons.",
    'wh2_main_tech_def_1_1_2': "You will never see the Shades. You will only notice that your captain has stopped talking.",
    'wh2_main_tech_def_1_1_3': "Do not bother to aim. Darken the sky and let Khaine sort out who deserved it.",
    'wh2_main_tech_def_1_2_0': "The breeders of Har Ganeth feed failed handlers to their Cold Ones. It improves the temper of both.",
    'wh2_main_tech_def_1_2_1': "A Hydra that rests remembers it could eat its handler. Keep it moving, keep it bleeding, keep it fed.",
    'wh2_main_tech_def_1_2_2': "In the arena the beast learns the taste of elf. On the battlefield, it remembers.",
    'wh2_main_tech_def_1_2_3': "Sleep is for the dead, and the dead can still haul stone. Wake them.",
    'wh2_main_tech_def_1_3_0': "Every diktat is written in a slave's blood. It makes them so much easier to enforce.",
    'wh2_main_tech_def_1_3_1': "On Death Night the Executioners do not stop at the altar. Why waste a sharp blade on only one neck?",
    'wh2_main_tech_def_1_3_2': "The weak go to the altar, the strong to the regiments. Either way, they serve.",
    'wh2_main_tech_def_1_3_3': "She steps into the Cauldron a maiden and climbs out a Bride of Khaine. Pity whoever touches her next.",
    'wh2_main_tech_def_2_0_0': "Let them storm the walls. The city's own sons have stood on them since birth, and know where every corpse will fall.",
    'wh2_main_tech_def_3_0_0': "Every chain forged in Naggaroth binds a slave, and every slave binds a kingdom. In time the whole world will wear our iron.",
    'wh2_main_tech_def_3_1_0': "Fear the enemy if you must. Fear the Witch King more.",
    'wh2_main_tech_def_3_1_2': "Kill the general and the Black Guard will not break. They will only stop caring whether they live.",
    'wh2_main_tech_def_3_1_3': "A Cold One knows its rider by the smell of blood. A Dreadlord makes sure it never forgets.",
    'wh2_main_tech_def_3_3_3': "Bar the doors, for the brides of Khaine walk abroad tonight.",
    'wh2_main_tech_def_3_3_2': "Each Death Night the cauldrons boil, and the brides drink of their god.",   # v68 Brides of Khaine
    'wh2_main_tech_def_3_1_1': "Nothing stirs in the Chaos Wastes that the Convent does not see. Nothing stirs in Naggaroth that it does not report.",
    'wh2_main_tech_def_3_3_0': "Khaine's altars are never dry. The temples see to that, and the Witch King lets them.",
    'wh2_main_tech_def_3_2_3': "Every sea is Naggaroth's sea. Every coast is a shore to be raided.",
    'wh2_main_tech_def_3_2_0': "The crowd cheers for the Hydra. The Beastmaster cheers for whatever is left standing.",
    'wh2_main_tech_def_3_2_1': ("Only the strongest beasts climb out of the deepest pits: dragons whose scarred hide turns "
                                "aside steel, Hydras fit for a king, and Beastmasters cruel enough to master both."),   # v55
    'wh2_main_tech_def_3_2_2': "Naggaroth cast them out. Now they scout ahead of its armies, and the cities pay well to forget why.",
    'wh2_main_tech_def_3_3_1': "Black steel, mixed with sacrificial blood and etched with powerful runes, makes the best armour produced in Naggarond.",
    # Era 3
    'wh2_main_tech_def_2_1_0': "We march by night, kill by night, and are gone by dawn. The Asur call it cowardice. The dead call it nothing at all.",
    'wh2_main_tech_def_2_1_1': "Forged in Har Ganeth, quenched in slave blood. The blood is not strictly necessary, but the smiths insist.",
    'wh2_main_tech_def_2_1_2': "Every scale on this cloak once belonged to something that tried to eat me.",
    'wh2_main_tech_def_2_1_3': "They are taken from their mothers at birth and given to the Witch King. He is a far stricter parent.",
    'wh2_main_tech_def_2_2_0': "Every forge, every barracks, every pen. When the Witch King calls, Naggaroth answers with steel, or with corpses.",
    'wh2_main_tech_def_2_2_1': "Smile at the Asur, embrace your kin, and always remember where each of them keeps their back.",
    'wh2_main_tech_def_2_2_2': "A Dark Rider's purse is heavy with ears. The Witch King pays by the pair.",
    'wh2_main_tech_def_2_2_3': "The beasts of Naggaroth fear nothing that walks. The War Hydra fears nothing at all.",
    'wh2_main_tech_def_2_3_0': "My predecessor died of poison at his own feast. I honour his memory by using the very same recipe.",
    'wh2_main_tech_def_2_3_1': "You failed me, so you will guard the north. Should you live, you are forgiven. You will not live.",
    'wh2_main_tech_def_2_3_2': "The temples send their daughters and their headsmen. Do not thank them. Thank Khaine, and keep the blood flowing.",
    'wh2_main_tech_def_2_3_3': "They sold their souls to the Dark Prince, and now they collect on the debt from everyone else.",
}

# --------------------------------------------------------------------------
db = Pack(DATA + r'\db.pack')
loc_vanilla = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loc_en.pkl'), 'rb'))
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


nodes = {r['technology_key']: r for r in table(db, 'technology_nodes_tables') if r['technology_node_set'] == NODE_SET}
techs = {r['key']: r for r in table(db, 'technologies_tables')}
effects = {}
for r in table(db, 'technology_effects_junction_tables'):
    effects.setdefault(r['technology'], []).append(r)
requires = {}
for r in table(db, 'technology_required_technology_junctions_tables'):
    requires.setdefault(r['technology'], []).append(r['required_technology'])
fx = {r['effect']: r for r in table(db, 'effects_tables')}
units = {r['unit'] for r in table(db, 'main_units_tables')}
_caste = {r['unit']: r['caste'] for r in table(db, 'main_units_tables')}
for set_key, members in UNIT_SETS.items():
    caste = None
    if isinstance(members, tuple):                      # ('caste', kept units): caste row + an exclude per other unit
        caste, members = members
        assert all(_caste.get(u) == caste for u in members), (set_key, caste)
    missing = [u for u in members if u not in units]
    assert not missing, (set_key, missing)
    add('unit_sets_tables', key=set_key, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
        max_unit_exp_level_inclusive=-1, special_category='')
    if caste:
        add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste=caste, unit_category='', unit_class='',
            unit_record='', unit_set=set_key)
        for u in sorted(u for u, c in _caste.items() if c == caste and u not in members):
            add('unit_set_to_unit_junctions_tables', exclude=True, unit_caste='', unit_category='', unit_class='',
                unit_record=u, unit_set=set_key)
        continue
    for u in members:
        add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
            unit_record=u, unit_set=set_key)
ca_sets = {r['key'] for r in table(db, 'unit_sets_tables')}
_subtypes = {r['key'] for r in table(db, 'agent_subtypes_tables')}
_rituals = {r['key'] for r in table(db, 'rituals_tables')}
_phases = {r['id'] for r in table(db, 'special_ability_phases_tables')}
_abilities = {r['key'] for r in table(db, 'unit_abilities_tables')}

# New abilities (v42): a copy of a CA ability (same auto-deactivate flags, display and timing) with its own stats.
_ua = {r['key']: r for r in table(db, 'unit_abilities_tables')}
_usa = {r['key']: r for r in table(db, 'unit_special_abilities_tables')}
_uids = {r['unique_id'] for r in _usa.values()}
for new_key, (template, name, tooltip, stats, display_from) in NEW_ABILITIES.items():
    uid = zlib.crc32(new_key.encode()) & 0x7fffffff
    while uid in _uids:
        uid += 1
    _uids.add(uid)
    add('unit_abilities_tables', **dict(_ua[template], key=new_key, requires_effect_enabling=True))
    add('unit_special_abilities_tables', **dict(_usa[template], key=new_key, unique_id=uid))
    link = next(r for r in table(db, 'special_ability_to_special_ability_phase_junctions_tables') if r['special_ability'] == template)
    phase = next(r for r in table(db, 'special_ability_phases_tables') if r['id'] == link['phase'])
    display = next(r for r in table(db, 'special_ability_phases_tables') if r['id'] == display_from)['phase_display']
    add('special_ability_phases_tables', **dict(phase, id=new_key, phase_display=display))
    add('special_ability_to_special_ability_phase_junctions_tables', **dict(link, special_ability=new_key, phase=new_key))
    for r in table(db, 'special_ability_to_auto_deactivate_flags_tables'):
        if r['special_ability'] == template:
            add('special_ability_to_auto_deactivate_flags_tables', **dict(r, special_ability=new_key))
    for stat, value, how in stats:
        add('special_ability_phase_stat_effects_tables', phase=new_key, stat=stat, value=value, how=how)
    loc[f'unit_abilities_onscreen_name_{new_key}'] = name
    loc[f'unit_abilities_tooltip_text_{new_key}'] = tooltip
    loc[f'special_ability_phases_onscreen_name_{new_key}'] = name + '!'
    _abilities.add(new_key)
# Own contact phases (2026-12-14, the Cult's Bolts Dipped in Nectar): a copy of a CA phase with own duration, vigour
# loss and stats, the display (icon) of another CA phase, enemies only.
_ph = {r['id']: r for r in table(db, 'special_ability_phases_tables')}
for new_key, (template, display_from, name, duration, fatigue, stats) in _cult_tree.CULT_PHASES.items():
    add('special_ability_phases_tables', **dict(_ph[template], id=new_key, duration=duration, fatigue_change_ratio=fatigue,
                                                phase_display=_ph[display_from]['phase_display'], affects_allies=False,
                                                affects_enemies=True, effect_type='negative'))
    for stat, value, how in stats:
        add('special_ability_phase_stat_effects_tables', phase=new_key, stat=stat, value=value, how=how)
    loc[f'special_ability_phases_onscreen_name_{new_key}'] = name
    _phases.add(new_key)
for new_key, (template, name, tooltip, intercept, flags) in ABILITY_COPIES.items():   # v49
    uid = zlib.crc32(new_key.encode()) & 0x7fffffff
    while uid in _uids:
        uid += 1
    _uids.add(uid)
    add('unit_abilities_tables', **dict(_ua[template], key=new_key, requires_effect_enabling=True))
    add('unit_special_abilities_tables', **dict(_usa[template], key=new_key, unique_id=uid, target_intercept_range=intercept))
    for r in table(db, 'special_ability_to_special_ability_phase_junctions_tables'):
        if r['special_ability'] == template:
            add('special_ability_to_special_ability_phase_junctions_tables', **dict(r, special_ability=new_key))
    _flags = [r['deactivate_flag'] for r in table(db, 'special_ability_to_auto_deactivate_flags_tables')
              if r['special_ability'] == template]
    for f in _flags + [f for f in flags if f not in _flags]:
        add('special_ability_to_auto_deactivate_flags_tables', deactivate_flag=f, special_ability=new_key)
    loc[f'unit_abilities_onscreen_name_{new_key}'] = name
    loc[f'unit_abilities_tooltip_text_{new_key}'] = tooltip
    _abilities.add(new_key)
# The Cult's Mantles of the Coven (2026-12-16): lore auras, copies of CA's Shadow Banner with own range, phase fields,
# attributes and (Dark, Slaanesh) the icon and phase look of another CA passive.
_pj = list(table(db, 'special_ability_to_special_ability_phase_junctions_tables'))
_at = _cult_tree.AURA_TEMPLATE
_at_link = next(r for r in _pj if r['special_ability'] == _at)
for new_key, (_set, _range, name, tooltip, fields, attrs, look) in _cult_tree.CULT_AURAS.items():
    uid = zlib.crc32(new_key.encode()) & 0x7fffffff
    while uid in _uids:
        uid += 1
    _uids.add(uid)
    _icon = _ua[look]['icon_name'] if look else _ua[_at]['icon_name']
    add('unit_abilities_tables', **dict(_ua[_at], key=new_key, requires_effect_enabling=True, icon_name=_icon))
    add('unit_special_abilities_tables', **dict(_usa[_at], key=new_key, unique_id=uid, effect_range=_range))
    _phase = dict(_ph[_at_link['phase']], id=new_key, **fields)
    if look:
        _phase['phase_display'] = _ph[look]['phase_display']
    add('special_ability_phases_tables', **_phase)
    add('special_ability_to_special_ability_phase_junctions_tables', **dict(_at_link, special_ability=new_key, phase=new_key))
    for r in table(db, 'special_ability_to_auto_deactivate_flags_tables'):
        if r['special_ability'] == _at:
            add('special_ability_to_auto_deactivate_flags_tables', **dict(r, special_ability=new_key))
    for attr in attrs:
        add('special_ability_phase_attribute_effects_tables', phase=new_key, attribute=attr, attribute_type='positive')
    loc[f'unit_abilities_onscreen_name_{new_key}'] = name
    loc[f'unit_abilities_tooltip_text_{new_key}'] = tooltip
    loc[f'special_ability_phases_onscreen_name_{new_key}'] = name
    _abilities.add(new_key)
_lore_groups = {}
for _r in table(db, 'special_ability_groups_to_unit_abilities_junctions_tables'):
    _lore_groups.setdefault(_r['special_ability_groups'], []).append(_r['unit_special_abilities'])


def _lore_spells(groups):
    spells = sorted({a for g in groups for a in _lore_groups[g] if '_passive_' not in a})
    assert spells and all(a in _abilities for a in spells), groups
    return spells


def emit_set_rows(effect, kind, bonus, sets):
    keys = [effect if len(sets) == 1 else f'{effect}_{i}' for i in range(len(sets))]   # junction keys, one per set
    for key, s in zip(keys, sets):
        if kind == 'set':
            for b in ((bonus,) if isinstance(bonus, str) else bonus):
                add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=b, effect=effect, unit_set=s)
        elif kind == 'phase':                           # CA: wh3_main_effect_contact_phase_poison_gnoblars
            assert bonus in _phases, bonus
            add('unit_set_special_ability_phase_junctions_tables', key=key, special_ability_phase=bonus, unit_set=s)
            add('effect_bonus_value_unit_set_special_ability_phase_junctions_tables', bonus_value_id='active', effect=effect,
                unit_set_special_ability_phase_junction=key)
        elif kind == 'set_ability':                     # CA: wh2_dlc16_effect_ability_mod_cooldown_sisters_of_the_thorn_bound_spells
            # (bonus, [CA lore groups]): every spell of those lores (not the lore passives), for this unit set (2026-12-16)
            for a in _lore_spells(bonus[1]):
                junction = f'{key}_{a}'
                add('unit_set_unit_ability_junctions_tables', key=junction, unit_ability=a, unit_set=s)
                add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id=bonus[0], effect=effect,
                    unit_set_ability=junction)
        elif kind in ('ability_disable', 'ability_enable'):   # CA: wh2_dlc14_effect_ability_disable_tzarkan /
            assert bonus in _abilities, bonus                    # wh3_dlc20_effect_ability_soulhunters_seeker_chariots
            add('unit_set_unit_ability_junctions_tables', key=key, unit_ability=bonus, unit_set=s)
            add('effect_bonus_value_unit_set_unit_ability_junctions_tables',
                bonus_value_id='disable' if kind == 'ability_disable' else 'enable', effect=effect, unit_set_ability=key)
        else:
            add('unit_set_unit_attribute_junctions_tables', key=key, unit_attribute=bonus, unit_set=s)
            add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=effect,
                unit_set_attribute=key)


TWINS = {}                                              # effect -> its hidden twin (same value on the same rows)
for effect, (template, kind, bonus, unit_set, text) in NEW_EFFECTS.items():
    sets = GROUPS.get(unit_set, (unit_set,)) if unit_set else ()
    assert kind in ('text', 'basic', 'context', 'agent', 'agent_subtype', 'ritual', 'subculture', 'ability') or (sets and all(s in UNIT_SETS or s in ca_sets for s in sets)), (effect, unit_set)
    add('effects_tables', **dict(fx[template], effect=effect))
    loc[f'effects_description_{effect}'] = text
    if kind == 'text':
        continue
    if kind == 'context':                               # CA: wh2_dlc10_effect_force_stat_ward_save_vs_chaos_norsca_beastmen
        add('effect_bonus_value_battle_context_junctions_tables', battle_context_key=bonus[1], bonus_value_id=bonus[0],
            effect_key=effect)
        continue
    if kind == 'basic':
        for b in ((bonus,) if isinstance(bonus, str) else bonus):
            add('effect_bonus_value_basic_junction_tables', effect=effect, bonus_value_id=b)
        continue
    if kind == 'agent':                                 # CA: wh2_dlc14_effect_agent_recruitment_xp_def_master
        add('effect_bonus_value_agent_junction_tables', effect=effect, bonus_value_id=bonus[0], agent=bonus[1])
        continue
    if kind == 'agent_subtype':                         # CA: wh2_dlc13_faction_trait_wulfhart_recruit (bonus, [subtypes])
        for s in bonus[1]:
            assert s in _subtypes, s
            add('effect_bonus_value_agent_subtype_junctions_tables', bonus_value_id=bonus[0], effect=effect, subtype=s)
        continue
    if kind == 'subculture':                            # CA: wh2_main_faction_political_diplomacy_mod_technology_dark_elves
        for s in bonus[1]:                              # (bonus, [subcultures])
            add('effect_bonus_value_subculture_junctions_tables', bonus_value_id=bonus[0], effect=effect, subculture=s)
        continue
    if kind == 'ability':                               # CA: wh2_dlc16_effect_magic_reduce_wom_cost_shadows_dark
        for a in bonus[1]:                              # (bonus, [unit abilities])  (2026-12-14)
            assert a in _abilities, a
            add('effect_bonus_value_unit_ability_junctions_tables', effect=effect, bonus_value_id=bonus[0], unit_ability=a)
        continue
    if kind == 'ritual':                                # CA: wh2_twa03_effect_cooldown_mod_ritual_def_hekarti (bonus, [rites])
        for r in bonus[1]:
            assert r in _rituals, r
            add('effect_bonus_value_ritual_junctions_tables', bonus_value_id=bonus[0], effect=effect, ritual=r)
        continue
    shown = [s for s in sets if s not in HIDDEN_SETS]
    hidden = [s for s in sets if s in HIDDEN_SETS]
    emit_set_rows(effect, kind, bonus, shown)
    if hidden:                                          # v28: the other mounts, on a hidden effect (no tooltip line)
        twin = effect + '_hidden'
        TWINS[effect] = twin
        add('effects_tables', **dict(fx[template], effect=twin))
        loc[f'effects_description_{twin}'] = text        # v32: shown in the army's mount bundle, not on the tech
        emit_set_rows(twin, kind, bonus, hidden)
known_effects = set(fx) | set(NEW_EFFECTS)

# Script support (Battle as Business): the Black Ark army bundle and the raiding slave factor.
bundle_template = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == 'wh3_dlc23_bundle_chd_unit_cap_rituals')
add('effect_bundles_tables', **dict(bundle_template, key=BLACK_ARK_CAPTIVES_BUNDLE, localised_title='Flesh is Coin',
                                    localised_description='', ui_icon='military.png', bundle_target='force', owner_only=True))
loc[f'effect_bundles_localised_title_{BLACK_ARK_CAPTIVES_BUNDLE}'] = 'Flesh is Coin'
loc[f'effect_bundles_localised_description_{BLACK_ARK_CAPTIVES_BUNDLE}'] = 'The holds of the Black Ark are never full.'
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=BLACK_ARK_CAPTIVES_BUNDLE,
    effect_key='wh_main_effect_force_all_campaign_captives', effect_scope='force_to_force_own', value=10.0,
    advancement_stage='start_turn_completed')
add('effect_bundles_tables', **dict(bundle_template, key=CITY_GUARD_BUNDLE, localised_title='City Guard',
                                    localised_description='', ui_icon='formed_attack.png', bundle_target='force', owner_only=True))
loc[f'effect_bundles_localised_title_{CITY_GUARD_BUNDLE}'] = 'City Guard'
loc[f'effect_bundles_localised_description_{CITY_GUARD_BUNDLE}'] = 'The regiments of the city hold the walls in close order.'
for _eff, _val in ((E + 'city_guard_formed_attack', 1.0), (E + 'city_guard_darkshards_ammo', 20.0)):
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=CITY_GUARD_BUNDLE, effect_key=_eff,
        effect_scope='force_to_force_own', value=_val, advancement_stage='start_turn_completed')
add('effect_bundles_tables', **dict(bundle_template, key=DREADLORD_UPKEEP_BUNDLE, localised_title='Frontier Punishment Duty',
                                    localised_description='', ui_icon='military.png', bundle_target='force', owner_only=True))
loc[f'effect_bundles_localised_title_{DREADLORD_UPKEEP_BUNDLE}'] = 'Frontier Punishment Duty'
loc[f'effect_bundles_localised_description_{DREADLORD_UPKEEP_BUNDLE}'] = "A Dreadlord's veterans live off the land and the enemy."
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=DREADLORD_UPKEEP_BUNDLE, effect_key=E + 'dreadlord_army_upkeep',
    effect_scope='force_to_force_own', value=-5.0, advancement_stage='start_turn_completed')
add('effect_bundles_tables', **dict(bundle_template, key=WATCHTOWER_SIGHT_BUNDLE, localised_title='Northern Watchtower',
                                    localised_description='', ui_icon='military.png', bundle_target='region', owner_only=False))
loc[f'effect_bundles_localised_title_{WATCHTOWER_SIGHT_BUNDLE}'] = 'Northern Watchtower'
loc[f'effect_bundles_localised_description_{WATCHTOWER_SIGHT_BUNDLE}'] = 'The watchtowers of the north look out over the Chaos Wastes.'
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=WATCHTOWER_SIGHT_BUNDLE,
    effect_key='wh2_dlc14_effect_line_of_sight_mod_region', effect_scope='region_to_character_own', value=50.0,
    advancement_stage='start_turn_completed')
add('effect_bundles_tables', **dict(bundle_template, key=BLACK_ARK_SIGHT_BUNDLE, localised_title='Supremacy & Treachery',
                                    localised_description='', ui_icon='military.png', bundle_target='force', owner_only=True))
loc[f'effect_bundles_localised_title_{BLACK_ARK_SIGHT_BUNDLE}'] = 'Supremacy & Treachery'
loc[f'effect_bundles_localised_description_{BLACK_ARK_SIGHT_BUNDLE}'] = 'From the crow\'s nest of a Black Ark, nothing on the sea is hidden.'
add('effect_bundles_tables', **dict(bundle_template, key=EXILES_BUNDLE, localised_title='The Exiles',
                                    localised_description='', ui_icon='military.png', bundle_target='force', owner_only=True))
loc[f'effect_bundles_localised_title_{EXILES_BUNDLE}'] = 'The Exiles'
loc[f'effect_bundles_localised_description_{EXILES_BUNDLE}'] = 'The Shades and Dark Riders of this army watch every road and gully.'
add('effect_bundles_tables', **dict(bundle_template, key=SEAS_BUNDLE, localised_title='Supremacy of the Seas',
                                    localised_description='', ui_icon='military.png', bundle_target='faction', owner_only=True))
loc[f'effect_bundles_localised_title_{SEAS_BUNDLE}'] = 'Supremacy of the Seas'
loc[f'effect_bundles_localised_description_{SEAS_BUNDLE}'] = 'Each Black Ark carries Kharibdysses in its flooded pens.'
assert any(r['unit'] == KHARIBDYSS_UNIT for r in table(db, 'main_units_tables'))
add('effects_tables', effect=SEAS_KHARIBDYSS_CAP, icon='unit_capacity.png', priority=2, icon_negative='unit_capacity.png',
    category='campaign', is_positive_value_good=True)       # as Druchii_Buildings_MOD's Black Guard cap effect
add('effect_bonus_value_unit_record_junctions_tables', bonus_value_id='unit_cap', effect=SEAS_KHARIBDYSS_CAP,
    unit_record_key=KHARIBDYSS_UNIT)
loc[f'effects_description_{SEAS_KHARIBDYSS_CAP}'] = 'Unit capacity: %+n for Kharibdyss units (one per Black Ark)'
add('effect_bundles_tables', **dict(bundle_template, key=DEATH_NIGHT_BUNDLE, localised_title='Death Night Cometh!',
                                    localised_description='', ui_icon='military.png', bundle_target='faction', owner_only=True))
loc[f'effect_bundles_localised_title_{DEATH_NIGHT_BUNDLE}'] = 'Death Night Cometh!'
loc[f'effect_bundles_localised_description_{DEATH_NIGHT_BUNDLE}'] = 'While the sacrifices to Khaine go on, his chosen hunt.'
for _eff, _scope, _val in (('wh2_main_effect_agent_action_success_chance_def_khainite_assassin', 'faction_to_character_own_unseen', 20.0),
                           (E + 'death_night_witch_elves_stalk', 'faction_to_force_own', 1.0)):
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=DEATH_NIGHT_BUNDLE, effect_key=_eff,
        effect_scope=_scope, value=_val, advancement_stage='start_turn_completed')
add('effect_bundles_tables', **dict(bundle_template, key=KHAINE_CHARGE_BUNDLE, localised_title='Brides of Khaine',
                                    localised_description='', ui_icon='military.png', bundle_target='faction', owner_only=True))
loc[f'effect_bundles_localised_title_{KHAINE_CHARGE_BUNDLE}'] = 'Brides of Khaine'          # v68
loc[f'effect_bundles_localised_description_{KHAINE_CHARGE_BUNDLE}'] = "Khaine's chosen charge home while the altars run red."
for _eff in (E + 'khaine_rite_charge', E + 'khaine_rite_ap'):                  # v69: + armour-piercing
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=KHAINE_CHARGE_BUNDLE, effect_key=_eff,
        effect_scope='faction_to_force_own', value=20.0, advancement_stage='start_turn_completed')
# The Cult's The Sorceress's Pupils (2026-12-12): the script puts this bundle on each Slaanesh (Supreme) Sorceress.
_PB = _cult_tree.PUPILS_CORRUPTION_BUNDLE
add('effect_bundles_tables', **dict(bundle_template, key=_PB, localised_title='Seductive Diplomacy',
                                    localised_description='', ui_icon='character.png', bundle_target='character', owner_only=True,
                                    is_global_effect=False))   # as Naggarond's Age of Vengeance bundle on Malekith
loc[f'effect_bundles_localised_title_{_PB}'] = 'Seductive Diplomacy'   # 2026-12-15: moved from The Sorceress's Pupils
loc[f'effect_bundles_localised_description_{_PB}'] = 'Where the Sorceress walks, her pupils follow, and the people begin to want.'
_pe, _ps, _pv = _cult_tree.PUPILS_CORRUPTION
assert _pe in fx
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=_PB, effect_key=_pe, effect_scope=_ps, value=_pv,
    advancement_stage='start_turn_completed')
# The Cult's Secrets of the Convent (2026-12-14): one faction bundle per Book of Nagash count (1-9); the script applies the
# one matching the books the Cult's armies hold. Research rate +12 per book (flat, 2026-12-14).
_be, _bs = _cult_tree.BOOKS_EFFECT
assert _be in fx
for _n, _bk in _cult_tree.BOOKS_BUNDLES.items():
    add('effect_bundles_tables', **dict(bundle_template, key=_bk, localised_title='Secrets of the Convent',
                                        localised_description='', ui_icon='technology.png', bundle_target='faction',
                                        owner_only=True))
    loc[f'effect_bundles_localised_title_{_bk}'] = 'Secrets of the Convent'
    loc[f'effect_bundles_localised_description_{_bk}'] = (
        "Pages torn from the Books of Nagash, read by candlelight in the Convent's deepest vaults.")
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=_bk, effect_key=_be, effect_scope=_bs,
        value=_cult_tree.BOOKS_RESEARCH_PER_BOOK * _n, advancement_stage='start_turn_completed')
# The Cult's Revels of the Dark Prince (2026-12-14): one faction bundle the script keeps on while Sacrifice to Slaanesh
# lasts (if the tech is researched).
_RB = _cult_tree.REVELS_BUNDLE
add('effect_bundles_tables', **dict(bundle_template, key=_RB, localised_title='Revels of the Dark Prince',
                                    localised_description='', ui_icon='technology.png', bundle_target='faction',
                                    owner_only=True))
loc[f'effect_bundles_localised_title_{_RB}'] = 'Revels of the Dark Prince'
loc[f'effect_bundles_localised_description_{_RB}'] = 'The Dark Prince walks among His chosen while the great sacrifice lasts.'
for _re, _rs, _rv in _cult_tree.REVELS_EFFECTS:
    assert _re in fx or _re in NEW_EFFECTS, _re
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=_RB, effect_key=_re, effect_scope=_rs, value=_rv,
        advancement_stage='start_turn_completed')
# Mantles of the Coven (2026-12-16): the force bundle with the aura switches (script: MOUNT_TECHS, every Cult army).
_AB = _cult_tree.AURAS_BUNDLE
add('effect_bundles_tables', **dict(bundle_template, key=_AB, localised_title='Mantles of the Coven', localised_description='',
                                    ui_icon='military.png', bundle_target='force', owner_only=True))
loc[f'effect_bundles_localised_title_{_AB}'] = 'Mantles of the Coven'
loc[f'effect_bundles_localised_description_{_AB}'] = "The Coven's Sorceresses carry their lore's aura into battle."
for _ab in _cult_tree.CULT_AURAS:
    _ae = _cult_tree.E + _ab.replace('druchii_tech_passive_cult_', '')
    assert _ae in NEW_EFFECTS, _ae
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=_AB, effect_key=_ae, effect_scope='force_to_force_own',
        value=1.0, advancement_stage='start_turn_completed')
# Sorcerous Supremacy (2026-12-16): the force bundle with the Sorceresses' and Morathi's miscast and spell cooldown
# (script: MOUNT_TECHS, every Cult army).
_SB = _cult_tree.SUPREMACY_BUNDLE
add('effect_bundles_tables', **dict(bundle_template, key=_SB, localised_title='Sorcerous Supremacy', localised_description='',
                                    ui_icon='magic.png', bundle_target='force', owner_only=True))
loc[f'effect_bundles_localised_title_{_SB}'] = 'Sorcerous Supremacy'
loc[f'effect_bundles_localised_description_{_SB}'] = "The Cult's Sorceresses bend the winds without a slip, and faster."
for _se, _sv in _cult_tree.SUPREMACY_EFFECTS:
    assert _se in NEW_EFFECTS, _se
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=_SB, effect_key=_se, effect_scope='force_to_force_own',
        value=_sv, advancement_stage='start_turn_completed')
# Palaces of Indulgence (2026-12-16): construction cost for the Pleasure Cult chain only (own building set; CA's temple
# set also holds the Khaine temples)
_bs_template = next(r for r in table(db, 'building_sets_tables') if r['key'] == 'wh2_main_set_darkelf_temples')
add('building_sets_tables', **dict(_bs_template, key=_cult_tree.PLEASURE_TEMPLES_SET))
_buildings = {r['level_name'] for r in table(db, 'building_levels_tables')}
for _b in _cult_tree.PLEASURE_TEMPLES:
    assert _b in _buildings, _b
    add('building_set_to_building_junctions_tables', building_chain='', building_level=_b,
        building_set=_cult_tree.PLEASURE_TEMPLES_SET, exclude=False)
add('effect_bonus_value_building_set_junctions_tables', bonus_value_id='mod_cost', building_set=_cult_tree.PLEASURE_TEMPLES_SET,
    effect=_cult_tree.PLEASURE_TEMPLES_COST)
loc.update(_cult_tree.VISIONS_LOC)   # the Cult's Bloodwrack Visions message (2026-12-16)
loc.update(_cult_tree.CONVERTS_LOC)
loc.update(_cult_tree.POPUP_LOC)   # the Cult's climate popups (2026-12-16)   # the Cult's Converts of the Battlefield message (2026-12-16)
# The Cult's Gilded Invitations (2026-12-15): relations with each High Elf faction from the Slaanesh corruption in its
# lands, both ways. One diplomacy effect per High Elf faction (on the Cult) and one towards the Cult (on the High Elves),
# as Naggarond's Eataine hatred; both bundles are empty here, the script adds the effects with their values.
_dt = fx['wh2_main_faction_political_diplomacy_mod_technology_high_elves']
_hef_factions = {r['key']: r for r in table(db, 'factions_tables')}
for _hf in _cult_tree.SEDUCTION_HEF_FACTIONS:
    assert _hf in _hef_factions and _hef_factions[_hf]['subculture'] == 'wh2_main_sc_hef_high_elves', _hf
    _se = _cult_tree.SEDUCTION_EFFECT_PREFIX + _hf
    add('effects_tables', **dict(_dt, effect=_se))
    add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=_se, faction=_hf)
    loc[f'effects_description_{_se}'] = f'Diplomatic relations: %+n with {loc_vanilla["factions_screen_name_" + _hf]}'
_sr = _cult_tree.SEDUCTION_REVERSE_EFFECT
add('effects_tables', **dict(_dt, effect=_sr))
add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=_sr,
    faction='wh2_main_def_cult_of_pleasure')
loc[f'effects_description_{_sr}'] = 'Diplomatic relations: %+n with the Cult of Pleasure'
for _sb, _title, _text in (
        (_cult_tree.SEDUCTION_BUNDLE, 'Gilded Invitations',
         'Where Slaanesh already whispers, the Asur listen to the Cult a little longer.'),
        (_cult_tree.SEDUCTION_REVERSE_BUNDLE, 'Gilded Invitations',
         'The Cult of Pleasure sends gifts, and the corruption in these lands makes them welcome.')):
    add('effect_bundles_tables', **dict(bundle_template, key=_sb, localised_title=_title, localised_description='',
                                        ui_icon='diplomacy.png', bundle_target='faction', owner_only=True))
    loc[f'effect_bundles_localised_title_{_sb}'] = _title
    loc[f'effect_bundles_localised_description_{_sb}'] = _text
# Morathi's Favour (2026-12-16): the same, for the Dark Elf factions (own effects and bundles)
_dt_def = fx['wh2_main_faction_political_diplomacy_mod_technology_dark_elves']
for _df in _cult_tree.FAVOUR_DEF_FACTIONS:
    assert _df in _hef_factions and _hef_factions[_df]['subculture'] == 'wh2_main_sc_def_dark_elves', _df
    _fe = _cult_tree.FAVOUR_EFFECT_PREFIX + _df
    add('effects_tables', **dict(_dt_def, effect=_fe))
    add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=_fe, faction=_df)
    loc[f'effects_description_{_fe}'] = f'Diplomatic relations: %+n with {loc_vanilla["factions_screen_name_" + _df]}'
_fr = _cult_tree.FAVOUR_REVERSE_EFFECT
add('effects_tables', **dict(_dt_def, effect=_fr))
add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=_fr,
    faction='wh2_main_def_cult_of_pleasure')
loc[f'effects_description_{_fr}'] = 'Diplomatic relations: %+n with the Cult of Pleasure'
for _fb, _text in ((_cult_tree.FAVOUR_BUNDLE, "Where Slaanesh already whispers, Naggaroth remembers who Morathi is."),
                   (_cult_tree.FAVOUR_REVERSE_BUNDLE, "The corruption in these lands makes the Hag Sorceress's envoys welcome.")):
    add('effect_bundles_tables', **dict(bundle_template, key=_fb, localised_title="Morathi's Favour", localised_description='',
                                        ui_icon='diplomacy.png', bundle_target='faction', owner_only=True))
    loc[f'effect_bundles_localised_title_{_fb}'] = "Morathi's Favour"
    loc[f'effect_bundles_localised_description_{_fb}'] = _text
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=BLACK_ARK_SIGHT_BUNDLE,
    effect_key='wh_main_effect_agent_field_line_of_sight_mod', effect_scope='force_to_general_own', value=25.0,
    advancement_stage='start_turn_completed')
add('pooled_resource_factors_tables', key=RAIDING_FACTOR, is_hidden=False)
add('pooled_resource_factor_junctions_tables', unique_id=f'def_slaves_{RAIDING_FACTOR}', factor=RAIDING_FACTOR,
    resource='def_slaves', minimum=0, maximum=2147483647, specific_faction_set='', sort_order=0)
for sign in ('positive', 'negative'):
    loc[f'pooled_resource_factors_display_name_{sign}_{RAIDING_FACTOR}'] = 'Raiding (Druchii Slave Raids)'
assert 'force_to_force_own' in {r['key'] for r in table(db, 'campaign_effect_scopes_tables')}

# Fleshmarket Connections (2026-12-15): the Cult's own port slave effect (copy of CA's, same pooled resource factor).
add('effects_tables', **dict(fx[_cult_tree.PORT_SLAVES_TEMPLATE], effect=_cult_tree.PORT_SLAVES_EFFECT))
loc[f'effects_description_{_cult_tree.PORT_SLAVES_EFFECT}'] = 'Slaves: %n per turn (Fleshmarket Connections)'
for r in table(db, 'effect_bonus_value_pooled_resource_factor_junctions_tables'):
    if r['effect'] == _cult_tree.PORT_SLAVES_TEMPLATE:
        add('effect_bonus_value_pooled_resource_factor_junctions_tables', **dict(r, effect=_cult_tree.PORT_SLAVES_EFFECT))
TECH_BUILDING_EFFECTS += [(b, _cult_tree.PORT_SLAVES_EFFECT, 'building_to_faction_own', v, _cult_tree.PORT_SLAVES_TECH)
                          for b, v in _cult_tree.PORT_SLAVES.items()]   # CA's scope for the port's own slaves
_buildings = {r['level_name'] for r in table(db, 'building_levels_tables')}
_contexts = {}
for building, effect, scope, value, tech_key in TECH_BUILDING_EFFECTS:
    assert building in _buildings, building
    ctx = _contexts.setdefault(tech_key, 'druchii_tech_has_' + tech_key.replace('druchii_tech_', ''))
    add('building_effects_junction_tables', building=building, effect=effect, effect_scope=scope, value=value,
        value_damaged=0.0, value_ruined=0.0, context_requirement=ctx)
for tech_key, ctx in _contexts.items():
    add('building_effect_context_expressions_tables', expression=f'Owner.IsTechnologyResearched("{tech_key}")', key=ctx,
        display_only_active_effects=True, always_show_display_text=False)
known_scopes = {r['key'] for r in table(db, 'campaign_effect_scopes_tables')}
taken_index = {r['unique_index'] for r in techs.values()}

for tech in CHANGES:
    assert tech in nodes, ('not a Dark Elf tech', tech)
for tech in LORE:
    assert tech in CHANGES, ('lore for an unchanged tech', tech)
for tech, change in CHANGES.items():
    for (effect, scope, *_) in list(change.get('set', {}).keys()) + [e[:2] for e in change.get('replace', [])]:
        assert effect in known_effects, (tech, effect)
        assert scope in known_scopes, (tech, scope)


def new_tech_key(vanilla):
    return 'druchii_tech_' + vanilla.replace('wh2_main_tech_', '')


def new_index(key):
    i = zlib.crc32(key.encode()) & 0x7fffffff
    while i in taken_index:
        i += 1
    taken_index.add(i)
    return i


replaced = {t: new_tech_key(t) for t, c in CHANGES.items() if 'replace' in c}
# Gates whose requirements include a replaced tech get a new key too (with the requirements remapped).
gates = {g: new_tech_key(g) for g, reqs in requires.items() if g in nodes and any(r in replaced for r in reqs)}
gates = {g: k for g, k in gates.items() if g not in replaced}


def copy_tech(vanilla, new, name=None, description=None):
    add('technologies_tables', **dict(techs[vanilla], key=new, unique_index=new_index(new)))
    for field in ('onscreen_name', 'short_description', 'long_description'):
        loc[f'technologies_{field}_{new}'] = loc_vanilla.get(f'technologies_{field}_{vanilla}', '')
    if name:
        loc[f'technologies_onscreen_name_{new}'] = name
    if description:
        loc[f'technologies_long_description_{new}'] = description


def node_row(vanilla_tech, **override):
    add('technology_nodes_tables', **dict(nodes[vanilla_tech], **override))


for tech, change in CHANGES.items():
    cost = change.get('cost')
    if tech in replaced:
        new = replaced[tech]
        copy_tech(tech, new, change.get('name'), change.get('description'))
        if tech in LORE:
            loc[f'technologies_short_description_{new}'] = LORE[tech]
        for effect, scope, value in change['replace']:
            add('technology_effects_junction_tables', technology=new, effect=effect, effect_scope=scope, value=float(value))
        node_row(tech, technology_key=new, **({'research_points_required': cost} if cost else {}))
    elif tech in gates:
        pass                                            # a remapped gate: its 'set' is applied to the copy below
    else:
        for (effect, scope), value in change.get('set', {}).items():
            add('technology_effects_junction_tables', technology=tech, effect=effect, effect_scope=scope, value=float(value))
        if cost:
            node_row(tech, research_points_required=cost)
        if change.get('name'):                          # v33: override of the vanilla key's name
            loc[f'technologies_onscreen_name_{tech}'] = change['name']
        if tech in LORE:                                # set mode: override the vanilla key's quote
            loc[f'technologies_short_description_{tech}'] = LORE[tech]

for gate, new in gates.items():
    copy_tech(gate, new, CHANGES.get(gate, {}).get('name'))
    if gate in LORE:
        loc[f'technologies_short_description_{new}'] = LORE[gate]
    gate_set = dict(CHANGES.get(gate, {}).get('set', {}))
    for e in effects.get(gate, []):
        value = gate_set.pop((e['effect'], e['effect_scope']), e['value'])
        add('technology_effects_junction_tables', **dict(e, technology=new, value=float(value)))
    for (effect, scope), value in gate_set.items():
        add('technology_effects_junction_tables', technology=new, effect=effect, effect_scope=scope, value=float(value))
    for req in requires[gate]:
        add('technology_required_technology_junctions_tables', technology=new, required_technology=replaced.get(req, req))
    node_row(gate, technology_key=new)
# Upgrade IV (v50, author 2026-12-03): a fourth era gate below Era 4 (tier 12, the gates' column), like CA's three: a
# copy of Upgrade III's row (icon), 100 RP and a gold cost (CA: 2,000 / 5,000 / 12,500), no arrows in (CA's gates have
# none either: requirements only). Needs Dread Majesty, Arenas of Naggaroth and Cult of Khaine Ascends. Effect for now:
# the gates' own Black Ark growth (CA: +3 / +5 / +8).
UPGRADE_IV = 'druchii_tech_def_4_0_0'
UPGRADE_IV_REQUIRES = ('wh2_main_tech_def_3_1_0', 'wh2_main_tech_def_3_2_0', 'wh2_main_tech_def_3_3_0')
# v60 (author 2026-12-07): the gate opens Era 5 and is locked by script until the faction holds Lothern, capital of
# Eataine (druchii_tech_tree.lua, "Era 5"; CA's tech lock as the Beastmen Herdstone techs, with a lock reason row).
# Name, lore and effects are placeholders for now (the Black Ark growth +10 placeholder is gone).
# v63 (author 2026-12-07): every Era 5 text is "TBA" and the gate is locked for everyone until Era 5 is designed
# (ERA5_CLOSED in the script). Lothern lock reason for later: '[[col:red]]Capture and hold Lothern, capital of Eataine.[[/col]]'
ERA5_TEXT = 'TBA'
copy_tech('wh2_main_tech_def_3_0_0', UPGRADE_IV, ERA5_TEXT, ERA5_TEXT)
loc[f'technologies_short_description_{UPGRADE_IV}'] = ERA5_TEXT
add('technology_script_lock_reasons_tables', technology=UPGRADE_IV)
loc[f'technology_script_lock_reasons_lock_reason_{UPGRADE_IV}'] = '[[col:red]]TBA: not available yet.[[/col]]'
for req in UPGRADE_IV_REQUIRES:
    assert req in replaced, req
    add('technology_required_technology_junctions_tables', technology=UPGRADE_IV, required_technology=replaced[req])
assert not any(n['tier'] == 12 for n in nodes.values() if n['technology_node_set'] == NODE_SET)
add('technology_nodes_tables', **dict(nodes['wh2_main_tech_def_3_0_0'], key='druchii_tech_node_def_4_0_0',
                                      technology_key=UPGRADE_IV, tier=12, research_points_required=100,
                                      cost_per_round=25000))
# v61 Era 5 (author 2026-12-07): three branches of four placeholder techs under the Lothern gate, laid out as Era 4 three
# tiers lower (heads tier 13 at indents 1/4/7, children tier 14 at indents 0-8; arrows gate -> heads -> children, as
# CA's technology_node_links rows). Icons from the matching Era 4 tech. No effects yet. Only the gate is locked by the
# script: once it is researched, losing Lothern does not lock the branches.
ERA5_BRANCHES = {1: 'Military', 2: 'Beasts & Plunder', 3: 'Society'}
ERA5_RP = {0: 1200, 1: 2000}                            # heads (halved to 600 by the v71 cost pass) / children
                                                        # (v72 1400 -> 1800; v73, author 2026-12-07: 2000)
ERA5_GATE_NODE = 'druchii_tech_node_def_4_0_0'
link_template = next(l for l in table(db, 'technology_node_links_tables')
                     if l['parent_key'] == nodes['wh2_main_tech_def_3_0_0']['key']
                     and l['child_key'] == nodes['wh2_main_tech_def_3_1_0']['key'])
assert not any(n['tier'] in (13, 14) for n in nodes.values())
for b, branch in ERA5_BRANCHES.items():
    head_node = f'druchii_tech_node_def_4_{b}_0'
    for i in range(4):
        vanilla = f'wh2_main_tech_def_3_{b}_{i}'
        new = f'druchii_tech_def_4_{b}_{i}'
        node = f'druchii_tech_node_def_4_{b}_{i}'
        copy_tech(vanilla, new, ERA5_TEXT, ERA5_TEXT)            # v63: was 'Era 5 <branch> <n> (placeholder)'
        loc[f'technologies_short_description_{new}'] = ERA5_TEXT
        # v72 (author 2026-12-07): every Era 5 tech shows as locked for now (the script locks them all, ERA5_CLOSED)
        add('technology_script_lock_reasons_tables', technology=new)
        loc[f'technology_script_lock_reasons_lock_reason_{new}'] = '[[col:red]]TBA: not available yet.[[/col]]'
        add('technology_nodes_tables', **dict(nodes[vanilla], key=node, technology_key=new, tier=nodes[vanilla]['tier'] + 3,
                                              research_points_required=ERA5_RP[min(i, 1)], cost_per_round=0))
        add('technology_node_links_tables', **dict(link_template, parent_key=ERA5_GATE_NODE if i == 0 else head_node,
                                                   child_key=node))
# A replaced tech that is itself a gate keeps its requirements (remapped).
for tech, new in replaced.items():
    for req in requires.get(tech, []):
        add('technology_required_technology_junctions_tables', technology=new, required_technology=replaced.get(req, req))

# v32 (author): the other mounts' share is NOT on the tech (even an empty-text hidden effect still drew their cards).
# Each such tech gets a force bundle with the twin effects; the script puts it on every army of a faction that has
# the tech (druchii_tech_tree.lua, "Mounted characters"). Keys: druchii_tech_bundle_mounts_<def_x_y_z>.
MOUNT_BUNDLES = {}
for r in list(out_tables.get('technology_effects_junction_tables', [])):
    if r['effect'] not in TWINS:
        continue
    tech = r['technology']
    bundle = 'druchii_tech_bundle_mounts_' + tech.replace('druchii_tech_', '').replace('wh2_main_tech_', '')
    if bundle not in MOUNT_BUNDLES.values():
        title = loc.get(f'technologies_onscreen_name_{tech}') or loc_vanilla.get(f'technologies_onscreen_name_{tech}', tech)
        add('effect_bundles_tables', **dict(bundle_template, key=bundle, localised_title=title, localised_description='',
                                            ui_icon='military.png', bundle_target='force', owner_only=True))
        loc[f'effect_bundles_localised_title_{bundle}'] = title
        loc[f'effect_bundles_localised_description_{bundle}'] = f"{title}: the technology's bonus for mounted characters."
    MOUNT_BUNDLES[tech] = bundle
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=bundle, effect_key=TWINS[r['effect']],
        effect_scope='force_to_force_own', value=r['value'], advancement_stage='start_turn_completed')
EXPECTED_MOUNT_TECHS = {'druchii_tech_def_2_3_1', 'druchii_tech_def_2_3_2', 'wh2_main_tech_def_2_1_1'}
assert set(MOUNT_BUNDLES) == EXPECTED_MOUNT_TECHS, ('update MOUNT_TECHS in druchii_tech_tree.lua', sorted(MOUNT_BUNDLES))
print('mount bundles:', MOUNT_BUNDLES)

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
# v71 (author 2026-12-07): research costs, one pass over every node of the tree (vanilla rows the mod did not touch get
# an override row). Branch heads (tiers 1, 4, 7, 10, 13) cost half; Era 3 children (Dread Citadels, tier 8) +200 and
# Era 4 children (Empire of Chains, tier 11, the Cult's own node included) +300. Gates and gold costs unchanged.
HEAD_TIERS = {1, 4, 7, 10, 13}
CHILD_BONUS = {8: 300, 11: 500}                        # v73 (author 2026-12-07): was +200 / +300
# v74 (author 2026-12-08): the three heads each era gate needs (Eras 1-4) cost +100 more (after halving). Era 5's
# heads unlock no further era.
GATE_HEAD_TIERS = {1, 4, 7, 10}
GATE_HEAD_BONUS = 100
_node_rows = {r['key']: r for r in out_tables['technology_nodes_tables']}
for _vanilla in nodes.values():
    if _vanilla['technology_node_set'] == NODE_SET and _vanilla['key'] not in _node_rows:
        _row = dict(_vanilla)
        if _row['tier'] in HEAD_TIERS or _row['tier'] in CHILD_BONUS:
            add('technology_nodes_tables', **_row)
            _node_rows[_row['key']] = out_tables['technology_nodes_tables'][-1]
for _row in _node_rows.values():
    if _row['technology_node_set'] != NODE_SET:
        continue
    if _row['tier'] in HEAD_TIERS:
        _row['research_points_required'] = _row['research_points_required'] // 2
        if _row['tier'] in GATE_HEAD_TIERS:
            _row['research_points_required'] += GATE_HEAD_BONUS
    elif _row['tier'] in CHILD_BONUS:
        _row['research_points_required'] += CHILD_BONUS[_row['tier']]

# v62 (author 2026-12-07): icons swapped where the inherited CA icon clearly did not fit the tech's name and effects.
# Only CA's Dark Elf tech icons (ui/campaign ui/technologies/wh2_def_tech_*), each still used once in the tree.
ICONS = {
    'druchii_tech_def_3_1_1': 'wh2_def_tech_under_the_yoke',            # Eyes of the Dark Convent: the eye sigil (was armour)
    'druchii_tech_def_3_3_1': 'wh2_def_tech_bloodforged_platemail',     # Bloodforged Platemail: CA's own platemail icon
    'druchii_tech_def_3_2_0': 'wh2_def_tech_harnessed_fury',            # Arenas of Naggaroth: the hydra (was the eye sigil)
    'druchii_tech_def_3_2_2': 'wh2_def_tech_a_life_of_dread',           # The Exiles: the hooded shade (was the hydra)
    'druchii_tech_def_3_3_0': 'wh2_def_tech_blood_and_death',           # Cult of Khaine Ascends: skull and blood cup (sacrifice)
    'druchii_tech_def_2_2_1': 'wh2_def_tech_divide_and_conquer',        # Supremacy & Treachery: intrigue (was chained convict)
    'druchii_tech_def_2_3_2': 'wh2_def_tech_masters_of_murder',         # Khainite Fervour: the assassin's dagger
    'druchii_tech_def_2_3_3': 'wh2_def_tech_deadly_accountability',     # Soul Harvesters: the dark armoured rider
    'druchii_tech_def_3_3_2': 'wh2_def_tech_recruit_convicts',          # Placeholder 3: leftover until it is designed
}
tech_rows = {r['key']: r for r in out_tables['technologies_tables']}
for tech, icon in ICONS.items():
    assert tech in tech_rows, tech
    assert any(r['icon_name'] == icon for r in techs.values()), icon
    tech_rows[tech]['icon_name'] = icon

# Cult of Pleasure versions (author 2026-12-07). The Cult keeps this tree: a faction's tree is fixed in the campaign
# startpos (FACTION_TECHNOLOGY_MANAGER holds def_mil for the Cult), so a node set of its own never reaches it. Techs
# that need changing for the Cult get a Cult-only copy named "<name> *", on a node at the same tier and indent with
# faction_key = the Cult. CA does the same in this tree (Festivals of Ruin, Endless Debauchery) and in the Skaven
# tree, where Clan Eshin's own branch head sits on the generic head's spot and the shared children link from both.
# Every arrow into and out of the generic node is copied for the Cult node. The copies keep the effects for now,
# until each is redesigned; the script features keyed on the original techs (Death Night, Supremacy of the Seas)
# don't run for the copies. Upgrade IV needs Cult of Khaine Ascends, so the Cult gets its own Upgrade IV (same
# name, it needs the Cult's copy instead), locked by the script like the original.
CULT_FACTION = 'wh2_main_def_cult_of_pleasure'
CULT_STAR = {
    'druchii_tech_def_0_2_3': 'Kharibdyss (the Cult keeps none)',
    'druchii_tech_def_1_3_1': 'Har Ganeth Executioners (the Cult raises none)',
    'druchii_tech_def_2_2_1': 'Black Ark sight (the Cult has no Black Arks)',
    'druchii_tech_def_2_3_2': 'Khainite Assassins and Executioners (Coven Assassins instead)',
    'druchii_tech_def_3_2_3': 'Fleetmasters, Black Arks, Kharibdyss',
    'druchii_tech_def_3_3_0': 'Sacrifice to Khaine and Executioners (no Khaine rite for the Cult)',
    'druchii_tech_def_3_3_1': 'Har Ganeth Executioners only',
    'druchii_tech_def_3_3_3': 'Sacrifice to Khaine and Khainite Assassins',
}
# 2026-12-10: + Upgrade I, which needs the branch head For Nagarythe! (the Cult's is Dark Coven's Allure, CULT_OWN)
CULT_COPY_ONLY = {UPGRADE_IV, 'druchii_tech_def_1_0_0'}   # copied for a requirement, not starred
# Cult techs with their own name and effects (author 2026-12-10, first draft of the Cult's own tree): cult_tech_tree.py.
# They replace the starred copies of the same techs.
CULT_OWN = _cult_tree.CULT_OWN
CULT_STAR = {t: why for t, why in CULT_STAR.items() if t not in CULT_OWN}


def cult_key(tech):
    return 'druchii_tech_cult_' + tech.split('tech_', 1)[1]      # druchii_tech_def_X / wh2_main_tech_def_X -> druchii_tech_cult_def_X


_cult = {t: cult_key(t) for t in list(CULT_STAR) + sorted(CULT_COPY_ONLY) + list(CULT_OWN)}
_tech_rows = {r['key']: r for r in out_tables['technologies_tables']}
_eff_rows = [r for r in out_tables['technology_effects_junction_tables']]
_all_nodes = {r['key']: r for r in table(db, 'technology_nodes_tables') if r['technology_node_set'] == NODE_SET}
_all_nodes.update({r['key']: r for r in out_tables['technology_nodes_tables']})
_links = {(l['parent_key'], l['child_key']): l for l in table(db, 'technology_node_links_tables')
          if l['parent_key'] in _all_nodes and l['child_key'] in _all_nodes}
_links.update({(l['parent_key'], l['child_key']): l for l in out_tables.get('technology_node_links_tables', [])})
_cult_nodes = {}
for tech, new in _cult.items():
    # the mod's own techs (no CA effects to inherit), or CULT_OWN ones (CA's row, own effects)
    assert tech in _tech_rows or tech in CULT_OWN, tech
    generic = [n for n in _all_nodes.values() if n['technology_key'] == tech and not n['faction_key']]
    assert len(generic) == 1, (tech, generic)
    node = generic[0]
    _row = _tech_rows.get(tech) or next(r for r in table(db, 'technologies_tables') if r['key'] == tech)
    add('technologies_tables', **dict(_row, key=new, unique_index=new_index(new)))
    for field in ('onscreen_name', 'short_description', 'long_description'):
        text = loc.get(f'technologies_{field}_{tech}', loc_vanilla.get(f'technologies_{field}_{tech}', ''))
        loc[f'technologies_{field}_{new}'] = text + (' *' if field == 'onscreen_name' and tech in CULT_STAR else '')
    if tech in CULT_OWN:
        own = CULT_OWN[tech]
        loc[f'technologies_onscreen_name_{new}'] = own['name']
        loc[f'technologies_short_description_{new}'] = own['lore']
        if 'effects' in own:
            for effect, scope, value in own['effects']:
                add('technology_effects_junction_tables', technology=new, effect=effect, effect_scope=scope, value=value)
            assert all(x[0] in known_effects and x[1] in known_scopes for x in own['effects']), (tech, own['effects'])
        else:   # the generic tech's effects: CA's rows, with this mod's rows on the same key replacing or adding
            _effs = {(e['effect'], e['effect_scope']): e for e in table(db, 'technology_effects_junction_tables')
                     if e['technology'] == tech}
            _effs.update({(e['effect'], e['effect_scope']): e for e in _eff_rows if e['technology'] == tech})
            assert _effs, tech
            for e in _effs.values():
                add('technology_effects_junction_tables', **dict(e, technology=new))
    else:
        for e in _eff_rows:
            if e['technology'] == tech:
                add('technology_effects_junction_tables', **dict(e, technology=new))
    _cult_nodes[node['key']] = new.replace('druchii_tech_cult_', 'druchii_tech_cult_node_')
    add('technology_nodes_tables', **dict(node, key=_cult_nodes[node['key']], technology_key=new, faction_key=CULT_FACTION))
for (parent, child), l in list(_links.items()):
    if parent in _cult_nodes or child in _cult_nodes:
        add('technology_node_links_tables', **dict(l, parent_key=_cult_nodes.get(parent, parent),
                                                   child_key=_cult_nodes.get(child, child)))
for r in list(out_tables['technology_required_technology_junctions_tables']):
    if r['technology'] in _cult:
        add('technology_required_technology_junctions_tables', technology=_cult[r['technology']],
            required_technology=_cult.get(r['required_technology'], r['required_technology']))
    else:
        assert r['required_technology'] not in _cult, r     # a generic tech needing a Cult-only one
for r in list(out_tables.get('technology_script_lock_reasons_tables', [])):
    if r['technology'] in _cult:
        add('technology_script_lock_reasons_tables', **dict(r, technology=_cult[r['technology']]))
        loc[f'technology_script_lock_reasons_lock_reason_{_cult[r["technology"]]}'] =             loc[f'technology_script_lock_reasons_lock_reason_{r["technology"]}']
# 2026-12-14: the Cult techs' hidden twins (the Cultist's second variant in The Sorceress's Pupils) get their mount bundle
# here, after the Cult's rows exist (the generic MOUNT_BUNDLES pass above runs before them).
CULT_MOUNT_BUNDLES = {}
for r in list(out_tables['technology_effects_junction_tables']):
    if not r['technology'].startswith('druchii_tech_cult_') or r['effect'] not in TWINS:
        continue
    tech = r['technology']
    bundle = 'druchii_tech_bundle_mounts_' + tech.replace('druchii_tech_', '')
    if bundle not in CULT_MOUNT_BUNDLES.values():
        title = loc[f'technologies_onscreen_name_{tech}']
        add('effect_bundles_tables', **dict(bundle_template, key=bundle, localised_title=title, localised_description='',
                                            ui_icon='military.png', bundle_target='force', owner_only=True))
        loc[f'effect_bundles_localised_title_{bundle}'] = title
        loc[f'effect_bundles_localised_description_{bundle}'] = f"{title}: the technology's bonus for the hero's other variant."
    CULT_MOUNT_BUNDLES[tech] = bundle
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=bundle, effect_key=TWINS[r['effect']],
        effect_scope='force_to_force_own', value=r['value'], advancement_stage='start_turn_completed')
assert set(CULT_MOUNT_BUNDLES) == {'druchii_tech_cult_def_0_3_2'}, ('update MOUNT_TECHS in druchii_tech_tree.lua',
                                                                   sorted(CULT_MOUNT_BUNDLES))
print('Cult mount bundles:', CULT_MOUNT_BUNDLES)
print('Cult versions:', len(CULT_STAR), 'starred,', len(CULT_COPY_ONLY), 'copied for requirements,', len(CULT_OWN), 'own')

if not out_tables:
    print('tech tree: no changes yet (CHANGES is empty), nothing written')
    sys.exit(0)
# Cult tech icons (cult_tech_tree.CULT_ICONS, author 2026-12-17): CA icons only, each once in the Cult's tree.
_rows = {r['key']: r for r in out_tables['technologies_tables']}
_ca_icons = {r['icon_name'] for r in table(db, 'technologies_tables')}
assert len(set(_cult_tree.CULT_ICONS.values())) == len(_cult_tree.CULT_ICONS), 'a Cult icon is used twice'
for _tech, _icon in _cult_tree.CULT_ICONS.items():
    assert _tech in _rows, _tech
    assert _icon in _ca_icons, _icon
    _rows[_tech]['icon_name'] = _icon

for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))
d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('tech tree:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries;',
      len(replaced), 'replaced techs,', len(gates), 'gates remapped')
