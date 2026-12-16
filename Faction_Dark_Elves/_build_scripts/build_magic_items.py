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
  Not for the Cult (2026-12-14, author): Cloak of Hag Graef and Armour of Living Death use an own faction set (Dark
  Elves minus the Cult of Pleasure), so the Cult never gets them. The Banner of Nagarythe too (2026-12-16).
  The Cult's replacement (2026-12-14, author): a new Soulstone (arcane item, Cult only, miscast base chance -35%). The
  Rod of Command is already the Cult's (build_cult.py section 26).
  More Cult-only pieces (2026-12-14, author): Demon Dagger (weapon: Spirit Leech + Inevitable End attacks) and the
  Wyrd-spawn Familiar (follower: all enemies Revealed in battle, ambush defence +20%, ambush success +10%).
  Dark Feather's Cloaks (2026-12-14, author): a magic standard for Dark Riders only (Stalk, Causes Fear, Discouraged
  attacks), every Dark Elf faction, drops normally.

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
# --------------------------------------------------------------------------
# Not for the Cult of Pleasure (author 2026-12-14): Cloak of Hag Graef and Armour of Living Death leave the Cult's
# rotation. Own faction set = the Dark Elf culture with the Cult removed (CA's "remove" rows, as its
# slaanesh_seducible_factions); both items' rows overridden with it, nothing else changed. Drops and CA's random-item
# picker (ancillary_is_available_to_faction) follow the set; every other Dark Elf faction still gets them.
# --------------------------------------------------------------------------
NOT_CULT_SET = 'druchii_items_set_dark_elves_not_cult'
NOT_CULT_ITEMS = ['wh2_main_anc_armour_cloak_of_hag_graef', 'wh2_main_anc_armour_armour_of_living_death']
add('faction_sets_tables', key=NOT_CULT_SET)
add('faction_set_items_tables', set=NOT_CULT_SET, culture='wh2_main_def_dark_elves', faction='', subculture='',
    remove=False, id=zlib.crc32((NOT_CULT_SET + 'culture').encode()) & 0x7fffffff)
add('faction_set_items_tables', set=NOT_CULT_SET, culture='', faction='wh2_main_def_cult_of_pleasure', subculture='',
    remove=True, id=zlib.crc32((NOT_CULT_SET + 'cult').encode()) & 0x7fffffff)
for _r in table(db, 'ancillaries_tables'):
    if _r['key'] in NOT_CULT_ITEMS:
        assert _r['faction_set'] == 'anc_set_exclusive_dark_elves', _r
        add('ancillaries_tables', **dict(_r, faction_set=NOT_CULT_SET))
assert sum(r['key'] in NOT_CULT_ITEMS for r in out_tables['ancillaries_tables']) == 2
# The Banner of Nagarythe too (author 2026-12-16): Malekith's loyalists' banner is no item for the Cult.
_banner_row = next(r for r in out_tables['ancillaries_tables'] if r['key'] == BANNER)
_banner_row['faction_set'] = NOT_CULT_SET

# --------------------------------------------------------------------------
# The Cult's replacement (author 2026-12-14). (The Rod of Command was also asked for: it is already the Cult's since
# 2026-11-25, through build_cult.py section 26, with the Slaaneshi Familiar and the other Slaanesh items.)
# --------------------------------------------------------------------------
CULT = 'wh2_main_def_cult_of_pleasure'
# Soulstone: new arcane item, Cult of Pleasure only, drops normally. Miscast base chance -50% (CA's own character
# effect wh_main_effect_character_stat_miscast; CA's items use -10/-15, its strongest use is Mother Ostankya's -50 for
# her Hag Witches). Only overcast spells can miscast (CA's base 0.5). Score 145, as the Armour of Living Death it
# replaces. A copy of CA's Tome of Furion row (arcane item, drops), generic arcane icon.
SOULSTONE = 'druchii_items_anc_arcane_item_soulstone'
CULT_ONLY_SET = 'druchii_items_set_cult_of_pleasure'
SOULSTONE_MISCAST = -35.0   # author 2026-12-14: -35 (first -50)
add('faction_sets_tables', key=CULT_ONLY_SET)
add('faction_set_items_tables', set=CULT_ONLY_SET, culture='', faction=CULT, subculture='', remove=False,
    id=zlib.crc32((CULT_ONLY_SET + CULT).encode()) & 0x7fffffff)
