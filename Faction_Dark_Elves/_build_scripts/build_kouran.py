"""Write Druchii_Kouran_MOD's DB tables, loc file and portrait settings into a pack source folder.

Kouran Darkhand, Captain of the Black Guard (author 2026-12-06, first version, untested): a unique hero for Malekith's
faction (wh2_main_def_naggarond), a copy of CA's Master (wh2_dlc14_def_master: same model, agent type "champion", hero
actions) on foot only. The script (script/campaign/mod/druchii_kouran.lua, v2) brings him the first time Naggarond
takes the Altar of Ultimate Darkness or one of its lords beats a legendary lord (CA's defeated-trait event), next to
that army, names him, gives him his two items and shows a large lore popup. He is never in the recruitment pool
(cap 1, auto_generate off, no recruitment unlock), like CA's unique heroes (Henri le Massif, Taoyan).

Starting set (the author picks the rest from the options in docs/HANDOFF.md):
- stats: melee attack 75 (Tyrion's), melee defence 55 and leadership 80 (Tyrion's -5); v6: hit points Caradryan's +10%,
  armour 100, own halberd (damage 400), Contempt and Perfect Vigour; v8: upkeep 0 (Caradryan's);
- one art set (the Master's _03 since v7; _02 in v6, _01 before), so he always looks the same;
- tree: the Master's, with
    row 0: the four mount skills -> Captain of the Black Guard, The Tower of Grief, No Retreat, Gutter-Brawler;
           Immortality from the start (his own copy of the node, point given on creation);
    row 1: Noble-Born Ruler -> A Commoner's Command (bigger leadership aura); Sycophantic Schemer -> Iron Rule (public
           order +2, corruption -2, his province); Weakness Abhorred and the Martial Name of Power kept;
    row 6: the random innate traits -> one fixed innate, The Witch King's Chosen (Morathi's Dark Manipulator effect: lords
           in his region gain loyalty);
- items: CA's Crimson Death (the Black Guard captains' halberd) and the Armour of Grief (new, his only).

Copy rules as in build_cult_characters.py (copy_character): rows naming one of his keys are copied with the keys renamed
in key/reference columns only; tables that define something are copied only for his own keys; weapons are never renamed.

Usage: build_kouran.py <pack source folder>
"""
import os, pickle, re, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twpack
twpack.round = lambda x, n=None: x      # exact F32 values in copies
from twpack import Pack, DATA, SCHEMA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Kouran_MOD'
FACTION = 'wh2_main_def_naggarond'
SELF, ARMY = 'character_to_character_own', 'character_to_force_own'

db = Pack(DATA + r'\db.pack')
ui_pack = Pack(DATA + r'\ui.pack')
loc_vanilla = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loc_en.pkl'), 'rb'))
out_tables, loc = {}, {}
_cache = {}


def T(name):
    if name not in _cache:
        _cache[name] = table(db, name)
    return _cache[name]


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def drop_rows(table_name, pred):
    out_tables[table_name] = [r for r in out_tables.get(table_name, []) if not pred(r)]


def new_key(text, taken):
    k = zlib.crc32(text.encode()) & 0x7fffffff
    while k in taken:
        k = (k + 1) & 0x7fffffff
    taken.add(k)
    return k


_schema_txt = open(SCHEMA, encoding='utf-8').read()
_linked = {}


def linked_columns(t):
    """Key and reference columns of a table (the only ones renamed in a copy)."""
    if t not in _linked:
        ver = table_version(db, t)
        m = re.search(r'^        "%s": \[\n(.*?)^        \],' % t, _schema_txt, re.S | re.M)
        vm = next(x for x in re.finditer(r'version: (\d+),\s*fields: \[(.*?)\n                \],', m.group(1), re.S)
                  if int(x.group(1)) == ver)
        _linked[t] = {fm.group(1) for fm in re.finditer(r'\(\s*name: "(\w+)",(.*?)\n                    \)', vm.group(2), re.S)
                      if 'is_key: true' in fm.group(2) or 'is_reference: Some' in fm.group(2)}
    return _linked[t]


# --------------------------------------------------------------------------
# 1. The copy of the Master (foot unit _0 only, art set _01 only)
# --------------------------------------------------------------------------
MASTER, KOURAN = 'wh2_dlc14_def_master', 'druchii_kouran_darkhand'
UNIT_V, UNIT = 'wh2_dlc14_def_cha_master_0', 'druchii_kouran_def_cha_kouran_0'
ART_V, ART = 'wh2_dlc14_art_set_def_master_03', 'druchii_kouran_art_set_def_kouran_01'   # v7 (author 2026-12-07): _03 to look at; was _02, _01
SET_V, SET = 'wh2_dlc14_skill_node_set_def_master', 'druchii_kouran_skill_node_set_def_kouran'
_mu = next(r for r in T('main_units_tables') if r['unit'] == UNIT_V)
M = {MASTER: KOURAN, UNIT_V: UNIT, _mu['land_unit']: UNIT, ART_V: ART, SET_V: SET}
for i in T('character_skill_node_set_items_tables'):
    if i['set'] == SET_V and i['item'].startswith('wh2_dlc14_skill_node_def_master'):
        M[i['item']] = i['item'].replace('wh2_dlc14_skill_node_def_master', 'druchii_kouran_skill_node_def_kouran')
