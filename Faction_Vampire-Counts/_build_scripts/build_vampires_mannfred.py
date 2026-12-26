"""Write Vampires_Mannfred_MOD's DB tables and loc file into a pack source folder (Mannfred von Carstein himself).

Set up 2026-12-26 (author). Lord changes (innate skill, unique skills, items, stats) go here, faction changes go in
Vampires_Drakenhof-Conclave_MOD. The checks below stop the build if a game patch renames or shares one of the vanilla
keys. Vanilla values: docs/MANNFRED_RESEARCH.md.

Lord effects (author 2026-12-26). His innate node points at his own copy of "Dark Acolyte" (the clean-copy method of
build_chaos_sigvald.py; CA's skill is left untouched). CA's speed and upkeep lines for Grave Guard and Black Knights also
cover Drakenhof Templars, with CA's values; the other two lines are unchanged. New campaigns only: a saved Mannfred keeps
the skill he started with.

Usage: build_vampires_mannfred.py <pack source folder>   (keep script/: hand-written Lua)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Vampires_Mannfred_MOD'
db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


SUBTYPE = 'wh_main_vmp_mannfred_von_carstein'
UNIT = 'wh_main_vmp_cha_mannfred_von_carstein_0'
INNATE_SKILL = 'wh_main_skill_innate_vmp_mannfred_von_carstein'   # "Dark Acolyte"
INNATE_NODE = 'wh_main_skill_node_vmp_mannfred_innate_01'
ITEMS = ['wh_main_anc_armour_armour_of_templehof', 'wh_main_anc_weapon_sword_of_unholy_power']

assert any(r['key'] == SUBTYPE for r in table(db, 'agent_subtypes_tables')), SUBTYPE
assert any(r['key'] == UNIT for r in table(db, 'land_units_tables')), UNIT
# The innate skill must stay on this one node: changing it must never reach another lord.
nodes = [r['key'] for r in table(db, 'character_skill_nodes_tables') if r['character_skill_key'] == INNATE_SKILL]
assert nodes == [INNATE_NODE], nodes
assert set(ITEMS) <= {r['key'] for r in table(db, 'ancillaries_tables')}, ITEMS


def one(table_name, **match):
    rows = [r for r in table(db, table_name) if all(r[k] == v for k, v in match.items())]
    assert len(rows) == 1, (table_name, match, len(rows))
    return rows[0]


# --------------------------------------------------------------------------
# His own innate skill (clean copy): the Grave Guard and Black Knights lines also cover Drakenhof Templars
# --------------------------------------------------------------------------
NEW_INNATE = 'vampires_mannfred_skill_innate_dark_acolyte'          # key must match vampires_mannfred.lua
SKILL_EFFECTS = 'character_skill_level_to_effects_junctions_tables'
TEMPLARS = 'wh3_dlc29_vmp_cav_drakenhof_templars'
VANILLA_SET = 'wh3_dlc29_vmp_black_knights_grave_guards'
# CA's effect -> (the mod's copy, its bonus value, its text)
REPLACED = {
    'wh3_dlc29_effect_force_stat_speed_vmp_black_knights_grave_guards': (
        'vampires_mannfred_effect_speed_guard_knights_templars', 'mod_land_movement_battle',
        'Speed: %+n% for Grave Guard, Black Knights and Drakenhof Templars units'),
    'wh_main_effect_tech_upkeep_reduction_black_knights_grave_guard': (
        'vampires_mannfred_effect_upkeep_guard_knights_templars', 'upkeep_mod',
        'Upkeep: %+n% for Grave Guard, Black Knights and Drakenhof Templars units'),
}

skill = one('character_skills_tables', key=INNATE_SKILL)
add('character_skills_tables', **dict(skill, key=NEW_INNATE))
loc[f'character_skills_localised_name_{NEW_INNATE}'] = skill['localised_name']
loc[f'character_skills_localised_description_{NEW_INNATE}'] = skill['localised_description']
add('character_skill_nodes_tables', **dict(one('character_skill_nodes_tables', key=INNATE_NODE),
                                           character_skill_key=NEW_INNATE))

# Each line keeps exactly the units CA's own line covers, plus the Templars. The two differ: Verek's Reavers get CA's
# upkeep line but not the speed line.
bonus_rows = table(db, 'effect_bonus_value_ids_unit_sets_tables')
set_rows = table(db, 'unit_set_to_unit_junctions_tables')
set_template = one('unit_sets_tables', key=VANILLA_SET)
one('main_units_tables', unit=TEMPLARS)

innate_rows = [r for r in table(db, SKILL_EFFECTS) if r['character_skill_key'] == INNATE_SKILL]
assert len(innate_rows) == 4 and set(REPLACED) <= {r['effect_key'] for r in innate_rows}, innate_rows
for r in innate_rows:
    if r['effect_key'] not in REPLACED:
        add(SKILL_EFFECTS, **dict(r, character_skill_key=NEW_INNATE))
        continue
    effect, bonus, text = REPLACED[r['effect_key']]
    add('effects_tables', **dict(one('effects_tables', effect=r['effect_key']), effect=effect))
    vanilla = [b for b in bonus_rows if b['effect'] == r['effect_key']]
    assert vanilla and {b['bonus_value_id'] for b in vanilla} == {bonus}, vanilla
    members = [m for m in set_rows if m['unit_set'] in {b['unit_set'] for b in vanilla}]
    units = {m['unit_record'] for m in members}
    assert '' not in units and not any(m['exclude'] for m in members), members
    assert TEMPLARS not in units, 'CA added the Templars to its own line'
    unit_set = effect.replace('_effect_', '_units_')
    add('unit_sets_tables', **dict(set_template, key=unit_set))
    for unit in sorted(units | {TEMPLARS}):
        add('unit_set_to_unit_junctions_tables', **dict(members[0], unit_record=unit, unit_set=unit_set))
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=bonus, effect=effect, unit_set=unit_set)
    add(SKILL_EFFECTS, **dict(r, character_skill_key=NEW_INNATE, effect_key=effect))
    loc[f'effects_description_{effect}'] = text

if not out_tables and not loc:
    print('mannfred: vanilla keys OK, no data changes yet, nothing written')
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
print('mannfred:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
