"""Write Druchii_Malekith_MOD's DB tables and loc file into a pack source folder.

Malekith's innate lord skill ("Witch King of Naggaroth"):
  Control +8              -> Slaves to the Throne: slave income +5% faction-wide while he is on the map
                             (not wounded; scope character_to_region_own_when_on_map, as CA's Slaanesh
                             Daemon Prince GDP skill) and Control +3 in his province. Was +15% in his province.
  Construction cost -15%  -> kept (CA's; 2026-12-17, author). Added: Formation Attack for Bleakswords, Dreadspears and Darkshards
                             (incl. Darkshards with shields; no Regiments of Renown) in his army
  Enemy leadership -8     -> unchanged (enemy armies in his region, on the campaign map)
  New                     -> Malekith's army: non-character units in his army get physical
                             resistance +3%, plus +1% per rank (+12% at rank 9, gold chevron 3)

Why two skills:
  The vanilla key wh2_main_skill_innate_def_malekith is baked into the campaign startpos for
  his starting character, and the pre-game faction screen lists that skill's effects. So the
  vanilla skill's rows are edited too (rows are keyed on skill+effect+level: override or add,
  never delete). In the campaign, the script (script/campaign/mod/druchii_malekith.lua) swaps his
  background skill for the copy druchii_malekith_skill_innate, the same way CA's
  wh3_campaign_innate_trait_reset.lua does. 2026-12-17 (author): the construction row was zeroed
  until now, which showed as a red "+0%" on the faction screen; it keeps CA's -15% in both skills.

The Legion bonus copies CA's own per-rank pattern (Archaon's innate, Tiger Warrior tech): ONE
effect linked to cumulative rank sets ("rank N and up"), so its value stacks once per rank.
Three copies of an all-ranks set give the +3% base; sets for rank 1+ ... 9+ add 1% each.

Destroyer (2026-12-01, author): vanilla "Discouraged" hits (leadership -16, 10 s) kept, plus "Unmade!": hits strip the
target unit's magical attacks and ward save -15%, for 15 s after the last hit (refreshed by every hit). A new effect on
the item activates the Unmade! contact phase (character phase-record junction, as CA's Gorduz poison). v2: the
"deactivate Discouraged" junction and Unmade!'s leadership -8 were dropped (author; Discouraged stays).

Armour of Midnight (2026-12-01, author): see the section below (wound recovery +3 turns, passive "The Burning King").

Usage: build_malekith.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Malekith_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


VANILLA_INNATE = 'wh2_main_skill_innate_def_malekith'
NEW_INNATE = 'druchii_malekith_skill_innate'
ARMY = 'general_to_force_own'


def new_effect(key, icon, priority, text, icon_negative=None):
    add('effects_tables', effect=key, icon=icon, priority=priority, icon_negative=icon_negative or icon,
        category='battle', is_positive_value_good=True)
    loc[f'effects_description_{key}'] = text


def unit_set(key, rows, min_level=None, max_level=None):
    add('unit_sets_tables', key=key, use_unit_exp_level_range=min_level is not None,
        min_unit_exp_level_inclusive=-1 if min_level is None else min_level,
        max_unit_exp_level_inclusive=-1 if max_level is None else max_level, special_category='')
    for r in rows:
        add('unit_set_to_unit_junctions_tables', **dict(r, unit_set=key))


# --------------------------------------------------------------------------
# Formation Attack (template: the vanilla Tomb Guard Formed Attack effect)
# --------------------------------------------------------------------------
FORMATION_SET = 'druchii_malekith_formation_units'
FORMATION_EFFECT = 'druchii_malekith_effect_enable_attribute_formed_attack'
unit_set(FORMATION_SET, [
    dict(exclude=False, unit_caste='', unit_category='', unit_class='', unit_record=u)
    for u in ['wh2_main_def_inf_bleakswords_0', 'wh2_main_def_inf_dreadspears_0',
              'wh2_main_def_inf_darkshards_0', 'wh2_main_def_inf_darkshards_1']
])
add('unit_set_unit_attribute_junctions_tables', key=FORMATION_EFFECT, unit_attribute='formed_attack',
    unit_set=FORMATION_SET)
add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=FORMATION_EFFECT,
    unit_set_attribute=FORMATION_EFFECT)
new_effect(FORMATION_EFFECT, 'formed_attack.png', 1,
           'Attribute: Formation Attack for Bleakswords, Dreadspears and Darkshards units',
           icon_negative='formed_attack.png')

# --------------------------------------------------------------------------
# Malekith's army: physical resistance 3% + 1% per rank (one effect, cumulative rank sets)
# --------------------------------------------------------------------------
LEGION_EFFECT = 'druchii_malekith_effect_legion_physical_resistance'
no_characters = [dict(r) for r in table(db, 'unit_set_to_unit_junctions_tables')
                 if r['unit_set'] == 'dlc14_all_units_excluding_characters']
for r in no_characters:
    del r['unit_set']
legion_sets = [(f'druchii_malekith_legion_base_{i}', 0) for i in range(3)]          # +3% base
legion_sets += [(f'druchii_malekith_legion_rank{n}_up', n) for n in range(1, 10)]    # +1% per rank
for key, min_rank in legion_sets:
    unit_set(key, no_characters, min_level=min_rank, max_level=9)
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id='unit_damage_resistance_physical_mod',
        effect=LEGION_EFFECT, unit_set=key)
new_effect(LEGION_EFFECT, 'resistance_physical.png', 582,
           "Physical resistance gained by Malekith's army based on experience: +3%, and %+n% more per rank "
           "(+12% at rank 9)")

# --------------------------------------------------------------------------
# The skills
# --------------------------------------------------------------------------
def skill_effect(skill, effect, scope, value):
    add('character_skill_level_to_effects_junctions_tables', character_skill_key=skill, effect_key=effect,
        effect_scope=scope, level=1, value=value)


def new_innate_effects(skill):
    skill_effect(skill, 'wh3_main_effect_economy_gdp_mod_slaves', 'character_to_region_own_when_on_map', 5)
    skill_effect(skill, 'wh_main_effect_public_order_characters', 'character_to_province_own', 3)
    skill_effect(skill, FORMATION_EFFECT, ARMY, 1)
    skill_effect(skill, LEGION_EFFECT, ARMY, 1)


# Vanilla skill (faction screen, and any Malekith the script hasn't swapped yet):
# Control 8 -> 3 overrides the vanilla row; construction cost -15% and enemy leadership -8 stay CA's.
# 2026-12-17 (author): construction is no longer zeroed. The row can't be deleted, so the zeroed value showed as a red
# "Construction cost +0%" on the faction screen unless the separate !!..._faction_screen pack (Mixu's twui) was loaded.
new_innate_effects(VANILLA_INNATE)

# Copy swapped in by the campaign script, with the same effects as the faction screen shows (construction included).
vanilla_skill = next(r for r in table(db, 'character_skills_tables') if r['key'] == VANILLA_INNATE)
add('character_skills_tables', **dict(vanilla_skill, key=NEW_INNATE))
loc[f'character_skills_localised_name_{NEW_INNATE}'] = vanilla_skill['localised_name']
loc[f'character_skills_localised_description_{NEW_INNATE}'] = vanilla_skill['localised_description']
new_innate_effects(NEW_INNATE)
skill_effect(NEW_INNATE, 'wh_main_effect_force_stat_leadership_enemy_unit', 'general_to_force_enemy_regionwide', -8)
skill_effect(NEW_INNATE, 'wh_main_effect_building_construction_cost_mod', 'character_to_region_own_provincewide', -15)

# --------------------------------------------------------------------------
# Circlet of Iron (rows keyed on ancillary + effect: same effect overrides vanilla)
# --------------------------------------------------------------------------
CIRCLET = 'wh2_main_anc_arcane_item_circlet_of_iron'
add('ancillary_to_effects_tables', ancillary=CIRCLET, effect='wh_main_effect_character_mod_ancillary_drop',
    effect_scope='character_to_force_own_unseen', value=25)   # was +5%
add('ancillary_to_effects_tables', ancillary=CIRCLET, effect='wh3_main_effect_winds_of_magic_pool_cap',
    effect_scope='character_to_force_own_unseen', value=25)   # new (same effect/scope as Magical Reserves)

# --------------------------------------------------------------------------
# Destroyer: "Unmade!" replaces "Discouraged" (template: CA's Dampen! contact, wh2_pro08_unit_contact_dampen)
# --------------------------------------------------------------------------
DESTROYER = 'wh2_main_anc_weapon_destroyer'
DISCOURAGED = 'wh_dlc06_unit_contact_discouraged'
UNMADE = 'druchii_malekith_contact_unmade'
UNMADE_EFFECT = 'druchii_malekith_effect_destroyer_unmade'
UNMADE_SECONDS, UNMADE_WARD = 15.0, -15.0
dampen = next(r for r in table(db, 'special_ability_phases_tables') if r['id'] == 'wh2_pro08_unit_contact_dampen')
assert dampen['remove_magical']
add('special_ability_phases_tables', **dict(dampen, id=UNMADE, duration=UNMADE_SECONDS))
add('special_ability_phase_stat_effects_tables', phase=UNMADE, stat='stat_resistance_all', value=UNMADE_WARD, how='add')
loc[f'special_ability_phases_onscreen_name_{UNMADE}'] = (
    '[[col:red]][[img:UI/Battle UI/ability_icons/wh2_pro08_unit_contact_dampen.png]][[/img]]Unmade!\n'
    '[[img:icon_magical_attacks]][[/img]] Removes Magical Attacks[[/col]]')
template = next(r for r in table(db, 'effects_tables') if r['effect'] == 'wh2_main_effect_character_stat_enable_discourage_attacks')
add('effects_tables', **dict(template, effect=UNMADE_EFFECT))
loc[f'effects_description_{UNMADE_EFFECT}'] = (
    'Attacks cause "Unmade!" effect: removes magical attacks and ward save -15% (15 seconds after the last hit)')
add('effect_bonus_value_special_ability_phase_record_junctions_tables', bonus_value_id='active', effect=UNMADE_EFFECT,
    special_ability_phase=UNMADE)
add('ancillary_to_effects_tables', ancillary=DESTROYER, effect=UNMADE_EFFECT, effect_scope='character_to_character_own',
    value=1.0)

# --------------------------------------------------------------------------
# Armour of Midnight (2026-12-01, author): the burned king inside the armour.
#   Vanilla armour +12, melee defence +6, physical resistance 20% kept; wound recovery -1 turn -> +3 turns.
#   + passive "The Burning King" (template: CA's Blazing Body, Chaos Dwarfs): 15% of melee damage reflected and
#     physical resistance +30% (v6; was 25% / +20%), flat and always on (CA's version grows with time in melee and switches off out of
#     melee; those two rows are not copied).
#   (v2: the "Dread Majesty" leadership -4 aura was dropped by the author: Malekith's innate already gives enemy
#   leadership -8 in his region.)
# --------------------------------------------------------------------------
import zlib
ARMOUR = 'wh2_main_anc_armour_armour_of_midnight'
SELF = 'character_to_character_own'
add('ancillary_to_effects_tables', ancillary=ARMOUR, effect='wh_main_effect_character_wound_recovery_time_mod',
    effect_scope=SELF, value=3.0)                       # was -1 (rows keyed on ancillary + effect: overrides vanilla)
# v8 (author 2026-12-02): physical resistance 35% on the armour itself, so the item tooltip shows it (v7 split it 5% item
# + 30% on The Burning King, and the tooltip only showed the 5%). The Burning King now only reflects damage.
add('ancillary_to_effects_tables', ancillary=ARMOUR, effect='wh_main_effect_character_stat_physical_resistance',
    effect_scope=SELF, value=35.0)

_taken_ids = {r['unique_id'] for r in table(db, 'unit_special_abilities_tables')}


def copy_passive(template, key, name, tooltip, stats, enable_effect, enable_template):
    """A new passive ability from a CA template, enabled by its own effect on the armour. stats: [(stat, value)]."""
    ability = next(r for r in table(db, 'unit_abilities_tables') if r['key'] == template)
    special = next(r for r in table(db, 'unit_special_abilities_tables') if r['key'] == template)
    link = next(r for r in table(db, 'special_ability_to_special_ability_phase_junctions_tables') if r['special_ability'] == template)
    phase = next(r for r in table(db, 'special_ability_phases_tables') if r['id'] == link['phase'])
    uid = zlib.crc32(key.encode()) & 0x7fffffff
    while uid in _taken_ids:
        uid += 1
    _taken_ids.add(uid)
    add('unit_abilities_tables', **dict(ability, key=key, requires_effect_enabling=True))
    add('unit_special_abilities_tables', **dict(special, key=key, unique_id=uid))
    add('special_ability_phases_tables', **dict(phase, id=key))
    add('special_ability_to_special_ability_phase_junctions_tables', **dict(link, special_ability=key, phase=key))
    for stat, value in stats:
        add('special_ability_phase_stat_effects_tables', phase=key, stat=stat, value=value, how='add')
    loc[f'unit_abilities_onscreen_name_{key}'] = name
    loc[f'unit_abilities_tooltip_text_{key}'] = tooltip
    loc[f'special_ability_phases_onscreen_name_{key}'] = ''
    effect_row = next(r for r in table(db, 'effects_tables') if r['effect'] == enable_template)
    add('effects_tables', **dict(effect_row, effect=enable_effect))
    loc[f'effects_description_{enable_effect}'] = f'Passive ability: "{name}"'
    add('effect_bonus_value_unit_ability_junctions_tables', effect=enable_effect, bonus_value_id='enable', unit_ability=key)
    add('ancillary_to_effects_tables', ancillary=ARMOUR, effect=enable_effect, effect_scope=SELF, value=1.0)


copy_passive('wh3_dlc23_unit_passive_blazing_body', 'druchii_malekith_passive_burning_king', 'The Burning King',
             "The Flame of Asuryan rejected Malekith but never left him. It still burns within the Armour of Midnight, "
             "and whoever strikes the Witch King is seared by it.",
             [('stat_damage_reflection', 15.0)],   # v8: physical resistance moved to the armour (v6: 15 / 30, v5: 25 / 20)
             'druchii_malekith_effect_enable_burning_king', 'wh3_dlc27_effect_ability_enable_blazing_body')

# --------------------------------------------------------------------------
# Hotek's Armoury (2026-12-02, author): Malekith's first combat skill was CA's shared "Sea Dragon Cloak" (armour +5).
# He gets his own copy under Hotek's name (the renegade priest of Vaul who forged for the Witch King), same bonus.
# The node row of his tree (vanilla key) points at the copy; every other lord keeps the Sea Dragon Cloak.
# --------------------------------------------------------------------------
SEA_DRAGON = 'wh2_main_skill_def_combat_sea_dragon_cloak'
HOTEK = 'druchii_malekith_skill_hoteks_armoury'
MAL_NODE = 'wh2_main_skill_node_def_malekith_combat_0'
_node = next(r for r in table(db, 'character_skill_nodes_tables') if r['key'] == MAL_NODE)
assert _node['character_skill_key'] == SEA_DRAGON, _node
add('character_skills_tables', **dict(next(r for r in table(db, 'character_skills_tables') if r['key'] == SEA_DRAGON),
                                      key=HOTEK, localised_name="Hotek's Armoury", localised_description=''))
for r in table(db, 'character_skill_level_to_effects_junctions_tables'):
    if r['character_skill_key'] == SEA_DRAGON:
        add('character_skill_level_to_effects_junctions_tables', **dict(r, character_skill_key=HOTEK))
for r in table(db, 'character_skill_level_details_tables'):
    if r['skill_key'] == SEA_DRAGON:
        add('character_skill_level_details_tables', **dict(r, skill_key=HOTEK))
add('character_skill_nodes_tables', **dict(_node, character_skill_key=HOTEK))
loc[f'character_skills_localised_name_{HOTEK}'] = "Hotek's Armoury"
loc[f'character_skills_localised_description_{HOTEK}'] = (
    "Hotek, the renegade priest of Vaul, forged for the Witch King what no Asur smith ever would. His black iron turns "
    "aside every blow.")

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
print('malekith data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
