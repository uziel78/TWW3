"""Write Druchii_Magic-Items_MOD's DB tables and loc file into a pack source folder.

The author's pack (2026-12-02) for magic items of NON-named Dark Elves: new items, and overrides of CA's own items.
Legendary / named characters' items stay in their own mods (Malekith's in Druchii_Malekith_MOD).

Item rows can't be deleted, only overridden: `ancillaries` rows by key, `ancillary_to_effects` rows by ancillary +
effect (same effect = new value), and new effects added. Use own effect keys for anything new.

Items:
  Black Staff (CA's wh2_main_anc_arcane_item_black_staff; 2026-12-02, author: the Cult's former "Convent Black
  Staff" folded into CA's item): spell intensity +10% (CA's) and +15% more for Lore of Dark Magic and Lore of
  Slaanesh spells (v3, 2026-12-06), spell targeting range +25%, barrier +200, bound spell kept, rare (score 150, CA's rare band; v4, author 2026-12-08: was legendary 200 in v3). Every Dark Elf faction; it can still drop at random. Only Sorceresses and Supreme
  Sorceresses may carry it (CA's whitelist table, as the Staff of Nagash is Arkhan-only): not Morathi. The Cult
  characters pack adds its two Slaanesh Sorceress copies to this whitelist. The Cult's Sacrifice to Slaanesh rite
  gives this item.
  The First Draich: rare Dark Elf magic weapon (see its section).
  Banner of Nagarythe (2026-12-06, author): legendary Dark Elf magic standard, never dropped. The script
  (script/campaign/mod/druchii_items_banner_of_nagarythe.lua, hand-written) puts it in Naggarond's items the first
  time Naggarond holds Tor Anlec (captured, settled or through confederation), with a lore popup for a human player.
  Effects (v2): an aura from the unit that carries it (leadership +15, physical resistance +10%, 60 m) and Unbreakable
  for that unit. Large lore popup: Malekith's loyalists in Nagarythe kept it for his return.

Usage: build_magic_items.py <pack source folder>   (keep script/: hand-written Lua)
"""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twpack
twpack.round = lambda x, n=None: x      # exact F32 values in copied ability rows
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
STAFF_GENERAL_INTENSITY = 10.0  # CA's own row, every spell (v3, author 2026-12-06)
STAFF_INTENSITY = 15.0          # on top, Lore of Dark Magic and Lore of Slaanesh spells only (v2: 25, alone)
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
# v3 (author 2026-12-06, one rarity step up from rare 150): legendary 200. randomly_dropped stays CA's True, as on
# CA's two random-drop 200 items, so it can still drop (rare at that score); the rite still gives it.
assert staff['randomly_dropped'], staff
# v4 (author 2026-12-08): back to rare (blue) 150, as v2 (CA's rare items score 130-150; CA's own 100 is uncommon).
add('ancillaries_tables', **dict(staff, uniqueness_score=150))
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
# v3 (author 2026-12-06): CA's general row (+10% for every spell) is back as it is (v2 set it to 0); the lore effect adds
# +15% for the two lores on top (both bonus value spell_mastery_percentage_mod, so they add up).
for r in vanilla_rows:
    if r['effect'] == 'wh3_main_effect_spell_mastery':
        assert r['value'] == STAFF_GENERAL_INTENSITY, r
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
# Banner of Nagarythe (2026-12-06, author): legendary Dark Elf magic standard. Set up like CA's Banner of Avelorn
# (High Elf legendary standard): ancillary (category general, subcategory banner, agent general) -> its battle banner
# (banners: effect bundle on the unit that carries it, any unit) -> the bundle switches on a passive ability.
# The passive is the aura (leadership, physical resistance): CA's "Dark Renown" (lord passive, aura on own and nearby allied units) copied with
# its Contempt-only flag left out, range 60 m (Dark Renown 55 m; CA's leadership auras are mostly 35 or 55 m).
# Item row: score 200 (legendary), never dropped / stolen / destroyed, Dark Elves only (CA's DE item set). The
# script gives it; it is not unique_to_world (that flag stopped Tullaris being re-equipped).
# --------------------------------------------------------------------------
BANNER = 'druchii_items_anc_magic_standard_banner_of_nagarythe'
BANNER_BATTLE = 'druchii_items_banner_magic_standard_banner_of_nagarythe'
BANNER_BUNDLE = 'druchii_items_bundle_anc_magic_standard_banner_of_nagarythe'
BANNER_PASSIVE = 'druchii_items_passive_banner_of_nagarythe'
BANNER_ENABLE = 'druchii_items_effect_enable_banner_of_nagarythe'
# v2 (author 2026-12-06, options 1, 5 and 9): aura leadership +15 (was +10) and physical resistance +10%; the unit
# carrying it is Unbreakable (CA's attribute effect on the banner bundle, as on the Banner of the Fallen Kings).
BANNER_RANGE = 60.0
BANNER_LEADERSHIP = 15.0
BANNER_PHYSICAL_RESISTANCE = 10.0
BANNER_UNBREAKABLE = 'wh_main_effect_attribute_enable_unbreakable'
AVELORN = 'wh2_dlc10_anc_magic_standard_banner_of_avelorn'
AVELORN_PASSIVE = 'wh2_dlc10_item_passive_banner_of_avelorn'
DARK_RENOWN = 'wh3_dlc23_lord_passive_dark_renown'
T = lambda name: table(db, name)

