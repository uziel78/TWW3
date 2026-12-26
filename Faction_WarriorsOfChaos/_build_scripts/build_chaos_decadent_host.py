"""Write Chaos_Decadent-Host_MOD's DB tables and loc file into a pack source folder (Sigvald's faction).

Set up 2026-12-26 (author). Faction changes (faction effects, starting army, faction mechanics) go here, changes to
Sigvald himself go in Chaos_Sigvald_MOD. The starting army is script only (script/campaign/mod/chaos_decadent_host.lua).
No data changes yet. The checks below stop the build if a game patch renames or shares one of the vanilla keys.
Vanilla values: docs/SIGVALD_RESEARCH.md.

Usage: build_chaos_decadent_host.py <pack source folder>   (keep script/: hand-written Lua)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Chaos_Decadent-Host_MOD'
db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


FACTION = 'wh3_dlc20_chs_sigvald'
SUBTYPE = 'wh_dlc01_chs_prince_sigvald'
FACTION_BUNDLE = 'wh_main_lord_trait_chs_prince_sigvald_the_magnificent'

assert any(r['key'] == FACTION for r in table(db, 'factions_tables')), FACTION
# The bundle must belong to Sigvald only: changing it must never reach another faction.
owners = [r['agent_subtype'] for r in table(db, 'faction_starting_general_effects_tables')
          if r['effect_bundle'] == FACTION_BUNDLE]
assert owners == [SUBTYPE], owners

# Faction changes go here. To add a line: add('effect_bundles_to_effects_junctions_tables', ...) on FACTION_BUNDLE.
# To remove a vanilla line, use a clean copy of the bundle (docs/ENGINE_LESSONS.md, "DB data"), not a zeroed row.

if not out_tables and not loc:
    print('decadent host: vanilla keys OK, no data changes yet, nothing written')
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
print('decadent host:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