assert len(set(M.values())) == len(M) - (0 if _mu['land_unit'] == UNIT_V else 1), M

COPY_TABLES = [
    'agent_subtypes_tables', 'agent_subtype_set_items_tables', 'campaign_agent_subtype_factorial_effect_junctions_tables',
    'ancillaries_included_agent_subtypes_tables', 'campaign_character_art_sets_tables', 'campaign_character_arts_tables',
    'character_skill_node_sets_tables', 'main_units_tables', 'land_units_tables', 'land_units_to_unit_abilites_junctions_tables',
    'unit_variants_tables', 'ui_unit_bullet_point_unit_overrides_tables', 'unit_banner_unit_height_offsets_tables',
    'campaign_map_attrition_unit_immunities_tables', 'unit_set_to_unit_junctions_tables', 'unit_to_unit_list_junctions_tables',
    'units_to_groupings_military_permissions_tables', 'land_units_to_battle_personalities_junctions_tables',
    'unit_attributes_groups_tables', 'unit_attributes_to_groups_junctions_tables',
    'battle_currency_units_cost_values_tables', 'cdir_military_generator_unit_qualities_tables',
    'character_skill_nodes_tables', 'character_skill_node_set_items_tables', 'character_skill_node_links_tables',
    'character_skill_nodes_skill_locks_tables', 'character_skill_node_ancillary_locks_tables',
]
# Not copied: the recruitment unlock (effect_bonus_value_agent_subtype_junctions: nothing unlocks him), permissions (one
# row below), DLC ownership rows (crash, see build_cult_characters.py).
OWN_KEY = {'agent_subtypes_tables': 'key', 'main_units_tables': 'unit', 'land_units_tables': 'key',
           'character_skill_nodes_tables': 'key', 'character_skill_node_sets_tables': 'key',
           'campaign_character_art_sets_tables': 'art_set_id', 'unit_attributes_groups_tables': 'group_name'}
INT_IDS = {'campaign_agent_subtype_factorial_effect_junctions_tables': 'key', 'campaign_character_arts_tables': 'id'}
taken_ids = {t: {r[c] for r in T(t)} for t, c in INT_IDS.items()}
for t in COPY_TABLES:
    for r in T(t):
        if t == 'character_skill_node_set_items_tables':
            hit = r['set'] == SET_V
        elif t == 'campaign_character_arts_tables':
            hit = r['art_set_id'] in M
        else:
            hit = any(isinstance(v, str) and v in M for v in r.values())
        if not hit or (t in OWN_KEY and r[OWN_KEY[t]] not in M):
            continue
        if t == 'unit_set_to_unit_junctions_tables' and r['unit_set'] in M:
            continue
        linked = linked_columns(t)
        row = {k: (M.get(v, v) if isinstance(v, str) and k in linked else v) for k, v in r.items()}
        if t == 'land_units_tables':
            for col in ('primary_melee_weapon', 'primary_missile_weapon'):   # never renamed (CRASH 12)
                row[col] = r[col]
        if t in INT_IDS:
            row[INT_IDS[t]] = new_key(f'{KOURAN}_{r[INT_IDS[t]]}', taken_ids[t])
        add(t, **row)

# Unique: cap 1, never generated for the recruitment pool; permitted for Malekith's faction only.
for r in out_tables['agent_subtypes_tables']:
    # v7 (author 2026-12-07): he uses up a Master slot (the champion cap; the Master is the Dark Elves' only champion).
    r.update(cap=1, auto_generate=False, contributes_to_agent_cap=True)
add('faction_agent_permitted_subtypes_tables', agent='champion', faction=FACTION, subtype=KOURAN, mod_disabled=False)
# Stats (author 2026-12-06): melee attack = Tyrion's (75), melee defence and leadership 5 below Tyrion's (55, 80), hit
# points +10% over the Master's.
TYRION = next(r for r in T('land_units_tables') if r['key'] == 'wh2_main_hef_cha_tyrion_0')
assert (TYRION['melee_attack'], TYRION['melee_defence'], TYRION['morale']) == (75, 60, 85), TYRION
for r in out_tables['land_units_tables']:
    r['melee_attack'] = TYRION['melee_attack']
    r['melee_defence'] = TYRION['melee_defence'] - 5
    r['morale'] = TYRION['morale'] - 5
    r['bonus_hit_points'] = round(r['bonus_hit_points'] * 1.1)
