"""Write Druchii_Malus-Darkblade_MOD's DB tables and loc file into a pack source folder (Malus Darkblade himself).

Set up 2026-12-07 (author) as Malus's own lord mod, next to his faction's mod (Druchii_Hag-Graef_MOD: Gift to the
Witch King's Slavemaster choice, starting army). The split follows Malekith: lord changes (innate skill, skills, items,
stats) go here, faction changes go in the faction mod. Nothing yet: with no rows, nothing is written and no pack is
built or installed.

Usage: build_malus.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Malus-Darkblade_MOD'
db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}

MALUS_SUBTYPE = 'wh2_dlc14_def_malus_darkblade'
MALUS_UNITS = ['wh2_dlc14_def_cha_malus_darkblade_0']   # on foot (his startpos unit)


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


assert any(r['key'] == MALUS_SUBTYPE for r in table(db, 'agent_subtypes_tables')), MALUS_SUBTYPE

# Lord changes go here.

if not out_tables and not loc:
    print('Malus: no changes yet, nothing written')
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
print('Malus:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
