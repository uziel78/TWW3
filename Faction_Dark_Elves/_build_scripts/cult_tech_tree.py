"""The Cult of Pleasure's own tech tree, Eras 1-4 (author 2026-12-10: first draft, to be reworked).

The Cult keeps CA's Dark Elf tree (def_mil, fixed in the startpos), so every Cult tech here is a Cult-only node on
the generic node's spot (build_tech_tree.py, "Cult of Pleasure versions"). Keyed on the generic node's tech key.
Each entry: 'name', 'lore' (tooltip quote) and 'effects' [(effect, scope, value)]; an entry without 'effects' keeps
the generic tech's effects. Costs, positions and arrows are the generic tree's.

Focus (author): sorcery, tradable resources and luxuries, agents and diplomacy over a standing army; no Black Arks.
Branches:  indent 0-2 The Faithful (the Cult's followers: Devotees, Depraved Cultists, Anointed Blade Maidens,
           Brides of Ecstasy, levies, lords and heroes); indent 3-5 Indulgence & Trade (luxuries, resources, trade,
           slaves, the Cult's daemons and beasts); indent 6-8 The Coven (sorcery, heroes, diplomacy, corruption).
Kept as they are: Pit-Blooded (Druchii_Units_MOD keys the Royal Hydra cap on its key), and CA's own Cult techs
Festivals of Ruin and Endless Debauchery (already Cult-only nodes).

Unit sets: the units the Cult recruits as its own copies (cult_unit_copies.py: Anointed Blade Maidens, Coven Guard,
Daemonettes...) and the Depraved Cultists exist only in the Cult pack, so their sets are empty here and the Cult pack
fills them (CULT_SET_MEMBERS). Own sets with only the Cult's units, not CA's sets (2026-12-10, author: the tooltips
showed the vanilla Witch Elves and Dreadspears cards next to the Cult's Blade Maidens and Coven Guard). CA's sets only
for units the Cult recruits as they are (Devotees of Slaanesh, Chaos Furies, Fiends, Spawn of Slaanesh).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cult_unit_copies import COPIES

S = 'druchii_tech_set_'
E = 'druchii_tech_effect_cult_'

# Own sets: vanilla members here (CULT_SETS), the Cult pack's units added by the Cult pack (CULT_SET_MEMBERS).
CULT_SETS = {
    S + 'cult_devotees_crossbows': ['wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows'],
}
CULT_SET_MEMBERS = {                                    # set -> the Cult pack's units (its copies by original key)
    S + 'cult_depraved': ['druchii_cult_inf_depraved_cultists'],
    S + 'cult_brides': [COPIES['wh2_main_def_inf_witch_elves_0'], COPIES['wh2_dlc10_def_inf_sisters_of_slaughter']],
    S + 'cult_levies': [COPIES['wh2_main_def_inf_bleakswords_0'], COPIES['wh2_main_def_inf_dreadspears_0']],
    S + 'cult_darkshards': [COPIES['wh2_main_def_inf_darkshards_0']],
    S + 'cult_daemonettes': [COPIES['wh3_main_sla_inf_daemonette_0'], COPIES['wh3_main_sla_inf_daemonette_1']],
    S + 'cult_seekers': [COPIES['wh3_main_sla_cav_seekers_of_slaanesh_0']],
    S + 'cult_pleasureseekers': [COPIES['wh3_dlc27_sla_cav_pleasureseekers']],
    S + 'cult_monsters': [COPIES['wh3_dlc27_sla_mon_preyton'], COPIES['wh2_main_def_mon_war_hydra']],
    S + 'cult_bloodwrack': [COPIES['wh2_dlc14_def_mon_bloodwrack_medusa_0'], COPIES['wh2_dlc14_def_veh_bloodwrack_shrine_0']],
    S + 'cult_warriors': [COPIES['wh3_dlc20_chs_inf_chaos_warriors_msla']],
}
for _s in CULT_SET_MEMBERS:
    CULT_SETS.setdefault(_s, [])                        # empty in the Tech-Tree pack

DEVOTEES = 'wh3_dlc27_sla_devotees_of_slaanesh'          # both Devotees units (CA's set; the Cult recruits CA's units)
CULT_GROUPS = {
    S + 'cult_devoted': (DEVOTEES, S + 'cult_depraved'),
    S + 'cult_brides_group': (S + 'cult_brides',),
    S + 'cult_faithful': (DEVOTEES, S + 'cult_depraved', S + 'cult_brides'),
    S + 'cult_levies_group': (S + 'cult_levies', S + 'cult_darkshards'),
    S + 'cult_crossbows': (S + 'cult_devotees_crossbows', S + 'cult_darkshards'),
    S + 'cult_roost': ('sla_furies_spawn_fiends',),
    S + 'cult_beasts': ('sla_furies_spawn_fiends', S + 'cult_monsters'),
    S + 'cult_daemonettes_group': (S + 'cult_daemonettes',),
    S + 'cult_daemons': (S + 'cult_daemonettes', S + 'cult_seekers'),
    S + 'cult_seekers_group': (S + 'cult_seekers', S + 'cult_pleasureseekers'),
    S + 'cult_monsters_group': (S + 'cult_monsters',),
    S + 'cult_bloodwrack_group': (S + 'cult_bloodwrack',),
    S + 'cult_warriors_group': (S + 'cult_warriors',),
}

_FORCE = 'faction_to_force_own_unseen'
_RANK = 'faction_to_character_own_unseen'
_T_MA = 'wh2_main_effect_force_stat_melee_attack_witchelf_blackguard_executioner'
_T_MD = 'wh2_main_effect_force_stat_melee_defence_def_blackguard'
_T_LD = 'wh2_main_effect_force_stat_leadership_def_militia_corsair_darkrider'
_T_COST = 'wh2_main_effect_tech_recruitment_cost_reduction_def_shades_darkriders'
_T_UPKEEP = 'wh2_main_effect_building_upkeep_reduction_def_harpy_hydra'
_T_RANK = 'wh2_main_effect_tech_unit_xp_levels_def_militia'
_T_XP = 'wh3_dlc20_effect_xp_gain_all_units'
_T_VIG = 'wh2_dlc10_effect_force_stat_vigour_loss_reduction_hellebron'
_T_PHYS = 'wh2_dlc10_effect_force_stat_physical_resistance_hellebron_witch_elves'
_T_WARD = 'wh2_main_effect_force_stat_ward_save_witch_elves'
_T_SPEED = 'wh2_main_effect_force_stat_speed_def_shades_darkriders'
_T_CHARGE = 'wh2_dlc12_effect_force_stat_charge_bonus_pct_skv_war_machines'
_T_WS = 'wh2_main_effect_force_stat_weapon_strength_def_militia_corsairs'
_T_AMMO = 'wh2_main_effect_force_stat_ammunition_def_crossbows_corsair_darkrider_shade'
_T_MISSILE = 'wh2_main_effect_force_stat_missile_damage_def_darkshard_corsairs'
_T_AGENT = 'wh2_dlc14_effect_agent_recruitment_xp_def_master'

_DEVOTED = 'Devotees of Slaanesh and Depraved Cultists units'
_BRIDES = 'Anointed Blade Maidens and Brides of Ecstasy units'
# key -> (template, kind, bonus, set or group, text): build_tech_tree.py's NEW_EFFECTS format
CULT_EFFECTS = {
    E + 'devoted_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_devoted', 'Recruitment cost: %+n% for ' + _DEVOTED),
    E + 'devoted_leadership': (_T_LD, 'set', 'morale', S + 'cult_devoted', 'Leadership: %+n for ' + _DEVOTED),
    E + 'devoted_rank': (_T_RANK, 'set', 'unit_xp_mod', S + 'cult_devoted', 'Recruit rank: %+n for ' + _DEVOTED),
    E + 'devoted_xp': (_T_XP, 'set', 'xp_gain_rate_mod', S + 'cult_devoted', 'Unit experience gain: %+n% for ' + _DEVOTED),
    E + 'devoted_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_devoted', 'Upkeep: %+n% for ' + _DEVOTED),
    E + 'devoted_physical': (_T_PHYS, 'set', 'unit_damage_resistance_physical_mod', S + 'cult_devoted',
                             'Physical resistance: %+n% for ' + _DEVOTED),
    E + 'devoted_melee_attack': (_T_MA, 'set', 'melee_attack_mod', S + 'cult_devoted',
                                 'Melee attack: %+n for ' + _DEVOTED),
    E + 'devoted_charge': (_T_CHARGE, 'set', 'charge_bonus', S + 'cult_devoted',
                           'Charge bonus: %+n% for ' + _DEVOTED),
    E + 'devoted_speed': (_T_SPEED, 'set', 'mod_land_movement_battle', S + 'cult_devoted',
                          'Speed: %+n% for ' + _DEVOTED),
    E + 'devoted_weapon': (_T_WS, 'set', ('melee_damage_mod_mult', 'melee_damage_ap_mod_mult'), S + 'cult_devoted',
                           'Weapon strength: %+n% for ' + _DEVOTED),
    E + 'faithful_vigour': (_T_VIG, 'set', 'unit_fatigue_resistance_mod', S + 'cult_faithful',
                            'Vigour loss reduction: %+n% for Devotees of Slaanesh, Depraved Cultists, Anointed Blade '
                            'Maidens and Brides of Ecstasy units'),
    E + 'faithful_leadership': (_T_LD, 'set', 'morale', S + 'cult_faithful',
                                'Leadership: %+n for Devotees of Slaanesh, Depraved Cultists, Anointed Blade Maidens and '
                                'Brides of Ecstasy units'),
    E + 'brides_weapon': (_T_WS, 'set', ('melee_damage_mod_mult', 'melee_damage_ap_mod_mult'), S + 'cult_brides_group',
                          'Weapon strength: %+n% for ' + _BRIDES),
    E + 'brides_melee_defence': (_T_MD, 'set', 'melee_defence_mod', S + 'cult_brides_group', 'Melee defence: %+n for ' + _BRIDES),
    E + 'brides_melee_attack': (_T_MA, 'set', 'melee_attack_mod', S + 'cult_brides_group', 'Melee attack: %+n for ' + _BRIDES),
    E + 'brides_ward': (_T_WARD, 'set', 'unit_damage_resistance_all_mod', S + 'cult_brides_group',
                        'Ward save: %+n% for ' + _BRIDES),
    E + 'brides_rank': (_T_RANK, 'set', 'unit_xp_mod', S + 'cult_brides_group', 'Recruit rank: %+n for ' + _BRIDES),
    E + 'levies_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_levies_group',
                        'Recruitment cost: %+n% for Bleakswords, Darkshards and Coven Guard units'),
    E + 'levies_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_levies_group',
                          'Upkeep: %+n% for Bleakswords, Darkshards and Coven Guard units'),
    E + 'crossbows_ammo': (_T_AMMO, 'set', 'ammo_mod', S + 'cult_crossbows',
                           'Ammunition: %+n% for Devotees of Slaanesh (Crossbows) and Darkshards units'),
    E + 'crossbows_missile': (_T_MISSILE, 'set', ('missile_damage_mod_mult', 'missile_damage_ap_mod_mult'),
                              S + 'cult_crossbows', 'Missile strength: %+n% for Devotees of Slaanesh (Crossbows) and '
                              'Darkshards units'),
    E + 'roost_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_roost',
                         'Upkeep: %+n% for Chaos Furies, Fiends and Spawn of Slaanesh units'),
    E + 'roost_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_roost',
                       'Recruitment cost: %+n% for Chaos Furies, Fiends and Spawn of Slaanesh units'),
    E + 'beasts_rank': (_T_RANK, 'set', 'unit_xp_mod', S + 'cult_beasts',
                        'Recruit rank: %+n for Chaos Furies, Fiends, Spawn of Slaanesh, War Hydra and Preyton units'),
    E + 'daemonettes_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_daemonettes_group', 'Upkeep: %+n% for Daemonettes units'),
    E + 'daemonettes_leadership': (_T_LD, 'set', 'morale', S + 'cult_daemonettes_group', 'Leadership: %+n for Daemonettes units'),
    E + 'daemons_rank': (_T_RANK, 'set', 'unit_xp_mod', S + 'cult_daemons',
                         'Recruit rank: %+n for Daemonettes and Seekers of Slaanesh units'),
    E + 'daemons_leadership': (_T_LD, 'set', 'morale', S + 'cult_daemons',
                               'Leadership: %+n for Daemonettes and Seekers of Slaanesh units'),
    E + 'seekers_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_seekers_group',
                           'Upkeep: %+n% for Seekers of Slaanesh and Pleasureseekers units'),
    E + 'seekers_speed': (_T_SPEED, 'set', 'mod_land_movement_battle', S + 'cult_seekers_group',
                          'Speed: %+n% for Seekers of Slaanesh and Pleasureseekers units'),
    E + 'monsters_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_monsters_group', 'Upkeep: %+n% for Preyton and War Hydra units'),
    E + 'monsters_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_monsters',
                          'Recruitment cost: %+n% for Preyton and War Hydra units'),
    E + 'bloodwrack_ward': (_T_WARD, 'set', 'unit_damage_resistance_all_mod', S + 'cult_bloodwrack_group',
                            'Ward save: %+n% for Bloodwrack Medusa and Bloodwrack Shrine units'),
    E + 'bloodwrack_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_bloodwrack_group',
                              'Upkeep: %+n% for Bloodwrack Medusa and Bloodwrack Shrine units'),
    E + 'warriors_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_warriors_group', 'Upkeep: %+n% for Chaos Warriors of Slaanesh units'),
    E + 'warriors_leadership': (_T_LD, 'set', 'morale', S + 'cult_warriors_group', 'Leadership: %+n for Chaos Warriors of Slaanesh units'),
    # heroes, by agent type (the Cult's own hero types: wizard Sorceress, spy Coven Assassin, champion Depraved Noble,
    # dignitary Cultist of Slaanesh)
    E + 'assassin_rank': (_T_AGENT, 'agent', ('recruitment_level', 'spy'), None, 'Hero recruit rank: %+n for Coven Assassins'),
    E + 'noble_rank': (_T_AGENT, 'agent', ('recruitment_level', 'champion'), None, 'Hero recruit rank: %+n for Depraved Nobles'),
    E + 'cultist_rank': (_T_AGENT, 'agent', ('recruitment_level', 'dignitary'), None, 'Hero recruit rank: %+n for Cultists of Slaanesh'),
}

# Effect scopes
GROWTH = ('wh_main_effect_province_growth_tech', 'faction_to_province_own_unseen')
ORDER = ('wh_main_effect_public_order_tech', 'faction_to_province_own_unseen')
SLAANESH = ('wh3_main_effect_corruption_slaanesh_technology', 'faction_to_province_own')
TARIFFS = ('wh_main_effect_economy_trade_tariff_mod', 'faction_to_faction_own_unseen')
LUXURIES = ('wh2_dlc16_effect_economy_gdp_mod_industry_wef', 'faction_to_region_own_unseen')   # Resource and Crafting buildings
MINES = ('wh2_main_effect_technology_economy_gdp_mod_mining_brt', 'faction_to_region_own_unseen')
ALL_INCOME = ('wh_main_effect_economy_gdp_mod_all', 'faction_to_region_own_unseen')
PORTS = ('wh_main_effect_economy_gdp_mod_trade_sea', 'faction_to_region_own_unseen')
SLAVES = ('wh3_main_effect_economy_gdp_mod_slaves', 'faction_to_region_own_unseen')
RESOURCE_BUILD = ('wh2_main_effect_building_construction_cost_mod_resource_buildings', 'faction_to_region_own_unseen')
ESPIONAGE = ('wh2_main_effect_faction_elven_espionage', 'faction_to_faction_own_unseen')
REL_ALL = ('wh_main_faction_political_diplomacy_mod', 'faction_to_faction_own_unseen')
REL_DEF_SLA = ('wh3_dlc27_faction_political_diplomacy_mod_dark_elves_slaanesh', 'faction_to_faction_own_unseen')
REL_HEF = ('wh2_main_faction_political_diplomacy_mod_technology_high_elves', 'faction_to_faction_own_unseen')
REL_CHAOS = ('druchii_tech_effect_chaos_norsca_relations', 'faction_to_faction_own_unseen')
LOYALTY = ('wh2_main_effect_character_mod_loyalty_all', 'faction_to_faction_own_unseen')
HERO_SUCCESS = ('wh_main_effect_agent_action_success_chance', 'faction_to_character_own_unseen')
HERO_COST = ('wh_main_effect_agent_recruitment_cost_mod', 'faction_to_province_own_unseen')
HERO_RANK = ('wh_main_effect_agent_recruitment_xp_all_agents', 'faction_to_province_own_unseen')
HERO_CAP = ('wh2_main_effect_agent_cap_increase_all_heroes', 'faction_to_faction_own_unseen')
SORCERESS_CAP = ('wh2_main_effect_agent_cap_increase_def_sorceress', 'faction_to_faction_own_unseen')
SORCERESS_RANK = ('wh2_main_effect_agent_recruitment_xp_def_sorceress', 'faction_to_province_own_unseen')
CULTIST_CAP = ('wh3_dlc27_effect_agent_cap_increase_cultist_of_slaanesh_druchii_anointed', 'faction_to_faction_own_unseen')
SPREAD_CORRUPTION = ('wh2_main_effect_agent_action_passive_spread_corruption_buff_sla', 'faction_to_character_own_dignitary_runesmith_only')
ASSASSINATE = ('wh2_main_effect_agent_action_hinder_agent_assassinate_buff', 'faction_to_character_own_agents')
HERO_UPKEEP = ('wh3_dlc27_effect_upkeep_reduction_lords_heroes', 'faction_to_force_own_unseen')
MOVEMENT = ('wh_main_effect_agent_movement_range_mod', 'faction_to_character_own_unseen')
LORDS_MA = ('wh2_main_effect_force_stat_melee_attack_lords_heroes', 'faction_to_force_own_unseen')
LORDS_MD = ('wh2_main_effect_force_stat_melee_defence_lords_heroes', 'faction_to_force_own_unseen')
LORDS_LD = ('wh3_dlc24_effect_force_stat_leadership_lords_heroes', 'faction_to_force_own_unseen')
WOM_PER_TURN = ('wh3_main_effect_winds_of_magic_technology', 'faction_to_force_own')
WOM_CAP = ('wh3_main_effect_winds_of_magic_pool_cap', 'faction_to_force_own')
WOM_COST_ALL = ('wh2_dlc14_effect_magic_cost_all_lores_percentage', 'faction_to_character_own')
SPELL_COOLDOWN_ALL = ('wh2_dlc12_effect_magic_cooldown_all_lores', 'faction_to_character_own')
WOM_COST_DARK = ('wh2_dlc16_effect_magic_reduce_wom_cost_shadows_dark', 'faction_to_force_own_unseen')
COOLDOWN_SLAANESH = ('wh3_main_effect_ability_cooldown_lore_of_slaanesh_shadow', 'faction_to_force_own_unseen')
CASTER_XP = ('wh2_main_effect_force_army_campaign_experience_hef_caster', 'faction_to_character_own_unseen')


def _u(key, value, scope=_FORCE):
    return (E + key, scope, value)


def _e(effect, value):
    return effect + (value,)


CULT_OWN = {
    # ---------------- Era 1 ----------------
    'wh2_main_tech_def_0_0_0': {
        'name': 'The Cult Settles',
        'lore': "Ghrond's faithful open their doors, and the Cult takes root. Where it settles, the hungry and the "
                "curious soon follow.",
        'effects': [_e(GROWTH, 5.0)],
    },
    # The Faithful
    'wh2_main_tech_def_0_1_0': {
        'name': "Dark Coven's Allure",
        'lore': "Whispers of forbidden pleasures slip through the streets of Ghrond, and the young and the restless follow "
                "them to the Coven's doors.",
        'effects': [_u('devoted_cost', -10.0), _u('devoted_leadership', 4.0)],
    },
    'druchii_tech_def_0_1_1': {
        'name': 'Draughts of Delirious Delights',
        'lore': "A cup of the Coven's wine before battle, and the watch forgets the cold, the fear and the hours. Some "
                "forget their names.",
        'effects': [_u('faithful_vigour', 15.0), _u('faithful_leadership', 5.0)],
    },
    'druchii_tech_def_0_1_2': {
        'name': 'Initiates of the Coven',
        'lore': "The first rites are taught in the dark, between one cup and the next. The second are taught in blood.",
        'effects': [_u('devoted_rank', 2.0, _RANK), _u('devoted_xp', 20.0)],
    },
    'wh2_main_tech_def_0_1_3': {
        'name': 'Levies of Ghrond',
        'lore': "The city's spears are cheap, and the Cult buys them by the hundred. Loyalty costs a little more.",
        'effects': [_u('levies_cost', -10.0), _u('levies_upkeep', -10.0)],
    },
    # Indulgence & Trade
    'druchii_tech_def_0_2_0': {
        'name': 'Merchants of Flesh',
        'lore': "Every appetite has a price, and the Cult keeps a ledger of them all.",
        'effects': [_e(SLAVES, 5.0), _e(TARIFFS, 5.0)],
    },
    'wh2_main_tech_def_0_2_1': {
        'name': 'Silks and Perfumes',
        'lore': "Silk from the south, musk from the north, and nothing in Naggaroth that the Cult cannot sell twice.",
        'effects': [_e(LUXURIES, 10.0), _e(RESOURCE_BUILD, -10.0)],
    },
    'wh2_main_tech_def_0_2_2': {
        'name': 'Caravans of Excess',
        'lore': "The caravans leave Ghrond laden with wine and return laden with gold. The drivers rarely return at all.",
        'effects': [_e(TARIFFS, 10.0), _e(PORTS, 5.0)],
    },
    'druchii_tech_def_0_2_3': {
        'name': 'Feeding the Roost',
        'lore': "The Furies are always hungry, and the Cult always has someone it can spare.",
        'effects': [_u('roost_upkeep', -10.0), _u('roost_cost', -5.0)],
    },
    # The Coven
    'wh2_main_tech_def_0_3_0': {
        'name': 'Whispers in the Dark',
        'lore': "A word in the right ear is worth a regiment, and costs far less to feed.",
        'effects': [_e(HERO_SUCCESS, 5.0), _e(SLAANESH, 1.0)],
    },
    'wh2_main_tech_def_0_3_1': {
        'name': 'Rites of Indulgence',
        'lore': "The temples never close. The faithful come, and stay, and bring their friends.",
        'effects': [_e(GROWTH, 10.0), _e(ORDER, 1.0)],
    },
    'wh2_main_tech_def_0_3_2': {
        'name': "The Sorceress's Pupils",
        'lore': "Every Sorceress of the Coven was once a girl who listened too closely at the wrong door.",
        'effects': [_e(SORCERESS_RANK, 2.0), _e(WOM_CAP, 5.0)],
    },
    'druchii_tech_def_0_3_3': {
        'name': 'Velvet Diplomacy',
        'lore': "Envoys of the Cult come bearing gifts. The gifts are always welcome. The envoys, rarely forgotten.",
        'effects': [_e(REL_DEF_SLA, 10.0), _e(REL_ALL, 5.0)],
    },
    # ---------------- Era 2 ----------------
    'druchii_tech_def_1_0_0': {
        'name': 'The Coven Spreads',
        'lore': "From Ghrond the Cult reaches out to every city of the Druchii, and every city has someone waiting.",
        'effects': [_e(GROWTH, 5.0), _e(CULTIST_CAP, 1.0)],
    },
    'druchii_tech_def_1_1_0': {
        'name': 'Blades of Ecstasy',
        'lore': "Pain and pleasure are one blade with two edges. The faithful have learned to love both.",
        'effects': [_u('devoted_melee_attack', 4.0), _u('brides_weapon', 5.0)],
    },
    'wh2_main_tech_def_1_1_1': {
        'name': 'Bolts Dipped in Nectar',
        'lore': "The bolt barely breaks the skin. What it carries does the rest, slowly, and to the victim's delight.",
        'effects': [_u('crossbows_ammo', 20.0), _u('crossbows_missile', 10.0)],
    },
    'druchii_tech_def_1_1_2': {
        'name': 'Masked Revellers',
        'lore': "Behind every mask at the revel is a lord, a spy or a killer. Often all three.",
        'effects': [_e(HERO_UPKEEP, -10.0), _e(HERO_SUCCESS, 5.0)],
    },
    'druchii_tech_def_1_1_3': {
        'name': 'Frenzied Throng',
        'lore': "They do not march. They surge, laughing, and the enemy line breaks more from horror than from steel.",
        'effects': [_u('devoted_charge', 15.0), _u('devoted_speed', 5.0)],
    },
    'druchii_tech_def_1_2_0': {
        'name': 'Pleasure Markets',
        'lore': "Gems for the eye, wine for the tongue, flesh for the rest. The markets of the Cult never run dry.",
        'effects': [_e(LUXURIES, 10.0), _e(MINES, 10.0)],
    },
    'druchii_tech_def_1_2_1': {
        'name': 'Daemonic Courtesans',
        'lore': "The Daemonettes ask for little. A touch, a scream, a soul now and then.",
        'effects': [_u('daemonettes_upkeep', -10.0), _u('daemonettes_leadership', 5.0)],
    },
    'druchii_tech_def_1_2_2': {
        'name': 'Spectacles of the Arena',
        'lore': "The crowds come for the beasts and stay for the blood. Both leave the arena hungrier than they came.",
        'effects': [_u('beasts_rank', 2.0, _RANK), _e(ORDER, 1.0)],
    },
    'druchii_tech_def_1_2_3': {
        'name': 'Thralls of Desire',
        'lore': "A slave who craves the lash works harder than one who fears it.",
        'effects': [_e(SLAVES, 5.0), _e(GROWTH, 10.0)],
    },
    'wh2_main_tech_def_1_3_0': {
        'name': 'Secrets of the Convent',
        'lore': "Ghrond's Convent of Sorcery keeps its secrets well. The Cult keeps the Convent.",
        'effects': [_e(WOM_COST_ALL, -10.0), _e(CASTER_XP, 20.0)],
    },
    'druchii_tech_def_1_3_1': {
        'name': 'Silken Daggers',
        'lore': "The Coven's killers come to their victims as lovers. Few of them are ever refused.",
        'effects': [_u('assassin_rank', 2.0, 'faction_to_province_own_unseen'), _e(ASSASSINATE, 5.0)],
    },
    'druchii_tech_def_1_3_2': {
        'name': 'Gilded Invitations',
        'lore': "Even the Asur are curious. The Cult sends them invitations, and waits.",
        'effects': [_e(REL_HEF, 10.0), _e(TARIFFS, 10.0)],
    },
    # ---------------- Era 3 ----------------
    'druchii_tech_def_2_0_0': {
        'name': 'The Coven Ascendant',
        'lore': "The Sorceresses of the Cult no longer ask the Convent's leave. The Convent asks theirs.",
        'effects': [_e(SORCERESS_CAP, 1.0), _e(WOM_CAP, 10.0)],
    },
    'druchii_tech_def_2_1_0': {
        'name': 'Processions of Pleasure',
        'lore': "The Cult's armies march to music, and the towns they pass empty out to follow them.",
        'effects': [_e(MOVEMENT, 10.0), _u('devoted_upkeep', -5.0)],
    },
    'wh2_main_tech_def_2_1_1': {
        'name': 'Ecstatic Numbness',
        'lore': "Cut them and they laugh. Cut them again and they ask for more.",
        'effects': [_u('devoted_physical', 5.0), _u('brides_melee_defence', 4.0)],
    },
    'wh2_main_tech_def_2_1_2': {
        'name': 'Chaos-Touched Champions',
        'lore': "Some of the Cult's warriors came from the north, wrapped in steel and seeking something to feel.",
        'effects': [_u('warriors_upkeep', -10.0), _u('warriors_leadership', 5.0)],
    },
    'druchii_tech_def_2_1_3': {
        'name': 'The Depraved Court',
        'lore': "Nobles of every Druchii house find their way to the Cult's court. Few find their way back.",
        'effects': [_u('noble_rank', 2.0, 'faction_to_province_own_unseen'), _e(LORDS_LD, 5.0)],
    },
    'druchii_tech_def_2_2_0': {
        'name': 'Trade Princes',
        'lore': "The Cult's coffers fill from a hundred markets, and each merchant thinks he alone has its favour.",
        'effects': [_e(TARIFFS, 10.0), _e(ALL_INCOME, 5.0)],
    },
    'druchii_tech_def_2_2_1': {
        'name': 'Eyes Among Partners',
        'lore': "Every trading partner is a door, and the Cult has a key to all of them.",
        'effects': [_e(ESPIONAGE, 1.0), _e(REL_ALL, 5.0)],
    },
    'druchii_tech_def_2_2_2': {
        'name': "Seekers' Chase",
        'lore': "The Steeds of Slaanesh run for the joy of it. Their riders let them.",
        'effects': [_u('seekers_upkeep', -10.0), _u('seekers_speed', 5.0)],
    },
    'druchii_tech_def_2_2_3': {
        'name': 'Gifts for the Pens',
        'lore': "The Beastmasters keep their monsters content, and a content monster is a cheap one.",
        'effects': [_u('monsters_upkeep', -10.0), _u('monsters_cost', -10.0)],
    },
    'druchii_tech_def_2_3_0': {
        'name': 'Seductive Diplomacy',
        'lore': "No treaty is signed in the Cult's halls without a feast first. No envoy remembers the feast.",
        'effects': [_e(REL_ALL, 5.0), _e(LOYALTY, 1.0)],
    },
    'druchii_tech_def_2_3_1': {
        'name': 'Whisperers in Every Court',
        'lore': "There is no court in the world without someone who owes the Cult a favour.",
        'effects': [_e(HERO_SUCCESS, 10.0), _e(HERO_COST, -15.0)],
    },
    'druchii_tech_def_2_3_2': {
        'name': 'Cultists of Desire',
        'lore': "The Cultists walk among the people, and where they walk, the people begin to want.",
        'effects': [_u('cultist_rank', 2.0, 'faction_to_province_own_unseen'), _e(SPREAD_CORRUPTION, 1.0), _e(SLAANESH, 1.0)],
    },
    'druchii_tech_def_2_3_3': {
        'name': 'Bloodwrack Visions',
        'lore': "The Bloodwrack sisters see what others cannot bear to. The Cult has learned to bear it.",
        'effects': [_u('bloodwrack_ward', 10.0), _u('bloodwrack_upkeep', -10.0)],
    },
    # ---------------- Era 4 ----------------
    'druchii_tech_def_3_0_0': {
        'name': 'Empire of Pleasure',
        'lore': "From the Land of Chill to the courts of the world, all of it is the Cult's to enjoy.",
        'effects': [_e(ALL_INCOME, 10.0), _e(SLAANESH, 1.0), _e(GROWTH, 10.0)],
    },
    'druchii_tech_def_3_1_0': {
        'name': 'The Anointed Host',
        'lore': "The faithful march as one body, and that body knows no shame and no fear.",
        'effects': [_u('faithful_leadership', 5.0), _u('brides_rank', 2.0, _RANK)],
    },
    'druchii_tech_def_3_1_1': {
        'name': 'Mistresses of the Convent',
        'lore': "The winds bend to the Sorceresses of the Cult as easily as men do.",
        'effects': [_e(WOM_PER_TURN, 3.0), _e(COOLDOWN_SLAANESH, -10.0), _e(WOM_COST_DARK, -1.0)],
    },
    'druchii_tech_def_3_1_2': {
        'name': 'Perfect Excess',
        'lore': "There is no limit to what the body can bear. The Cult has checked.",
        'effects': [_u('devoted_weapon', 10.0), _u('brides_melee_attack', 4.0)],
    },
    'druchii_tech_def_3_1_3': {
        'name': 'Supreme Indulgence',
        'lore': "The Cult's lords take their pleasures first and their enemies' lives second. Both, thoroughly.",
        'effects': [_e(HERO_RANK, 2.0), _e(LORDS_MA, 5.0), _e(LORDS_MD, 5.0)],
    },
    'druchii_tech_def_3_2_0': {
        'name': 'Palaces of Indulgence',
        'lore': "The Cult's palaces rise in every province, and every one of them turns a profit.",
        'effects': [_e(LUXURIES, 15.0), _e(ORDER, 2.0)],
    },
    'druchii_tech_def_3_2_2': {
        'name': 'Wealth Beyond Measure',
        'lore': "Gold flows to the Cult like the faithful do: eagerly, and never quite enough.",
        'effects': [_e(TARIFFS, 15.0), _e(PORTS, 10.0)],
    },
    'druchii_tech_def_3_2_3': {
        'name': 'Daemonic Hosts',
        'lore': "The veil grows thin around the Cult. The Prince's servants step through it gladly.",
        'effects': [_u('daemons_rank', 2.0, _RANK), _u('daemons_leadership', 5.0)],
    },
    'druchii_tech_def_3_3_0': {
        'name': "Morathi's Favour",
        'lore': "The Hag Sorceress smiles on her Cult, and the whole of Naggaroth takes note.",
        'effects': [_e(REL_DEF_SLA, 15.0), _e(HERO_CAP, 1.0)],
    },
    'druchii_tech_def_3_3_1': {
        'name': 'Sorcerous Supremacy',
        'lore': "The Cult's magic flows without pause, and the enemy's wizards are left gasping for the winds.",
        'effects': [_e(SPELL_COOLDOWN_ALL, -10.0), _e(WOM_CAP, 10.0)],
    },
    'druchii_tech_def_3_3_3': {
        'name': 'Night of a Thousand Pleasures',
        'lore': "On that night, every Druchii city remembers who it truly worships.",
        'effects': [_e(HERO_SUCCESS, 10.0), _e(SLAANESH, 1.0), _e(REL_CHAOS, 10.0)],
    },
}

# CA's own Cult-only node Festivals of Ruin: same effects, but the ward save on the Cult's Anointed Blade Maidens and
# Brides of Ecstasy (the Cult's Sisters of Slaughter) instead of CA's Witch Elves set (author 2026-12-10: no Witch Elves in the Cult's tree).
# A 'replace' entry of build_tech_tree.py's CHANGES (new tech on CA's node).
CULT_CHANGES = {
    'wh2_main_tech_def_1_3_3_slaanesh': {
        'replace': [
            (E + 'brides_ward', _FORCE, 5.0),
            ('wh3_main_effect_corruption_slaanesh_technology', 'faction_to_province_own', 1.0),       # vanilla
        ],
        'name': 'Festivals of Ruin',
    },
}
