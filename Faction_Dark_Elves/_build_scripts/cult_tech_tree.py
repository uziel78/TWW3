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
for units the Cult recruits as they are (Devotees of Slaanesh). 2026-12-12 (author): no Fiends anywhere in the Cult's
tree: the Furies and Spawn effects use the own set cult_roost_units (CA's sla_furies_spawn_fiends set holds the Fiends).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cult_unit_copies import COPIES

S = 'druchii_tech_set_'
E = 'druchii_tech_effect_cult_'

# Own sets: vanilla members here (CULT_SETS), the Cult pack's units added by the Cult pack (CULT_SET_MEMBERS).
CULT_SETS = {
    S + 'cult_devotees_crossbows': ['wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows'],
    S + 'cult_roost_units': ['wh3_main_sla_inf_chaos_furies_0', 'wh3_main_sla_mon_spawn_of_slaanesh_0'],   # no Fiends
    S + 'cult_spawn': ['wh3_main_sla_mon_spawn_of_slaanesh_0'],   # Sorcerous Alterations (2026-12-14)
    # Revels of the Dark Prince (2026-12-14, author): CA's characters among Druchii Anointed, Sorceresses, Supreme
    # Sorceresses and Morathi (every lore and mount; the Cult's own copies are in the Characters pack's set below)
    S + 'cult_revels_vanilla': (
        ['wh3_dlc27_sla_cha_druchii_anointed', 'wh3_dlc27_sla_cha_druchii_anointed_cold_one',
         'wh3_dlc27_sla_cha_druchii_anointed_daemonic_steed', 'wh2_main_def_cha_morathi_0', 'wh2_main_def_cha_morathi_1']
        + [f'wh2_main_def_cha_sorceress_{lore}_{i}' for lore in ('dark', 'fire', 'shadow') for i in range(4)]
        + [f'wh2_dlc10_def_cha_sorceress_{lore}_{i}' for lore in ('beasts', 'death') for i in range(4)]
        + [f'wh2_dlc10_def_cha_supreme_sorceress_{lore}_{i}' for lore in ('beasts', 'dark', 'death', 'fire', 'shadow')
           for i in range(6)]),
}
# Mantles of the Coven (2026-12-16): CA's Sorceresses of the Cult's two vanilla lores, every mount, hero and lord apart.
# Sorcerous Supremacy (2026-12-16, author): CA's Sorceresses and Supreme Sorceresses (every lore and mount) and Morathi;
# the Cult's Slaanesh ones are in the Characters pack's set (cult_casters_characters).
CULT_SETS[S + 'cult_casters_vanilla'] = [u for u in CULT_SETS[S + 'cult_revels_vanilla'] if 'anointed' not in u]
for _lore in ('dark', 'shadow'):
    CULT_SETS[S + f'cult_aura_{_lore}_sorceress'] = [f'wh2_main_def_cha_sorceress_{_lore}_{i}' for i in range(4)]
    CULT_SETS[S + f'cult_aura_{_lore}_supreme'] = [f'wh2_dlc10_def_cha_supreme_sorceress_{_lore}_{i}' for i in range(6)]
# 2026-12-16 (author): Morathi counts as a Lore of Shadows Supreme Sorceress where a tech picks one of the three lores
CULT_SETS[S + 'cult_aura_shadow_supreme'] += ['wh2_main_def_cha_morathi_0', 'wh2_main_def_cha_morathi_1']
CULT_SET_MEMBERS = {                                    # set -> the Cult pack's units (its copies by original key)
    S + 'cult_depraved': ['druchii_cult_inf_depraved_cultists'],
    S + 'cult_brides': [COPIES['wh2_main_def_inf_witch_elves_0'], COPIES['wh2_dlc10_def_inf_sisters_of_slaughter']],
    S + 'cult_levies': [COPIES['wh2_main_def_inf_bleakswords_0'], COPIES['wh2_main_def_inf_dreadspears_0']],
    S + 'cult_darkshards': [COPIES['wh2_main_def_inf_darkshards_0']],
    S + 'cult_daemonettes': [COPIES['wh3_main_sla_inf_daemonette_0'], COPIES['wh3_main_sla_inf_daemonette_1']],
    S + 'cult_seekers': [COPIES['wh3_main_sla_cav_seekers_of_slaanesh_0']],
    S + 'cult_pleasureseekers': [COPIES['wh3_dlc27_sla_cav_pleasureseekers']],
    S + 'cult_monsters': [COPIES['wh2_main_def_mon_war_hydra']],   # 2026-12-14: the Preyton is gone (author); not the Royal Hydra
    S + 'cult_bloodwrack': [COPIES['wh2_dlc14_def_mon_bloodwrack_medusa_0'], COPIES['wh2_dlc14_def_veh_bloodwrack_shrine_0']],
    S + 'cult_warriors': [COPIES['wh3_dlc20_chs_inf_chaos_warriors_msla']],
    S + 'cult_coven_guard': [COPIES['wh2_main_def_inf_dreadspears_0']],        # The Voiceless Ones (2026-12-15)
    # Riders of Excess (2026-12-16, author; was Mistresses of the Convent)
    S + 'cult_cold_one_knights': [COPIES['wh2_main_def_cav_cold_one_knights_0']],
    S + 'cult_chaos_knights': [COPIES['wh3_dlc20_chs_cav_chaos_knights_msla']],
}
# Sets of the Cult-Characters pack's own heroes (empty here and in the Cult pack; that pack fills them).
# 2026-12-14 (author: the Cultist's picture showed twice in The Sorceress's Pupils): the tech names only the Cultist's
# first variant (one card, as the Dreadlords on foot); the second gets the same bonus through a hidden twin effect in a
# force bundle the script puts on every army (build_tech_tree.py MOUNT_BUNDLES, druchii_tech_tree.lua MOUNT_TECHS).
CULT_CHARACTER_SET_MEMBERS = {
    S + 'cult_cultist_hero': ['druchii_cult_sla_cha_cultist_0'],              # Cultist of Slaanesh (card)
    S + 'cult_cultist_hero_other': ['druchii_cult_sla_cha_cultist_1'],        # her other variant (hidden twin)
    # Revels of the Dark Prince (2026-12-14): the Cult's Cultists and Slaanesh (Supreme) Sorceresses, all mounts (a
    # script bundle's effect, not a tech tooltip, so no card question and no hidden twin)
    S + 'cult_revels_characters': (['druchii_cult_sla_cha_cultist_0', 'druchii_cult_sla_cha_cultist_1']
                                   + [f'druchii_cult_def_cha_sorceress_slaanesh_{i}' for i in range(4)]
                                   + [f'druchii_cult_def_cha_supreme_sorceress_slaanesh_{i}' for i in range(6)]),
}
CULT_CHARACTER_SET_MEMBERS[S + 'cult_aura_slaanesh_sorceress'] = [f'druchii_cult_def_cha_sorceress_slaanesh_{i}' for i in range(4)]
CULT_CHARACTER_SET_MEMBERS[S + 'cult_aura_slaanesh_supreme'] = [
    f'druchii_cult_def_cha_supreme_sorceress_slaanesh_{i}' for i in range(6)]
CULT_CHARACTER_SET_MEMBERS[S + 'cult_casters_characters'] = (
    [f'druchii_cult_def_cha_sorceress_slaanesh_{i}' for i in range(4)]
    + [f'druchii_cult_def_cha_supreme_sorceress_slaanesh_{i}' for i in range(6)])
CULT_HIDDEN_SETS = {S + 'cult_cultist_hero_other'}
for _s in CULT_CHARACTER_SET_MEMBERS:
    CULT_SETS.setdefault(_s, [])
for _s in CULT_SET_MEMBERS:
    CULT_SETS.setdefault(_s, [])                        # empty in the Tech-Tree pack

DEVOTEES = 'wh3_dlc27_sla_devotees_of_slaanesh'          # both Devotees units (CA's set; the Cult recruits CA's units)
CULT_GROUPS = {
    S + 'cult_devoted': (DEVOTEES, S + 'cult_depraved'),
    S + 'cult_brides_group': (S + 'cult_brides',),
    S + 'cult_faithful': (DEVOTEES, S + 'cult_depraved', S + 'cult_brides'),
    S + 'cult_levies_group': (S + 'cult_levies', S + 'cult_darkshards'),
    S + 'cult_crossbows': (S + 'cult_devotees_crossbows', S + 'cult_darkshards'),
    S + 'cult_allure': (DEVOTEES, S + 'cult_depraved', S + 'cult_levies', S + 'cult_darkshards'),
    S + 'cult_roost': (S + 'cult_roost_units',),
    S + 'cult_daemonettes_group': (S + 'cult_daemonettes',),
    S + 'cult_daemons': (S + 'cult_daemonettes', S + 'cult_seekers'),
    S + 'cult_seekers_group': (S + 'cult_seekers', S + 'cult_pleasureseekers'),
    S + 'cult_monsters_group': (S + 'cult_monsters',),
    S + 'cult_bloodwrack_group': (S + 'cult_bloodwrack',),
    S + 'cult_warriors_group': (S + 'cult_warriors',),
    S + 'cult_cultist_group': (S + 'cult_cultist_hero', S + 'cult_cultist_hero_other'),
    S + 'cult_spawn_group': (S + 'cult_spawn',),
    S + 'cult_scouts': ('def_shades', 'def_darkriders'),   # CA's sets (CA's own reload effect uses the same two)
    S + 'cult_coven_guard_group': (S + 'cult_coven_guard',),
    S + 'cult_revels': (S + 'cult_revels_vanilla', S + 'cult_brides', S + 'cult_revels_characters'),
    S + 'cult_riders': (S + 'cult_cold_one_knights', S + 'cult_chaos_knights', S + 'cult_pleasureseekers'),
    S + 'cult_casters': (S + 'cult_casters_vanilla', S + 'cult_casters_characters'),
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
_T_VANGUARD = 'wh_main_effect_attribute_enable_vanguard_deployment'
_T_FEAR = 'wh2_dlc11_effect_attribute_enable_causes_fear_corsairs'   # CA: Corsairs' Causes Fear (unit set attribute)
_T_REPLENISH = 'wh3_dlc27_effect_tech_replenishment_rate_common_hef_inf'  # CA tech: casualty replenishment for a unit set
_T_CORRUPTION = 'wh3_main_effect_corruption_slaanesh_characters'
_T_REFLECT = 'wh3_dlc29_effect_force_stat_melee_reflection_pusbags'      # CA's only melee reflection stat effect
_T_SPELL_RES = 'wh2_twa03_effect_force_stat_magic_resistance_hydras'     # CA: Rakarth's War Hydra spell resistance
_T_RESEARCH = 'wh_main_effect_technology_research_points'
_T_RITE_COST = 'wh2_main_effect_def_rite_cost_mod'                        # CA's "Rite cost: %+n%"
_T_DURATION = 'wh3_dlc27_effect_payload_duration_mod_dechala_caress_of_slaanesh'   # CA's ritual duration (+n turns)
_T_WOM_FLAT = 'wh2_dlc16_effect_magic_reduce_wom_cost_shadows_dark'      # CA's flat Winds cost for two lores
_T_RELATIONS = 'wh2_main_faction_political_diplomacy_mod_technology_dark_elves'
_REVELS = ('Druchii Anointed, Anointed Blade Maidens, Brides of Ecstasy, Cultists of Slaanesh, Sorceresses, Supreme '
           'Sorceresses and Morathi')
_RITE = 'While Sacrifice to Slaanesh lasts: '
# CA's "Humans" (its Men and High Elves relations effect, without the High Elves) and the Dark Elves
HUMAN_SUBCULTURES = ['wh_main_sc_emp_empire', 'wh_main_sc_brt_bretonnia', 'wh3_main_sc_ksl_kislev', 'wh3_main_sc_cth_cathay',
                     'wh_main_sc_teb_teb']

_DEVOTED = 'Devotees of Slaanesh and Depraved Cultists units'
_RIDERS = 'Cold One Knights, Chaos Knights of Slaanesh and Pleasureseekers units'
_CASTERS = 'Sorceresses, Supreme Sorceresses and Morathi'
PLEASURE_TEMPLES_COST = E + 'pleasure_temples_cost'
PLEASURE_TEMPLES_SET = 'druchii_tech_set_cult_pleasure_temples'      # building set (Pleasure Cult levels 1-5)
PLEASURE_TEMPLES = [f'wh2_main_def_pleasure_cult_{i}' for i in range(1, 6)]
GATE_USES_EFFECT = E + 'gate_uses'
GATE_ABILITY = 'druchii_cult_character_abilities_gate_of_slaanesh'   # cult_gates.py
RITE_COOLDOWN_EFFECT = E + 'slaanesh_rite_cooldown'
# Daemonic Hosts (2026-12-16, author): the Anointed Blade Maidens' Possession swapped for an upgraded copy (weapon
# strength +20% while possessed). The ability rows (unit set, disable/enable junctions) are in the Cult pack (build_cult.py).
POSSESSION_UPGRADE_EFFECT = E + 'possession_upgrade'
# The lores whose spells Sorcerous Supremacy speeds up (CA's lore groups; passives left out by the builder)
SUPREMACY_LORES = [g + u for g in ('wh2_main_lore_dark_magic', 'wh_dlc05_lore_shadows', 'wh3_main_lore_slaanesh',
                                   'wh_main_lore_fire', 'wh_main_lore_death', 'wh_dlc03_lore_beasts') for u in ('', '_upgraded')]
_BRIDES = 'Anointed Blade Maidens and Brides of Ecstasy units'
_ALLURE = 'Devotees of Slaanesh, Depraved Cultists, Bleakswords, Darkshards and Coven Guard units'
_FAITHFUL = 'Devotees of Slaanesh, Depraved Cultists, Anointed Blade Maidens and Brides of Ecstasy units'
# key -> (template, kind, bonus, set or group, text): build_tech_tree.py's NEW_EFFECTS format
# Own contact phases (2026-12-14), made by build_tech_tree.py from a CA phase:
# key -> (CA template phase, CA phase whose display/icon to use, name, duration s, vigour loss ratio, [(stat, value, how)])
NECTAR_PHASE = 'druchii_tech_phase_cult_sweet_exhaustion'
CULT_PHASES = {
    # Bolts Dipped in Nectar, option 2: 15 s, extra vigour loss as CA's Sticky Webs (0.01), leadership -8; enemies only,
    # no slow (Sticky Webs' speed x0.75 left out); Slaanesh icon of CA's Acquiescence
    NECTAR_PHASE: ('wh3_dlc26_unit_contact_sticky_webs', 'wh3_main_spell_slaanesh_acquiescence', 'Sweet Exhaustion', 15.0,
                   0.01, [('stat_morale', -8.0, 'add')]),
}

CULT_EFFECTS = {
    E + 'devoted_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_devoted', 'Recruitment cost: %+n% for ' + _DEVOTED),
    # Dark Coven's Allure (2026-12-12, author): the Devotees' cost and leadership lines also cover the levies
    E + 'allure_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_allure',
                        'Recruitment cost: %+n% for ' + _ALLURE),
    E + 'allure_leadership': (_T_LD, 'set', 'morale', S + 'cult_allure', 'Leadership: %+n for ' + _ALLURE),
    E + 'devoted_leadership': (_T_LD, 'set', 'morale', S + 'cult_devoted', 'Leadership: %+n for ' + _DEVOTED),
    E + 'devoted_rank': (_T_RANK, 'set', 'unit_xp_mod', S + 'cult_devoted', 'Recruit rank: %+n for ' + _DEVOTED),
    E + 'devoted_xp': (_T_XP, 'set', 'xp_gain_rate_mod', S + 'cult_devoted', 'Unit experience gain: %+n% for ' + _DEVOTED),
    E + 'devoted_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_devoted', 'Upkeep: %+n% for ' + _DEVOTED),
    E + 'devoted_physical': (_T_PHYS, 'set', 'unit_damage_resistance_physical_mod', S + 'cult_devoted',
                             'Physical resistance: %+n% for ' + _DEVOTED),
    E + 'devoted_melee_attack': (_T_MA, 'set', 'melee_attack_mod', S + 'cult_devoted',
                                 'Melee attack: %+n for ' + _DEVOTED),
    # Blades of Ecstasy (2026-12-14, author): the melee attack line also covers the Blade Maidens and Brides
    E + 'faithful_melee_attack': (_T_MA, 'set', 'melee_attack_mod', S + 'cult_faithful', 'Melee attack: %+n for ' + _FAITHFUL),
    E + 'brides_speed': (_T_SPEED, 'set', 'mod_land_movement_battle', S + 'cult_brides_group', 'Speed: %+n% for ' + _BRIDES),
    E + 'devoted_charge': (_T_CHARGE, 'set', 'charge_bonus', S + 'cult_devoted',
                           'Charge bonus: %+n% for ' + _DEVOTED),
    E + 'devoted_speed': (_T_SPEED, 'set', 'mod_land_movement_battle', S + 'cult_devoted',
                          'Speed: %+n% for ' + _DEVOTED),
    E + 'devoted_weapon': (_T_WS, 'set', ('melee_damage_mod_mult', 'melee_damage_ap_mod_mult'), S + 'cult_devoted',
                           'Weapon strength: %+n% for ' + _DEVOTED),
    E + 'faithful_vigour': (_T_VIG, 'set', 'unit_fatigue_resistance_mod', S + 'cult_faithful',
                            'Vigour loss reduction: %+n% for Devotees of Slaanesh, Depraved Cultists, Anointed Blade '
                            'Maidens and Brides of Ecstasy units'),
    E + 'faithful_physical': (_T_PHYS, 'set', 'unit_damage_resistance_physical_mod', S + 'cult_faithful',
                              'Physical resistance: %+n% for ' + _FAITHFUL),
    # Frenzied Throng (2026-12-15, author): Causes Fear for Devotees and Depraved Cultists
    E + 'devoted_fear': (_T_FEAR, 'attribute', 'causes_fear', S + 'cult_devoted', 'Causes Fear for ' + _DEVOTED),
    # Initiates of the Coven (2026-12-15, author): campaign casualty replenishment (turn to turn, not in battle)
    E + 'depraved_replenishment': (_T_REPLENISH, 'set', 'replenishment_percentage_bonus', S + 'cult_depraved',
                                   'Casualty replenishment rate: %+n% for Depraved Cultists units'),
    E + 'depraved_vanguard': (_T_VANGUARD, 'attribute', 'guerrilla_deploy', S + 'cult_depraved',
                              'Attribute: Vanguard Deployment for Depraved Cultists units'),
    E + 'faithful_leadership': (_T_LD, 'set', 'morale', S + 'cult_faithful',
                                'Leadership: %+n for Devotees of Slaanesh, Depraved Cultists, Anointed Blade Maidens and '
                                'Brides of Ecstasy units'),
    E + 'brides_weapon': (_T_WS, 'set', ('melee_damage_mod_mult', 'melee_damage_ap_mod_mult'), S + 'cult_brides_group',
                          'Weapon strength: %+n% for ' + _BRIDES),
    # Ecstatic Numbness (2026-12-15, author)
    E + 'devoted_missile_resistance': ('wh2_dlc09_effect_force_stat_missile_resistance_tmb_archer_rank7', 'set',
                                       'unit_damage_resistance_missile_mod', S + 'cult_devoted',
                                       'Missile resistance: %+n% for ' + _DEVOTED),
    # Chaos-Touched Champions (2026-12-15, author): speed +6% (a cap 3 -> 6 was tried the same day and dropped: maybe later)
    E + 'warriors_speed': (_T_SPEED, 'set', 'mod_land_movement_battle', S + 'cult_warriors_group',
                           'Speed: %+n% for Chaos Warriors of Slaanesh units'),
    # The Voiceless Ones (2026-12-15, author). (A Coven Guard cap +3 was tried the same day; dropped by the author,
    # Ghrond's Convent already raises it: melee attack and defence +6 instead.)
    E + 'coven_guard_armour': ('wh2_main_effect_force_stat_armour_def_militia', 'set', 'armour_mod', S + 'cult_coven_guard_group',
                               'Armour: %+n for Coven Guard units'),
    E + 'coven_guard_melee_attack': (_T_MA, 'set', 'melee_attack_mod', S + 'cult_coven_guard_group',
                                     'Melee attack: %+n for Coven Guard units'),
    E + 'coven_guard_melee_defence': (_T_MD, 'set', 'melee_defence_mod', S + 'cult_coven_guard_group',
                                      'Melee defence: %+n for Coven Guard units'),
    E + 'brides_melee_defence': (_T_MD, 'set', 'melee_defence_mod', S + 'cult_brides_group', 'Melee defence: %+n for ' + _BRIDES),
    E + 'brides_melee_attack': (_T_MA, 'set', 'melee_attack_mod', S + 'cult_brides_group', 'Melee attack: %+n for ' + _BRIDES),
    E + 'brides_ward': (_T_WARD, 'set', 'unit_damage_resistance_all_mod', S + 'cult_brides_group',
                        'Ward save: %+n% for ' + _BRIDES),
    E + 'brides_rank': (_T_RANK, 'set', 'unit_xp_mod', S + 'cult_brides_group', 'Recruit rank: %+n for ' + _BRIDES),
    E + 'levies_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_levies_group',
                        'Recruitment cost: %+n% for Bleakswords, Darkshards and Coven Guard units'),
    E + 'levies_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_levies_group',
                          'Upkeep: %+n% for Bleakswords, Darkshards and Coven Guard units'),
    E + 'levies_speed': (_T_SPEED, 'set', 'mod_land_movement_battle', S + 'cult_levies_group',     # 2026-12-14 (author)
                         'Speed: %+n% for Bleakswords, Darkshards and Coven Guard units'),
    E + 'crossbows_ammo': (_T_AMMO, 'set', 'ammo_mod', S + 'cult_crossbows',
                           'Ammunition: %+n% for Devotees of Slaanesh (Crossbows) and Darkshards units'),
    E + 'crossbows_missile': (_T_MISSILE, 'set', ('missile_damage_mod_mult', 'missile_damage_ap_mod_mult'),
                              S + 'cult_crossbows', 'Missile strength: %+n% for Devotees of Slaanesh (Crossbows) and '
                              'Darkshards units'),
    # Bolts Dipped in Nectar (2026-12-14, author's option 2): hits put the contact phase below on the enemy
    E + 'crossbows_nectar': ('wh3_main_effect_contact_phase_poison_gnoblars', 'phase', NECTAR_PHASE, S + 'cult_crossbows',
                             'Attacks inflict "Sweet Exhaustion" (extra vigour loss, reduced leadership) for Devotees of '
                             'Slaanesh (Crossbows) and Darkshards units'),
    E + 'roost_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_roost',
                         'Upkeep: %+n% for Chaos Furies and Spawn of Slaanesh units'),
    E + 'roost_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_roost',
                       'Recruitment cost: %+n% for Chaos Furies and Spawn of Slaanesh units'),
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
    E + 'seekers_charge': (_T_CHARGE, 'set', 'charge_bonus', S + 'cult_seekers_group',      # Seekers' Chase, 2026-12-15
                           'Charge bonus: %+n% for Seekers of Slaanesh and Pleasureseekers units'),
    E + 'monsters_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_monsters_group', 'Upkeep: %+n% for War Hydra units'),
    E + 'monsters_cost': (_T_COST, 'set', 'cost_mod', S + 'cult_monsters',
                          'Recruitment cost: %+n% for War Hydra units'),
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
    # The Sorceress's Pupils (2026-12-12, author): the Cultist hero's own battle unit (force effect on its unit set)
    E + 'cultist_ward': (_T_WARD, 'set', 'unit_damage_resistance_all_mod', S + 'cult_cultist_group',
                         'Ward save: %+n% for Cultists of Slaanesh'),
    # Fleshmarket Connections (2026-12-15, author): Slavemaster hero capacity +1 (agent type engineer: in the Cult only
    # the Slavemaster, as the Characters pack's own cap effect)
    E + 'slaver_cap': ('wh2_main_effect_agent_cap_increase_def_sorceress', 'agent', ('cap', 'engineer'), None,
                       'Hero capacity: %+n for Slavemasters'),
    # Gifts for the Pens (2026-12-15, author): the Scourgerunners' harpoons (CA's Scourgerunner set)
    E + 'scourgerunner_missile': (_T_MISSILE, 'set', ('missile_damage_mod_mult', 'missile_damage_ap_mod_mult'),
                                  'wh2_dlc14_def_scourgerunner_chariots', 'Missile strength: %+n% for Scourgerunner Chariot units'),
    E + 'slaver_rank': (_T_AGENT, 'agent', ('recruitment_level', 'engineer'), None,     # the Slavemaster's own hero type
                        'Hero recruit rank: %+n for Slavemasters'),
    # Sorcerous Alterations (2026-12-14, author)
    E + 'spawn_reflection': (_T_REFLECT, 'set', 'melee_damage_reflection_mod', S + 'cult_spawn_group',
                             'Melee damage reflection: %+n% for Spawn of Slaanesh units'),
    E + 'hydra_spell_resistance': (_T_SPELL_RES, 'set', 'unit_damage_resistance_magic_mod', S + 'cult_monsters_group',
                                   'Spell resistance: %+n% for War Hydra units (not the Royal Hydra)'),
    # Agents of the Mother (2026-12-14, author): speed for Shades and Dark Riders (CA's reload effect is used as it is)
    E + 'scouts_speed': (_T_SPEED, 'set', 'mod_land_movement_battle', S + 'cult_scouts', 'Speed: %+n% for Shades and Dark Riders units'),
    # Secrets of the Convent (2026-12-14, author): tooltip line only; the script puts a research bundle on the faction
    # for the Books of Nagash its armies hold (BOOKS_BUNDLES, druchii_tech_tree.lua)
    # 2026-12-14 (author): a flat +12 per book, as CA's research rate effect shows it (no %)
    E + 'books_research_display': (_T_RESEARCH, 'text', None, None,
                                   'Research rate: %+n for each Book of Nagash the Cult holds'),
    # Secrets of the Convent (2026-12-14, author): rite cost for Sacrifice to Slaanesh only. The ritual junction is
    # in the Cult pack (build_cult.py), which has the rite; here only the effect row and its text.
    E + 'slaanesh_rite_cost': (_T_RITE_COST, 'text', None, None, 'Sacrifice to Slaanesh cost: %+n%'),
    # Thralls of Desire (2026-12-14, author): +1 turn for the Cult's three slave diktats (CA's payload duration bonus;
    # the ritual junctions are in the Cult pack, as above)
    E + 'diktat_duration': (_T_DURATION, 'text', None, None, 'Duration: %+n turns for slave diktats'),
    # Daemonic Courtesans (2026-12-14, author): flat Winds cost for Lore of Slaanesh spells (CA only has a % one)
    # (per spell, as CA's flat cost effect: its group junction only takes %; the lore's passive has no cost)
    E + 'slaanesh_wom_cost': (_T_WOM_FLAT, 'ability', ('cost_mod', [f'wh3_main_spell_slaanesh_{s}{u}' for s in (
                                  'acquiescence', 'hysterical_frenzy', 'lash_of_slaanesh', 'pavane_of_slaanesh', 'phantasmagoria',
                                  'slicing_shards') for u in ('', '_upgraded')]),
                              None, 'Winds of Magic cost: %+n for Lore of Slaanesh spells'),
    # Silken Daggers (2026-12-14, author): relations with the Dark Elves and the Human factions
    E + 'relations_def_humans': (_T_RELATIONS, 'subculture', ('diplomatic_mod', ['wh2_main_sc_def_dark_elves'] + HUMAN_SUBCULTURES),
                                 None, 'Diplomatic relations: %+n with Dark Elves and Human factions'),
    # Revels of the Dark Prince (2026-12-14, author): the bundle the script puts on while the rite lasts, and its
    # tooltip lines on the tech
    E + 'revels_leadership': (_T_LD, 'set', 'morale', S + 'cult_revels', 'Leadership: %+n for ' + _REVELS),
    E + 'revels_ward': (_T_WARD, 'set', 'unit_damage_resistance_all_mod', S + 'cult_revels', 'Ward save: %+n% for ' + _REVELS),
    E + 'revels_corruption_display': (_T_CORRUPTION, 'text', None, None, _RITE + 'Slaanesh corruption %+n in own provinces'),
    E + 'revels_adjacent_display': (_T_CORRUPTION, 'text', None, None, _RITE + 'Slaanesh corruption %+n in adjacent provinces'),
    E + 'revels_leadership_display': (_T_LD, 'text', None, None, _RITE + 'Leadership %+n for ' + _REVELS),
    E + 'revels_ward_display': (_T_WARD, 'text', None, None, _RITE + 'Ward save %+n% for ' + _REVELS),
    # The Verdant Covens (2026-12-12): tooltip lines only; the Cult script does both
    E + 'coven_garrisons_display': ('wh3_dlc27_effect_ability_enable_frenzy_garrison', 'text', None, None,
                                    'Settlement garrisons: extra Depraved Cultists units, as far as the garrison has room'),
    E + 'seduction_display': ('wh2_main_faction_political_diplomacy_mod_technology_high_elves', 'text', None, None,
                              'Diplomatic relations with each High Elf faction, both ways: up to %+n, rising with the '
                              'Slaanesh corruption in its lands'),
    E + 'bloodwrack_visions_display': ('wh2_dlc14_effect_line_of_sight_mod_region', 'text', None, None,
                                       'Bloodwrack visions: %+n% chance each turn for every Bloodwrack Shrine in your '
                                       'armies to reveal the lands of a random faction until your next turn'),
    # Mantles of the Coven (2026-12-16): the tech's lines (text) and the bundle's ability switches (CULT_AURAS)
    E + 'aura_shadow_display': ('wh3_dlc27_effect_ability_enable_frenzy_garrison', 'text', None, None,
                                'Lore of Shadows Sorceresses and Morathi: aura "Veil of Shadows" (nearby allies gain Stalk; '
                                'wider around Supreme Sorceresses and Morathi)'),
    E + 'aura_dark_display': ('wh3_dlc27_effect_ability_enable_frenzy_garrison', 'text', None, None,
                              'Lore of Dark Magic Sorceresses: aura "Quickening Darkness" (nearby allies\' abilities and '
                              'spells recharge faster; wider around Supreme Sorceresses)'),
    E + 'aura_slaanesh_display': ('wh3_dlc27_effect_ability_enable_frenzy_garrison', 'text', None, None,
                                  'Lore of Slaanesh Sorceresses: aura "Bliss of the Dark Prince" (nearby allies slowly '
                                  'heal; wider around Supreme Sorceresses)'),
    E + 'converts_display': ('wh2_main_effect_agent_action_assist_army_scavenge_buff', 'text', None, None,
                             'Converts: %+n% chance that a Depraved Cultists unit joins the army after a won battle '
                             '(more where Slaanesh corruption runs high)'),
    # Era 4 rework (2026-12-16, author)
    E + 'savanna_display': ('wh3_dlc24_effect_ksl_commandment_anti_chaos_dummy', 'text', None, None,
                            "Savanna climate: no climate penalties in the Cult's settlements"),
    E + 'brides_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_brides_group', 'Upkeep: %+n% for ' + _BRIDES),
    E + 'brides_ap': ('wh2_dlc09_effect_force_stat_weapon_strength_tmb_all_monster_rank7', 'set', 'melee_damage_ap_mod_mult',
                      S + 'cult_brides_group', 'Armour-piercing weapon damage: %+n% for ' + _BRIDES),
    E + 'daemons_ward': (_T_WARD, 'set', 'unit_damage_resistance_all_mod', S + 'cult_daemons',
                         'Ward save: %+n% for Daemonettes and Seekers of Slaanesh units'),
    # CA's poison contact phase, as CA's Shadow Warriors tech effect (wh3_dlc27_effect_enable_poison_attacks_hef_shadow_warriors)
    E + 'shades_poison': ('wh3_dlc27_effect_enable_poison_attacks_hef_shadow_warriors', 'phase', 'wh_main_unit_contact_poison',
                          'druchii_tech_set_shades', 'Enables poison attacks for Shades units'),
    E + 'shades_melee_attack': (_T_MA, 'set', 'melee_attack_mod', 'druchii_tech_set_shades', 'Melee attack: %+n for Shades units'),
    E + 'port_slaves_display': ('wh3_main_pooled_resource_def_slaves_buildings_gained', 'text', None, None,
                                'Slaves: extra per turn from Dark Elf ports'),
    E + 'jungle_display': ('wh3_dlc24_effect_ksl_commandment_anti_chaos_dummy', 'text', None, None,
                           'Jungle climate: no climate penalties in the Cult\'s settlements'),
    # Tooltip line only: the script puts PUPILS_CORRUPTION_BUNDLE on each Slaanesh Sorceress and Supreme Sorceress
    E + 'pupils_corruption_display': (_T_CORRUPTION, 'text', None, None,
                                      'Slaanesh corruption: %+n for Sorceresses and Supreme Sorceresses (Lore of Slaanesh) and Morathi'),
    # Converts of the Battlefield, third line (2026-12-16, author: option 3)
    E + 'depraved_upkeep': (_T_UPKEEP, 'set', 'upkeep_mod', S + 'cult_depraved', 'Upkeep: %+n% for Depraved Cultists units'),
    # Riders of Excess (2026-12-16, author: Cold One Knights, Chaos Knights of Slaanesh and Pleasureseekers, four buffs)
    E + 'riders_charge': (_T_CHARGE, 'set', 'charge_bonus', S + 'cult_riders', 'Charge bonus: %+n% for ' + _RIDERS),
    E + 'riders_melee_attack': (_T_MA, 'set', 'melee_attack_mod', S + 'cult_riders', 'Melee attack: %+n for ' + _RIDERS),
    E + 'riders_melee_defence': (_T_MD, 'set', 'melee_defence_mod', S + 'cult_riders', 'Melee defence: %+n for ' + _RIDERS),
    E + 'riders_rank': (_T_RANK, 'set', 'unit_xp_mod', S + 'cult_riders', 'Recruit rank: %+n for ' + _RIDERS),
    # Palaces of Indulgence (2026-12-16, author: no Khaine): CA's temple cost effect read "Cult of Khaine or Cult of
    # Pleasure buildings"; own effect on an own building set of the Pleasure Cult chain only (build_tech_tree.py)
    PLEASURE_TEMPLES_COST: ('wh_main_effect_building_construction_cost_mod_worship_def', 'text', None, None,
                            'Construction cost: %+n% for Pleasure Cult buildings'),
    # Sorcerous Supremacy (2026-12-16, author): tooltip lines; the effects sit in SUPREMACY_BUNDLE (a force bundle the
    # script puts on every Cult army, MOUNT_TECHS), so the tech draws no unit cards for all the Sorceress variants
    E + 'supremacy_miscast_display': ('wh2_dlc12_effect_force_stat_miscast_doomflayer_mounts', 'text', None, None,
                                      'Miscast base chance: %+n% for ' + _CASTERS),
    E + 'supremacy_cooldown_display': ('wh2_dlc12_effect_magic_cooldown_all_lores', 'text', None, None,
                                       'Cooldown: %+n% to all spells of ' + _CASTERS),
    E + 'supremacy_miscast': ('wh2_dlc12_effect_force_stat_miscast_doomflayer_mounts', 'set', 'miscast_chance_mod',
                              S + 'cult_casters', 'Miscast base chance: %+n% for ' + _CASTERS),
    E + 'supremacy_cooldown': ('wh2_dlc12_effect_magic_cooldown_all_lores', 'set_ability', ('recharge_mod', SUPREMACY_LORES),
                               S + 'cult_casters', 'Cooldown: %+n% to all spells of ' + _CASTERS),
    # +1 use of the Cult's own Gate of Slaanesh (Sorceresses, Supreme Sorceresses, Morathi; Daemonettes). Not the Greater
    # Gate: Morathi still calls a single Keeper of Secrets. The ability junction is in the packs that have the ability
    # (cult_gates.py: Cult-Characters and Morathi packs); here the effect row and its text, as the rite cost above.
    GATE_USES_EFFECT: ('wh3_main_effect_ability_uses_gate_of_slaanesh', 'text', None, None,
                       'Ability number of uses: %+n for "Gate of Slaanesh" (' + _CASTERS + ')'),
    # Night of a Thousand Pleasures (2026-12-16, author): caps raised by the Cult pack's script for each rite performed
    E + 'night_caps_display': ('wh2_dlc09_effect_unit_cap_tmb_art_casket_of_souls_0', 'text', None, None,
                               'Each Sacrifice to Slaanesh performed: unit capacity %+n for Chaos Warriors of Slaanesh and '
                               'Summoned Daemon Princes of Slaanesh, for the rest of the campaign'),
    # Endless Debauchery (2026-12-16, author): the Cult's own version of CA's node. Rite cooldown (ritual junction in the
    # Cult pack, as the rite cost above) and the Daemonette caps doubled (the Cult pack's script, update_den_caps).
    POSSESSION_UPGRADE_EFFECT: ('wh2_dlc09_effect_force_stat_weapon_strength_tmb_all_monster_rank7', 'text', None, None,
                                'Weapon strength: %+n% while possessed ("Possession") for Anointed Blade Maidens units'),
    RITE_COOLDOWN_EFFECT: ('wh2_twa03_effect_cooldown_mod_ritual_def_hekarti', 'text', None, None,
                           'Cooldown: %+n turns for Sacrifice to Slaanesh'),
    E + 'endless_caps_display': ('wh2_dlc09_effect_unit_cap_tmb_art_casket_of_souls_0', 'text', None, None,
                                 'Unit capacity: %+n% for Daemonettes and Exalted Daemonettes'),
    # Morathi's Favour (2026-12-16, author): Gilded Invitations' corruption relations, for the Dark Elf factions
    E + 'favour_display': ('wh2_main_faction_political_diplomacy_mod_technology_dark_elves', 'text', None, None,
                           'Diplomatic relations with each Dark Elf faction, both ways: up to %+n, rising with the '
                           'Slaanesh corruption in its lands'),
}