# v6 (author 2026-12-07): hit points = Caradryan's with his Fuelled by Flame skill (+10%); armour 90 -> 100 (CA's
# plate_100); his own halberd (a copy of the Master's) with damage 360 -> 400, base/armour-piercing ratio kept.
CARADRYAN = next(r for r in T('land_units_tables') if r['key'] == 'wh3_dlc27_hef_cha_caradryan')
KOURAN_ARMOUR = 'wh2_main_plate_100'
assert any(a['key'] == KOURAN_ARMOUR and a['armour_value'] == 100 for a in T('unit_armour_types_tables'))
KOURAN_WEAPON, KOURAN_DAMAGE = 'druchii_kouran_halberd', 400
_mw = next(r for r in T('melee_weapons_tables') if r['key'] == 'wh2_dlc14_def_master_halberd')
assert (_mw['damage'], _mw['ap_damage']) == (145, 215), _mw
_base = round(KOURAN_DAMAGE * _mw['damage'] / (_mw['damage'] + _mw['ap_damage']))
add('melee_weapons_tables', **dict(_mw, key=KOURAN_WEAPON, damage=_base, ap_damage=KOURAN_DAMAGE - _base))
for r in out_tables['land_units_tables']:
    assert r['armour'] == 'wh2_main_plate_90' and r['primary_melee_weapon'] == _mw['key'], r
    r['bonus_hit_points'] = round(CARADRYAN['bonus_hit_points'] * 1.1)
    r['armour'] = KOURAN_ARMOUR
    r['primary_melee_weapon'] = KOURAN_WEAPON
_weapons = {r['key'] for r in T('melee_weapons_tables')} | {r['key'] for r in out_tables['melee_weapons_tables']}
assert all(r['primary_melee_weapon'] in _weapons for r in out_tables['land_units_tables'])
# v8 (author 2026-12-08): no upkeep, as Caradryan (CA's legendary heroes have upkeep 0). Recruitment cost stays the
# Master's.
_CARADRYAN_MU = next(r for r in T('main_units_tables') if r['unit'] == 'wh3_dlc27_hef_cha_caradryan')
assert _CARADRYAN_MU['upkeep_cost'] == 0, _CARADRYAN_MU
for r in out_tables['main_units_tables']:
    r['upkeep_cost'] = _CARADRYAN_MU['upkeep_cost']

# Loc: every vanilla entry of a copied key, then his own names.
for k, v in loc_vanilla.items():
    for old in sorted(M, key=len, reverse=True):
        if k.endswith('_' + old):
            loc[k[:-len(old)] + M[old]] = v
            break
loc[f'agent_subtypes_onscreen_name_override_{KOURAN}'] = 'Captain of the Black Guard'
loc[f'agent_subtypes_description_text_override_{KOURAN}'] = (
    'Born in the gutters of Naggarond, Kouran rose to command the Black Guard over the corpses of his predecessors. '
    'Utterly loyal to the Witch King, he holds the line where nobles break, and hunts treachery with a bloodhound\'s '
    'instinct.')
loc[f'land_units_onscreen_name_{UNIT}'] = 'Kouran Darkhand'
loc[f'character_skill_node_sets_enc_title_{SET}'] = "Kouran's Skills"

# --------------------------------------------------------------------------
# 2. Skills
# --------------------------------------------------------------------------
NODES = {r['key']: r for r in out_tables['character_skill_nodes_tables']}
NODES_V = {r['key']: r for r in T('character_skill_nodes_tables')}
SKILL_TEMPLATE = next(r for r in T('character_skills_tables') if r['key'] == 'wh2_dlc14_skill_def_master_unique_noble_born')
DETAIL_TEMPLATE = next(r for r in T('character_skill_level_details_tables') if r['skill_key'] == SKILL_TEMPLATE['key'])
INNATE_TEMPLATE = next(r for r in T('character_skills_tables') if r['key'] == 'wh2_main_skill_innate_def_morathi')
INNATE_DETAIL = None      # CA's innate traits (Morathi's Dark Manipulator) have no level-details row
_effects = {r['effect'] for r in T('effects_tables')}


def new_skill(key, name, description, image, effects, rank=0, innate=False):
    base, detail = (INNATE_TEMPLATE, INNATE_DETAIL) if innate else (SKILL_TEMPLATE, DETAIL_TEMPLATE)
    add('character_skills_tables', **dict(base, key=key, localised_name=name, localised_description=description,
                                          image_path=image, unlocked_at_rank=rank))
    if detail:
        add('character_skill_level_details_tables', **dict(detail, skill_key=key, unlocked_at_rank=rank))
    for effect, scope, value in effects:
        assert effect in _effects or effect.startswith('druchii_kouran_'), effect
        add('character_skill_level_to_effects_junctions_tables', character_skill_key=key, effect_key=effect,
            effect_scope=scope, level=1, value=float(value))
    loc[f'character_skills_localised_name_{key}'] = name
    loc[f'character_skills_localised_description_{key}'] = description


