"""Write Druchii_Dilemmas_MOD's DB tables, loc file and campaign script into a pack source folder.

CA's old Dark Elf court dilemmas (the WH2 "loyalty" dilemmas: still in WH3's data, but nothing triggers them), brought
back for human Dark Elf factions (author 2026-12-16). Each kept dilemma is copied to a druchii_dilemma_* key with CA's
text, choices and payloads (loyalty included; WH3 still has Dark Elf Lord loyalty). Only the conditions are left out:
the script (dilemmas.lua) triggers them, the first on turn 10, then every 12 turns, aimed at a random Lord.

Left out (author 2026-12-16): Contest of Claws, The Dark Crag, Stitch-Up, Sunless Seas, The Purge (weak payoffs), the
positive Black Council (Druchii_Naggarond_MOD's Decrees do that job) and The Beastmaster.
Pools: see POOL below. The Cult of Pleasure (2026-12-17, author) gets its own variant of all 14 CA dilemmas in its pool
(keys ending _cult: Morathi's voice, aimed at a Sorceress, no loyalty) and six Cult-only dilemmas; see dilemmas_cult.py.

Usage: build_dilemmas.py <pack source folder>
"""
import os, re, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version, parse_loc

root = sys.argv[1]
FRAG = 'Druchii_Dilemmas_MOD'
db = Pack(DATA + r'\db.pack')
loc_pack = Pack(DATA + r'\local_en.pack')
VANILLA_LOC = {}
for fn in loc_pack.files:
    if fn.endswith('.loc'):
        VANILLA_LOC.update(parse_loc(loc_pack.read(fn)))
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def rid(text):
    return zlib.crc32(text.encode()) & 0x7fffffff


NAG = 'wh2_main_def_naggarond'
HELLEBRON = 'wh2_main_def_har_ganeth'
MALUS = 'wh2_main_def_hag_graef'
CULT = 'wh2_main_def_cult_of_pleasure'
NEG = 'wh2_main_dilemma_loyalty_def_'
POS = 'wh2_main_dilemma_loyalty_positive_def_'

# (our short name, CA's key, only these factions, not these factions, has a Cult text variant)
POOL = [
    ('watchtowers', NEG + 'all_along_the_watch_towers_1', {NAG, HELLEBRON, MALUS}, None, False),
    ('black_council', NEG + 'black_council_1', None, {NAG, CULT}, False),
    ('black_dragon_egg', NEG + 'black_dragon_egg_1', None, {NAG}, True),
    ('blessing_of_khaine', NEG + 'blessing_of_khaine_1', None, {CULT}, False),
    ('price_of_treachery', NEG + 'price_of_treachery_1', None, None, True),
    ('sorcerer_delinquent', NEG + 'sorceror_delinquent_1', None, {NAG}, True),
    ('tribute', POS + 'a_tribute', None, None, True),
    ('assassin', POS + 'assassin', None, None, True),
    ('insurgents', POS + 'insurgents', {NAG}, None, False),
    ('alchemist', POS + 'the_alchemist', None, None, True),
    ('audience', POS + 'the_audience', None, None, True),
    ('curse_of_kurnous', POS + 'the_curse_of_kurnous', None, None, True),
    ('dagger', POS + 'the_dagger', None, None, True),
    ('hermit', POS + 'the_hermit', None, None, True),
    ('relic', POS + 'the_relic', None, None, True),
    ('statue', POS + 'the_statue', None, None, True),
    ('traitors', POS + 'the_traitors', None, None, True),
    ('wrongly_accused', POS + 'wrongly_accused', None, None, True),
]

from dilemmas_cult import (CULT_TEXT, CULT_PAYLOADS, POOL_TARGETS, CULT_BUNDLES, BUNDLE_SWAP, DISCONTENT, DISCONTENT_TURNS,
                           NEW_DILEMMAS, GRANTS)

dilemma_rows = {r['key']: r for r in table(db, 'dilemmas_tables')}
choice_rows = table(db, 'cdir_events_dilemma_choice_details_tables')
payload_rows = table(db, 'cdir_events_dilemma_payloads_tables')