# Fleshmarket Connections (2026-12-15, author): extra slaves per turn from each Dark Elf port level once the Cult's tech is
# researched. Own copy of CA's building slave effect (a building can't list one effect twice), same factor; the
# building rows switch on with the tech (build_tech_tree.py TECH_BUILDING_EFFECTS).
PORT_SLAVES_EFFECT = E + 'port_slaves'
PORT_SLAVES_TEMPLATE = 'wh3_main_pooled_resource_def_slaves_buildings_gained'
PORT_SLAVES_TECH = 'druchii_tech_cult_def_2_2_0'
PORT_SLAVES = {'wh2_main_def_port_1': 5.0, 'wh2_main_def_port_2': 10.0, 'wh2_main_def_port_3': 15.0}

# The Sorceress's Pupils (2026-12-12): character bundle the script (druchii_tech_tree.lua) puts on every Slaanesh Sorceress
# and Supreme Sorceress (the Cult-Characters pack's subtypes) of a faction that has researched the Cult's copy of the tech.
PUPILS_TECH = 'druchii_tech_cult_def_2_3_0'   # 2026-12-15 (author): Seductive Diplomacy (was The Sorceress's Pupils, 0_3_2)
PUPILS_CORRUPTION_BUNDLE = 'druchii_tech_bundle_cult_pupils_corruption'
PUPILS_SUBTYPES = ['druchii_cult_sorceress_slaanesh', 'druchii_cult_supreme_sorceress_slaanesh',
                   'wh2_main_def_morathi']   # 2026-12-16 (author): Morathi counts as Lore of Slaanesh here
