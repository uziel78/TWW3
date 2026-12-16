"""Write Druchii_Dilemmas_MOD's DB tables, loc file and campaign script into a pack source folder.

CA's old Dark Elf court dilemmas (the WH2 "loyalty" dilemmas: still in WH3's data, but nothing triggers them), brought
back for human Dark Elf factions (author 2026-12-16). Each kept dilemma is copied to a druchii_dilemma_* key with CA's
text, choices and payloads (loyalty included; WH3 still has Dark Elf Lord loyalty). Only the conditions are left out:
the script (dilemmas.lua) triggers them, the first on turn 10, then every 12 turns, aimed at a random Lord.

Left out (author 2026-12-16): Contest of Claws, The Dark Crag, Stitch-Up, Sunless Seas, The Purge (weak payoffs), the
positive Black Council (Druchii_Naggarond_MOD's Decrees do that job) and The Beastmaster.
Pools: see POOL below. The Cult of Pleasure gets its own text for Black Dragon Egg, The Sorcerer Delinquent and Wrongly
Accused? (keys ending _cult): the Cult answers to Morathi, so Malekith is her son there, not the overlord.

Usage: build_dilemmas.py <pack source folder>
"""
import os, struct, sys, zlib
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
    ('price_of_treachery', NEG + 'price_of_treachery_1', None, None, False),
    ('sorcerer_delinquent', NEG + 'sorceror_delinquent_1', None, {NAG}, True),
    ('tribute', POS + 'a_tribute', None, None, False),
    ('assassin', POS + 'assassin', None, None, False),
    ('insurgents', POS + 'insurgents', {NAG}, None, False),
    ('alchemist', POS + 'the_alchemist', None, None, False),
    ('audience', POS + 'the_audience', None, None, False),
    ('curse_of_kurnous', POS + 'the_curse_of_kurnous', None, None, False),
    ('dagger', POS + 'the_dagger', None, None, False),
    ('hermit', POS + 'the_hermit', None, None, False),
    ('relic', POS + 'the_relic', None, None, False),
    ('statue', POS + 'the_statue', None, None, False),
    ('traitors', POS + 'the_traitors', None, None, False),
    ('wrongly_accused', POS + 'wrongly_accused', None, None, True),
]

# The Cult's own text (the rest of each dilemma is CA's). Keys: 'title', 'description', or a choice (FIRST, ...).
CULT_TEXT = {
    'black_dragon_egg': {
        'description': 'A Black Dragon egg appears to have rolled from its nest to lie before you. Your son will '
                       'surely covet such a thing, but if you were to keep it… just think of the power that could '
                       'be yours to command!',
        'FIRST': 'Let Malekith have his accursed egg. A gift keeps a son pliant, and a pliant son is a useful thing.',
    },
    'sorcerer_delinquent': {
        'description': 'You have discovered that most pitiful and distrusted of creatures: the male Sorcerer! Your son, '
                       'in his fear, has decreed that all such wretches must die by his hands, but now this one is '
                       'begging pathetically at your feet, proffering power in exchange for his freedom…',
        'FIRST': "If Malekith truly fears these conjurers, then he will pay handsomely for this one's miserable life. "
                 'The strong survive; the weak are destroyed. This one is weak.',
    },
    'wrongly_accused': {
        'description': None,   # filled in below: CA's text with the Cult's court in place of Naggaroth's
    },
}
_wa = VANILLA_LOC[f'dilemmas_localised_description_{POS}wrongly_accused']
assert _wa.startswith('Naggarothi politics are devious and deadly.'), _wa[:60]
CULT_TEXT['wrongly_accused']['description'] = _wa.replace(
    'Naggarothi politics are devious and deadly.', 'The politics of the Cult are devious and deadly.', 1)

dilemma_rows = {r['key']: r for r in table(db, 'dilemmas_tables')}
choice_rows = table(db, 'cdir_events_dilemma_choice_details_tables')
payload_rows = table(db, 'cdir_events_dilemma_payloads_tables')


def copy_dilemma(ca_key, new_key, text):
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
            value = text.get(choice) if part == 'title' and text.get(choice) else VANILLA_LOC.get(ca_loc)
            if value:
                loc[f'cdir_events_dilemma_choice_details_localised_choice_{part}_{new_key}{choice}'] = value
    n = 0
    for row in payload_rows:
        if row['dilemma_key'] == ca_key:
            add('cdir_events_dilemma_payloads_tables',
                **dict(row, dilemma_key=new_key, id=rid(new_key + row['choice_key'] + row['payload_key'] + row['value'])))
            n += 1
    assert n, ca_key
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
        copy_dilemma(ca_key, key + '_cult', CULT_TEXT[short])
    fields = [f'key = "{key}"']
    if only:
        fields.append('only = { ' + ', '.join(f'{f} = true' for f in sorted(only)) + ' }')
    if exclude:
        fields.append('exclude = { ' + ', '.join(f'{f} = true' for f in sorted(exclude)) + ' }')
    if cult:
        fields.append(f'cult = "{key}_cult"')
    lua_pool.append('\t{ ' + ', '.join(fields) + ' },')

# The payloads' own keys must exist in the game data.
import re
ancillaries = {r['key'] for r in table(db, 'ancillaries_tables')}
traits = {r['key'] for r in table(db, 'character_trait_levels_tables')}
bundles = {r['key'] for r in table(db, 'effect_bundles_tables')}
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