def set_node_skill(node_key, skill):
    NODES[node_key]['character_skill_key'] = skill


def remove_nodes(keys):
    drop_rows('character_skill_nodes_tables', lambda r: r['key'] in keys)
    drop_rows('character_skill_node_set_items_tables', lambda r: r['set'] == SET and r['item'] in keys)
    drop_rows('character_skill_node_links_tables', lambda r: r['parent_key'] in keys or r['child_key'] in keys)
    drop_rows('character_skill_nodes_skill_locks_tables', lambda r: r['character_skill_node'] in keys)
    drop_rows('character_skill_node_ancillary_locks_tables', lambda r: r['character_skill_node'] in keys)


def own_node(vanilla_node, skill, **changes):
    """His own copy of a node his tree shares with CA's Master (e.g. Immortality), with another skill or settings."""
    key = f'{SET}__{vanilla_node}'
    add('character_skill_nodes_tables', **dict(NODES_V[vanilla_node], key=key, character_skill_key=skill, **changes))
    for r in out_tables['character_skill_node_set_items_tables']:
        if r['set'] == SET and r['item'] == vanilla_node:
            r['item'] = key
    for r in T('character_skill_node_links_tables'):
        assert vanilla_node not in (r['parent_key'], r['child_key']), r     # none for the nodes used here
    return key


_taken_ability_ids = {r['unique_id'] for r in T('unit_special_abilities_tables')}


def copy_passive(template, key, name, tooltip, enable_effect, enable_template, stats=(), attributes=(), icon=None,
                 copy_flags=False):
    """A new passive ability from a CA template (its range and targets kept; with copy_flags its invalid-target flags
    too; its stat and attribute rows replaced by `stats` [(stat, value)] and `attributes` [attribute]), switched on by
    its own effect."""
    ability = next(r for r in T('unit_abilities_tables') if r['key'] == template)
    special = next(r for r in T('unit_special_abilities_tables') if r['key'] == template)
    link = next(r for r in T('special_ability_to_special_ability_phase_junctions_tables') if r['special_ability'] == template)
    phase = next(r for r in T('special_ability_phases_tables') if r['id'] == link['phase'])
    add('unit_abilities_tables', **dict(ability, key=key, requires_effect_enabling=True, icon_name=icon or ability['icon_name']))
    add('unit_special_abilities_tables', **dict(special, key=key, unique_id=new_key(key, _taken_ability_ids)))
    add('special_ability_phases_tables', **dict(phase, id=key))
    add('special_ability_to_special_ability_phase_junctions_tables', **dict(link, special_ability=key, phase=key))
    for r in T('special_ability_to_invalid_target_flags_tables'):
        if copy_flags and r['special_ability'] == template:
            add('special_ability_to_invalid_target_flags_tables', **dict(r, special_ability=key))
    for stat, value in stats:
        add('special_ability_phase_stat_effects_tables', phase=key, stat=stat, value=float(value), how='add')
    for attribute in attributes:
        add('special_ability_phase_attribute_effects_tables', phase=key, attribute=attribute, attribute_type='positive')
    loc[f'unit_abilities_onscreen_name_{key}'] = name
    loc[f'unit_abilities_tooltip_text_{key}'] = tooltip
    loc[f'special_ability_phases_onscreen_name_{key}'] = ''
    add('effects_tables', **dict(next(r for r in T('effects_tables') if r['effect'] == enable_template), effect=enable_effect))
    loc[f'effects_description_{enable_effect}'] = f'Passive ability: "{name}"'
    add('effect_bonus_value_unit_ability_junctions_tables', effect=enable_effect, bonus_value_id='enable', unit_ability=key)


BLAZING_BODY, BLAZING_BODY_EFFECT = 'wh3_dlc23_unit_passive_blazing_body', 'wh3_dlc27_effect_ability_enable_blazing_body'
# Black Guard aura (author 2026-12-06): Charge Defence against all for Black Guard near him. Template: CA's "Dark Renown"
# (Drazhoath's lord passive, 55 m aura, own unit included) which only affects units with the Contempt attribute
# (invalid-target flag unit_is_not_contempt). Among Dark Elves only the Black Guard have Contempt (Druchii_Units_MOD).
BG_AURA, BG_AURA_EFFECT = 'druchii_kouran_passive_captains_wall', 'druchii_kouran_effect_enable_captains_wall'
copy_passive('wh3_dlc23_lord_passive_dark_renown', BG_AURA, "The Captain's Wall",
             'Black Guard near their captain set their halberds and do not give a step.', BG_AURA_EFFECT,
             'wh3_dlc23_effect_ability_enable_dark_renown', attributes=['charge_defense'], copy_flags=True)
