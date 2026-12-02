"""Write Druchii_Magic-Items_MOD's DB tables and loc file into a pack source folder.

The author's pack (2026-12-02) for magic items of NON-named Dark Elves: new items, and overrides of CA's own items.
Legendary / named characters' items stay in their own mods (Malekith's in Druchii_Malekith_MOD).

Item rows can't be deleted, only overridden: `ancillaries` rows by key, `ancillary_to_effects` rows by ancillary +
effect (same effect = new value), and new effects added. Use own effect keys for anything new.

Items:
  Black Staff (CA's wh2_main_anc_arcane_item_black_staff; 2026-12-02, author: the Cult's former "Convent Black
  Staff" folded into CA's item): spell intensity +25% (CA +10%), spell targeting range +25%, barrier +200, bound
  spell kept, rare (blue). Every Dark Elf faction; it still drops normally. Only Sorceresses and Supreme
  Sorceresses may carry it (CA's whitelist table, as the Staff of Nagash is Arkhan-only): not Morathi. The Cult
  characters pack adds its two Slaanesh Sorceress copies to this whitelist. The Cult's Sacrifice to Slaanesh rite
  gives this item.

Usage: build_magic_items.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Magic-Items_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


effects_by_key = {r['effect']: r for r in table(db, 'effects_tables')}
subtypes = {r['key'] for r in table(db, 'agent_subtypes_tables')}

# --------------------------------------------------------------------------
# Black Staff
# --------------------------------------------------------------------------
BLACK_STAFF = 'wh2_main_anc_arcane_item_black_staff'
STAFF_INTENSITY = 25.0          # CA: +10
STAFF_RANGE = 25.0
STAFF_BARRIER = 200.0
STAFF_RANGE_EFFECT = 'druchii_items_effect_black_staff_spell_range'
STAFF_SUBTYPES = ['wh2_main_def_sorceress_dark', 'wh2_main_def_sorceress_fire', 'wh2_main_def_sorceress_shadow',
                  'wh2_dlc10_def_sorceress_death', 'wh2_dlc10_def_sorceress_beasts',
                  'wh2_dlc10_def_supreme_sorceress_dark', 'wh2_dlc10_def_supreme_sorceress_fire',
                  'wh2_dlc10_def_supreme_sorceress_shadow', 'wh2_dlc10_def_supreme_sorceress_death',
                  'wh2_dlc10_def_supreme_sorceress_beasts']
assert all(s in subtypes for s in STAFF_SUBTYPES), [s for s in STAFF_SUBTYPES if s not in subtypes]
assert 'wh2_main_def_morathi' not in STAFF_SUBTYPES

staff = next(r for r in table(db, 'ancillaries_tables') if r['key'] == BLACK_STAFF)
add('ancillaries_tables', **dict(staff, uniqueness_score=150))       # rare (CA's rare items score 130-150; was 100)
for s in STAFF_SUBTYPES:
    add('ancillaries_included_agent_subtypes_tables', agent_subtype=s, ancillary=BLACK_STAFF)
vanilla_rows = [r for r in table(db, 'ancillary_to_effects_tables') if r['ancillary'] == BLACK_STAFF]
assert any(r['effect'] == 'wh3_main_effect_spell_mastery' for r in vanilla_rows), vanilla_rows
for r in vanilla_rows:
    if r['effect'] == 'wh3_main_effect_spell_mastery':
        add('ancillary_to_effects_tables', **dict(r, value=STAFF_INTENSITY))   # same key: overrides CA's +10
add('ancillary_to_effects_tables', ancillary=BLACK_STAFF, effect='wh3_main_effect_battle_barrier_health_add',
    effect_scope='character_to_character_own', value=STAFF_BARRIER)
# Spell targeting range over every lore group (as CA's wh3_main_effect_spell_targeting_range_all), own key and text.
range_groups = {r['special_ability_group'] for r in table(db, 'effect_bonus_value_special_ability_group_junctions_tables')
                if r['effect'] == 'wh3_main_effect_spell_targeting_range_all'}
add('effects_tables', **dict(effects_by_key['wh3_main_effect_spell_targeting_range_all'], effect=STAFF_RANGE_EFFECT))
for group in sorted(range_groups):
    add('effect_bonus_value_special_ability_group_junctions_tables', bonus_value_id='target_intercept_range_mod',
        effect=STAFF_RANGE_EFFECT, special_ability_group=group)
loc[f'effects_description_{STAFF_RANGE_EFFECT}'] = 'Targeting range: %+n% for spells'
add('ancillary_to_effects_tables', ancillary=BLACK_STAFF, effect=STAFF_RANGE_EFFECT,
    effect_scope='character_to_character_own', value=STAFF_RANGE)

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
print('magic items:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
