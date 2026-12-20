"""Write Lizardmen_TEST_MOD's DB tables and loc file into a pack source folder (Faction_Lizardmen). TEST only.

2026-12-18 (author): does extra Geomantic Web strength from an effect bundle ADD to the strength from the Geomantic
buildings (Locus 5 + 3 = 8), or does the game only take the higher value? The answer decides how a Mazdamundi-driven
web (strength 6..10) can be built.

The bundle copies CA's Oxyotl threat-map reward wh2_dlc17_threat_map_reward_norsca_region_hard: a faction bundle with
wh2_main_effect_geomancy_building_dummy (the hidden value the Geomantic buildings give: Pylon 3, Spire 4, Locus 5),
scope faction_to_province_own. The script (script/campaign/mod/lizardmen_test.lua) applies it to Hexoatl from turn 2.
Answered 2026-12-20: it adds (strength 8 seen). v3 (2026-12-20) tests Lizardmen_Geomancy_MOD's levels 6..10 instead:
+2 from turn 2, +4 from turn 3 (the script swaps them).

Usage: build_lizardmen_test.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Lizardmen_TEST_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


WEB_EFFECT = 'wh2_main_effect_geomancy_building_dummy'
TEMPLATE = 'wh2_dlc17_threat_map_reward_norsca_region_hard'
BUNDLES = {2: 'lizardmen_test_web_strength_2', 4: 'lizardmen_test_web_strength_4'}   # keys must match the script

template = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == TEMPLATE)
template_fx = [r for r in table(db, 'effect_bundles_to_effects_junctions_tables')
               if r['effect_bundle_key'] == TEMPLATE and r['effect_key'] == WEB_EFFECT]
assert len(template_fx) == 1, template_fx

# v3 (2026-12-20): two steps, +2 (turn 2) then +4 (turn 3), to see web levels 6, 8 and 10 one after the other.
for value, key in BUNDLES.items():
    add('effect_bundles_tables', **dict(template, key=key, ui_icon='magic.png',
                                        localised_title='', localised_description=''))
    add('effect_bundles_to_effects_junctions_tables', **dict(template_fx[0], effect_bundle_key=key, value=float(value)))
    loc[f'effect_bundles_localised_title_{key}'] = f'TEST: Geomantic Web +{value}'
    loc[f'effect_bundles_localised_description_{key}'] = (
        f'Test only: every province of this faction gets +{value} Geomantic Web strength, on top of its Geomantic '
        'buildings.')

# v5 (2026-12-20): a REGION bundle +3 (CA's web effect, region_to_province_own, the scope the temple-city bundle uses)
# for the neighbour capitals, so they stay above Hexoatl and don't cap it.
REGION_BUNDLE = 'lizardmen_test_web_region_3'                                     # key must match the script
add('effect_bundles_tables', **dict(next(r for r in table(db, 'effect_bundles_tables')
                                         if r['key'] == 'wh2_main_lzd_the_greater_good_first'),
                                    key=REGION_BUNDLE, ui_icon='magic.png', localised_title='', localised_description=''))
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=REGION_BUNDLE, effect_key=WEB_EFFECT,
    effect_scope='region_to_province_own', value=3.0, advancement_stage='start_turn_completed')
loc[f'effect_bundles_localised_title_{REGION_BUNDLE}'] = 'TEST: Geomantic Web +3 (this province)'
loc[f'effect_bundles_localised_description_{REGION_BUNDLE}'] = 'Test only: +3 Geomantic Web strength in this province.'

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
print('lizardmen test data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