PUPILS_CORRUPTION = (_T_CORRUPTION, 'character_to_province_own', 1.0)     # CA's scope in the Slaanesh characters' skills

# Secrets of the Convent (2026-12-14): faction bundles for 1-9 Books of Nagash held by the Cult's armies; the script
# (druchii_tech_tree.lua) applies the one matching the count (CA's books script keeps the count per faction).
BOOKS_TECH = 'druchii_tech_cult_def_1_3_0'
BOOKS_RESEARCH_PER_BOOK = 12.0
BOOKS_BUNDLES = {n: f'druchii_tech_bundle_cult_books_{n}' for n in range(1, 10)}
BOOKS_EFFECT = (_T_RESEARCH, 'faction_to_faction_own_unseen')

# Gilded Invitations (2026-12-15, author): relations with each High Elf faction = average Slaanesh corruption over that
# faction's regions / 10, rounded up (max +10), both ways. The script (druchii_tech_tree.lua) recomputes it at the Cult's
# turn start: a custom faction bundle on the Cult with one effect per High Elf faction (diplomatic_mod towards it), and a
# custom bundle on each High Elf faction with the reverse effect (diplomatic_mod towards the Cult).
# Mantles of the Coven (2026-12-16, author): one passive aura per lore, copied from CA's Shadow Banner
# (wh3_dlc29_unit_passive_provide_aoe_stalk: friendly units in range, updated every frame), 35 m on Sorceresses and 55 m
# on Supreme Sorceresses, same values. Key -> (unit set, range, name, tooltip, phase fields, attributes, look from).
# Values: Dark recharge -15 (CA: Prismatic Plurality -10 = faster, Dampening Miasma +20 = slower); Slaanesh heal 0.15%
# of hit points a second (CA's friendly heal auras 0.1-0.25%). The switches sit in AURAS_BUNDLE (force bundle, put on
# every Cult army by druchii_tech_tree.lua MOUNT_TECHS), so the tech draws no unit cards.
AURA_TECH = 'druchii_tech_cult_def_2_3_1'
AURA_TEMPLATE = 'wh3_dlc29_unit_passive_provide_aoe_stalk'
AURAS_BUNDLE = 'druchii_tech_bundle_cult_auras'
_AURA_LORES = {
    'shadow': ('Veil of Shadows', 'Shadows gather about the Sorceress and hide her nearby allies from the eyes of the enemy.',
               {}, ['stalk'], None),
    'dark': ('Quickening Darkness', 'Raw Dark Magic gathers about the Sorceress and quickens the arts of her nearby allies: '
             'their abilities and spells recharge faster.',
             {'ability_recharge_change': -15.0}, [], 'wh3_main_lord_passive_prismatic_plurality'),
    'slaanesh': ('Bliss of the Dark Prince', "In the Sorceress's presence pain turns to pleasure, and the wounds of her "
                 'nearby allies slowly close.',
                 {'heal_amount': 0.0015, 'hp_change_frequency': 1.0}, [], 'wh2_pro08_character_passive_blood_oath'),
}
CULT_AURAS = {}
for _lore, (_name, _tip, _fields, _attrs, _look) in _AURA_LORES.items():
    for _tier, _range in (('sorceress', 35.0), ('supreme', 55.0)):
        CULT_AURAS[f'druchii_tech_passive_cult_aura_{_lore}_{_tier}'] = (
            S + f'cult_aura_{_lore}_{_tier}', _range, _name, _tip, _fields, _attrs, _look)
