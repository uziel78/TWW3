"""Write Druchii_Hanil-Khar_MOD's DB tables, loc file and campaign script into a pack source folder.

The Hanil-Khar (author 2026-11-29): every 4th turn from turn 4, a human Dark Elf faction's vassals renew their oaths
and bring tribute (slaves and an item or follower, scaled by their settlements); one may bring a paltry tribute (a
dilemma); Malekith also gets tribute from the Black Ark Fleetmasters of the Dark Elf factions he isn't at war with.
The logic is in hanil_khar.lua (written into the pack with the Dark Elf follower list filled in). This builder makes:
  - incidents druchii_hanil_khar (vassals) and druchii_hanil_khar_fleets (Malekith's Black Arks), text payloads;
  - dilemma druchii_hanil_khar_paltry_tribute: make an example (15 slaves, "Fear of the Hanil-Khar": public order
    +3 in all provinces for 5 turns) or accept the offering (the script adds a common item);
  - slave factor druchii_hanil_khar_tribute ("Hanil-Khar tribute" in the slave tooltip).

Usage: build_hanil_khar.py <pack source folder>
"""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Hanil-Khar_MOD'
db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def rid(text):
    return zlib.crc32(text.encode()) & 0x7fffffff


INCIDENT = 'druchii_hanil_khar'
FLEET_INCIDENT = 'druchii_hanil_khar_fleets'
DILEMMA = 'druchii_hanil_khar_paltry_tribute'
FACTOR = 'druchii_hanil_khar_tribute'
DREAD = 'druchii_hanil_khar_dread'
PALTRY_SLAVES = 15

# Slave factor
add('pooled_resource_factors_tables', key=FACTOR, is_hidden=False)
_j = next(r for r in table(db, 'pooled_resource_factor_junctions_tables') if r['resource'] == 'def_slaves' and r['factor'] == 'battles')
add('pooled_resource_factor_junctions_tables', **dict(_j, unique_id='def_slaves_druchii_hanil_khar', factor=FACTOR))
for sign in ('positive', 'negative'):
    loc[f'pooled_resource_factors_display_name_{sign}_{FACTOR}'] = 'Hanil-Khar tribute'

# Incidents (text payloads; the script gives the tribute)
_inc = next(r for r in table(db, 'incidents_tables') if r['key'] == 'wh2_main_incident_intercontinental_diplomacy')
for key, title, text, component, line in (
        (INCIDENT, 'Hanil-Khar',
         "Highborn, Dreadlords and corsair captains have knelt once more and renewed their oaths of fealty. Each laid "
         "a share of the year's spoils at your feet: captives in chains, and treasures to buy your favour.",
         'dummy_druchii_hanil_khar', 'Your vassals pay tribute: slaves, and treasures or followers'),
        (FLEET_INCIDENT, 'Hanil-Khar: the Black Arks',
         "The Fleetmasters of the Black Arks have sailed home to bend the knee to the Witch King, their holds heavy "
         "with plunder and the cages below decks full. The Witch King's tithe is counted out from every sacked city "
         "and every battlefield they have stripped since they last knelt.",
         # 2026-12-14 (author): + a share of the Black Arks' plunder since the last tribute
         'dummy_druchii_hanil_khar_fleets', 'The Black Arks pay tribute to the Witch King: slaves, gold, a share of their '
                                            'plunder, now and then a treasure')):
    add('incidents_tables', **dict(_inc, key=key))
    loc[f'incidents_localised_title_{key}'] = title
    loc[f'incidents_localised_description_{key}'] = text
    loc[f'incidents_button_text_{key}'] = 'Continue'
    for option, value in (('VAR_CHANCE', '100'), ('GEN_TARGET_NONE', '')):
        add('cdir_events_incident_option_junctions_tables', id=rid(key + option), incident_key=key, option_key=option,
            value=value, target='default')
    add('campaign_payload_ui_details_tables', component=component, icon='ui/campaign ui/effect_bundles/slaves.png',
        state='positive', sort_order=0)
    loc[f'campaign_payload_ui_details_description_{component}'] = line
    add('cdir_events_incident_payloads_tables', id=rid(key + 'TEXT'), incident_key=key, payload_key='TEXT_DISPLAY',
        value=f'LOOKUP[{component}]', target_key='default')

# "Fear of the Hanil-Khar": public order +3 in every province for 5 turns
_fb = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == 'wh2_dlc09_bundle_tretch_treaty_broken')
add('effect_bundles_tables', **dict(_fb, key=DREAD, localised_title='Fear of the Hanil-Khar', localised_description='',
                                     ui_icon='public_order.png'))