loc[f'unit_abilities_tooltip_text_{BG_AURA}'] += ' Charge Defence against all for Black Guard of Naggarond units nearby.'
# No Retreat (author 2026-12-06, replaces the Hold the Line! skill): Unbreakable for Black Guard near him, the same
# Contempt-only aura as The Captain's Wall.
NO_RETREAT, NO_RETREAT_EFFECT = 'druchii_kouran_passive_no_retreat', 'druchii_kouran_effect_enable_no_retreat'
copy_passive('wh3_dlc23_lord_passive_dark_renown', NO_RETREAT, 'No Retreat',
             'Where the captain stands, the Black Guard stand. None of them has ever been seen to run.', NO_RETREAT_EFFECT,
             'wh3_dlc23_effect_ability_enable_dark_renown', attributes=['unbreakable'], copy_flags=True)
loc[f'unit_abilities_tooltip_text_{NO_RETREAT}'] += ' Unbreakable for Black Guard of Naggarond units nearby.'
# Gutter-Brawler (author 2026-12-06): melee damage reflection +10 on its own passive, stacking with the Armour of Grief's.
BRAWLER, BRAWLER_EFFECT = 'druchii_kouran_passive_gutter_brawler', 'druchii_kouran_effect_enable_gutter_brawler'
copy_passive(BLAZING_BODY, BRAWLER, 'Gutter-Brawler',
             'A fist, a rock, an underling: whoever closes with Kouran pays for it.', BRAWLER_EFFECT, BLAZING_BODY_EFFECT,
             stats=[('stat_damage_reflection', 10)])

# Row 0: the mount skills become Black Guard / battle-line skills (same tiers). (v3, author 2026-12-06: the Black Guard
# melee defence / weapon strength moved from Captain to The Tower of Grief; Captain gives Murderous Mastery, Hold the Line!
# and the Black Guard aura; the old Hold the Line! node became No Retreat (v4);
# Gutter-Brawler is melee damage reflection.)
MOUNT_SKILLS = {
    'wh2_dlc14_skill_def_master_mount_dark_steed': (
        'druchii_kouran_skill_captain_of_the_black_guard', 'Captain of the Black Guard',
        'Seventeen challengers for his post now adorn the gates of the Tower of Grief. The Black Guard know what '
        'their captain expects of them.', 'character_morale.png',
        [('wh3_dlc25_effect_ability_enable_murderous_mastery', SELF, 1),
         ('wh_main_effect_ability_enable_hold_the_line', SELF, 1),
         (BG_AURA_EFFECT, SELF, 1)]),
    'wh2_dlc14_skill_def_master_mount_cold_one': (
        'druchii_kouran_skill_tower_of_grief', 'The Tower of Grief',
        'The warriors of the Tower of Grief once piled the dead of Tor Anroc into a rune of Khaine. Their enemies '
        'have not forgotten.', 'character_armour.png',
        [('wh2_main_effect_force_stat_melee_defence_def_blackguard', ARMY, 6),
         ('wh2_main_effect_force_stat_weapon_strength_def_blackguard', ARMY, 10)]),
    'wh2_dlc14_skill_def_master_mount_cold_one_chariot': (     # v4: No Retreat (was Hold the Line!, key kept)
        'druchii_kouran_skill_hold_the_line', 'No Retreat',
        '"Drown them in their own blood! For Naggarond! For Malekith!"', 'character_morale.png',
        [(NO_RETREAT_EFFECT, SELF, 1)]),
    'wh2_dlc14_skill_def_master_mount_dark_pegasus': (
        'druchii_kouran_skill_gutter_brawler', 'Gutter-Brawler',
        'To Kouran everything is a weapon: a blade, a rock, a fist, an underling. It matters not how the enemy dies, '
        'only that he is dead.', 'character_melee_attack.png',
        [(BRAWLER_EFFECT, SELF, 1)]),
}
_mount_nodes = {k: n for k, n in NODES.items() if n['character_skill_key'] in MOUNT_SKILLS}
assert len(_mount_nodes) == 4, sorted(_mount_nodes)
for k, n in _mount_nodes.items():
    key, name, desc, image, effects = MOUNT_SKILLS[n['character_skill_key']]
    new_skill(key, name, desc, image, effects)
    set_node_skill(k, key)