for _ab, (_set, *_rest) in CULT_AURAS.items():
    CULT_EFFECTS[E + _ab.replace('druchii_tech_passive_cult_', '')] = (
        'wh3_dlc27_effect_ability_enable_frenzy_garrison', 'ability_enable', _ab, _set, 'Ability: "' + _rest[1] + '"')

# Converts of the Battlefield (2026-12-16, author): after each battle won by a Cult lord who led it (first attacker or
# defender), chance = 20% + Slaanesh corruption in the battle's region / 5 (max 40%) that a Depraved Cultists unit joins
# his army if it has room (druchii_tech_tree.lua). Human Cult: a message (these loc keys).
CONVERTS_LOC = {
    'campaign_localised_strings_string_druchii_tech_converts_title': 'Converts of the Battlefield',
    'campaign_localised_strings_string_druchii_tech_converts_primary': 'Converts join the Cult',
    'campaign_localised_strings_string_druchii_tech_converts_detail': (
        "After the battle, some of the beaten threw down their arms and begged to join the revel. A unit of Depraved "
        "Cultists has joined the victorious army."),
    # 2026-12-18: without Tides of Torment (Dechala) the converts come as Coven Guard, the Cult's Dreadspears (druchii_tech_tree.lua)
    'campaign_localised_strings_string_druchii_tech_converts_detail_base': (
        "After the battle, some of the beaten threw down their arms and begged to join the revel. A unit of "
        "Coven Guard has joined the victorious army."),
}

