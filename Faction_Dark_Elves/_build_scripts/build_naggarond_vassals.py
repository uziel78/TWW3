"""Write Druchii_Naggarond_MOD's vassal-pact tables (fragment Druchii_Naggarond_MOD_vassals) into a pack source folder.

The Scourge of Khaine (wh2_main_def_scourge_of_khaine) starts as Naggarond's vassal (author 2026-11-30), with the same
relations pattern as the Cult of Pleasure and its vassal the Cult of Excess (build_cult.py): a new
"Diplomatic relations: +n with <faction>" effect for each side (bonus value diplomatic_mod,
effect_bonus_value_faction_junctions) in its own permanent bundle, +75 each way. The script
(naggarond_faction_mod.lua section 4) makes the vassal and applies both bundles on a new campaign.
Also (2026-12-14) the Cult of Excess and Eataine: relations -60 each way, same pattern (script section 7).

Usage: build_naggarond_vassals.py <pack source folder>   (after build_naggarond_data.py and build_black_council.py)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Naggarond_MOD_vassals'
NAGGAROND = 'wh2_main_def_naggarond'
SCOURGE = 'wh2_main_def_scourge_of_khaine'
RELATIONS = 75.0

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


factions = {r['key'] for r in table(db, 'factions_tables')}
assert NAGGAROND in factions and SCOURGE in factions
# Templates, as build_cult.py: CA's "relations with N'Kari" effect and a plain faction bundle.
diplo_template = next(r for r in table(db, 'effects_tables') if r['effect'] == 'wh3_main_ie_faction_political_diplomacy_mod_nkari')
bundle_template = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == 'wh3_dlc23_bundle_chd_unit_cap_rituals')

TOWARDS_SCOURGE = 'naggarond_mod_effect_diplomacy_mod_scourge_of_khaine'   # on Naggarond
TOWARDS_NAGGAROND = 'naggarond_mod_effect_diplomacy_mod_naggarond'         # on the Scourge
for effect, faction, name in ((TOWARDS_SCOURGE, SCOURGE, 'the Scourge of Khaine'), (TOWARDS_NAGGAROND, NAGGAROND, 'Naggarond')):
    add('effects_tables', **dict(diplo_template, effect=effect))
    add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=effect, faction=faction)
    loc[f'effects_description_{effect}'] = f'Diplomatic relations: %+n with {name}'

for bundle, effect, title, text in (
        ('naggarond_mod_pact_scourge', TOWARDS_SCOURGE, 'Pact with the Scourge of Khaine',
         'The Scourge of Khaine rides at the Witch King\'s command.'),
        ('naggarond_mod_pact_scourge_vassal', TOWARDS_NAGGAROND, 'Sworn to the Witch King',
         'The Scourge of Khaine serves Naggarond, and Naggarond remembers its loyal blades.')):
    add('effect_bundles_tables', **dict(bundle_template, key=bundle, localised_title=title, localised_description='',
                                        ui_icon='diplomacy.png'))
    loc[f'effect_bundles_localised_title_{bundle}'] = title
    loc[f'effect_bundles_localised_description_{bundle}'] = text
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=bundle, effect_key=effect,
        effect_scope='faction_to_faction_own', value=RELATIONS, advancement_stage='start_turn_completed')

# Allegiance (author 2026-11-30, as the Cult and the Cult of Excess): there's no setter, so the script sends these
# incidents with the payload favour_points (+66): one to Naggarond (with the Scourge), one to the Scourge (with
# Naggarond). Same template as build_cult.py's pact incidents.
incident_template = next(r for r in table(db, 'incidents_tables') if r['key'] == 'wh2_main_incident_intercontinental_diplomacy')
button = 'Continue'
for key, title, text in (
        ('naggarond_mod_incident_pact_scourge', 'The Scourge Sworn',
         'The Scourge of Khaine has sworn itself to the Witch King. Its blades are Naggarond\'s to command.'),
        ('naggarond_mod_incident_pact_scourge_vassal', 'Sworn to the Witch King',
         'The Scourge of Khaine serves Naggarond, and the Witch King remembers those who serve him well.')):
    add('incidents_tables', **dict(incident_template, key=key))
    loc[f'incidents_localised_title_{key}'] = title
    loc[f'incidents_localised_description_{key}'] = text
    loc[f'incidents_button_text_{key}'] = button

# Old hatred (author 2026-12-14): the Cult of Excess and Eataine made a non-aggression pact on turn 1 of a Malekith
# campaign. Relations -60 each way, the same pattern as the pact above (own effect + permanent bundle each); the script
# (naggarond_faction_mod.lua section 7) applies both bundles once, in a new campaign or an existing save.
EXCESS = 'wh2_main_def_cult_of_excess'
EATAINE = 'wh2_main_hef_eataine'
HATRED = -60.0
assert EXCESS in factions and EATAINE in factions
TOWARDS_EATAINE = 'naggarond_mod_effect_diplomacy_mod_eataine'           # on the Cult of Excess
TOWARDS_EXCESS = 'naggarond_mod_effect_diplomacy_mod_cult_of_excess'     # on Eataine
for effect, faction, name in ((TOWARDS_EATAINE, EATAINE, 'Eataine'), (TOWARDS_EXCESS, EXCESS, 'the Cult of Excess')):
    add('effects_tables', **dict(diplo_template, effect=effect))
    add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=effect, faction=faction)
    loc[f'effects_description_{effect}'] = f'Diplomatic relations: %+n with {name}'
for bundle, effect, title, text in (
        ('naggarond_mod_hatred_eataine', TOWARDS_EATAINE, 'Hatred of Eataine',
         'The Cult of Excess remembers who drove its mothers from Ulthuan, and it will make no peace with Lothern.'),
        ('naggarond_mod_hatred_cult_of_excess', TOWARDS_EXCESS, 'The Cult of Excess',
         'Lothern knows the Cult of Excess for what it is: the same corruption that once brought Ulthuan to ruin.')):
    add('effect_bundles_tables', **dict(bundle_template, key=bundle, localised_title=title, localised_description='',
                                        ui_icon='diplomacy.png'))
    loc[f'effect_bundles_localised_title_{bundle}'] = title
    loc[f'effect_bundles_localised_description_{bundle}'] = text
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=bundle, effect_key=effect,
        effect_scope='faction_to_faction_own', value=HATRED, advancement_stage='start_turn_completed')

for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))

d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('vassal pact data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
