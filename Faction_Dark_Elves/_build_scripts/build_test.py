"""Write the TEST script (DRUCHII_TEST_MOD, was Druchii_Cult-TEST_MOD) from test_template.lua, with the top level of every building chain.

The TEST script (author 2026-11-29, v2 2026-11-30) sets up a new campaign for testing, for whichever faction is
being played: settlement at tier 5, its buildings at their top level, a faction list of buildings in the empty
slots, gold (and slaves for Dark Elves), characters at level 30. See test_template.lua.

TOP = chain -> its highest level, from the game's building_levels plus every Druchii_* master pack (the Cult's
own chains). Chains that branch (several buildings on the same level) are left out, so the script never picks a
branch for the author. Every FILL building must be in TOP (checked here).

Usage: build_test.py <TEST mod folder>   (e.g. "../DRUCHII_TEST_MOD"), then pack it with build_pack.py.
"""
import collections, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table

root = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
masters = os.path.dirname(here)

levels = collections.defaultdict(dict)        # chain -> level name -> level number
sources = [Pack(DATA + r'\db.pack')] + [Pack(p) for p in sorted(glob.glob(os.path.join(masters, 'Druchii_*.pack')))
                                         if 'TEST' not in p]
for pack in sources:
    try:
        rows = table(pack, 'building_levels_tables')
    except Exception:
        continue
    for r in rows:
        levels[r['chain']][r['level_name']] = r['level']

top, branched = {}, 0
for chain, names in levels.items():
    best = max(names.values())
    at_top = [n for n, lv in names.items() if lv == best]
    if len(at_top) == 1 and len(set(names.values())) == len(names):
        top[chain] = at_top[0]
    else:
        branched += 1

# ITEMS (2026-12-03, author): every item/follower the Druchii packs add or change (mounts left out: they're mount
# choices, not items) plus the quest items of every Dark Elf legendary lord (quests counted as done), into the test
# faction's item pool. The Cult's own packs go to the Cult only; the rest to every Dark Elf faction.
DEF_SUBCULTURE, CULT = 'wh2_main_sc_def_dark_elves', 'wh2_main_def_cult_of_pleasure'
CULT_PACKS = {'Druchii_Cult-of-Pleasure_MOD.pack', 'Druchii_Cult-Characters_MOD.pack'}
items = {DEF_SUBCULTURE: [], CULT: []}
anc_rows, allowed_agents, allowed_subtypes = {}, collections.defaultdict(set), collections.defaultdict(set)
for pack in sources:                    # vanilla first, then the Druchii packs (their rows win / add)
    for t, col, out in (('ancillary_to_included_agents_tables', 'agent', allowed_agents),
                        ('ancillaries_included_agent_subtypes_tables', 'agent_subtype', allowed_subtypes)):
        try:
            for r in table(pack, t):
                out[r['ancillary']].add(r[col])
        except Exception:
            pass
    try:
        anc_rows.update({r['key']: r for r in table(pack, 'ancillaries_tables')})
    except Exception:
        pass
for p in sorted(glob.glob(os.path.join(masters, 'Druchii_*.pack'))):
    if 'TEST' in p:
        continue
    try:
        rows = table(Pack(p), 'ancillaries_tables')
    except Exception:
        continue
    for r in rows:
        if r['category'] != 'mount':
            items[CULT if os.path.basename(p) in CULT_PACKS else DEF_SUBCULTURE].append(r['key'])
# Legacy items left out (still in the data for old saves): the Cult's Convent Black Staff copy is the modded Black
# Staff now (2026-12-03, author), and the faction gets the Black Staff itself.
LEGACY = {'druchii_cult_anc_arcane_item_convent_black_staff'}
# LEGENDARY (2026-12-03, author): the Dark Elf legendary lords' quest items go straight onto those lords (equipped), not
# into the pool: agent subtype -> its quest items (CA's character_ancillary_quest_ui_details).
_def_subtypes = {r['key'] for r in table(sources[0], 'agent_subtypes_tables') if '_def_' in r['key']}
legendary = collections.defaultdict(list)
for r in table(sources[0], 'character_ancillary_quest_ui_details_tables'):
    if r['agent_subtype'] in _def_subtypes:
        legendary[r['agent_subtype']].append(r['ancillary'])
quest_items = {a for v in legendary.values() for a in v}
# RITES and QUESTS (2026-12-06, author): read from CA's own scripts in data_script.pack, so they follow game patches.
# RITES = culture -> every rite CA's wh2_campaign_rites.lua locks behind a condition (all cultures: the TEST script
# runs for any faction). QUESTS = Dark Elf legendary lord subtype -> {quest item, mission} from the main_warhammer
# wh_quests.lua (the lords in LEGENDARY only, whose items the script equips).
_script = Pack(os.path.join(DATA, 'data_script.pack'))
def _ca_lua(path):
    for f in _script.files:
        if f.lower().replace('\\', '/') == path:
            return _script.read(f).decode('utf-8', 'replace')
    raise SystemExit('not in data_script.pack: ' + path)
rites = collections.defaultdict(list)
for culture, rite in re.findall(r'\["culture"\]\s*=\s*"([a-z0-9_]+)",\s*\["rite_name"\]\s*=\s*"([a-z0-9_]+)"',
                                _ca_lua('script/campaign/wh2_campaign_rites.lua')):
    if rite not in rites[culture]:
        rites[culture].append(rite)