_avelorn = next(r for r in T('ancillaries_tables') if r['key'] == AVELORN)
assert _avelorn['subcategory'] == 'banner' and _avelorn['uniqueness_score'] == 200 and not _avelorn['randomly_dropped']
add('ancillaries_tables', **dict(_avelorn, key=BANNER, type=BANNER, provided_banner=BANNER_BATTLE,
                                 faction_set='anc_set_exclusive_dark_elves', unique_to_world=False))
add('ancillary_info_tables', ancillary=BANNER)
_icon = next(r for r in T('ancillary_types_tables') if r['type'] == 'wh2_main_anc_magic_standard_dread_banner')
add('ancillary_types_tables', **dict(_icon, type=BANNER))               # CA's Dread Banner icon
for r in T('ancillary_to_included_agents_tables'):
    if r['ancillary'] == AVELORN:
        add('ancillary_to_included_agents_tables', **dict(r, ancillary=BANNER))
_battle = next(r for r in T('banners_tables') if r['banner'] == 'wh2_dlc10_banner_magic_standard_banner_of_avelorn')
add('banners_tables', **dict(_battle, banner=BANNER_BATTLE, effect_bundle=BANNER_BUNDLE))
for r in T('banners_permitted_unit_sets_tables'):
    if r['banner'] == _battle['banner']:
        add('banners_permitted_unit_sets_tables', **dict(r, banner=BANNER_BATTLE))
_bundle = next(r for r in T('effect_bundles_tables') if r['key'] == _battle['effect_bundle'])
add('effect_bundles_tables', **dict(_bundle, key=BANNER_BUNDLE, localised_title='Banner of Nagarythe', localised_description=''))
loc[f'effect_bundles_localised_title_{BANNER_BUNDLE}'] = 'Banner of Nagarythe'
loc[f'effect_bundles_localised_description_{BANNER_BUNDLE}'] = ''

# The aura: Avelorn's item-passive ability row (item ability type and icon), Dark Renown's special ability and phase.
_taken_ids = {r['unique_id'] for r in T('unit_special_abilities_tables')}
_uid = zlib.crc32(BANNER_PASSIVE.encode()) & 0x7fffffff
while _uid in _taken_ids:
    _uid = (_uid + 1) & 0x7fffffff
_ability = next(r for r in T('unit_abilities_tables') if r['key'] == AVELORN_PASSIVE)
_special = next(r for r in T('unit_special_abilities_tables') if r['key'] == DARK_RENOWN)
_link = next(r for r in T('special_ability_to_special_ability_phase_junctions_tables') if r['special_ability'] == DARK_RENOWN)
_phase = next(r for r in T('special_ability_phases_tables') if r['id'] == _link['phase'])
assert _special['passive'] and _special['effect_range'] == 55.0, _special
add('unit_abilities_tables', **dict(_ability, key=BANNER_PASSIVE, requires_effect_enabling=True))
add('unit_special_abilities_tables', **dict(_special, key=BANNER_PASSIVE, unique_id=_uid, effect_range=BANNER_RANGE))
add('special_ability_phases_tables', **dict(_phase, id=BANNER_PASSIVE))
add('special_ability_to_special_ability_phase_junctions_tables', **dict(_link, special_ability=BANNER_PASSIVE, phase=BANNER_PASSIVE))
add('special_ability_phase_stat_effects_tables', phase=BANNER_PASSIVE, stat='stat_morale', value=BANNER_LEADERSHIP, how='add')
add('special_ability_phase_stat_effects_tables', phase=BANNER_PASSIVE, stat='stat_resistance_physical',
    value=BANNER_PHYSICAL_RESISTANCE, how='add')
