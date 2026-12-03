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
# v2 (author 2026-12-03): spell intensity only for Lore of Dark Magic and Lore of Slaanesh spells. CA's general row
# (+10% for every spell) can't be deleted, so it is set to 0; the intensity comes from an own per-spell effect (bonus
# spell_mastery_percentage_mod on each spell of the two lores, upgraded versions included: CA's pattern for "Spell
# intensity +n% for Lore of Undeath spells").
STAFF_LORE_INTENSITY = 'druchii_items_effect_black_staff_intensity_dark_slaanesh'
STAFF_LORES = ('wh2_main_lore_dark_magic', 'wh2_main_lore_dark_magic_upgraded', 'wh3_main_lore_slaanesh',
               'wh3_main_lore_slaanesh_upgraded')
for r in vanilla_rows:
    if r['effect'] == 'wh3_main_effect_spell_mastery':
        add('ancillary_to_effects_tables', **dict(r, value=0.0))     # same key: overrides CA's +10 (v1: +25 for all)
lore_spells = sorted({r['unit_special_abilities'] for r in table(db, 'special_ability_groups_to_unit_abilities_junctions_tables')
                      if r['special_ability_groups'] in STAFF_LORES})
abilities = {r['key'] for r in table(db, 'unit_abilities_tables')}
assert lore_spells and all(s in abilities for s in lore_spells), lore_spells
add('effects_tables', **dict(effects_by_key['wh3_dlc29_spell_intensity_undeath'], effect=STAFF_LORE_INTENSITY))
for s in lore_spells:
    add('effect_bonus_value_unit_ability_junctions_tables', effect=STAFF_LORE_INTENSITY,
        bonus_value_id='spell_mastery_percentage_mod', unit_ability=s)
loc[f'effects_description_{STAFF_LORE_INTENSITY}'] = 'Spell intensity: %+n% for Lore of Dark Magic and Lore of Slaanesh spells'
add('ancillary_to_effects_tables', ancillary=BLACK_STAFF, effect=STAFF_LORE_INTENSITY,
    effect_scope='character_to_character_own', value=STAFF_INTENSITY)
print('Black Staff intensity: %d spells of' % len(lore_spells), STAFF_LORES)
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
# The First Draich (2026-12-03, author): rare Dark Elf magic weapon. Melee attack +10, armour-piercing damage +30 and
# the Executioner attribute (CA's own item effect wh3_dlc24_effect_attribute_enable_executor: executes enemies below
# 20% hit points). A copy of CA's Crimson Death row (Dark Elves only, drops normally), rare.
# --------------------------------------------------------------------------
DRAICH = 'druchii_items_anc_weapon_the_first_draich'
_crimson = next(r for r in table(db, 'ancillaries_tables') if r['key'] == 'wh2_main_anc_weapon_crimson_death')
add('ancillaries_tables', **dict(_crimson, key=DRAICH, uniqueness_score=150))
add('ancillary_info_tables', ancillary=DRAICH)
for r in table(db, 'ancillary_to_included_agents_tables'):
    if r['ancillary'] == 'wh2_main_anc_weapon_crimson_death':
        add('ancillary_to_included_agents_tables', **dict(r, ancillary=DRAICH))
for effect, value in (('wh_main_effect_character_stat_melee_attack', 10.0), ('wh_main_effect_character_stat_ap_damage', 30.0),
                      ('wh3_dlc24_effect_attribute_enable_executor', 1.0)):
    assert effect in effects_by_key, effect
    add('ancillary_to_effects_tables', ancillary=DRAICH, effect=effect, effect_scope='character_to_character_own', value=value)
loc[f'ancillaries_onscreen_name_{DRAICH}'] = 'The First Draich'
loc[f'ancillaries_colour_text_{DRAICH}'] = (
    'This weapon claimed the first victim during the great sacrifice which led to the creation of the Executioners, '
    'and it has thirsted for blood ever since.')
loc[f'ancillaries_explanation_text_{DRAICH}'] = ''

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