quests, _subtype = collections.defaultdict(list), None
for line in _ca_lua('script/campaign/main_warhammer/wh_quests.lua').splitlines():
    m = re.match(r'\s*\["([a-z0-9_]+)"\]\s*=\s*\{', line)
    if m:
        _subtype = m.group(1)
    m = re.match(r'\s*\{\s*"[a-z_]+"\s*,\s*"([a-z0-9_]+)"\s*,\s*"([a-z0-9_]+)"', line)
    if m and _subtype in legendary:
        quests[_subtype].append(m.groups())
assert len(rites['wh2_main_def_dark_elves']) >= 8, rites['wh2_main_def_dark_elves']
assert quests['wh2_main_def_malekith'] and quests['wh2_main_def_morathi'], dict(quests)
assert all(a in legendary[s] for s, v in quests.items() for a, _ in v)
items[DEF_SUBCULTURE] = sorted(set(items[DEF_SUBCULTURE]) - LEGACY - quest_items)
items[CULT] = sorted(set(items[CULT]) - set(items[DEF_SUBCULTURE]) - LEGACY - quest_items)
# FOLLOWERS (2026-12-03, author): followers can't sit in the faction's item pool, so they go onto a character who may
# take them (the faction leader first): key -> {agent types, subtypes (empty = any)}.
# A follower: category "general" with subcategory "follower", or empty like CA's character followers (Malus's,
# Tullaris since 2026-12-03); banners, marks, gifts etc. stay pool items.
def is_follower(a):
    r = anc_rows[a]
    return r['category'] == 'general' and r['subcategory'] in ('follower', '')
followers = {k: [a for a in v if is_follower(a)] for k, v in items.items()}
items = {k: [a for a in v if not is_follower(a)] for k, v in items.items()}
assert 'druchii_hg_anc_follower_tullaris_dreadbringer' in followers[DEF_SUBCULTURE]
assert 'druchii_items_anc_weapon_the_first_draich' in items[DEF_SUBCULTURE]

lua = open(os.path.join(here, 'test_template.lua'), encoding='utf-8').read()
fill = set(re.findall(r'^\s*"([a-z0-9_]+)",', lua, re.M))
missing = sorted(b for b in fill if b not in top.values())
assert not missing, ('FILL buildings that are not a chain top', missing)
assert lua.count('--@TOP@') == 1 and lua.count('--@ITEMS@') == 1
lua = lua.replace('--@ITEMS@', 'local ITEMS = {   -- faction or subculture -> items (generated by build_test.py)\n'
                  + ''.join(f'\t["{k}"] = {{\n' + ''.join(f'\t\t"{a}",\n' for a in v) + '\t},\n' for k, v in items.items())
                  + '}\n'
                  + 'local FOLLOWERS = {   -- faction or subculture -> followers, given to a character who may take them\n'
                  + ''.join(f'\t["{k}"] = {{\n' + ''.join(
                      f'\t\t{{ key = "{a}", agents = {{ ' + ', '.join(f'"{x}"' for x in sorted(allowed_agents[a]))
                      + ' }, subtypes = { ' + ', '.join(f'"{x}"' for x in sorted(allowed_subtypes[a])) + ' } },\n'
                      for a in v) + '\t},\n' for k, v in followers.items())
                  + '}\n'
                  + 'local LEGENDARY = {   -- legendary lord subtype -> its quest items, equipped (generated by build_test.py)\n'
                  + ''.join(f'\t["{k}"] = {{ ' + ', '.join(f'"{a}"' for a in v) + ' },\n' for k, v in sorted(legendary.items()))
                  + '}\n'
                  + 'local RITES = {   -- culture -> rites CA locks behind a condition (generated from CA\'s wh2_campaign_rites.lua)\n'
                  + ''.join(f'\t["{k}"] = {{ ' + ', '.join(f'"{r}"' for r in v) + ' },\n' for k, v in sorted(rites.items()))
                  + '}\n'
                  + 'local QUESTS = {   -- legendary lord subtype -> { quest item, quest mission } (generated from CA\'s wh_quests.lua)\n'
                  + ''.join(f'\t["{k}"] = {{ ' + ', '.join(f'{{ "{a}", "{m}" }}' for a, m in v) + ' },\n' for k, v in sorted(quests.items()))
                  + '}')
lua = lua.replace('--@TOP@', 'local TOP = {   -- chain -> top level (generated by build_test.py; branched chains left out)\n'
                  + ''.join(f'\t["{c}"] = "{b}",\n' for c, b in sorted(top.items())) + '}')
path = os.path.join(root, 'script', 'campaign', 'mod', 'druchii_TEST.lua')
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, 'w', encoding='utf-8', newline='\n').write(lua)
print('TEST script:', len(top), 'chain tops,', branched, 'branched chains left out,', len(fill), 'fill buildings;',
      {k: len(v) for k, v in items.items()}, 'pool items,', {k: len(v) for k, v in followers.items()}, 'followers,', len(quest_items), 'legendary items for', len(legendary), 'lords;',
      sum(len(v) for v in rites.values()), 'rites for', len(rites), 'cultures;', sum(len(v) for v in quests.values()),
      'quest missions for', len(quests), 'lords')