_tome = next(r for r in table(db, 'ancillaries_tables') if r['key'] == 'wh2_main_anc_arcane_item_tome_of_furion')
add('ancillaries_tables', **dict(_tome, key=SOULSTONE, uniqueness_score=145, faction_set=CULT_ONLY_SET))
add('ancillary_info_tables', ancillary=SOULSTONE)
assert 'wh_main_effect_character_stat_miscast' in effects_by_key
add('ancillary_to_effects_tables', ancillary=SOULSTONE, effect='wh_main_effect_character_stat_miscast',
    effect_scope='character_to_character_own', value=SOULSTONE_MISCAST)
loc[f'ancillaries_onscreen_name_{SOULSTONE}'] = 'Soulstone'
loc[f'ancillaries_colour_text_{SOULSTONE}'] = (
    'This gem holds the tortured soul of a sacrificed wizard. If a Sorceress is in danger of losing control of her '
    'magic she can try to feed the captured soul to the Daemons to save herself.')
loc[f'ancillaries_explanation_text_{SOULSTONE}'] = ''

# Demon Dagger (author 2026-12-14, option 5 "Soul Feast"): Cult-only magic weapon. Attacks cause Spirit Leech (CA's
# effect on Malus's Dagger of Souls: drains hit points) and Inevitable End (CA's effect on Heartseeker: blocks the
# victim's healing). A copy of CA's Venom Sword row (Dark Elf weapon, drops normally, score 100), Cult-only set.
DAGGER = 'druchii_items_anc_weapon_demon_dagger'
_venom = next(r for r in table(db, 'ancillaries_tables') if r['key'] == 'wh2_main_anc_weapon_venom_sword')
add('ancillaries_tables', **dict(_venom, key=DAGGER, faction_set=CULT_ONLY_SET))
add('ancillary_info_tables', ancillary=DAGGER)
for effect in ('wh2_dlc14_effect_character_stat_enable_spirit_leech_attacks', 'wh3_dlc26_effect_contact_phase_inevitable_end'):
    assert effect in effects_by_key, effect
    add('ancillary_to_effects_tables', ancillary=DAGGER, effect=effect, effect_scope='character_to_character_own', value=1.0)
loc[f'ancillaries_onscreen_name_{DAGGER}'] = 'Demon Dagger'
loc[f'ancillaries_colour_text_{DAGGER}'] = (
    'This dagger contains a powerful daemon of Slaanesh bound within it and has been used by the cult to slay traitors '
    'for millennia.')
loc[f'ancillaries_explanation_text_{DAGGER}'] = ''

# Wyrd-spawn Familiar (author 2026-12-14, option 1 + a medium option 2): Cult-only follower. All enemies permanently
# Revealed in battle (CA's effect and scope from the Lahmian Spy follower), ambush defence +20% and ambush success +10%
# (the middle of CA's follower / item values, same army scope). A copy of CA's Power Familiar row (follower that drops
# after battles, any character), own type with the Power Familiar's icon, score 100.
FAMILIAR = 'druchii_items_anc_follower_wyrd_spawn_familiar'
_power = next(r for r in table(db, 'ancillaries_tables') if r['key'] == 'wh3_dlc27_anc_follower_power_familiar')
_power_type = next(r for r in table(db, 'ancillary_types_tables') if r['type'] == _power['type'])
add('ancillary_types_tables', type=FAMILIAR, ui_icon=_power_type['ui_icon'])
add('ancillaries_tables', **dict(_power, key=FAMILIAR, type=FAMILIAR, uniqueness_score=100, faction_set=CULT_ONLY_SET))
add('ancillary_info_tables', ancillary=FAMILIAR)
for effect, value in (('wh3_main_effect_battle_reveal_all_enemies', 1.0),
                      ('wh_main_effect_force_army_campaign_ambush_defence_success_chance', 20.0),
                      ('wh_main_effect_force_army_campaign_ambush_attack_success_chance', 10.0)):
    assert effect in effects_by_key, effect
    add('ancillary_to_effects_tables', ancillary=FAMILIAR, effect=effect, effect_scope='character_to_force_own_alt_text',
        value=value)
loc[f'ancillaries_onscreen_name_{FAMILIAR}'] = 'Wyrd-spawn Familiar'
loc[f'ancillaries_colour_text_{FAMILIAR}'] = (
    'These are small familiars which resemble small dragons, which are summoned and bound by the High Temptresses. The '
    'owner can see through its eyes at will and they also sometimes grant a degree of precognition.')