loc[f'effect_bundles_localised_title_{DREAD}'] = 'Fear of the Hanil-Khar'
loc[f'effect_bundles_localised_description_{DREAD}'] = 'Word of the envoy\'s fate has spread. No one wishes to be next.'
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=DREAD, effect_key='wh_main_effect_public_order_global',
    effect_scope='faction_to_province_own', value=3.0, advancement_stage='start_turn_completed')

# Dilemma: a paltry tribute
title = 'Hanil-Khar: A Paltry Tribute'
desc = ("One vassal's envoy has knelt before you with an offering barely fit for a slave market. The assembled "
        "court watches to see what you will do.")
add('dilemmas_tables', generate=False, key=DILEMMA, localised_description=desc, localised_title=title, ui_image='politics',
    prioritized=False, event_category='Event', sound_popup_override='UI_CAM_EVENT_Dilemma', sound_click_override='',
    override_icon='', is_large_dilemma=False)
loc[f'dilemmas_localised_title_{DILEMMA}'] = title
loc[f'dilemmas_localised_description_{DILEMMA}'] = desc
add('campaign_payload_ui_details_tables', component='dummy_druchii_hanil_khar_accept',
    icon='ui/campaign ui/effect_bundles/slaves.png', state='default', sort_order=0)
loc['campaign_payload_ui_details_description_dummy_druchii_hanil_khar_accept'] = 'Receive the paltry offering: a minor treasure'
for choice, label, text, payloads in (
        ('FIRST', 'Make an example', 'The envoy is put to death before the court, and his retinue sold in chains.',
         [('FACTION_POOLED_RESOURCE_TRANSACTION', f'RESOURCE[def_slaves];FACTOR[{FACTOR}];AMOUNT[{PALTRY_SLAVES}];CONTEXT[absolute]'),
          ('EFFECT_BUNDLE', f'KEY[{DREAD}];DURATION[5]')]),
        ('SECOND', 'Accept the offering', 'A poor gift, but a gift. There will be other years.',
         [('TEXT_DISPLAY', 'LOOKUP[dummy_druchii_hanil_khar_accept]')])):
    add('cdir_events_dilemma_choice_details_tables', choice_key=choice, dilemma_key=DILEMMA, audio_event_hover='', audio_choice_vo='')
    for n, (payload_key, value) in enumerate(payloads):
        add('cdir_events_dilemma_payloads_tables', choice_key=choice, dilemma_key=DILEMMA, id=rid(DILEMMA + choice + str(n)),
            payload_key=payload_key, value=value, target_key='default')
    loc[f'cdir_events_dilemma_choice_details_localised_choice_label_{DILEMMA}{choice}'] = label
    loc[f'cdir_events_dilemma_choice_details_localised_choice_title_{DILEMMA}{choice}'] = text
for option, value in (('VAR_CHANCE', '100'), ('GEN_TARGET_NONE', '')):
    add('cdir_events_dilemma_option_junctions_tables', dilemma_key=DILEMMA, id=rid(DILEMMA + option), option_key=option,
        value=value, target='default')

# Icon check: the payload icon must be CA's
ui = Pack(DATA + r'\ui.pack')
assert any(f.lower() == 'ui/campaign ui/effect_bundles/slaves.png' for f in ui.files), 'slaves.png icon missing'

# Script: the Dark Elf follower list filled in
followers = sorted(k for k, r in {r['key']: r for r in table(db, 'ancillaries_tables')}.items()
                   if '_follower_def_' in k and r['faction_set'] == 'anc_set_exclusive_dark_elves')
assert len(followers) >= 20, followers
lua = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hanil_khar.lua'), encoding='utf-8').read()
assert lua.count('--@FOLLOWERS@') == 1
lua = lua.replace('--@FOLLOWERS@', 'local FOLLOWERS = {   -- the Dark Elf followers (CA\'s Dark Elf item set), generated\n'
                  + ''.join(f'\t"{k}",\n' for k in followers) + '}')
path = os.path.join(root, 'script', 'campaign', 'mod', 'druchii_hanil_khar.lua')
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, 'w', encoding='utf-8', newline='\n').write(lua)

# Write
for table_name, rows in out_tables.items():
    p = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))
d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(loc))
for k, v in loc.items():
    d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
open(os.path.join(root, 'text', 'db', f'{FRAG}.loc'), 'wb').write(d)
print('Hanil-Khar data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries,', len(followers), 'followers')
