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
S = 'druchii_tech_set_'
UNIT_SETS = {
    S + 'bleakswords': BLEAKSWORDS, S + 'dreadspears': DREADSPEARS, S + 'darkshards': DARKSHARDS,
    S + 'dark_riders': DARK_RIDERS,
    S + 'dark_riders_crossbows': ['wh2_main_def_cav_dark_riders_2', 'wh2_dlc10_def_cav_raven_heralds_ror_0'],
    S + 'watchtower': BLEAKSWORDS + DREADSPEARS + DARKSHARDS + DARK_RIDERS + BOLT_THROWERS,
    S + 'nagarythe': DREADSPEARS + DARKSHARDS + BLEAKSWORDS + CORSAIRS,
    S + 'corsairs': CORSAIRS,
    S + 'harpies_kharibdyss': HARPIES_KHARIBDYSS,
}
# New effects: key -> (CA template effect (icon, priority, category), kind, bonus value or attribute, unit set, text).
# kind 'set' = effect_bonus_value_ids_unit_sets; 'attribute' = unit_set_unit_attribute_junctions + enable.
E = 'druchii_tech_effect_'
NEW_EFFECTS = {
    E + 'bleakswords_bonus_vs_infantry': ('wh2_dlc10_effect_force_stat_bonus_vs_infantry_witchelves_executioners', 'set',
                                          'damage_vs_infantry', S + 'bleakswords', 'Bonus vs Infantry: %+n for Bleakswords units'),
    E + 'watchtower_leadership': ('wh2_main_effect_force_stat_leadership_def_militia_corsair_darkrider', 'set', 'morale',
                                  S + 'watchtower', 'Leadership: %+n for Bleakswords, Dreadspears, Darkshards, Dark Riders and Reaper Bolt Thrower units'),
    E + 'bleakswords_melee_defence': ('wh2_main_effect_force_stat_melee_defence_def_blackguard', 'set', 'melee_defence_mod',
                                      S + 'bleakswords', 'Melee defence: %+n for Bleakswords units'),
    # v2 (author): the Dreadspears' extra leadership +5 -> Bonus vs Large +4 (v6: physical resistance +5% removed).
    E + 'dreadspears_bonus_vs_large': ('wh3_main_effect_force_stat_bonus_vs_large_ksl_streltsi', 'set', 'damage_vs_large_entities',
                                       S + 'dreadspears', 'Bonus vs Large: %+n for Dreadspears units'),
    E + 'dreadspears_charge_defence': ('wh2_dlc16_effect_unit_enable_attribute_expert_charge_defence_eternal_guard', 'attribute',
                                       'charge_defense', S + 'dreadspears', 'Attribute: Expert Charge Defence for Dreadspears units'),
    # v6 (author): Darkshards range +10% (was reload); Dark Riders (Repeater Crossbows) + Raven Heralds reload (was charge +15%).
    E + 'darkshards_range': ('wh2_main_effect_force_stat_range_def_darkshards_shades_darkrider_corsair', 'set', 'range_mod',
                             S + 'darkshards', 'Range: %+n% for Darkshards units'),
    E + 'dark_riders_crossbows_reload': ('wh2_main_effect_force_stat_reload_time_reduction_def_darkrider_shade', 'set', 'reload',
                                         S + 'dark_riders_crossbows', 'Reload time reduction: %+n% for Dark Riders (Repeater Crossbows) units'),
    E + 'dark_riders_speed': ('wh2_main_effect_force_stat_speed_def_shades_darkriders', 'set', 'mod_land_movement_battle',
                              S + 'dark_riders', 'Speed: %+n% for Dark Riders units'),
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
    # Choose or Die! (v6, author): Hushalta, CA's army casualty replenishment under its own name.
    E + 'hushalta_replenishment': ('wh_main_effect_force_all_campaign_replenishment_rate', 'basic', 'replenishment_percentage_bonus',
                                   None, "Hushalta (\"Mother's Milk\"): casualty replenishment rate %+n%"),
}

