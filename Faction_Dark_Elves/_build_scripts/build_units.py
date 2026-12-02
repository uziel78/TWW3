"""Write Druchii_Units_MOD's DB tables and loc file into a pack source folder.

Druchii_Units_MOD replaces BlackGuard_MOD (2026-11-23) and gathers the user's Dark Elf unit
changes. Everything is add-only (new attribute junction rows); no vanilla row is overridden (since
2026-11-29).

  Black Guard of Naggarond          Contempt (kept from BlackGuard_MOD); Guardian dropped;
                                    + Formation Attack (attribute formed_attack)
  Dark Riders, Dark Riders (Shields)+ Devastating Flanker (attribute devastating_flanker)
  Khainite Assassin                 + Snipe (attribute snipe)
  Shades (all three versions)       + Strider (attribute strider)

Removed 2026-11-29 (author): Bleakswords' Bonus vs Infantry +8 / Anti-Infantry line (to be done in the tech
tree) and Dark Riders (Repeater Crossbows)' +50% acceleration, deceleration and turn speed.

Dark Riders (Repeater Crossbows) had Fire Whilst Moving (mounted_fire_move) until 2026-11-24: removed
after a battle test (170-degree rider arc, crossbow animations without move-and-shoot).

Usage: build_units.py <pack source folder>
"""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Units_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def new_id(text):
    return zlib.crc32(text.encode()) & 0x7fffffff


# --------------------------------------------------------------------------
# Unit attributes (each of these units has its own attribute group, shared with no other unit)
# --------------------------------------------------------------------------
ATTRIBUTES = [
    ('contempt', 'wh2_main_def_inf_black_guard_0'),
    ('formed_attack', 'wh2_main_def_inf_black_guard_0'),
    ('devastating_flanker', 'wh2_main_def_cav_dark_riders_0'),
    ('devastating_flanker', 'wh2_main_def_cav_dark_riders_1'),
    ('snipe', 'wh2_main_def_cha_khainite_assassin_0'),
    ('strider', 'wh2_main_def_inf_shades_0'),
    ('strider', 'wh2_main_def_inf_shades_1'),
    ('strider', 'wh2_main_def_inf_shades_2'),
    # 2026-12-02 (author): Doomfire Warlocks, and their Regiment of Renown Slaanesh's Harvesters, get Stalk.
    ('stalk', 'wh2_dlc10_def_cav_doomfire_warlocks_0'),
    ('stalk', 'wh2_dlc10_def_cav_slaanesh_harvesters_ror_0'),
]
for attribute, group in ATTRIBUTES:
    add('unit_attributes_to_groups_junctions_tables', attribute=attribute, attribute_group=group)

# --------------------------------------------------------------------------
# Removed 2026-11-29 (author): the Bleakswords' Bonus vs Infantry +8 (own sword copy
# druchii_units_def_sword_bleakswords, land unit override, "Anti-Infantry" line; the author will do that kind
# of change in the tech tree instead) and the Dark Riders (Repeater Crossbows)' +50% acceleration,
# deceleration and turn speed (own Dark Steed entity / mount copy, land unit override).
# --------------------------------------------------------------------------

# --------------------------------------------------------------------------
# Bleakswords' shields (author 2026-12-02): missile block 55% -> 65% (CA's wh_missile_block_65_metal; shield types in
# WH3 only set the missile block chance). A land unit override, so it shows on the unit card and reaches every
# faction; the Cult's Bleakswords copy picks it up (cult_unit_copies reads this pack's land units). Their Bonus vs
# Infantry +8 is on the tech tree (For Nagarythe!).
# --------------------------------------------------------------------------
_bleak = next(r for r in table(db, 'land_units_tables') if r['key'] == 'wh2_main_def_inf_bleakswords_0')
assert _bleak['shield'] == 'wh_missile_block_55_metal', _bleak['shield']
assert 'wh_missile_block_65_metal' in {r['key'] for r in table(db, 'unit_shield_types_tables')}
add('land_units_tables', **dict(_bleak, shield='wh_missile_block_65_metal'))

# --------------------------------------------------------------------------
# The Slavemaster hero for every Dark Elf faction except the Cult (user 2026-11-29): a vanilla version of the Cult's
# Slavemaster (no Mark of Slaanesh, nothing Slaanesh or Cult), recruited at the Slave Market. Details in
# slavemaster_vanilla.py; it reads the built Druchii_Cult-Characters_MOD pack, so build that pack first.
# --------------------------------------------------------------------------
from slavemaster_followers import add_slavemaster_followers
print('Slavemaster followers:', add_slavemaster_followers(add, loc, db, table))   # same rows as the characters pack's
from slavemaster_vanilla import add_vanilla_slavemaster
print('Slavemaster (vanilla Dark Elves):', add_vanilla_slavemaster(
    add, out_tables, loc, db, table, root, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))

d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('units data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