loc[f'ancillaries_explanation_text_{FAMILIAR}'] = ''

# Dark Feather's Cloaks (author 2026-12-14): a magic standard in all but name (CA's own precedent: the Empire's Dragon
# Hide Cloaks), for Dark Riders only (the three Dark Rider units; not the Raven Heralds RoR). The carrying unit gets
# Stalk, Causes Fear and Discouraged attacks (hits reduce leadership), all CA effects at CA's banner scope. A copy of
# CA's Banner of Murder (Dark Elf standard, drops normally, score 80), the Dragon Hide Cloaks' icon. Every Dark Elf
# faction.
CLOAKS = 'druchii_items_anc_magic_standard_dark_feathers_cloaks'
CLOAKS_BATTLE = 'druchii_items_banner_magic_standard_dark_feathers_cloaks'
CLOAKS_BUNDLE = 'druchii_items_bundle_anc_magic_standard_dark_feathers_cloaks'
CLOAKS_UNITS = 'druchii_items_dark_riders'
DARK_RIDERS = ['wh2_main_def_cav_dark_riders_0', 'wh2_main_def_cav_dark_riders_1', 'wh2_main_def_cav_dark_riders_2']
_murder = next(r for r in T('ancillaries_tables') if r['key'] == 'wh2_main_anc_magic_standard_banner_of_murder')
assert _murder['subcategory'] == 'banner' and _murder['randomly_dropped'], _murder
add('ancillaries_tables', **dict(_murder, key=CLOAKS, type=CLOAKS, provided_banner=CLOAKS_BATTLE))
add('ancillary_info_tables', ancillary=CLOAKS)
_cloak_icon = next(r for r in T('ancillary_types_tables') if r['type'] == 'wh3_dlc25_anc_banner_dragon_hide_cloaks')
add('ancillary_types_tables', type=CLOAKS, ui_icon=_cloak_icon['ui_icon'])
for r in T('ancillary_to_included_agents_tables'):
    if r['ancillary'] == _murder['key']:
        add('ancillary_to_included_agents_tables', **dict(r, ancillary=CLOAKS))
_murder_battle = next(r for r in T('banners_tables') if r['banner'] == _murder['provided_banner'])
add('banners_tables', banner=CLOAKS_BATTLE, effect_bundle=CLOAKS_BUNDLE)
add('unit_sets_tables', key=CLOAKS_UNITS, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
    max_unit_exp_level_inclusive=-1, special_category='')
_main_units = {r['unit'] for r in T('main_units_tables')}
for u in DARK_RIDERS:
    assert u in _main_units, u
    add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
        unit_record=u, unit_set=CLOAKS_UNITS)
add('banners_permitted_unit_sets_tables', banner=CLOAKS_BATTLE, unit_set=CLOAKS_UNITS)
_murder_bundle = next(r for r in T('effect_bundles_tables') if r['key'] == _murder_battle['effect_bundle'])
add('effect_bundles_tables', **dict(_murder_bundle, key=CLOAKS_BUNDLE, localised_title="Dark Feather's Cloaks",
                                    localised_description=''))
loc[f'effect_bundles_localised_title_{CLOAKS_BUNDLE}'] = "Dark Feather's Cloaks"
loc[f'effect_bundles_localised_description_{CLOAKS_BUNDLE}'] = ''
for effect in ('wh_main_effect_attribute_enable_stalk', 'wh_main_effect_attribute_enable_causes_fear',
               'wh2_main_effect_character_stat_enable_discourage_attacks'):
    assert effect in effects_by_key, effect
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=CLOAKS_BUNDLE, effect_key=effect,
        effect_scope='character_to_character_own_banner', value=1.0, advancement_stage='start_turn_completed')
loc[f'ancillaries_onscreen_name_{CLOAKS}'] = "Dark Feather's Cloaks"
loc[f'ancillaries_colour_text_{CLOAKS}'] = (
    'Black cloaks of raven feathers, once the badge of office of the Raven Heralds of Nagarythe. Those of the order '
    "who followed Malekith into exile still ride Naggaroth's borders in them, unseen until the hour Morai-Heg has "
    'foretold, when the ravens gather above the doomed.')
loc[f'ancillaries_explanation_text_{CLOAKS}'] = ''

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