# Bundles and slave factor for the script (Battle as Business). The Black Ark bundle is applied by the script to each
# Black Ark army (force type SEA_LOCKED_HORDE, as Naggarond's Glorious Torment) and refreshed every turn.
BLACK_ARK_CAPTIVES_BUNDLE = 'druchii_tech_bundle_black_ark_captives'
RAIDING_FACTOR = 'druchii_tech_battle_as_business_raiding'

# --------------------------------------------------------------------------
# The author's changes
# --------------------------------------------------------------------------
FORCE = 'faction_to_force_own_unseen'   # CA's scope for every unit effect in this tree
CHANGES = {
    'wh2_main_tech_def_0_0_0': {                        # Choose or Die!: vanilla slave income +3% + Hushalta
        'set': {(E + 'hushalta_replenishment', 'faction_to_character_own_unseen'): 2.0},   # CA's tech scope for it
    },
    # Era 1 Military (author 2026-11-30)
    'wh2_main_tech_def_0_1_0': {                        # Driven by Vengeance: vanilla + Bleakswords Bonus vs Infantry +8
        'set': {(E + 'bleakswords_bonus_vs_infantry', FORCE): 8.0},
    },
    'wh2_main_tech_def_0_1_1': {                        # Marching to War -> Northern Watchtower Duty
        'replace': [
            (E + 'watchtower_leadership', FORCE, 5.0),
            (E + 'bleakswords_melee_defence', FORCE, 3.0),
            (E + 'dreadspears_charge_defence', FORCE, 1.0),
            (E + 'dreadspears_bonus_vs_large', FORCE, 4.0),
            (E + 'darkshards_range', FORCE, 10.0),
            (E + 'dark_riders_speed', FORCE, 10.0),
            (E + 'dark_riders_crossbows_reload', FORCE, 10.0),
        ],
        'name': 'Northern Watchtower Duty',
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
        'description': ("To the Druchii, war is commerce: every battle is fought for its spoils, and the finest spoils "
                        "walk. The Black Arks return from every raid with their holds full of captives."),
    },
    'wh2_main_tech_def_0_2_1': {                        # Chartered Piracy: vanilla + Corsairs AP missile +10%
        'set': {('wh2_main_effect_force_stat_ap_missile_damage_black_ark_corsairs', FORCE): 10.0},
    },
    'wh2_main_tech_def_0_2_2': {                        # Naval Training: vanilla + Seasoned Raiders (Corsairs Vanguard)
        'set': {(E + 'corsairs_vanguard', FORCE): 1.0},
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
    'wh2_main_tech_def_0_3_0': {                        # Founded on Tyranny: vanilla growth +10 + public order +1
        'set': {('wh_main_effect_public_order_tech', 'faction_to_province_own_unseen'): 1.0},
    },
    'wh2_main_tech_def_0_3_1': {                        # Revel in Suffering: vanilla growth +15 + diktats cost -5%
        # CA's diktat (slave action) cost effect; its buildings use region scopes, so faction -> own regions here.
        'set': {('wh3_main_pooled_resource_slave_action_cost_mod', 'faction_to_region_own_unseen'): -5.0},
    },
    'wh2_main_tech_def_0_3_3': {                        # Exploit Feuds -> Vigil of the Witch King
        'replace': [(f'wh3_main_effect_corruption_{god}_technology', 'faction_to_province_own', -1.0)
                    for god in ('chaos', 'khorne', 'nurgle', 'tzeentch', 'skaven')],   # Slaanesh left alone
        'name': 'Vigil of the Witch King',
        'description': ("From the watchtowers of the north to the deepest catacombs of the cities, the Witch King's servants "
                        "hunt down the cults of the Ruinous Powers and the ratkin that gnaw beneath. Only the worship of "
                        "Slaanesh, whom many Druchii secretly adore, escapes their notice."),
    },
    'wh2_main_tech_def_0_1_2': {                        # Martial Society -> Legacy of Nagarythe (v3, author)
        'replace': [
            (E + 'nagarythe_recruit_rank', 'faction_to_character_own_unseen', 2.0),   # CA's scope for recruit rank
            (E + 'nagarythe_xp_gain', FORCE, 20.0),
            (E + 'nagarythe_vigour', FORCE, 15.0),
        ],
        'name': 'Legacy of Nagarythe',
        'description': ("Nagarythe was the warrior-realm of Ulthuan, where every child learned the spear before the plough. "
                        "Its exiles carried that law across the sea: in Naggaroth every Druchii is a soldier from birth, "
                        "and the regiments of the cities march to war already hardened by a lifetime of drill."),
    },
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
for set_key, members in UNIT_SETS.items():
    missing = [u for u in members if u not in units]
    assert not missing, (set_key, missing)
    add('unit_sets_tables', key=set_key, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
        max_unit_exp_level_inclusive=-1, special_category='')
    for u in members:
        add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
            unit_record=u, unit_set=set_key)
for effect, (template, kind, bonus, unit_set, text) in NEW_EFFECTS.items():
    assert kind in ('text', 'basic') or unit_set in UNIT_SETS, (effect, unit_set)
    add('effects_tables', **dict(fx[template], effect=effect))
    loc[f'effects_description_{effect}'] = text
    if kind == 'text':
        continue
    if kind == 'basic':
        add('effect_bonus_value_basic_junction_tables', effect=effect, bonus_value_id=bonus)
        continue
    if kind == 'set':
        add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=bonus, effect=effect, unit_set=unit_set)
    else:
        add('unit_set_unit_attribute_junctions_tables', key=effect, unit_attribute=bonus, unit_set=unit_set)
        add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=effect,
            unit_set_attribute=effect)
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
add('pooled_resource_factors_tables', key=RAIDING_FACTOR, is_hidden=False)
add('pooled_resource_factor_junctions_tables', unique_id=f'def_slaves_{RAIDING_FACTOR}', factor=RAIDING_FACTOR,
    resource='def_slaves', minimum=0, maximum=2147483647, specific_faction_set='', sort_order=0)