# Climate popups (2026-12-16, author): when the human Cult researches The Verdant Covens (jungle) or Empire of Pleasure
# (savanna), a dialog explains why battles look and play the same; a "Do not show this again" checkbox, remembered in a
# file next to the game's logs (druchii_tech_tree.lua CLIMATE_POPUPS). Fallback: an event message with the same text.
_POPUP_BATTLE = ("\n\nThis changes what the climate does to the Cult on the campaign map, not the land itself. The "
                 "settlement panel still calls the climate Unsuitable: a hidden bonus on each such region cancels the "
                 "penalties, the way CA's own techs change a climate. Battles are not affected: a battle map's weather, "
                 "heat and vigour come from its terrain, so these battles look and play as they always have.")
POPUP_LOC = {
    'campaign_localised_strings_string_druchii_tech_popup_title': 'A Climate Embraced',
    'campaign_localised_strings_string_druchii_tech_popup_verdant': (
        "The Verdant Covens: the Cult's settlements in jungle regions no longer suffer climate penalties." + _POPUP_BATTLE
        + "\n\nTick the box to stop this message in later campaigns."),
    'campaign_localised_strings_string_druchii_tech_popup_empire': (
        "Empire of Pleasure: the Cult's settlements in savanna regions no longer suffer climate penalties." + _POPUP_BATTLE
        + "\n\nTick the box to stop this message in later campaigns."),
    'campaign_localised_strings_string_druchii_tech_popup_checkbox': 'Do not show this again',
}

# Bloodwrack Visions (2026-12-16, author): the script (druchii_tech_tree.lua) rolls 6% per Bloodwrack Shrine in the
# human Cult's armies at its turn start; on a hit it reveals every region of a random faction for that turn and shows a
# message naming it (these loc keys).
VISIONS_LOC = {
    'campaign_localised_strings_string_druchii_tech_visions_title': 'Bloodwrack Visions',
    'campaign_localised_strings_string_druchii_tech_visions_detail': (
        "The Bloodwrack Shrines stare into the distance, and the Medusae see far-off lands as if they stood within them. "
        "This faction's territory lies open to the Cult until its next turn."),
}

SEDUCTION_TECH = 'druchii_tech_cult_def_1_3_2'
SEDUCTION_HEF_FACTIONS = [
    'wh2_dlc15_hef_imrik', 'wh2_main_hef_avelorn', 'wh2_main_hef_caledor', 'wh2_main_hef_chrace',
    'wh2_main_hef_citadel_of_dusk', 'wh2_main_hef_cothique', 'wh2_main_hef_eataine', 'wh2_main_hef_ellyrion',
    'wh2_main_hef_fortress_of_dawn', 'wh2_main_hef_high_elves', 'wh2_main_hef_nagarythe',
    'wh2_main_hef_order_of_loremasters', 'wh2_main_hef_saphery', 'wh2_main_hef_tiranoc', 'wh2_main_hef_tor_elasor',
    'wh2_main_hef_yvresse', 'wh3_dlc27_hef_aislinn', 'wh3_dlc27_hef_aislinn_confederation_owner',
]
SEDUCTION_EFFECT_PREFIX = E + 'seduction_'                  # + High Elf faction key; on the Cult
SEDUCTION_REVERSE_EFFECT = E + 'seduced_by_cult'            # on each High Elf faction
SEDUCTION_BUNDLE = 'druchii_tech_bundle_cult_seduction'     # Cult side
SEDUCTION_REVERSE_BUNDLE = 'druchii_tech_bundle_cult_seduced'   # High Elf side

# Revels of the Dark Prince (2026-12-14, author; the Cult's Festivals of Ruin): one faction bundle the script
# (druchii_tech_tree.lua) keeps on while the Cult's Sacrifice to Slaanesh bundle lasts, for the same turns.
REVELS_TECH = 'druchii_tech_def_1_3_3_slaanesh'
REVELS_BUNDLE = 'druchii_tech_bundle_cult_revels'
REVELS_EFFECTS = [
    ('wh3_main_effect_corruption_slaanesh_technology', 'faction_to_province_own', 2.0),
    ('wh3_main_effect_corruption_slaanesh_adjacent_provinces', 'faction_to_province_own', 1.0),   # as the rite's bundle
    (E + 'revels_leadership', 'faction_to_force_own_unseen', 10.0),
    (E + 'revels_ward', 'faction_to_force_own_unseen', 10.0),
]