# Rank requirements (v7, author 2026-12-07; Caradryan's unique skills unlock at 3/5/7/9/11/13).
SKILL_RANKS = {
    'druchii_kouran_skill_tower_of_grief': 3,
    'druchii_kouran_skill_captain_of_the_black_guard': 5,
    # 2026-12-16 (author: compare with the Master): his unique row as the Master's 3/5/7/9 (Noble-Born, Sycophantic
    # Schemer, Weakness Abhorred, Martial Name of Power): Commoner's Command 3 (template), Iron Rule 5 (was 3), Weakness
    # Abhorred 7 (CA's), Only the Strongest 9 (was 5)
    'druchii_kouran_skill_iron_rule': 5,
    'druchii_kouran_skill_only_the_strongest': 9,
    'druchii_kouran_skill_gutter_brawler': 7,
    'druchii_kouran_skill_hold_the_line': 11,          # No Retreat
}
# Row 1: two of the Master's unique skills become Kouran's.
UNIQUE = {
    'wh2_dlc14_skill_def_master_unique_noble_born': (
        'druchii_kouran_skill_commoners_command', "A Commoner's Command",
        'Nobles mistake his plain speech for a dull wit. The Black Guard know better, and hold where their captain '
        'stands.', 'character_morale.png',
        [('wh_main_effect_character_stat_aura_leadership_effect', SELF, 6),
         ('wh_main_effect_character_stat_leadership_aura_size', SELF, 75)]),
    'wh2_dlc14_skill_def_master_unique_sycophantic_schemer': (
        'druchii_kouran_skill_iron_rule', 'Iron Rule',
        'Plotters are hauled before the Witch King\'s council or vanish into the night. Under the regent\'s eye, '
        'order holds and taint is burned out.', 'character_public_order.png',
        # author 2026-12-06: +2 / -2, his own province only
        [('wh_main_effect_public_order_characters', 'character_to_province_own', 2),
         ('wh3_main_effect_corruption_reduction_characters', 'character_to_province_own', -2)]),
}
_unique_nodes = {k: n for k, n in NODES.items() if n['character_skill_key'] in UNIQUE}
assert len(_unique_nodes) == 2, sorted(_unique_nodes)
for k, n in _unique_nodes.items():
    key, name, desc, image, effects = UNIQUE[n['character_skill_key']]
    new_skill(key, name, desc, image, effects, rank=DETAIL_TEMPLATE['unlocked_at_rank'])
    set_node_skill(k, key)
# Row 6: one fixed innate instead of the random traits (as Morathi's: indent 6, tier 0, point on creation, hidden node).
_innate_nodes = {k for k, n in NODES.items() if n['indent'] == 6}
assert len(_innate_nodes) == 16, len(_innate_nodes)
remove_nodes(_innate_nodes)
INNATE = 'druchii_kouran_skill_innate_witch_kings_chosen'
new_skill(INNATE, "The Witch King's Chosen",
          '"There is no power that can stand before the burning rage of the Witch King\'s chosen!"', 'trait_dark_elves.png',
          [('wh2_main_effect_character_mod_loyalty_regional', 'character_to_character_regionwide_local_region', 2)],
          innate=True)
_morathi_node = next(r for r in T('character_skill_nodes_tables') if r['character_skill_key'] == INNATE_TEMPLATE['key'])
INNATE_NODE = 'druchii_kouran_skill_node_def_kouran_innate'
add('character_skill_nodes_tables', **dict(_morathi_node, key=INNATE_NODE, character_skill_key=INNATE))
add('character_skill_node_set_items_tables', set=SET, item=INNATE_NODE, mod_disabled=False)
# Immortality from the start: his own copy of the shared node with the point given on creation.
own_node('wh3_dlc24_skill_generic_immortality_hero', 'wh2_main_skill_all_immortality_hero', points_on_creation=1)
# Row 1, Martial Name of Power -> "Only the Strongest are Worthy" (author 2026-12-06): Black Guard in his army gain
# experience 20% faster (bonus value xp_gain_rate_mod on CA's def_blackguard unit set, as CA's Nurgle monster effect).
WORTHY = 'druchii_kouran_skill_only_the_strongest'
WORTHY_EFFECT = 'druchii_kouran_effect_xp_gain_black_guard'
assert [r['unit_record'] for r in T('unit_set_to_unit_junctions_tables') if r['unit_set'] == 'def_blackguard'] == \
    ['wh2_main_def_inf_black_guard_0']
add('effects_tables', **dict(next(r for r in T('effects_tables') if r['effect'] == 'wh2_dlc25_effect_xp_gain_rate_nur_monsters'),
                             effect=WORTHY_EFFECT))