def copy_dilemma(ca_key, new_key, text, payload_changes=None, target_faction=False, cult=False):
    src = dilemma_rows[ca_key]
    title = text.get('title') or VANILLA_LOC[f'dilemmas_localised_title_{ca_key}']
    description = text.get('description') or VANILLA_LOC[f'dilemmas_localised_description_{ca_key}']
    add('dilemmas_tables', **dict(src, key=new_key, generate=False, localised_title=title,
                                  localised_description=description))
    loc[f'dilemmas_localised_title_{new_key}'] = title
    loc[f'dilemmas_localised_description_{new_key}'] = description
    choices = sorted({r['choice_key'] for r in choice_rows if r['dilemma_key'] == ca_key})
    assert choices, ca_key
    for row in choice_rows:
        if row['dilemma_key'] == ca_key:
            add('cdir_events_dilemma_choice_details_tables', **dict(row, dilemma_key=new_key))
    for choice in choices:
        for part in ('label', 'title'):
            ca_loc = f'cdir_events_dilemma_choice_details_localised_choice_{part}_{ca_key}{choice}'
            own = text.get(choice) if part == 'title' else text.get(choice + '_label')
            value = own or VANILLA_LOC.get(ca_loc)
            if value:
                loc[f'cdir_events_dilemma_choice_details_localised_choice_{part}_{new_key}{choice}'] = value
    n = 0
    payload_changes = {c: list(v) for c, v in (payload_changes or {}).items()}
    for row in payload_rows:
        if row['dilemma_key'] == ca_key:
            n += 1
            row = dict(row)
            if cult and row['payload_key'] == 'LOYALTY':
                # A14: no loyalty for the Cult; a large loss becomes a short public-order malus (DISCONTENT)
                m = re.search(r'EFFECT\[(\w+)\]', row['value'])
                if m and m.group(1) in DISCONTENT:
                    payload_changes.setdefault(row['choice_key'], []).append(
                        ('EFFECT_BUNDLE', f'KEY[{DISCONTENT[m.group(1)]}];DURATION[{DISCONTENT_TURNS}]', 'default'))
                continue
            if cult:
                for old, new in BUNDLE_SWAP.items():
                    row['value'] = row['value'].replace(f'KEY[{old}]', f'KEY[{new}]')
            add('cdir_events_dilemma_payloads_tables',
                **dict(row, dilemma_key=new_key, id=rid(new_key + row['choice_key'] + row['payload_key'] + row['value'])))
    assert n, ca_key
    for choice, extra in payload_changes.items():
        assert choice in choices, (ca_key, choice)
        for payload_key, value, target in extra:
            add('cdir_events_dilemma_payloads_tables', choice_key=choice, dilemma_key=new_key, payload_key=payload_key,
                value=value, target_key=target, id=rid(new_key + choice + payload_key + value))
    if target_faction:
        add('cdir_events_dilemma_option_junctions_tables', dilemma_key=new_key, id=rid(new_key + 'GEN_TARGET_FACTION'),
            option_key='GEN_TARGET_FACTION', value='', target='target_faction_1')
    # Only the target and the chance: no CND_* conditions (the script decides when and for whom).
    for option, value in (('GEN_TARGET_MODEL', ''), ('VAR_CHANCE', '100')):
        add('cdir_events_dilemma_option_junctions_tables', dilemma_key=new_key, id=rid(new_key + option),
            option_key=option, value=value, target='default')


lua_pool = []
for short, ca_key, only, exclude, cult in POOL:
    assert ca_key in dilemma_rows, ca_key
    key = f'druchii_dilemma_{short}'
    copy_dilemma(ca_key, key, {})
    if cult:
        copy_dilemma(ca_key, key + '_cult', CULT_TEXT[short], CULT_PAYLOADS.get(short), short in POOL_TARGETS, cult=True)
    fields = [f'key = "{key}"']
    if only:
        fields.append('only = { ' + ', '.join(f'{f} = true' for f in sorted(only)) + ' }')
    if exclude:
        fields.append('exclude = { ' + ', '.join(f'{f} = true' for f in sorted(exclude)) + ' }')
    if cult:
        fields.append(f'cult = "{key}_cult"')
    if short in POOL_TARGETS:
        fields.append('cult_targets = { ' + ', '.join(f'"{f}"' for f in POOL_TARGETS[short]) + ' }')
    lua_pool.append('\t{ ' + ', '.join(fields) + ' },')

# The Cult's own effect bundles (dilemmas_cult.CULT_BUNDLES), on CA's dilemma bundle row.
bundle_rows = {r['key']: r for r in table(db, 'effect_bundles_tables')}
_template = bundle_rows['wh2_main_dilemma_loyalty_positive_def_tribute_3']
_ca_of = {new: old for old, new in BUNDLE_SWAP.items()}
for key, (title, description, effects) in CULT_BUNDLES.items():
    if key in _ca_of:
        src = _ca_of[key]
        title = VANILLA_LOC[f'effect_bundles_localised_title_{src}']
        description = VANILLA_LOC.get(f'effect_bundles_localised_description_{src}', '')
        row = bundle_rows[src]
    else:
        row = _template
    add('effect_bundles_tables', **dict(row, key=key, localised_title=title, localised_description=description))
    loc[f'effect_bundles_localised_title_{key}'] = title
    loc[f'effect_bundles_localised_description_{key}'] = description
    for (effect, scope), value in effects:
        add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=key, effect_key=effect, effect_scope=scope,
            value=value, advancement_stage='start_turn_completed')

