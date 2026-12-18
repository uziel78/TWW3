"""Write Druchii_Units_MOD's DB tables and loc file into a pack source folder.

Druchii_Units_MOD replaces BlackGuard_MOD (2026-11-23) and gathers the user's Dark Elf unit
changes. Everything is add-only (new attribute junction rows); no vanilla row is overridden (since
2026-11-29).

  Black Guard of Naggarond          Contempt (kept from BlackGuard_MOD); Guardian dropped;
                                    + Formation Attack (attribute formed_attack)
  Dark Riders, Dark Riders (Shields)+ Devastating Flanker (attribute devastating_flanker)
  Khainite Assassin                 + Snipe (attribute snipe)
  Shades (all three versions)       + Strider (attribute strider)
  Monster caps (2026-12-06)         faction cap 4 Black Dragons, 6 War Hydras, 6 Kharibdysses (same mechanism)
  Black Guard cap (2026-12-06)      faction cap 6 (20 with the Towers of the Black Guard, Druchii_Buildings_MOD)
  Shades caps (2026-12-06)          faction cap 4 each (Shades, Dual Weapons, Greatswords):
                                    main_units campaign_cap, three rows overridden (re-copied from vanilla)

Removed 2026-11-29 (author): Bleakswords' Bonus vs Infantry +8 / Anti-Infantry line (to be done in the tech
tree) and Dark Riders (Repeater Crossbows)' +50% acceleration, deceleration and turn speed.

Dark Riders (Repeater Crossbows) had Fire Whilst Moving (mounted_fire_move) until 2026-11-24: removed
after a battle test (170-degree rider arc, crossbow animations without move-and-shoot).

Royal Hydra (2026-12-06): War Hydra clone, +5% size, +10% health, +5% damage, armour +20, 3 per faction after
                                    Pit-Blooded; recruited with the Black Dragons (royal_hydra.py)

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
# Shades faction caps (author 2026-12-06): 4 each of Shades, Shades (Dual Weapons) and Shades (Greatswords) per
# faction (first set at 6/5/4, lowered the same day). Counts every army, Black Arks included; the Cult recruits the same
# vanilla units (druchii_cult_roster), so it is capped too. main_units.campaign_cap is the game's own faction-wide unit cap (card shows "x/y"; CA uses
# fixed caps of 2 and 5 the same way). Vanilla Shades are -1 (uncapped), so the three main_units rows are overridden,
# re-copied from vanilla on every build. Applies to every faction that recruits them, AI included.
# --------------------------------------------------------------------------
SHADES_CAPS = {'wh2_main_def_inf_shades_0': 4, 'wh2_main_def_inf_shades_1': 4, 'wh2_main_def_inf_shades_2': 4,
               # monster caps (author 2026-12-06, same mechanism): Black Dragons 4, War Hydras 6, Kharibdysses 6
               'wh2_main_def_mon_black_dragon': 4, 'wh2_main_def_mon_war_hydra': 6, 'wh2_dlc10_def_mon_kharibdyss_0': 6,
               # Black Guard (author 2026-12-06): 6 per faction now that they recruit from tier 3 (Druchii_Buildings_MOD's
               # Dread Manse); Druchii_Buildings_MOD's Towers of the Black Guard raise it to 20 for Naggarond's owner.
               'wh2_main_def_inf_black_guard_0': 6}
for _mu in table(db, 'main_units_tables'):
    if _mu['unit'] in SHADES_CAPS:
        assert _mu['campaign_cap'] == -1, (_mu['unit'], _mu['campaign_cap'])
        add('main_units_tables', **dict(_mu, campaign_cap=SHADES_CAPS[_mu['unit']]))
assert len(out_tables['main_units_tables']) == len(SHADES_CAPS)

# --------------------------------------------------------------------------
# Royal Hydra (author 2026-12-06): a bigger, tougher War Hydra clone, 3 per faction once Pit-Blooded is researched.
# Details in royal_hydra.py (needs loc_en.pkl from make_loc_cache.py for the breath's vanilla texts).
# --------------------------------------------------------------------------
import pickle
from royal_hydra import add_royal_hydra
_loc_vanilla = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loc_en.pkl'), 'rb'))
print('Royal Hydra:', add_royal_hydra(add, loc, _loc_vanilla, db, table))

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
# DLC ownership (2026-12-18, author): tooltips for the units script/campaign/mod/druchii_dlc_ownership.lua locks for a
# player who doesn't own the DLC they come from (one per group of DRUCHII_DLC_GROUPS there).
# --------------------------------------------------------------------------
for _group, _name in {
    'queen_crone': 'The Queen & The Crone',
    'shadow': 'The Shadow & The Blade',
    'tides_sla': 'Tides of Torment: Dechala',
    'tides_nor': 'Tides of Torment: Sayl',
    'champions': 'Champions of Chaos',
}.items():
    loc[f'campaign_localised_strings_string_druchii_requires_dlc_{_group}'] = (
        f'[[col:red]]Requires {_name}, which you do not own.[[/col]]')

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