add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id='xp_gain_rate_mod', effect=WORTHY_EFFECT, unit_set='def_blackguard')
loc[f'effects_description_{WORTHY_EFFECT}'] = 'Unit experience gain: %+n% for Black Guard of Naggarond units'
new_skill(WORTHY, 'Only the Strongest are Worthy',
          'The Black Guard take only the best, and the Tower of Grief makes them better still, or buries them.',
          'character_morale.png', [(WORTHY_EFFECT, ARMY, 20)])
_names = [k for k, n in NODES.items() if n['character_skill_key'] == 'wh2_main_skill_def_names_of_power_1']
_shared = [i['item'] for i in out_tables['character_skill_node_set_items_tables']
           if i['set'] == SET and NODES_V.get(i['item'], {}).get('character_skill_key') == 'wh2_main_skill_def_names_of_power_1']
assert len(_names) + len(_shared) == 1, (_names, _shared)
if _names:
    set_node_skill(_names[0], WORTHY)
else:
    own_node(_shared[0], WORTHY)

for _t in ('character_skills_tables', 'character_skill_level_details_tables'):
    _col = 'key' if _t == 'character_skills_tables' else 'skill_key'
    _hit = [r for r in out_tables[_t] if r[_col] in SKILL_RANKS]
    assert len(_hit) == len(SKILL_RANKS), (_t, len(_hit))
    for r in _hit:
        r['unlocked_at_rank'] = SKILL_RANKS[r[_col]]

# Charge Defence against all for Kouran himself (author 2026-12-06): his own attribute group (a copy of the Master's)
# swaps Charge Defence vs Large for it.
_group = out_tables['land_units_tables'][0]['attribute_group']
_rows = [r for r in out_tables['unit_attributes_to_groups_junctions_tables'] if r['attribute_group'] == _group]
assert any(r['attribute'] == 'charge_defense_vs_large' for r in _rows), _rows
for r in _rows:
    if r['attribute'] == 'charge_defense_vs_large':
        r['attribute'] = 'charge_defense'
# v6 (author 2026-12-07): Contempt (so his own No Retreat and Captain's Wall auras cover him too) and Perfect Vigour
# (CA's attribute key fatigue_immune, as Caradryan's Fuelled by Flame gives).
assert not any(r['attribute'] in ('contempt', 'fatigue_immune') for r in _rows), _rows
for attribute in ('contempt', 'fatigue_immune'):
    add('unit_attributes_to_groups_junctions_tables', **dict(_rows[0], attribute=attribute))

# --------------------------------------------------------------------------
# 3. Items: Crimson Death is CA's (wh2_main_anc_weapon_crimson_death, given by the script); one new one, his only
#    (a copy of the Armour of Midnight row: not transferable, whitelisted to his subtype).
# --------------------------------------------------------------------------
_midnight = next(r for r in T('ancillaries_tables') if r['key'] == 'wh2_main_anc_armour_armour_of_midnight')
_types = {r['type'] for r in T('ancillary_types_tables')}   # the item's icon
ARMOUR_OF_GRIEF = 'druchii_kouran_anc_armour_armour_of_grief'


def new_item(key, category, type_key, name, colour, effects):
    assert type_key in _types, type_key
    add('ancillaries_tables', **dict(_midnight, key=key, category=category, type=type_key))
    add('ancillary_info_tables', ancillary=key)
    add('ancillaries_included_agent_subtypes_tables', agent_subtype=KOURAN, ancillary=key)
    for effect, scope, value in effects:
        add('ancillary_to_effects_tables', ancillary=key, effect=effect, effect_scope=scope, value=float(value))
    loc[f'ancillaries_onscreen_name_{key}'] = name
    loc[f'ancillaries_colour_text_{key}'] = colour
    loc[f'ancillaries_explanation_text_{key}'] = ''


# Armour of Grief: armour, and attackers suffer (damage reflection, CA's Blazing Body passive as Malekith's armour).
PAIN = 'druchii_kouran_passive_paralysing_pain'
PAIN_EFFECT = 'druchii_kouran_effect_enable_paralysing_pain'
new_item(ARMOUR_OF_GRIEF, 'armour', _midnight['type'], 'Armour of Grief',
         'First worn by Arnaetbron, a veteran of the Sundering. Its black steel shifts like oil with the souls of '
         'sacrifices, and whoever strikes its wearer must endure a shock of paralysing pain.',
         [('wh_main_effect_character_stat_armour', SELF, 15), (PAIN_EFFECT, SELF, 1)])
copy_passive(BLAZING_BODY, PAIN, 'Paralysing Pain', 'The trapped souls in the Armour of Grief lash out at whoever strikes its wearer.',
             PAIN_EFFECT, BLAZING_BODY_EFFECT, stats=[('stat_damage_reflection', 10)])
# (The Blade of Ensorcelled Iron, an enchanted item with melee attack +10, was dropped by the author on 2026-12-06.)