# Effect scopes
GROWTH = ('wh_main_effect_province_growth_tech', 'faction_to_province_own_unseen')
ORDER = ('wh_main_effect_public_order_tech', 'faction_to_province_own_unseen')
SLAANESH = ('wh3_main_effect_corruption_slaanesh_technology', 'faction_to_province_own')
# CA's effect for corruption that spreads to neighbouring provinces (its Slaanesh buildings, province scope)
SLAANESH_ADJACENT = ('wh3_main_effect_corruption_slaanesh_adjacent_provinces', 'faction_to_province_own_unseen')
SCOUTS_RELOAD = ('wh2_main_effect_force_stat_reload_time_reduction_def_darkrider_shade', _FORCE)   # CA's, +n = faster
TARIFFS = ('wh_main_effect_economy_trade_tariff_mod', 'faction_to_faction_own_unseen')
LUXURIES = ('wh2_dlc16_effect_economy_gdp_mod_industry_wef', 'faction_to_region_own_unseen')   # Resource and Crafting buildings
MINES = ('wh2_main_effect_technology_economy_gdp_mod_mining_brt', 'faction_to_region_own_unseen')
ALL_INCOME = ('wh_main_effect_economy_gdp_mod_all', 'faction_to_region_own_unseen')
PORTS = ('wh_main_effect_economy_gdp_mod_trade_sea', 'faction_to_region_own_unseen')
SLAVES = ('wh3_main_effect_economy_gdp_mod_slaves', 'faction_to_region_own_unseen')
CAPTIVES = ('wh_main_effect_force_all_campaign_captives', 'faction_to_force_own_unseen')   # CA's scope (Continuous Slave Supply)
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
LOCAL_RECRUIT = ('wh_main_effect_unit_recruitment_points', 'faction_to_province_own')   # CA's usual tech scope
SORCERESS_CAP = ('wh2_main_effect_agent_cap_increase_def_sorceress', 'faction_to_faction_own_unseen')
SORCERESS_RANK = ('wh2_main_effect_agent_recruitment_xp_def_sorceress', 'faction_to_province_own_unseen')   # agent type wizard
CULTIST_CAP = ('wh3_dlc27_effect_agent_cap_increase_cultist_of_slaanesh_druchii_anointed', 'faction_to_faction_own_unseen')
SPREAD_CORRUPTION = ('wh2_main_effect_agent_action_passive_spread_corruption_buff_sla', 'faction_to_character_own_dignitary_runesmith_only')
ASSASSINATE = ('wh2_main_effect_agent_action_hinder_agent_assassinate_buff', 'faction_to_character_own_agents')
HERO_UPKEEP = ('wh3_dlc27_effect_upkeep_reduction_lords_heroes', 'faction_to_force_own_unseen')
MOVEMENT = ('wh_main_effect_agent_movement_range_mod', 'faction_to_character_own_unseen')
ITEM_DROP = ('wh_main_effect_character_mod_ancillary_drop', 'faction_to_character_own_unseen')   # CA's tech scope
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
LORD_RANK = ('wh_main_faction_xp_increase_generals', 'faction_to_province_own_unseen')   # CA's tech scope
AMBUSH = ('wh_main_effect_force_army_campaign_ambush_attack_success_chance', 'faction_to_force_own_unseen')   # CA's tech scope
STALK_STANCE = ('wh3_dlc26_effect_enable_stance_stalk_skarsnik', 'faction_to_force_own')   # CA: Skarsnik's bundle, Dechala's gift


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
        'effects': [_u('allure_cost', -10.0), _u('allure_leadership', 4.0)],   # 2026-12-12: + Bleakswords, Darkshards, Coven Guard
    },
    'druchii_tech_def_0_1_1': {
        'name': 'Draughts of Delirious Delights',
        'lore': "A cup of the Coven's wine before battle, and the watch forgets the cold, the fear and the hours. Some "
                "forget their names.",
        # 2026-12-12 (author): physical resistance +6% instead of leadership +5; Vanguard for the Depraved Cultists
        # 2026-12-12: vigour -15 (CA writes "vigour loss reduction" negative; +15 showed red and was a penalty)
        'effects': [_u('faithful_vigour', -15.0), _u('faithful_physical', 6.0), _u('depraved_vanguard', 1.0)],
    },
    'druchii_tech_def_0_1_2': {
        'name': 'Initiates of the Coven',
        'lore': "The first rites are taught in the dark, between one cup and the next. The second are taught in blood.",
        # 2026-12-12 (author): + leadership +5; speed +6% instead of experience gain +20%
        # 2026-12-15 (author): speed removed; + Depraved Cultists casualty replenishment +6%
        'effects': [_u('devoted_rank', 2.0, _RANK), _u('devoted_leadership', 5.0), _u('depraved_replenishment', 6.0)],
    },
    'wh2_main_tech_def_0_1_3': {
        'name': 'Levies of Ghrond',
        'lore': "The city's spears are cheap, and the Cult buys them by the hundred. Loyalty costs a little more.",
        'effects': [_u('levies_cost', -10.0), _u('levies_upkeep', -10.0), _u('levies_speed', 10.0)],   # + speed 2026-12-14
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
        'name': 'Sorcerous Experiments',   # 2026-12-12 (author), was Feeding the Roost
        'lore': "The Coven's Sorceresses bend flesh to see what it becomes. What crawls out of the vats, the Cult puts to use.",
        'effects': [_u('roost_upkeep', -10.0), _u('roost_cost', -5.0)],
    },
    # The Coven
    # 2026-12-12 (author): Rites of Indulgence and Whispers in the Dark swapped places; Rites' growth +10 -> +15
    'wh2_main_tech_def_0_3_0': {
        'name': 'Rites of Indulgence',
        'lore': "The temples never close. The faithful come, and stay, and bring their friends.",
        'effects': [_e(GROWTH, 15.0), _e(ORDER, 1.0)],
    },
    'wh2_main_tech_def_0_3_1': {
        'name': 'Whispers in the Dark',
        'lore': "A word in the right ear is worth a regiment, and costs far less to feed.",
        # 2026-12-14 (author): Slaanesh corruption in adjacent provinces instead of in the own province
        'effects': [_e(HERO_SUCCESS, 5.0), _e(SLAANESH_ADJACENT, 1.0)],
    },
    'wh2_main_tech_def_0_3_2': {
        'name': "The Sorceress's Pupils",
        'lore': "Every Sorceress of the Coven was once a girl who listened too closely at the wrong door.",
        # 2026-12-12 (author): recruit rank for the Cultist instead of the Sorceress, no Winds of Magic line; the
        # Cultist's ward save +6%; Slaanesh corruption +1 from each Slaanesh (Supreme) Sorceress (script bundle)
        # 2026-12-15 (author): the Slaanesh corruption moved to Seductive Diplomacy
        'effects': [_u('cultist_rank', 2.0, 'faction_to_province_own_unseen'), _u('cultist_ward', 6.0)],
    },
    # 2026-12-12 (author): replaces Velvet Diplomacy. Captives +10% on every army (the other Druchii get +15% from
    # Continuous Slave Supply, +10% more on Black Arks) and raiding slaves +50% (author: was +100%, too much; the other Druchii +25%,
    # Battle as Business): druchii_tech_tree.lua's raiding listener pays +50% of each raiding gain for this tech.
    'druchii_tech_def_0_3_3': {
        'name': 'Chains of Velvet',
        'lore': "The Cult's raiders bring back more than plunder. Their captives come quietly, dazed by the musk and the "
                "promises, and wake in Ghrond's pens begging for more.",
        'effects': [_e(CAPTIVES, 10.0), ('druchii_tech_effect_raiding_slaves_display', 'faction_to_faction_own', 50.0)],
    },
    # ---------------- Era 2 ----------------
    # 2026-12-12 (author): also the Coven garrisons (build_cult.py 43b) and the jungle climate without penalties
    # (build_cult.py JUNGLE_BUNDLE), both by the Cult script; renamed from The Coven Spreads.
    'druchii_tech_def_1_0_0': {
        'name': 'The Verdant Covens',
        'lore': "In the steaming jungles of the south the Cult found what Naggaroth never gave it: heat, perfume and a "
                "thousand hungry converts. Wherever a Coven takes root, its faithful stand armed at the gates, and ask "
                "nothing for it but the next revel.",
        # 2026-12-14 (author): growth +10 instead of the hero capacity (5 + 10)
        # 2026-12-15 (author): growth 15 -> 10
        'effects': [_e(GROWTH, 10.0),
                    _u('coven_garrisons_display', 1.0, 'faction_to_faction_own'),
                    _u('jungle_display', 1.0, 'faction_to_faction_own')],
    },
    'druchii_tech_def_1_1_0': {
        'name': 'Blades of Ecstasy',
        'lore': "Pain and pleasure are one blade with two edges. The faithful have learned to love both.",
        # 2026-12-14 (author): melee attack also for the Blade Maidens and Brides, weapon strength 5 -> 10, their speed +6%
        'effects': [_u('faithful_melee_attack', 4.0), _u('brides_weapon', 10.0), _u('brides_speed', 6.0)],
    },
    'wh2_main_tech_def_1_1_1': {
        'name': 'Bolts Dipped in Nectar',
        'lore': "The bolt barely breaks the skin. What it carries does the rest, slowly, and to the victim's delight.",
        # 2026-12-14 (author, option 2): + hits inflict Sweet Exhaustion (15 s: extra vigour loss, leadership -8)
        'effects': [_u('crossbows_ammo', 20.0), _u('crossbows_missile', 10.0), _u('crossbows_nectar', 1.0)],
    },
    'druchii_tech_def_1_1_2': {
        'name': 'Agents of the Mother',   # 2026-12-14 (author), was Masked Revellers
        'lore': "Morathi's eyes ride ahead of every host of the Cult: a shadow on the ridge, a rider on the wind. They "
                "answer to the Mother alone, and what they see, she knows.",
        # reload time reduction +10% (CA's effect: a positive value is the faster reload) and speed +10%
        # 2026-12-14 (author): + the Stalking stance for every army (CA's effect, as Dechala's Gift of Subtlety)
        'effects': [_e(SCOUTS_RELOAD, 10.0), _u('scouts_speed', 10.0), _e(STALK_STANCE, 1.0)],
    },
    'druchii_tech_def_1_1_3': {
        'name': 'Frenzied Throng',
        'lore': "They do not march. They surge, laughing, and the enemy line breaks more from horror than from steel.",
        # 2026-12-15 (author): charge 15 -> 18%, speed 5 -> 6%, + Causes Fear
        'effects': [_u('devoted_charge', 18.0), _u('devoted_speed', 6.0), _u('devoted_fear', 1.0)],
    },
    'druchii_tech_def_1_2_0': {
        'name': 'Pleasure Markets',
        'lore': "Gems for the eye, wine for the tongue, flesh for the rest. The markets of the Cult never run dry.",
        # 2026-12-14 (author): + Slavemaster recruit rank +2 (the Depraved Noble's moved to Gilded Invitations)
        'effects': [_e(LUXURIES, 10.0), _e(MINES, 10.0), _u('slaver_rank', 2.0, 'faction_to_province_own_unseen')],
    },
    'druchii_tech_def_1_2_1': {
        'name': 'Daemonic Courtesans',
        'lore': "The Daemonettes ask for little. A touch, a scream, a soul now and then.",
        # 2026-12-14 (author): + Winds of Magic cost -1 for Lore of Slaanesh spells
        'effects': [_u('daemonettes_upkeep', -10.0), _u('daemonettes_leadership', 5.0),
                    _u('slaanesh_wom_cost', -1.0, 'faction_to_force_own_unseen')],
    },
    'druchii_tech_def_1_2_2': {
        'name': 'Sorcerous Alterations',   # 2026-12-14 (author), was Spectacles of the Arena
        'lore': "In the Convent's flesh-vats the Sorceresses reshape the Prince's beasts: hides that wound the blade that "
                "strikes them, and hydra scales that drink the spells cast against them.",
        # melee damage reflection 10% (CA's one reference: the Thousand Claws passive, 10%), War Hydra spell resistance 25%
        # 2026-12-14 (author): + Sorceress recruit rank +2 (CA's effect, agent type wizard: the Cult's Sorceresses too)
        'effects': [_u('spawn_reflection', 10.0), _u('hydra_spell_resistance', 25.0), _e(SORCERESS_RANK, 2.0)],
    },
    'druchii_tech_def_1_2_3': {
        'name': 'Thralls of Desire',
        'lore': "A slave who craves the lash works harder than one who fears it.",
        # 2026-12-14 (author): + slave diktats last a turn longer (5 -> 6)
        'effects': [_e(SLAVES, 5.0), _e(GROWTH, 10.0), _u('diktat_duration', 1.0, 'faction_to_faction_own_unseen')],
    },
    'wh2_main_tech_def_1_3_0': {
        'name': 'Secrets of the Convent',
        'lore': "Ghrond's Convent of Sorcery keeps its secrets well. The Cult keeps the Convent.",
        # 2026-12-14 (author): hero capacity +1 for Cultists of Slaanesh and Druchii Anointed (CA's effect names both), and
        # research rate +12% per Book of Nagash the Cult's armies hold (script bundle; stacks with each book)
        # 2026-12-14 (author): research a flat +12 per book (not %); Sacrifice to Slaanesh cost -33%
        'effects': [_e(CULTIST_CAP, 1.0), _u('books_research_display', 12.0, 'faction_to_faction_own_unseen'),
                    _u('slaanesh_rite_cost', -33.0, 'faction_to_faction_own_unseen')],
    },
    'druchii_tech_def_1_3_1': {
        'name': 'Silken Daggers',
        'lore': "The Coven's killers come to their victims as lovers. Few of them are ever refused.",
        # 2026-12-14 (author): + relations +5 with the Dark Elves and the Human factions
        'effects': [_u('assassin_rank', 2.0, 'faction_to_province_own_unseen'), _e(ASSASSINATE, 5.0),
                    _u('relations_def_humans', 5.0, 'faction_to_faction_own_unseen')],
    },
    'druchii_tech_def_1_3_2': {
        'name': 'Gilded Invitations',
        'lore': "Even the Asur are curious. The Cult sends them invitations, and waits.",
        # 2026-12-14 (author): + Depraved Noble recruit rank +2 (moved here from Pleasure Markets)
        # 2026-12-15 (author): the fixed High Elf relations +10 replaced by relations from Slaanesh corruption (script)
        'effects': [_u('seduction_display', 10.0, 'faction_to_faction_own'), _e(TARIFFS, 10.0),
                    _u('noble_rank', 2.0, 'faction_to_province_own_unseen')],
    },
    # ---------------- Era 3 ----------------
    'druchii_tech_def_2_0_0': {
        'name': 'The Coven Ascendant',
        'lore': "The Sorceresses of the Cult no longer ask the Convent's leave. The Convent asks theirs.",
        # 2026-12-15 (author): Winds of Magic 10 -> 6, + local recruitment capacity +1
        'effects': [_e(SORCERESS_CAP, 1.0), _e(WOM_CAP, 6.0), _e(LOCAL_RECRUIT, 1.0)],
    },
    'druchii_tech_def_2_1_0': {
        'name': 'Processions of Pleasure',
        'lore': "The Cult's armies march to music, and the towns they pass empty out to follow them.",
        # 2026-12-15 (author): + magic item drop chance from battle +10%
        'effects': [_e(MOVEMENT, 10.0), _u('devoted_upkeep', -5.0), _e(ITEM_DROP, 10.0)],
    },
    'wh2_main_tech_def_2_1_1': {
        'name': 'Ecstatic Numbness',
        'lore': "Cut them and they laugh. Cut them again and they ask for more.",
        # 2026-12-15 (author): physical resistance 5 -> 6%, + missile resistance +10% for Devotees and Depraved Cultists
        'effects': [_u('devoted_physical', 6.0), _u('brides_melee_defence', 4.0), _u('devoted_missile_resistance', 10.0)],
    },
    'wh2_main_tech_def_2_1_2': {
        'name': 'Chaos-Touched Champions',
        'lore': "Some of the Cult's warriors came from the north, wrapped in steel and seeking something to feel.",
        # 2026-12-15 (author): + speed +6% (instead of a unit capacity +3, dropped for now)
        'effects': [_u('warriors_upkeep', -10.0), _u('warriors_leadership', 5.0), _u('warriors_speed', 6.0)],
    },
    'druchii_tech_def_2_1_3': {
        # 2026-12-15 (author): renamed Placeholder 1 for now (was The Depraved Court); Depraved Noble rank removed
        # (Gilded Invitations has it)
        # 2026-12-15 (author): The Voiceless Ones (was Placeholder 1 / The Depraved Court): Coven Guard melee attack +6,
        # melee defence +6 and armour +10 (the lords' leadership +5 dropped)
        'name': 'The Voiceless Ones',
        # 2026-12-15 (author): alludes to the Voiceless Ones of Ghrond (Morathi's tongueless Dreadspears of the upper chambers)
        'lore': "In the upper chambers of Ghrond lie delights that would drive a mortal mind to madness. The spears that "
                "guard them were robbed of their tongues the day they took their post, so that nothing they witness is "
                "ever spoken. Few are let inside. Fewer ever leave.",
        'effects': [_u('coven_guard_melee_attack', 6.0), _u('coven_guard_melee_defence', 6.0), _u('coven_guard_armour', 10.0)],
    },
    'druchii_tech_def_2_2_0': {
        # 2026-12-15 (author): renamed (was Trade Princes); + slaves per turn from Dark Elf ports +5/+10/+15
        # (PORT_SLAVES below, building effects behind the tech); tariffs and income unchanged
        'name': 'Fleshmarket Connections',
        'lore': "The Cult's coffers fill from a hundred markets, and each merchant thinks he alone has its favour.",
        # 2026-12-15 (author's option): Slavemaster hero capacity +1 instead of tariffs +10% (tariffs already +25% from
        # Merchants of Flesh, Caravans of Excess and Gilded Invitations)
        'effects': [_u('slaver_cap', 1.0, 'faction_to_faction_own_unseen'), _e(ALL_INCOME, 5.0),
                    _u('port_slaves_display', 1.0, 'faction_to_faction_own_unseen')],
    },
    'druchii_tech_def_2_2_1': {
        'name': 'Eyes Among Partners',
        'lore': "Every trading partner is a door, and the Cult has a key to all of them.",
        # 2026-12-15 (author): relations +5 with all factions dropped; the visibility stands alone
        'effects': [_e(ESPIONAGE, 1.0)],
    },
    'druchii_tech_def_2_2_2': {
        'name': "Seekers' Chase",
        'lore': "The Steeds of Slaanesh run for the joy of it. Their riders let them.",
        # 2026-12-15 (author): + charge bonus +10%
        'effects': [_u('seekers_upkeep', -10.0), _u('seekers_speed', 5.0), _u('seekers_charge', 10.0)],
    },
    'druchii_tech_def_2_2_3': {
        'name': 'Gifts for the Pens',
        'lore': "The Beastmasters keep their monsters content, and a content monster is a cheap one.",
        # 2026-12-15 (author): + Scourgerunner Chariots missile strength +10%
        'effects': [_u('monsters_upkeep', -10.0), _u('monsters_cost', -10.0), _u('scourgerunner_missile', 10.0)],
    },
    'druchii_tech_def_2_3_0': {
        'name': 'Seductive Diplomacy',
        'lore': "No treaty is signed in the Cult's halls without a feast first. No envoy remembers the feast.",
        # 2026-12-15 (author): + the Slaanesh corruption from each Slaanesh (Supreme) Sorceress (moved here from The
        # Sorceress's Pupils; script bundle, PUPILS_TECH) + hero recruitment cost -15%
        # 2026-12-16 (author): relations +5 with all and loyalty +1 dropped; + hero action success +10%
        'effects': [_u('pupils_corruption_display', 1.0, 'faction_to_faction_own_unseen'), _e(HERO_COST, -15.0),
                    _e(HERO_SUCCESS, 10.0)],
    },
    'druchii_tech_def_2_3_1': {
        # 2026-12-16 (author): redone (was Whisperers in Every Court: hero action success +10%, hero cost -15%). Lore
        # auras for the Cult's Sorceresses (35 m) and Supreme Sorceresses (55 m), same values; CULT_AURAS below. The
        # tech shows text lines only (no unit cards); the abilities are switched on by a script force bundle.
        'name': 'Mantles of the Coven',
        'lore': ("A Sorceress of the Cult never goes to war alone. Her magic hangs about her like perfume: shadows that "
                 "hide her sisters, Dark Magic that quickens every art, and a bliss that closes wounds before they are felt."),
        'effects': [_u('aura_shadow_display', 1.0, 'faction_to_faction_own'),
                    _u('aura_dark_display', 1.0, 'faction_to_faction_own'),
                    _u('aura_slaanesh_display', 1.0, 'faction_to_faction_own')],
    },
    'druchii_tech_def_2_3_2': {
        # 2026-12-16 (author): redone (was Cultists of Desire: Cultist rank +2, corruption action +1, Slaanesh
        # corruption +1). Converts after won battles (script, CONVERTS_* below).
        'name': 'Converts of the Battlefield',
        'lore': ("When the killing is done, some of the beaten throw down their arms and crawl to the Cult's banners, "
                 "begging to share in a joy they have only glimpsed. The Cult never turns away a willing soul."),
        # 2026-12-16 (author): the two converts lines merged into one; post-battle loot -> captives (slaves) +15%
        # 2026-12-16 (author): third line, Depraved Cultists upkeep -15%
        'effects': [_u('converts_display', 20.0, 'faction_to_faction_own'), _e(CAPTIVES, 15.0), _u('depraved_upkeep', -15.0)],
    },
    'druchii_tech_def_2_3_3': {
        'name': 'Bloodwrack Visions',
        'lore': "The Bloodwrack sisters see what others cannot bear to. The Cult has learned to bear it.",
        # 2026-12-16 (author): + Bloodwrack visions (script, human Cult only; see VISIONS_* below)
        'effects': [_u('bloodwrack_ward', 10.0), _u('bloodwrack_upkeep', -10.0),
                    _u('bloodwrack_visions_display', 6.0, 'faction_to_faction_own')],
    },
    # ---------------- Era 4 ----------------
    # 2026-12-16 (author): Era 4 reworked to the Dark Elf tree's format: three lines in every tech and the two empty
    # end-branch slots filled (wh2_main_tech_def_3_2_1: The Velvet Shades, with the Shades' poison; druchii_tech_def_3_3_2:
    # Chosen of the Dark Prince, removed the same day: that spot is CA's Endless Debauchery). Empire of Pleasure: growth -> savanna acclimatisation (build_cult.py 43d, script).
    'druchii_tech_def_3_0_0': {
        'name': 'Empire of Pleasure',
        'lore': ("From the Land of Chill to the sun-baked plains of the south, all of it is the Cult's to enjoy, and the "
                 "Cult has learned to love the heat."),
        'effects': [_e(ALL_INCOME, 10.0), _e(SLAANESH, 1.0), _u('savanna_display', 1.0, 'faction_to_faction_own')],
    },
    'druchii_tech_def_3_1_0': {
        'name': 'The Anointed Host',
        'lore': "The faithful march as one body, and that body knows no shame and no fear.",
        'effects': [_u('faithful_leadership', 5.0), _u('brides_rank', 2.0, _RANK), _u('brides_upkeep', -10.0)],
    },
    'druchii_tech_def_3_1_1': {
        # 2026-12-16 (author): redone (was Mistresses of the Convent: Winds +3 a turn, Slaanesh cooldown -10%, Dark Magic
        # Winds cost -1). Four buffs for the Cult's riders.
        'name': 'Riders of Excess',
        'lore': ("Highborn on reeking Cold Ones, Chaos Knights in the Prince's colours, Pleasureseekers who laugh as they "
                 "ride men down: the Cult's riders chase every sensation at full gallop, and the screams are the sweetest."),
        'effects': [_u('riders_charge', 10.0), _u('riders_melee_attack', 5.0), _u('riders_melee_defence', 5.0),
                    _u('riders_rank', 2.0, _RANK)],
    },
    'druchii_tech_def_3_1_2': {
        'name': 'Perfect Excess',
        'lore': "There is no limit to what the body can bear. The Cult has checked.",
        # 2026-12-16 (author): + ward save for the Maidens and Brides (stacks with the other techs' ward)
        'effects': [_u('devoted_weapon', 10.0), _u('brides_melee_attack', 4.0), _u('brides_ap', 15.0),
                    _u('brides_ward', 6.0)],
    },
    'druchii_tech_def_3_1_3': {
        'name': 'Supreme Indulgence',
        'lore': "The Cult's lords take their pleasures first and their enemies' lives second. Both, thoroughly.",
        # 2026-12-16 (author): + Lord recruit rank
        'effects': [_e(HERO_RANK, 2.0), _e(LORDS_MA, 5.0), _e(LORDS_MD, 5.0), _e(LORD_RANK, 2.0)],
    },
    'druchii_tech_def_3_2_0': {
        'name': 'Palaces of Indulgence',
        'lore': "The Cult's palaces rise in every province, and every one of them turns a profit.",
        # 2026-12-16 (author): no Khaine (CA's temple cost line named the Cult of Khaine): own Pleasure Cult cost effect
        'effects': [_e(LUXURIES, 15.0), _e(ORDER, 2.0), (PLEASURE_TEMPLES_COST, 'faction_to_region_own_unseen', -15.0)],
    },
    'wh2_main_tech_def_3_2_1': {
        'name': 'The Velvet Shades',
        'lore': ("The Cult's Shades learned their craft from Naggaroth's assassins, and their perfumes from the Cult. Their "
                 "blades carry both, and the victims die smiling."),
        'effects': [_u('shades_poison', 1.0),
                    ('druchii_tech_effect_shades_recruit_rank', _RANK, 2.0), _u('shades_melee_attack', 5.0),
                    _e(AMBUSH, 10.0)],   # 2026-12-16 (author): + ambush success chance, every army
    },
    'druchii_tech_def_3_2_2': {
        'name': 'Wealth Beyond Measure',
        'lore': "Gold flows to the Cult like the faithful do: eagerly, and never quite enough.",
        'effects': [_e(TARIFFS, 15.0), _e(PORTS, 10.0), _e(HERO_UPKEEP, -15.0)],
    },
    'druchii_tech_def_3_2_3': {
        'name': 'Daemonic Hosts',
        'lore': "The veil grows thin around the Cult. The Prince's servants step through it gladly.",
        # 2026-12-16 (author): + the Maidens' Possession upgraded (weapon strength while possessed)
        'effects': [_u('daemons_rank', 2.0, _RANK), _u('daemons_leadership', 5.0), _u('daemons_ward', 10.0),
                    (POSSESSION_UPGRADE_EFFECT, 'faction_to_force_own_unseen', 20.0)],
    },
    'druchii_tech_def_3_3_0': {
        'name': "Morathi's Favour",
        'lore': "The Hag Sorceress smiles on her Cult, and the whole of Naggaroth takes note.",
        # 2026-12-16 (author): Dark Elf relations from Slaanesh corruption (as Gilded Invitations; was a flat +15)
        'effects': [_u('favour_display', 10.0, 'faction_to_faction_own'), _e(HERO_CAP, 1.0), _e(LORDS_LD, 10.0)],
    },
    'druchii_tech_def_3_3_1': {
        'name': 'Sorcerous Supremacy',
        'lore': "The Cult's magic flows without pause, and the enemy's wizards are left gasping for the winds.",
        # 2026-12-16 (author): miscast -15% and spell cooldown -10% for the Sorceresses and Morathi (SUPREMACY_BUNDLE),
        # +1 Gate of Slaanesh (was all spells' cooldown -10%, Winds reserve +10, spellcaster XP +25%)
        'effects': [_u('supremacy_miscast_display', -15.0, 'faction_to_faction_own'),
                    _u('supremacy_cooldown_display', -10.0, 'faction_to_faction_own'),
                    (GATE_USES_EFFECT, _FORCE, 1.0)],
    },
    # 2026-12-16 (author): Chosen of the Dark Prince (druchii_tech_def_3_3_2: Chaos Warriors armour +10, melee attack +5,
    # recruit rank +2) removed: its Cult node sat on the same spot as CA's Cult-only Endless Debauchery (tier 11, indent 7).
    'druchii_tech_def_3_3_3': {
        'name': 'Night of a Thousand Pleasures',
        'lore': "On that night, every Druchii city remembers who it truly worships.",
        # 2026-12-16 (author): relations kept; +1 cap per rite for Chaos Warriors and Summoned Daemon Princes (was hero
        # success +10%, Slaanesh corruption +1)
        'effects': [_e(REL_CHAOS, 10.0), _u('night_caps_display', 1.0, 'faction_to_faction_own')],
    },
}

