"""Write Chaos_Sigvald_MOD's DB tables and loc file into a pack source folder (Sigvald the Magnificent himself).

Set up 2026-12-26 (author). The split follows Malekith and Malus: lord changes (innate skill, unique skills, items,
stats) go here, faction changes go in Chaos_Decadent-Host_MOD. The checks below stop the build if a game patch renames or
shares one of the vanilla keys. Vanilla values: docs/SIGVALD_RESEARCH.md.

Lord effects (author 2026-12-26). His innate node points at his own copy of "Supreme Vanity" (the clean-copy method of
build_lizardmen_hexoatl.py, confirmed there; CA's skill is left untouched), which holds:
1. Speed +6 (flat) for every non-daemonic Slaanesh unit of his roster, instead of CA's +15% for marked infantry. The game
   has no flat speed bonus (CA's unit-set bonus and ability phases are all percentages), so units are grouped by base
   speed and each group gets the whole percentage that comes to +6: 18% for Chaos Warriors (33), 6% for Hellstriders
   (100). Base speeds are read from the game data on every build. The group effects are hidden (priority 0, no icon, as
   CA does on innate skills); one text-only line shows the "+6".
2. Campaign movement range +10% for his army (CA's effect, scope general_to_force_own so the line ends in "(Lord's army)").
3. CA's Sweet Sorrow and Slaanesh corruption +4, unchanged.
New campaigns only: a saved Sigvald keeps the skill he started with.

Usage: build_chaos_sigvald.py <pack source folder>   (keep script/: hand-written Lua)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Chaos_Sigvald_MOD'
db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


SUBTYPE = 'wh_dlc01_chs_prince_sigvald'
UNIT = 'wh_dlc01_chs_cha_prince_sigvald_the_magnificent'
INNATE_SKILL = 'wh_main_skill_innate_chs_prince_sigvald_the_magnificent'   # "Supreme Vanity"
INNATE_NODE = 'wh_main_skill_node_chs_sigvald_innate_01'
ITEMS = ['wh_main_anc_armour_auric_armour', 'wh_main_anc_weapon_sliverslash']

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
# His own innate skill (clean copy)
# --------------------------------------------------------------------------
NEW_INNATE = 'chaos_sigvald_skill_innate_supreme_vanity'            # key must match chaos_sigvald.lua
OLD_SPEED = 'wh3_dlc20_effect_movement_speed_slaanesh_mortal_infantry'
SKILL_EFFECTS = 'character_skill_level_to_effects_junctions_tables'

skill = one('character_skills_tables', key=INNATE_SKILL)
add('character_skills_tables', **dict(skill, key=NEW_INNATE))
loc[f'character_skills_localised_name_{NEW_INNATE}'] = skill['localised_name']
loc[f'character_skills_localised_description_{NEW_INNATE}'] = skill['localised_description']
add('character_skill_nodes_tables', **dict(one('character_skill_nodes_tables', key=INNATE_NODE),
                                           character_skill_key=NEW_INNATE))
innate_rows = [r for r in table(db, SKILL_EFFECTS) if r['character_skill_key'] == INNATE_SKILL]
assert len(innate_rows) == 3, innate_rows
speed_row = next(r for r in innate_rows if r['effect_key'] == OLD_SPEED)
assert speed_row['value'] == 15.0, speed_row
for r in innate_rows:
    if r is not speed_row:
        add(SKILL_EFFECTS, **dict(r, character_skill_key=NEW_INNATE))

# --------------------------------------------------------------------------
# 1. Speed +6 for non-daemonic Slaanesh units
# --------------------------------------------------------------------------
SPEED = 6
ROSTER = 'wh3_dlc20_group_chs_azazel'                               # his military group, shared with Azazel
EXTRA_UNITS = {'wh_pro04_chs_inf_chaos_warriors_ror_0'}             # Mirror Guard: his RoR, had CA's bonus too
assert one('factions_tables', key='wh3_dlc20_chs_sigvald')['military_group'] == ROSTER

attributes = {}
for r in table(db, 'unit_attributes_to_groups_junctions_tables'):
    attributes.setdefault(r['attribute_group'], set()).add(r['attribute'])
main_units = {r['unit']: r for r in table(db, 'main_units_tables')}
land_units = {r['key']: r for r in table(db, 'land_units_tables')}
entities = {r['key']: r for r in table(db, 'battle_entities_tables')}
mounts = {r['key']: r for r in table(db, 'mounts_tables')}
roster = {r['unit'] for r in table(db, 'units_to_groupings_military_permissions_tables')
          if r['military_group'] == ROSTER} | EXTRA_UNITS

groups = {}                                                         # percentage -> [(unit, base speed)]
for unit in sorted(roster):
    row = main_units[unit]
    land = land_units[row['land_unit']]
    attrs = attributes.get(land['attribute_group'], set())
    if row['caste'] in ('lord', 'hero') or 'mark_slaanesh' not in attrs or 'daemonic' in attrs:
        continue
    entity = mounts[land['mount']]['entity'] if land['mount'] else land['man_entity']
    base = round(entities[entity]['run_speed'] * 10)                # the speed on the unit card
    percent = round(100 * SPEED / base)
    assert round(base * percent / 100) == SPEED, (unit, base, percent)
    groups.setdefault(percent, []).append((unit, base))
vanilla_set = {r['unit_record'] for r in table(db, 'unit_set_to_unit_junctions_tables')
               if r['unit_set'] == 'sla_mortal_infantry'}
covered = {u for units in groups.values() for u, _ in units}
assert vanilla_set <= covered, vanilla_set - covered                # nobody loses the bonus

set_template = one('unit_sets_tables', key='sla_mortal_infantry')
member_template = next(r for r in table(db, 'unit_set_to_unit_junctions_tables') if r['unit_set'] == 'sla_mortal_infantry')
speed_effect = one('effects_tables', effect=OLD_SPEED)
for percent, units in sorted(groups.items()):
    key = f'chaos_sigvald_speed_{percent}'
    effect = f'chaos_sigvald_effect_speed_{percent}_hidden'
    add('unit_sets_tables', **dict(set_template, key=key))
    for unit, _ in units:
        add('unit_set_to_unit_junctions_tables', **dict(member_template, unit_record=unit, unit_set=key))
    add('effects_tables', **dict(speed_effect, effect=effect, icon='', icon_negative='', priority=0))
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id='mod_land_movement_battle', effect=effect, unit_set=key)
    add(SKILL_EFFECTS, **dict(speed_row, character_skill_key=NEW_INNATE, effect_key=effect, value=float(percent),
                              effect_scope='general_to_force_own_unseen'))
    loc[f'effects_description_{effect}'] = ''
    print(f'speed +{percent}%:', ', '.join(f'{u} {b}' for u, b in units))

SPEED_TEXT = 'chaos_sigvald_effect_speed_text'
add('effects_tables', **dict(speed_effect, effect=SPEED_TEXT))
add(SKILL_EFFECTS, **dict(speed_row, character_skill_key=NEW_INNATE, effect_key=SPEED_TEXT, value=float(SPEED)))
loc[f'effects_description_{SPEED_TEXT}'] = 'Speed: %+n for non-daemonic Slaanesh units'

# --------------------------------------------------------------------------
# 2. Campaign movement range +10%
# --------------------------------------------------------------------------
MOVEMENT = 'wh_main_effect_force_all_campaign_movement_range'
one('effects_tables', effect=MOVEMENT)
add(SKILL_EFFECTS, **dict(speed_row, character_skill_key=NEW_INNATE, effect_key=MOVEMENT, value=10.0,
                          effect_scope='general_to_force_own'))   # shows "(Lord's army)" (author); CA's ..._unseen shows no suffix

if not out_tables and not loc:
    print('sigvald: vanilla keys OK, no data changes yet, nothing written')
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
print('sigvald:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
