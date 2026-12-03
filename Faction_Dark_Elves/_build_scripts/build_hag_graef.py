"""Write Druchii_Hag-Graef_MOD's DB tables and loc file into a pack source folder (Malus Darkblade's faction).

Gift to the Witch King (2026-12-03, author): Malus's rite opens CA's dilemma wh2_dlc14_def_witch_king_agent_select
(Death Hag, Khainite Assassin, Sorceress, Master). This pack adds a FIFTH choice, the Slavemaster (the vanilla
Dark Elf Slavemaster from Druchii_Units_MOD). CA's own handler (wh2_dlc14_malus_malekiths_favour.lua) sends every
choice past the third to the Master; the hand-written script druchii_hag_graef.lua (in the mod folder, not written by
this builder) wraps CA's global rite_agent_spawn so choice 5 spawns the Slavemaster instead. CA's files are untouched.
The AI's random pick is unchanged (no Slavemaster for the AI).

Usage: build_hag_graef.py <pack source folder>   (keep script/: hand-written Lua)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Hag-Graef_MOD'
db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


DILEMMA = 'wh2_dlc14_def_witch_king_agent_select'
choices = {r['choice_key']: r for r in table(db, 'cdir_events_dilemma_choice_details_tables') if r['dilemma_key'] == DILEMMA}
assert set(choices) == {'FIRST', 'SECOND', 'THIRD', 'FOURTH'}, sorted(choices)   # CA's four; FIFTH is ours
add('cdir_events_dilemma_choice_details_tables', **dict(choices['FOURTH'], choice_key='FIFTH'))
loc[f'cdir_events_dilemma_choice_details_localised_choice_label_{DILEMMA}FIFTH'] = 'Slavemaster'
loc[f'cdir_events_dilemma_choice_details_localised_choice_title_{DILEMMA}FIFTH'] = ''

for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))
d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('hag graef:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