# CA's own Cult-only node Festivals of Ruin, as a 'replace' entry of build_tech_tree.py's CHANGES (new tech on CA's
# node). 2026-12-14 (author): renamed Revels of the Dark Prince; its effects only while the Sacrifice to Slaanesh rite
# lasts (REVELS_BUNDLE, put on by the script): Slaanesh corruption +2 in own provinces and +1 in adjacent ones, and
# leadership +10 and ward save +10% for Druchii Anointed, Anointed Blade Maidens, Brides of Ecstasy, Cultists of
# Slaanesh, Sorceresses, Supreme Sorceresses and Morathi. The tech itself shows them as text lines.
CULT_CHANGES = {
    'wh2_main_tech_def_1_3_3_slaanesh': {
        'replace': [
            (E + 'revels_corruption_display', 'faction_to_faction_own_unseen', 2.0),
            (E + 'revels_adjacent_display', 'faction_to_faction_own_unseen', 1.0),
            (E + 'revels_leadership_display', 'faction_to_faction_own_unseen', 10.0),
            (E + 'revels_ward_display', 'faction_to_faction_own_unseen', 10.0),
        ],
        'name': 'Revels of the Dark Prince',
        'cost': 800,   # 2026-12-15 (author): as the Dark Elf tech on the same spot (CA's Festivals of Ruin: 600)
        'description': "When the Cult offers its great sacrifice, the Dark Prince walks among His chosen. Their fear "
                       "falls away, His gaze turns them from harm, and His touch lingers on every land they hold.",
    },
    # 2026-12-16 (author): CA's Endless Debauchery (Slaanesh corruption +1, Province Capital income +15%) -> the rite's
    # cooldown -5 turns and the Daemonette and Exalted Daemonette caps doubled (Cult pack script). CA's name and lore kept.
    'wh2_main_tech_def_3_3_2_slaanesh': {
        'replace': [
            (RITE_COOLDOWN_EFFECT, 'faction_to_faction_own_unseen', -5.0),
            (E + 'endless_caps_display', 'faction_to_faction_own_unseen', 100.0),
        ],
        'name': 'Endless Debauchery',
        'description': "Every depraved, degenerate, impure licentiousness; everything to excess, for that is the Dark Prince's wish.",
    },
}
ENDLESS_TECH = 'druchii_tech_def_3_3_2_slaanesh'   # the replace key (as REVELS_TECH)
NIGHT_TECH = 'druchii_tech_cult_def_3_3_3'
SUPREMACY_TECH = 'druchii_tech_cult_def_3_3_1'
SUPREMACY_BUNDLE = 'druchii_tech_bundle_cult_supremacy'
SUPREMACY_EFFECTS = [(E + 'supremacy_miscast', -15.0), (E + 'supremacy_cooldown', -10.0)]   # force_to_force_own
# Morathi's Favour (2026-12-16, author): Gilded Invitations' relations for the Dark Elf factions (not the Cult, its
# separatists, rebels, quest-battle, invasion or Dark Mirror factions). Own effects and bundles, same script.
FAVOUR_TECH = 'druchii_tech_cult_def_3_3_0'
FAVOUR_DEF_FACTIONS = [
    'wh2_dlc10_def_blood_voyage', 'wh2_dlc11_def_the_blessed_dread', 'wh2_dlc11_def_the_blessed_dread_separatists',
    'wh2_main_def_bleak_holds', 'wh2_main_def_blood_hall_coven', 'wh2_main_def_clar_karond', 'wh2_main_def_cult_of_excess',
    'wh2_main_def_dark_elves', 'wh2_main_def_deadwood_sentinels', 'wh2_main_def_drackla_coven', 'wh2_main_def_ghrond',
    'wh2_main_def_hag_graef', 'wh2_main_def_hag_graef_separatists', 'wh2_main_def_har_ganeth',
    'wh2_main_def_har_ganeth_separatists', 'wh2_main_def_karond_kar', 'wh2_main_def_naggarond',
    'wh2_main_def_naggarond_separatists', 'wh2_main_def_scourge_of_khaine', 'wh2_main_def_ssildra_tor',
    'wh2_main_def_the_forgebound', 'wh2_twa03_def_rakarth', 'wh2_twa03_def_rakarth_separatists',
]
FAVOUR_EFFECT_PREFIX = E + 'favour_'                       # + Dark Elf faction key; on the Cult
FAVOUR_REVERSE_EFFECT = E + 'favoured_by_cult'             # on each Dark Elf faction
FAVOUR_BUNDLE = 'druchii_tech_bundle_cult_favour'
FAVOUR_REVERSE_BUNDLE = 'druchii_tech_bundle_cult_favoured'