for sign in ('positive', 'negative'):
    loc[f'pooled_resource_factors_display_name_{sign}_{RAIDING_FACTOR}'] = 'Raiding (Battle as Business)'
assert 'force_to_force_own' in {r['key'] for r in table(db, 'campaign_effect_scopes_tables')}
known_scopes = {r['key'] for r in table(db, 'campaign_effect_scopes_tables')}
taken_index = {r['unique_index'] for r in techs.values()}

for tech in CHANGES:
    assert tech in nodes, ('not a Dark Elf tech', tech)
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
        for effect, scope, value in change['replace']:
            add('technology_effects_junction_tables', technology=new, effect=effect, effect_scope=scope, value=float(value))
        node_row(tech, technology_key=new, **({'research_points_required': cost} if cost else {}))
    else:
        for (effect, scope), value in change.get('set', {}).items():
            add('technology_effects_junction_tables', technology=tech, effect=effect, effect_scope=scope, value=float(value))
        if cost:
            node_row(tech, research_points_required=cost)
        if change.get('name') or change.get('description'):
            print('NOTE: name/description of', tech, 'kept vanilla (set mode keeps the vanilla key)')

for gate, new in gates.items():
    copy_tech(gate, new)
    for e in effects.get(gate, []):
        add('technology_effects_junction_tables', **dict(e, technology=new))
    for req in requires[gate]:
        add('technology_required_technology_junctions_tables', technology=new, required_technology=replaced.get(req, req))
    node_row(gate, technology_key=new)
# A replaced tech that is itself a gate keeps its requirements (remapped).
for tech, new in replaced.items():
    for req in requires.get(tech, []):
        add('technology_required_technology_junctions_tables', technology=new, required_technology=replaced.get(req, req))

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
if not out_tables:
    print('tech tree: no changes yet (CHANGES is empty), nothing written')
    sys.exit(0)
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
