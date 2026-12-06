"""Write Druchii_Buildings_MOD's DB tables into a pack source folder.

Druchii_Buildings_MOD (author, 2026-12-06): changes to Dark Elf buildings, for every Dark Elf faction that uses the
vanilla chains. The Cult of Pleasure builds its own copies of some chains (druchii_cult_*, in build_cult.py); those
are not touched here.

Vanilla rows are overridden by key and re-copied from the game data on each build (rebuild after CA patches). Rows
can't be deleted: an effect that goes away is overridden with value 0 (untested whether the building tooltip then
shows "+0" or hides the line).

  1. Dread Manse (wh2_main_def_coldones_1, settlement building):
     - needs a tier 3 settlement instead of tier 4 (building_levels.primary_slot_building_building_level_requirement
       4 -> 3); cost (5000) and build time (5 turns) unchanged. Its upgrade, the Palace of Dread Knights, stays at
       tier 5.
     - public order +3 -> +2 (the "control" line).
     - recruitment slot +1 in the province removed (value 0).
     The Black Ark versions (wh2_dlc11_horde_def_aristocracy_1, wh3_main_horde_def_lokhir_aristocracy_1) are other
     buildings and stay as they are.
  2. Tower of Dark Sorcery (wh2_main_def_sorcery_2, settlement): needs tier 4 instead of 5 (the Sorceress' Abode below
     it stays at tier 3).
  3. Towers of the Black Guard (wh2_main_special_naggarond_blackguard, Naggarond's landmark): Black Guard upkeep -10%
     (was -5%) for every army of the faction.
  4. Harpy Roost (wh2_main_def_beasts_1, tier 3) becomes the Manticore Caves: new name and lore line, and it recruits
     Feral Manticores (a new units-allowed row; they stay at the two levels above as before).
  5. Harpies move to the Torture Posts chain (wh2_main_def_order_1-3: Torture Posts tier 2, Fighting Pits, Arena) and
     leave the beasts chain. Each level of a chain must list every unit it recruits, and the beasts chain has six
     Harpy rows (two per level); building_units_allowed is keyed on its `key` column alone, so those six vanilla rows
     are re-pointed (same key, new building), two to each Torture Posts level. Every faction using the vanilla
     chains gets this, the Cult too (it uses the vanilla Torture Posts; its beasts chain is its own copy).
     The Black Arks' Harpy Cages are other buildings and stay as they are.
  6. Towers of the Black Guard also raise the Black Guard faction cap (6, set in Druchii_Units_MOD) to 20 for the
     owning faction (unit_cap +14).

Usage: build_buildings.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Buildings_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


levels = {r['level_name']: r for r in table(db, 'building_levels_tables')}
effects = table(db, 'building_effects_junction_tables')


def level(building, **changes):
    """Override a vanilla building_levels row (same key) with `changes`."""
    add('building_levels_tables', **dict(levels[building], **changes))


def effect(building, effect_key, value):
    """Override the vanilla building_effects_junction row of `building` + `effect_key` (exactly one) with `value`."""
    rows = [r for r in effects if r['building'] == building and r['effect'] == effect_key]
    assert len(rows) == 1, (building, effect_key, rows)
    add('building_effects_junction_tables', **dict(rows[0], value=float(value)))


# 1. Dread Manse ------------------------------------------------------------------------------------------------------
MANSE = 'wh2_main_def_coldones_1'
assert levels[MANSE]['primary_slot_building_building_level_requirement'] == 4, levels[MANSE]
level(MANSE, primary_slot_building_building_level_requirement=3)
effect(MANSE, 'wh_main_effect_public_order_base', 2)
effect(MANSE, 'wh_main_effect_unit_recruitment_points', 0)

# 2. Tower of Dark Sorcery -------------------------------------------------------------------------------------------
TOWER = 'wh2_main_def_sorcery_2'
assert levels[TOWER]['primary_slot_building_building_level_requirement'] == 5, levels[TOWER]
level(TOWER, primary_slot_building_building_level_requirement=4)

# 3. Towers of the Black Guard ----------------------------------------------------------------------------------------
effect('wh2_main_special_naggarond_blackguard', 'wh2_main_effect_building_upkeep_reduction_def_blackguard', -10)

# 4. Harpy Roost -> Manticore Caves -----------------------------------------------------------------------------------
CAVES, MANTICORE, HARPIES = 'wh2_main_def_beasts_1', 'wh2_dlc10_def_mon_feral_manticore_0', 'wh2_main_def_inf_harpies'
units = table(db, 'building_units_allowed_tables')
used_keys = {u['key'] for u in units}
loc[f'building_culture_variants_name_{CAVES}'] = 'Manticore Caves'
loc[f'building_short_description_texts_short_description_{CAVES}'] = (
    'Taken wild from the Blackspine Mountains, Manticores are starved and goaded in the caves beneath the city. '
    'None is ever truly tamed; the beastmasters only teach it whom to hate.')
template = next(u for u in units if u['building'] == 'wh2_main_def_beasts_2' and u['unit'] == MANTICORE)
MANTICORE_KEY = 1991206401              # own key for the new row (checked unused)
assert MANTICORE_KEY not in used_keys
assert not any(u['building'] == CAVES and u['unit'] == MANTICORE for u in units)
add('building_units_allowed_tables', **dict(template, building=CAVES, key=MANTICORE_KEY))

# 5. Harpies to the Torture Posts chain -------------------------------------------------------------------------------
harpy_rows = sorted((u for u in units if u['unit'] == HARPIES and u['building'].startswith('wh2_main_def_beasts_')),
                    key=lambda u: (u['building'], u['key']))
assert len(harpy_rows) == 6 and all(u['faction'] == '' for u in harpy_rows), harpy_rows
ORDER = ['wh2_main_def_order_1', 'wh2_main_def_order_2', 'wh2_main_def_order_3']
assert all(b in levels for b in ORDER) and not any(u['building'] in ORDER and u['unit'] == HARPIES for u in units)
for i, u in enumerate(harpy_rows):
    add('building_units_allowed_tables', **dict(u, building=ORDER[i // 2]))

# 6. Black Guard faction cap (author 2026-12-06) ---------------------------------------------------------------------
# Druchii_Units_MOD caps Black Guard of Naggarond at 6 per faction (main_units.campaign_cap; they recruit from tier 3 now,
# the Dread Manse). The Towers of the Black Guard raise that to 20 for the faction owning Naggarond: a unit_cap effect
# (+14) on the unit record, scope building_to_faction_own as CA's Mistwalker field HQs (same value when damaged).
BG_CAP = 'druchii_buildings_effect_unit_cap_black_guard'
BLACK_GUARD = 'wh2_main_def_inf_black_guard_0'
assert any(r['unit'] == BLACK_GUARD for r in table(db, 'main_units_tables'))
add('effects_tables', effect=BG_CAP, icon='unit_capacity.png', priority=2, icon_negative='unit_capacity.png',
    category='campaign', is_positive_value_good=True)
add('effect_bonus_value_unit_record_junctions_tables', bonus_value_id='unit_cap', effect=BG_CAP, unit_record_key=BLACK_GUARD)
add('building_effects_junction_tables', building='wh2_main_special_naggarond_blackguard', effect=BG_CAP,
    effect_scope='building_to_faction_own', value=14.0, value_damaged=14.0, value_ruined=0.0, context_requirement='')
loc[f'effects_description_{BG_CAP}'] = 'Unit capacity: %+n for Black Guard of Naggarond units'

for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))
if loc:
    d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
    for k, v in loc.items():
        d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
    os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
    open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('buildings data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