loc[f'unit_abilities_onscreen_name_{BANNER_PASSIVE}'] = 'Banner of Nagarythe'
loc[f'unit_abilities_tooltip_text_{BANNER_PASSIVE}'] = (
    "The Witch King's own standard. Beneath it, no Dark Elf forgets the wrongs done to Nagarythe, nor gives ground "
    'to those who did them. Leadership and physical resistance bonus for the carrying unit and allied units nearby.')
loc[f'special_ability_phases_onscreen_name_{BANNER_PASSIVE}'] = ''
add('effects_tables', **dict(effects_by_key['wh2_dlc10_effect_ability_enable_banner_of_avelorn'], effect=BANNER_ENABLE))
loc[f'effects_description_{BANNER_ENABLE}'] = 'Passive ability: "Banner of Nagarythe"'
add('effect_bonus_value_unit_ability_junctions_tables', effect=BANNER_ENABLE, bonus_value_id='enable', unit_ability=BANNER_PASSIVE)
_junction = next(r for r in T('effect_bundles_to_effects_junctions_tables') if r['effect_bundle_key'] == _battle['effect_bundle'])
assert _junction['effect_scope'] == 'character_to_character_own_banner' and _junction['value'] == 1.0, _junction
add('effect_bundles_to_effects_junctions_tables', **dict(_junction, effect_bundle_key=BANNER_BUNDLE, effect_key=BANNER_ENABLE))
assert BANNER_UNBREAKABLE in effects_by_key
add('effect_bundles_to_effects_junctions_tables', **dict(_junction, effect_bundle_key=BANNER_BUNDLE, effect_key=BANNER_UNBREAKABLE))

loc[f'ancillaries_onscreen_name_{BANNER}'] = 'Banner of Nagarythe'
loc[f'ancillaries_colour_text_{BANNER}'] = (
    "The greatest of Nagarythe's lost treasures, woven through with silver thread and set with pearls and diamonds. "
    "It is the Witch King's personal standard, and proclaims his right to rule not only Naggaroth but all ten "
    'kingdoms of Ulthuan.')
loc[f'ancillaries_explanation_text_{BANNER}'] = ''

# The popup when the script gives it (v2, author 2026-12-06: lore of Malekith's loyalists in Nagarythe keeping the
# banner for his return). A large incident like Kouran's (CA's is_large_incident layout), CA's Dark Elf treasure
# picture, payload-less.
BANNER_INCIDENT = 'druchii_items_incident_banner_of_nagarythe'
_large = next(r for r in T('incidents_tables') if r['key'] == 'wh3_cp1_cth_khrone_invasion_tigers')
assert _large['is_large_incident']
add('incidents_tables', **dict(_large, key=BANNER_INCIDENT, ui_image='wh2_treasure_hunt'))
loc[f'incidents_localised_title_{BANNER_INCIDENT}'] = 'The Banner of Nagarythe'
loc[f'incidents_localised_description_{BANNER_INCIDENT}'] = (
    "When the Sundering tore Ulthuan apart, not all of Nagarythe followed the Witch King across the sea. In the "
    'shattered towers and mountain holds of the north, a few families sworn to Malekith stayed behind, hidden among '
    'the very people who had cast him out. With them they kept the greatest of the treasures of Nagarythe: his own '
    'standard, woven through with silver thread and set with pearls and diamonds.\n\n'
    'For more than five thousand years they guarded it in secret, handing it from parent to child in the cellars '
    "beneath ruined Anlec. The Shadow Warriors hunted them without rest, for to Alith Anar's folk the banner is too "
    'steeped in betrayal to be anything but destroyed. Many of its keepers died under their knives, and not one of '
    'them gave up its hiding place.\n\n'
    "Now the Witch King's host stands in Anlec once more, and the last of the keepers have come out of the shadows. "
    "They kneel before his warriors and lay the banner at their feet: proof, they say, that Malekith was always "
    "Aenarion's true heir and the rightful ruler of all ten kingdoms of Ulthuan, and that Nagarythe never forgot "
    'it.\n\n'
    "The Banner of Nagarythe has been added to your faction's items.")
loc[f'incidents_button_text_{BANNER_INCIDENT}'] = 'Nagarythe remembers'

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