# The six Cult-only dilemmas (dilemmas_cult.NEW_DILEMMAS), on CA's A Tribute dilemma row.
CHOICE_KEYS = ['FIRST', 'SECOND', 'THIRD', 'FOURTH']
for short, spec in NEW_DILEMMAS.items():
    key = f'druchii_dilemma_{short}'
    add('dilemmas_tables', **dict(dilemma_rows[POS + 'a_tribute'], key=key, generate=False,
                                  localised_title=spec['title'], localised_description=spec['description']))
    loc[f'dilemmas_localised_title_{key}'] = spec['title']
    loc[f'dilemmas_localised_description_{key}'] = spec['description']
    for choice, (label, text, payloads) in zip(CHOICE_KEYS, spec['choices']):
        add('cdir_events_dilemma_choice_details_tables', choice_key=choice, dilemma_key=key, audio_event_hover='',
            audio_choice_vo='')
        loc[f'cdir_events_dilemma_choice_details_localised_choice_label_{key}{choice}'] = label
        loc[f'cdir_events_dilemma_choice_details_localised_choice_title_{key}{choice}'] = text
        for payload_key, value, target in payloads:
            add('cdir_events_dilemma_payloads_tables', choice_key=choice, dilemma_key=key, payload_key=payload_key,
                value=value, target_key=target, id=rid(key + choice + payload_key + value))
    for component, text in spec.get('show', []):
        add('campaign_payload_ui_details_tables', component=component, icon='UI\\Campaign UI\\Effect_bundles\\wh3_cp1_unit_reward.png',
            state='positive', sort_order=0)
        loc[f'campaign_payload_ui_details_description_{component}'] = text
    if short in POOL_TARGETS:
        add('cdir_events_dilemma_option_junctions_tables', dilemma_key=key, id=rid(key + 'GEN_TARGET_FACTION'),
            option_key='GEN_TARGET_FACTION', value='', target='target_faction_1')
    for option, value in (('GEN_TARGET_MODEL', ''), ('VAR_CHANCE', '100')):
        add('cdir_events_dilemma_option_junctions_tables', dilemma_key=key, id=rid(key + option),
            option_key=option, value=value, target='default')
    fields = [f'key = "{key}"', f'only = {{ {CULT} = true }}']
    if short in POOL_TARGETS:
        fields.append('targets = { ' + ', '.join(f'"{f}"' for f in POOL_TARGETS[short]) + ' }')
    lua_pool.append('\t{ ' + ', '.join(fields) + ' },')
lua_grants = ['local GRANTS = {   -- generated by build_dilemmas.py: dilemma key -> { [choice index] = { units } }']
for key, by_choice in GRANTS.items():
    assert key in {r['key'] for r in out_tables['dilemmas_tables']}, key
    lua_grants.append(f'\t["{key}"] = {{ ' + ', '.join(
        f'[{i}] = {{ ' + ', '.join(f'"{u}"' for u in units) + ' }' for i, units in by_choice.items()) + ' },')
lua_grants.append('}')

# The payloads' own keys must exist in the game data (or in this pack).
ancillaries = {r['key'] for r in table(db, 'ancillaries_tables')}
traits = {r['key'] for r in table(db, 'character_trait_levels_tables')}
bundles = {r['key'] for r in table(db, 'effect_bundles_tables')} | set(CULT_BUNDLES)
for row in out_tables['cdir_events_dilemma_payloads_tables']:
    v = row['value']
    for pattern, pool in ((r'ANCILLARY_KEY\[([^\]]+)\]', ancillaries), (r'TRAIT_LEVEL_KEY\[([^\]]+)\]', traits),
                          (r'(?<![A-Z_])KEY\[([^\]]+)\]', bundles)):
        m = re.search(pattern, v)
        if m:
            assert m.group(1) in pool, (row['dilemma_key'], v)

# Script: the pool filled in
lua = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dilemmas.lua'), encoding='utf-8').read()
assert lua.count('--@POOL@') == 1
lua = lua.replace('--@POOL@', 'local POOL = {   -- generated by build_dilemmas.py\n' + '\n'.join(lua_pool) + '\n}')
assert lua.count('--@GRANTS@') == 1
lua = lua.replace('--@GRANTS@', '\n'.join(lua_grants))
path = os.path.join(root, 'script', 'campaign', 'mod', 'druchii_dilemmas.lua')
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
print('Dilemmas data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries,', len(lua_pool), 'in the pool')