# --------------------------------------------------------------------------
# 4. Portrait settings for his art set (v4 format, the Master's _01 entry, id renamed)
# --------------------------------------------------------------------------
def ps_entries(b):
    o = [8]
    def u8():
        o[0] += 1; return b[o[0] - 1]
    def u32():
        o[0] += 4; return struct.unpack_from('<I', b, o[0] - 4)[0]
    def st():
        n = struct.unpack_from('<H', b, o[0])[0]; o[0] += 2 + n; return b[o[0] - n:o[0]].decode()
    assert struct.unpack_from('<I', b, 0)[0] == 4
    out = []
    for _ in range(struct.unpack_from('<I', b, 4)[0]):
        start = o[0]
        key = st(); o[0] += 20; st()
        if u8():
            o[0] += 20; st()
        for _ in range(u32()):
            for _ in range(5):
                st()
        out.append((key, b[start:o[0]]))
    assert o[0] == len(b)
    return out


for kind in ('portholes', 'units'):
    new = [struct.pack('<H', len(ART)) + ART.encode() + blob[2 + len(ART_V):]
           for key, blob in ps_entries(ui_pack.read(f'ui/portraits/{kind}/portrait_settings__.bin')) if key == ART_V]
    assert len(new) == 1, (kind, len(new))
    path = os.path.join(root, 'ui', 'portraits', kind, 'portrait_settings__druchii_kouran.bin')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(struct.pack('<II', 4, len(new)) + b''.join(new))

# --------------------------------------------------------------------------
# Arrival popups (v5, author 2026-12-06: he no longer starts on the map; the script brings him when Naggarond takes
# the Altar of Ultimate Darkness or beats a legendary lord). Large incidents (CA's is_large_incident layout, as
# wh3_cp1_cth_khrone_invasion_tigers) with the Dark Elf faction picture, payload-less like the Har Ganeth popup.
# --------------------------------------------------------------------------
_large = next(r for r in T('incidents_tables') if r['key'] == 'wh3_cp1_cth_khrone_invasion_tigers')
assert _large['is_large_incident']
KOURAN_STORY = (
    "Kouran Darkhand was born to nothing. An orphan of Naggarond's gutters, he fought for scraps in its alleys until "
    "the Black Guard took him in, a commoner among the sons of noble houses. Within a decade he was a Tower Master, and "
    "every step he climbed after that was paid for by the one above him: the first strangled with his own hair, the "
    "next thrown from the east wall of the Black Tower.\n\n"
    "He has carried the Witch King's wars to the Empire, to Bretonnia and to distant Ind. On the night of the Bloody "
    "Dawn he led the Black Guard through the streets of Tor Anroc, birthplace of the hated Bel Shanaar, and heaped the "
    "dead before its palace in the shape of a rune of Khaine. The corpses of seventeen men who wanted his post now hang "
    "on the gates of the Tower of Grief.\n\n"
    "Nobles take his plain speech for a dull mind. Few live to make that mistake twice: traitors are dragged before the "
    "Witch King's council, or simply vanish into the night. When the throne stood empty and eight dreadlords fought "
    "over it, Kouran sealed them in one room and told them that only one would leave it; and if that one were him, he "
    "would hold the throne for its rightful master.\n\n"
    "He wants no crown and serves no house. He serves Malekith alone.")
for key, opening in (
        ('druchii_kouran_incident_arrives_altar',
         'The Altar of Ultimate Darkness has fallen to Naggarond. The Witch King has taken note, and to the army that '
         'took it he sends the one servant he trusts above all others: the Captain of his Black Guard.'),
        ('druchii_kouran_incident_arrives_victory',
         "A great champion of the enemy has fallen before a host of Naggarond. The Witch King has taken note, and to "
         'the army that won the day he sends the one servant he trusts above all others: the Captain of his Black '
         'Guard.')):
    # v7 (author 2026-12-07): 'faction' showed Witch Elves; 'epithets' is a lone armoured Dark Elf warrior.
    add('incidents_tables', **dict(_large, key=key, ui_image='epithets'))
    loc[f'incidents_localised_title_{key}'] = 'Kouran Darkhand, Captain of the Black Guard'
    loc[f'incidents_localised_description_{key}'] = (
        opening + '\n\n' + KOURAN_STORY + '\n\nKouran Darkhand has joined your forces.')
    loc[f'incidents_button_text_{key}'] = 'For the Witch King!'

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
# Both Black Guard auras keep CA's Contempt-only flag (and nothing else has one).
_flagged = sorted(r['special_ability'] for r in out_tables['special_ability_to_invalid_target_flags_tables'])
assert _flagged == sorted([BG_AURA, NO_RETREAT]), _flagged
for table_name, rows in out_tables.items():
    if not rows:
        continue
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))
d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('kouran data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
