"""Tech tooltip portrait check: lists technologies whose tooltip would show the same unit card more than once.

The tech tooltip draws a unit card for every unit record in the unit sets of the tech's effects (vanilla effects on
the tech included). Units in several sets, and mount variants of one character (they share one card,
unit_variants.unit_card), therefore repeat. Caste-based sets (CA's 'lords' / 'heroes', or a caste row with excludes)
list no records and draw no cards. Effects whose key ends in '_hidden' are skipped (hidden twin effects).

Usage: techcheck.py <mod pack source folder>     (needs PYTHONPATH=tools/pylib and TWPACK_SCHEMA, as refcheck.py)
Prints "DUP <technology> [cards]" per problem and "checked N techs" at the end.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Faction_Dark_Elves', '_build_scripts'))
from twpack import Pack, DATA, table, parse_db

root = sys.argv[1]
db = Pack(DATA + '/db.pack')


def mod_rows(t):
    """All rows of table t in the mod folder (every fragment file)."""
    folder = os.path.join(root, 'db', t)
    rows = []
    if os.path.isdir(folder):
        for name in os.listdir(folder):
            rows += parse_db(t, open(os.path.join(folder, name), 'rb').read())[1]
    return rows


members = collections.defaultdict(set)
for r in list(table(db, 'unit_set_to_unit_junctions_tables')) + mod_rows('unit_set_to_unit_junctions_tables'):
    if r['unit_record'] and not r['exclude']:
        members[r['unit_set']].add(r['unit_record'])

eff_sets = collections.defaultdict(set)
for r in list(table(db, 'effect_bonus_value_ids_unit_sets_tables')) + mod_rows('effect_bonus_value_ids_unit_sets_tables'):
    eff_sets[r['effect']].add(r['unit_set'])
for jt, et, kcol in [
        ('unit_set_unit_attribute_junctions_tables', 'effect_bonus_value_unit_set_unit_attribute_junctions_tables', 'unit_set_attribute'),
        ('unit_set_special_ability_phase_junctions_tables', 'effect_bonus_value_unit_set_special_ability_phase_junctions_tables',
         'unit_set_special_ability_phase_junction'),
        ('unit_set_unit_ability_junctions_tables', 'effect_bonus_value_unit_set_unit_ability_junctions_tables', 'unit_set_ability')]:
    keys = {r['key']: r['unit_set'] for r in list(table(db, jt)) + mod_rows(jt)}
    for r in list(table(db, et)) + mod_rows(et):
        if r[kcol] in keys:
            eff_sets[r['effect']].add(keys[r[kcol]])

card = {}
for r in table(db, 'unit_variants_tables'):
    card.setdefault(r['unit'], r['unit_card'])

mod_te = collections.defaultdict(list)
for r in mod_rows('technology_effects_junction_tables'):
    mod_te[r['technology']].append(r['effect'])
vanilla_te = collections.defaultdict(list)
for r in table(db, 'technology_effects_junction_tables'):
    vanilla_te[r['technology']].append(r['effect'])

for tech in sorted(mod_te):
    effects = [e for e in mod_te[tech] + vanilla_te.get(tech, []) if not e.endswith('_hidden')]
    units = {u for e in effects for s in eff_sets.get(e, ()) for u in members[s]}
    seen = collections.Counter(card.get(u, u) for u in units)
    dup = sorted(c for c, n in seen.items() if n > 1)
    if dup:
        print('DUP', tech, dup)
print('checked', len(mod_te), 'techs')