# Icons (author 2026-12-17: "fix the icons where needed"). The Cult techs inherited the icon of the generic Dark Elf
# tech on the same spot (Khaine, Black Arks, Kharibdyss...). Each Cult tech of Eras 1-4 gets an icon matching its
# name and effects, mostly CA's Slaanesh tech icons (wh3_main_tech_sla_* / wh3_dlc27_tech_sla_*), each used once in
# the Cult's tree. Kept: the era gates and the Dark Elf icons that already fit. Keyed on the Cult tech key.
C = 'druchii_tech_cult_def_'
SM, SD = 'wh3_main_tech_sla_', 'wh3_dlc27_tech_sla_'
CULT_ICONS = {
    C + '0_1_0': SM + '1_4',                                  # Dark Coven's Allure: a worshipper, arms raised
    C + '0_2_0': 'wh2_def_tech_continuous_slave_supply',      # Merchants of Flesh: slaves in a line
    C + '0_3_0': SM + '1_1',                                  # Rites of Indulgence: dancing revellers
    C + '0_1_1': SM + '2_1',                                  # Draughts of Delirious Delights: a figure in heady smoke
    C + '0_1_2': SD + 'inquisitive_servants',                 # Initiates of the Coven: a young Devotee
    C + '0_2_1': SM + '2_5',                                  # Silks and Perfumes: a silk banner with an orb
    C + '0_2_2': 'wh2_def_tech_piracy_charters',              # Caravans of Excess: the trade ship
    C + '0_2_3': SD + 'madness_and_mutation',                 # Sorcerous Experiments: Spawn
    C + '0_3_1': SD + 'eternal_agony',                        # Whispers in the Dark: a wraith-like whisperer
    C + '0_3_2': SD + 'instinctive_reactions',                # The Sorceress's Pupils: a young Sorceress
    C + '0_3_3': 'wh2_def_tech_broken_by_lashes',             # Chains of Velvet: chains
    C + '1_1_0': SD + 'masterful_beguilement',                # Blades of Ecstasy: a blade dancer
    C + '1_2_0': 'wh2_def_tech_purge_the_weak',               # Pleasure Markets: the coin purse
    C + '1_3_0': SD + 'deviant_authority',                    # Secrets of the Convent: a sealed scroll
    C + '1_1_3': SD + 'incessant_dance',                      # Frenzied Throng: a frenzied melee
    C + '1_2_1': SM + '5_2',                                  # Daemonic Courtesans: a Daemonette
    C + '1_2_3': SD + 'yearning_to_obey',                     # Thralls of Desire: a crawling thrall
    C + '1_3_1': 'wh2_def_tech_masters_of_murder',            # Silken Daggers: the assassin's dagger
    C + '1_3_2': SM + '1_2',                                  # Gilded Invitations: a masquerade mask
    'druchii_tech_def_1_3_3_slaanesh': SM + '2_6',            # Revels of the Dark Prince: Keeper of Secrets (was Khaine's)
    C + '2_1_0': SD + 'changing_the_feet',                    # Processions of Pleasure: dancing feet
    C + '2_2_0': 'wh3_dlc27_tech_nor_slavemasters',           # Fleshmarket Connections: a slaver with his whip
    C + '2_3_0': SM + '3_4',                                  # Seductive Diplomacy: a painted face
    C + '2_1_1': SD + 'staunch_fighters2',                    # Ecstatic Numbness: a golden mask
    C + '2_1_2': SD + 'lethal_seduction',                     # Chaos-Touched Champions: a Chaos Warrior
    C + '2_2_1': SM + '4_1',                                  # Eyes Among Partners: the all-seeing orb
    C + '2_2_2': SD + 'seekers_of_pain_and_pleasure',         # Seekers' Chase: a Steed of Slaanesh
    C + '2_3_1': SD + 'the_princes_protection',               # Mantles of the Coven: a hand holding sorcery
    C + '2_3_2': SM + '4_4',                                  # Converts of the Battlefield: converted warriors
    C + '2_3_3': SM + '4_3',                                  # Bloodwrack Visions: a serpent-bodied seeress
    C + '3_1_0': SD + 'feats_of_cruelty',                     # The Anointed Host: a crowned Anointed
    C + '3_2_0': SM + '1_6',                                  # Palaces of Indulgence: the pleasure palace
    C + '3_3_0': SD + '5_1',                                  # Morathi's Favour: the Hag Queen
    C + '3_1_1': SD + 'riders_of_hell',                       # Riders of Excess: a rider
    C + '3_1_2': SD + 'mortal_acolytes',                      # Perfect Excess: a perfect blade
    C + '3_1_3': SM + '4_2',                                  # Supreme Indulgence: an ecstatic champion
    C + '3_2_1': 'wh2_def_tech_a_life_of_dread',              # The Velvet Shades: a hooded Shade
    C + '3_2_2': SM + '6_1',                                  # Wealth Beyond Measure: the golden sigil
    C + '3_2_3': SM + '6_6',                                  # Daemonic Hosts: a Daemonette with blade
    C + '3_3_1': SM + '6_4',                                  # Sorcerous Supremacy: a moon-orb of power
    'druchii_tech_def_3_3_2_slaanesh': SM + '1_3',            # Endless Debauchery: a many-armed daemon
    C + '3_3_3': SM + '6_3',                                  # Night of a Thousand Pleasures: a dark rapture
}
