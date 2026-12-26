"""Write Vampires_Mannfred_MOD's DB tables and loc file into a pack source folder (Mannfred von Carstein himself).

Set up 2026-12-26 (author). Lord changes (innate skill, unique skills, items, stats) go here, faction changes go in
Vampires_Drakenhof-Conclave_MOD. No data changes yet. The checks below stop the build if a game patch renames or shares one of the vanilla
keys. Vanilla values: docs/MANNFRED_RESEARCH.md.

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

# Lord changes go here.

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
