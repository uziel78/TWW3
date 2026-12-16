"""Write Druchii_Cult-of-Pleasure_MOD's DB tables and loc file into a pack source folder.

The pack also carries the campaign/frontend Lua (starting army + Druchii Anointed), which lives
in the source folder's script/ directory and isn't touched by this builder.

1. Faction effects: Morathi gets a new bundle (druchii_cult_faction_effects) via an override of
   the faction_starting_general_effects row keyed wh2_main_def_morathi, the same pointer swap as
   Druchii_Naggarond_MOD (overriding vanilla loc keys doesn't show on the faction screen, new
   keys do). For now it's the vanilla bundle's effects plus a "Cult Recruitment changes" line.
2. Cult recruitment: Devotees of Slaanesh (not the Crossbows version) can be recruited from the
   Den of Indulgence (Pleasure Cult tier 2) and House of Pleasure (tier 3) as well, so they're
   available from tier 2 up (vanilla: tiers 4-5). The rows are limited to the Cult of Pleasure
   with building_units_allowed.faction (as CA does for e.g. the Host of Nagash's port units).
3. Daemonette caps: 5 Daemonettes (+1 per Den of Indulgence) and 2 Exalted Daemonettes (+1 per
   Halls of Hedonism) faction-wide, and a per-army cap of 6 combined (bonuses/army cap scripted).
4. Mark of Slaanesh for the Cult's units (attributes + resistance + speed, faction-wide).

Usage: build_cult.py <pack source folder>
"""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Cult-of-Pleasure_MOD'
FACTION = 'wh2_main_def_cult_of_pleasure'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}
import pickle
loc_vanilla = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loc_en.pkl'), 'rb'))


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def new_key(text, taken):
    k = zlib.crc32(text.encode()) & 0x7fffffff
    while k in taken:
        k = (k + 1) & 0x7fffffff
    taken.add(k)
    return k


# --------------------------------------------------------------------------
# 1. Faction effects bundle (vanilla effects + the Cult Recruitment line)
# --------------------------------------------------------------------------
VANILLA_BUNDLE = 'wh2_main_lord_trait_def_morathi'
BUNDLE = 'druchii_cult_faction_effects'
RECRUITMENT_EFFECT = 'druchii_cult_effect_cult_recruitment'

add('faction_starting_general_effects_tables', agent_subtype='wh2_main_def_morathi', effect_bundle=BUNDLE)

vanilla = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == VANILLA_BUNDLE)
add('effect_bundles_tables', **dict(vanilla, key=BUNDLE))
loc[f'effect_bundles_localised_title_{BUNDLE}'] = vanilla['localised_title']
loc[f'effect_bundles_localised_description_{BUNDLE}'] = vanilla['localised_description']
# Vanilla effects left out of the Cult's bundle (user, 2026-11-24): -25% construction cost for
# Sorcery buildings. The faction-select screen lists this bundle, so it's gone there too.
DROPPED_EFFECTS = {'wh_main_effect_building_construction_cost_mod_sorcery_def'}
for r in table(db, 'effect_bundles_to_effects_junctions_tables'):
    if r['effect_bundle_key'] == VANILLA_BUNDLE and r['effect_key'] not in DROPPED_EFFECTS:
        add('effect_bundles_to_effects_junctions_tables', **dict(r, effect_bundle_key=BUNDLE))

add('effects_tables', effect=RECRUITMENT_EFFECT, icon='edict_dae_slaanesh.png', priority=2, icon_negative='edict_dae_slaanesh.png',
    category='campaign', is_positive_value_good=True)
loc[f'effects_description_{RECRUITMENT_EFFECT}'] = 'Cult Recruitment changes'
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=BUNDLE, effect_key=RECRUITMENT_EFFECT,
    effect_scope='faction_to_faction_own_unseen', value=1.0, advancement_stage='start_turn_completed')
# Supreme Sorceresses recruited at rank +3 (author 2026-12-12): a faction bonus (this bundle is the one the
# faction-select screen lists). Fixed the same day: the first version copied Cathay's Caravan Master effect at faction
# scope, which shows on the screen but does nothing for lords recruited the normal way (in game: rank 1). Now CA's
# pattern for recruited characters (Daemon Prince Slaanesh bundle wh3_main_bundle_dae_slaanesh_07): a shown effect at
# faction_to_province_own_unseen plus a hidden twin (priority 0) at faction_to_force_own_unseen, both on
# recruitment_level for the Supreme Sorceress lores the Cult recruits: Dark Magic, Shadows and its own Slaanesh copy
# (Cult-Characters pack). Reverse: delete these lines.
SUPREME_RANK_EFFECT = 'druchii_cult_effect_supreme_sorceress_recruit_rank'
SUPREME_RANK_HIDDEN = SUPREME_RANK_EFFECT + '_hidden'
SUPREME_SUBTYPES = ['wh2_dlc10_def_supreme_sorceress_dark', 'wh2_dlc10_def_supreme_sorceress_shadow',
                    'druchii_cult_supreme_sorceress_slaanesh']
_effects = {r['effect']: r for r in table(db, 'effects_tables')}
add('effects_tables', **dict(_effects['wh3_main_faction_xp_increase_generals_sla'], effect=SUPREME_RANK_EFFECT))
add('effects_tables', **dict(_effects['wh3_main_faction_xp_increase_generals_sla_hidden'], effect=SUPREME_RANK_HIDDEN))
loc[f'effects_description_{SUPREME_RANK_EFFECT}'] = 'Lord recruit rank: %+n for Supreme Sorceresses'
loc[f'effects_description_{SUPREME_RANK_HIDDEN}'] = 'Lord recruit rank: %+n for Supreme Sorceresses'
_subtypes = {r['key'] for r in table(db, 'agent_subtypes_tables')}
for _s in SUPREME_SUBTYPES:
    assert _s in _subtypes or _s.startswith('druchii_cult_'), _s
    for _e in (SUPREME_RANK_EFFECT, SUPREME_RANK_HIDDEN):
        add('effect_bonus_value_agent_subtype_junctions_tables', bonus_value_id='recruitment_level', effect=_e, subtype=_s)
for _e, _scope in ((SUPREME_RANK_EFFECT, 'faction_to_province_own_unseen'), (SUPREME_RANK_HIDDEN, 'faction_to_force_own_unseen')):
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=BUNDLE, effect_key=_e,
        effect_scope=_scope, value=3.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 2. Cult recruitment: Devotees of Slaanesh from tier 2 up, Cult of Pleasure only
# --------------------------------------------------------------------------
DEVOTEES = 'wh3_dlc27_sla_inf_devotees_of_slaanesh'
allowed = table(db, 'building_units_allowed_tables')
taken = {r['key'] for r in allowed}
template = next(r for r in allowed if r['building'] == 'wh2_main_def_pleasure_cult_4' and r['unit'] == DEVOTEES)
for building in ['wh2_main_def_pleasure_cult_2', 'wh2_main_def_pleasure_cult_3']:
    # enabled=True: every one of CA's faction-specific rows has it (all non-faction rows have False);
    # v1 copied False from the template and the rows did nothing in game.
    add('building_units_allowed_tables', **dict(template, building=building, faction=FACTION, enabled=True,
                                                key=new_key(building + DEVOTEES, taken)))

# --------------------------------------------------------------------------
# 2b. More Slaanesh recruits (user, 2026-11-25), Cult of Pleasure only (faction rows, as above):
#      Seekers of Slaanesh   House of Pleasure (Pleasure Cult tier 3) and up
#      Spawn of Slaanesh     Sorceress' Abode (the Sorcery building of settlement tier 3) and up
#    A level only offers the units it lists itself, so every level from the first one gets a row.
#    The units (and the Cultist hero's unit, section 17) also join the Cult roster, Morathi's
#    military group wh3_main_def_morathi (used by the Cult and its separatists only), which already
#    holds the Daemonettes, Devotees and the Druchii Anointed.
# --------------------------------------------------------------------------
SEEKERS = 'wh3_main_sla_cav_seekers_of_slaanesh_0'
SPAWN = 'wh3_main_sla_mon_spawn_of_slaanesh_0'
FURIES, PREYTON = 'wh3_main_sla_inf_chaos_furies_0', 'wh3_dlc27_sla_mon_preyton'   # Beastmasters, section 25b
COLD_ONE_KNIGHTS = 'wh2_main_def_cav_cold_one_knights_0'                                  # Dread Manse, section 25c
CHAOS_WARRIORS_SLA = 'wh3_dlc20_chs_inf_chaos_warriors_msla'    # hand weapon & shield
PLEASURESEEKERS = 'wh3_dlc27_sla_cav_pleasureseekers'
CHAOS_KNIGHTS_SLA = 'wh3_dlc20_chs_cav_chaos_knights_msla'
# 2026-12-14 (author): no Preytons for the Cult (out of the roster, the Beastmasters chain, the Regiments of Renown,
# the army skills and Names of Power; excluded and script-locked, section 8).
ROSTER_ADDITIONS = [SEEKERS, SPAWN, FURIES, 'wh3_main_sla_cha_cultist_0',
                    CHAOS_WARRIORS_SLA, PLEASURESEEKERS, CHAOS_KNIGHTS_SLA]
for unit, buildings in [(SEEKERS, ['wh2_main_def_pleasure_cult_3', 'wh2_main_def_pleasure_cult_4', 'wh2_main_def_pleasure_cult_5']),
                        (SPAWN, ['wh2_main_def_sorcery_1', 'wh2_main_def_sorcery_2'])]:
    for building in buildings:
        add('building_units_allowed_tables', **dict(template, building=building, unit=unit, faction=FACTION, enabled=True,
                                                    key=new_key(building + unit, taken)))
for unit in ROSTER_ADDITIONS:
    add('units_to_groupings_military_permissions_tables', unit=unit, military_group='wh3_main_def_morathi')

# --------------------------------------------------------------------------
# 3. Daemonette caps (faction-wide, separate per unit): 5 Daemonettes / 2 Exalted in the faction bundle. CA's own
#    unit-cap system (bonus value unit_cap on the unit record, as the Tomb Kings/Eltharion use).
#    +1 Daemonettes per Den of Indulgence (Pleasure Cult tier 2 and up) and +1 Exalted per Halls of
#    Hedonism (tier 4 and up) come from a second bundle
#    whose values the campaign script sets each turn (wh3_dlc23 Hellforge pattern); the per-army
#    cap of 6 combined is scripted too. (Replaced the Sorceress-based bonus, 2026-11-24.)
# --------------------------------------------------------------------------
DAEMONETTES = 'wh3_main_sla_inf_daemonette_0'
EXALTED = 'wh3_main_sla_inf_daemonette_1'
CAP_D = 'druchii_cult_effect_unit_cap_daemonettes'
CAP_E = 'druchii_cult_effect_unit_cap_exalted_daemonettes'
for effect, unit, name, base in [(CAP_D, DAEMONETTES, 'Daemonettes of Slaanesh', 5.0),
                                 (CAP_E, EXALTED, 'Exalted Daemonettes of Slaanesh', 2.0)]:
    add('effects_tables', effect=effect, icon='unit_capacity.png', priority=1, icon_negative='unit_capacity.png',
        category='campaign', is_positive_value_good=True)
    add('effect_bonus_value_unit_record_junctions_tables', bonus_value_id='unit_cap', effect=effect, unit_record_key=unit)
    loc[f'effects_description_{effect}'] = f'Unit capacity: %+n\n{name}'
    # The base (5 Daemonettes, 2 Exalted) is no longer in the faction bundle: the faction-select
    # screen lists every effect of that bundle, so the script puts base + bonus in DEN_BUNDLE.

DEN_BUNDLE = 'druchii_cult_den_daemonette_caps'
template_bundle = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == 'wh3_dlc23_bundle_chd_unit_cap_rituals')
add('effect_bundles_tables', **dict(template_bundle, key=DEN_BUNDLE, localised_title='Dens of Indulgence',
                                     localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{DEN_BUNDLE}'] = 'Temples of Excess'
loc[f'effect_bundles_localised_description_{DEN_BUNDLE}'] = (
    "The Cult's temples of excess draw the servants of the Dark Prince to its revels.")
# Legacy: the retired Sorceress bundle stays defined so saves that still carry it load cleanly
# (the script removes it from the faction on load).
OLD_SORC_BUNDLE = 'druchii_cult_sorceress_daemonette_caps'
add('effect_bundles_tables', **dict(template_bundle, key=OLD_SORC_BUNDLE, localised_title='Sorceresses of the Cult',
                                     localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{OLD_SORC_BUNDLE}'] = 'Sorceresses of the Cult'
for effect in [CAP_D, CAP_E]:
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=OLD_SORC_BUNDLE, effect_key=effect,
        effect_scope='faction_to_faction_own', value=0.0, advancement_stage='start_turn_completed')
# +1 Khainite Assassin per Executioner's Hall (wh2_main_def_murder_2), on top of its vanilla +1.
# 2026-12-06: the Cult's Coven Assassin cap effect (section 9; same "spy" cap, Coven wording). The script sets its value.
ASSASSIN_CAP = 'druchii_cult_effect_agent_cap_increase_coven_assassin'
for effect in [CAP_D, CAP_E, ASSASSIN_CAP]:
    # Values are overwritten by the script (cm:create_new_custom_effect_bundle + set_effect_value).
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=DEN_BUNDLE, effect_key=effect,
        effect_scope='faction_to_faction_own', value=1.0, advancement_stage='start_turn_completed')

# Event feed message when the script cancels a Daemonette unit queued past a limit.
loc['campaign_localised_strings_string_druchii_cult_cancel_title'] = 'Recruitment cancelled'
loc['campaign_localised_strings_string_druchii_cult_cancel_army'] = (
    'This army can hold no more Daemonette units (Daemonettes and Exalted Daemonettes together).')
loc['campaign_localised_strings_string_druchii_cult_cancel_temples'] = (
    "The Cult's temples can bind no more of these daemons. Build or upgrade Pleasure Cult temples to summon more.")
loc['campaign_localised_strings_string_druchii_cult_cancel_refunded'] = 'The unit was removed from the queue and refunded.'
# v21: levies (Bleakswords, Darkshards, Dreadspears) are cancelled and refunded too, like Daemonettes.
loc['campaign_localised_strings_string_druchii_cult_cancel_levies'] = (
    "The Cult already has as many regiments of this kind as it will keep under arms.")
loc['campaign_localised_strings_string_druchii_cult_cancel_halls'] = (
    'Dreadspears are only raised in provinces with Halls of Ravaging.')

# (v11, no longer used by the script: kept so older saves' tooltips still resolve.)
# Tooltip when the faction has as many as its Dens / Halls allow (script lock).
loc['campaign_localised_strings_string_druchii_cult_daemonette_cap_full'] = (
    '[[col:red]]The Cult\'s temples can bind no more of these daemons. '
    'Build or upgrade more Pleasure Cult temples to summon more.[[/col]]')
# Tooltip on the greyed-out unit cards when the selected army already has 6 (script).
loc['campaign_localised_strings_string_druchii_cult_army_daemonette_cap'] = (
    '[[col:red]]This army already has 6 Daemonette units (Daemonettes and Exalted Daemonettes '
    'together, including units in the recruitment queue).[[/col]]')

# --------------------------------------------------------------------------
# 4. Mark of Slaanesh for the Cult's units (as on the Devotees of Slaanesh): the mark_slaanesh,
#    immune_to_psychology and strider attributes, plus the stats CA builds into marked units
#    (+5% physical resistance like the Slaanesh Chaos Warriors, and +10% speed).
#    Units: the Cult's own roster (Morathi's military group), without lords, Regiments of Renown,
#    Daemons, and units that already have the Mark (the Devotees); plus the Dark Elf heroes
#    (every Sorceress lore, Master, Khainite Assassin; user 2026-11-24, which also reverses the
#    earlier Assassin exclusion; Death Hags taken out again 2026-11-25). An attribute a unit already has (Black Guard /
#    Executioners' / the Assassin's Immune to Psychology, the Assassin's Strider) isn't given again.
# --------------------------------------------------------------------------
groups = {}
for r in table(db, 'unit_attributes_to_groups_junctions_tables'):
    groups.setdefault(r['attribute_group'], set()).add(r['attribute'])
main_units = {r['unit']: r for r in table(db, 'main_units_tables')}
land_units = {r['key']: r for r in table(db, 'land_units_tables')}
mark_units = []
# Left out by the user's choice (2026-11-24), on top of the rules above.
NO_MARK = {
    'wh2_dlc10_def_cav_doomfire_warlocks_0',     # Doomfire Warlocks
    'wh2_main_def_mon_black_dragon',             # Black Dragon
    'wh2_dlc10_def_mon_kharibdyss_0',            # Kharibdyss
    'wh2_main_def_mon_war_hydra',                # War Hydra
    'wh2_dlc10_def_mon_feral_manticore_0',       # Feral Manticore
}
for r in table(db, 'units_to_groupings_military_permissions_tables'):
    if r['military_group'] != 'wh3_main_def_morathi':
        continue
    m = main_units[r['unit']]
    attrs = groups.get(land_units[m['land_unit']]['attribute_group'], set())
    # Regiments of Renown: is_renown, and "_ror" in the key as a backstop.
    if m['caste'] in ('lord', 'hero') or m['is_renown'] or '_ror' in r['unit'] or r['unit'] in NO_MARK \
            or 'mark_slaanesh' in attrs or 'daemonic' in attrs or '_sla_' in r['unit']:
        continue
    mark_units.append((r['unit'], attrs))
# All Dark Elf heroes (every variant/mount; the roster only lists some of them). The Druchii
# Anointed (a Slaanesh hero) already has the Mark.
for u, m in sorted(main_units.items()):
    # Death Hags left out again (user, 2026-11-25: the Cult recruits Cultists of Slaanesh instead).
    # Sorceresses: Lore of Dark Magic only (user 2026-11-27; the Slaanesh copies join through the
    # characters pack, which gives each copy the sets of its Dark Magic original).
    # (2026-11-28: Lore of Shadows added; Fire, Death, Beasts aren't Cult lores any more.)
    if '_def_cha_sorceress_' in u and not u.startswith(('wh2_main_def_cha_sorceress_dark_', 'wh2_main_def_cha_sorceress_shadow_')):
        continue
    if m['caste'] == 'hero' and '_def_cha_' in u and '_death_hag' not in u and u not in NO_MARK and not m['is_renown']:
        attrs = groups.get(land_units[m['land_unit']]['attribute_group'], set())
        if 'mark_slaanesh' not in attrs and 'daemonic' not in attrs:
            mark_units.append((u, attrs))
# Lords with the Mark (user 2026-11-27): Supreme Sorceress (Lore of Dark Magic; the Slaanesh copy joins
# as above) and the High Beastmaster, every mount variant. Morathi and the other lores don't get it.
for u, m in sorted(main_units.items()):
    if m['caste'] == 'lord' and (u.startswith('wh2_dlc10_def_cha_supreme_sorceress_dark_')
                                 or u.startswith('wh2_dlc10_def_cha_supreme_sorceress_shadow_')   # 2026-11-28
                                 or u.startswith('wh2_dlc14_def_cha_high_beastmaster_')):
        attrs = groups.get(land_units[m['land_unit']]['attribute_group'], set())
        if 'mark_slaanesh' not in attrs:
            mark_units.append((u, attrs))
mark_units.sort()


def unit_set(key, units):
    add('unit_sets_tables', key=key, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
        max_unit_exp_level_inclusive=-1, special_category='')
    for u in units:
        add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
            unit_record=u, unit_set=key)


# Only the Mark of Slaanesh attribute line sits in the faction bundle (so the faction-select screen
# shows one Mark line). The other parts are in MARK_BUNDLE, applied to the faction by the script.
MARK_BUNDLE = 'druchii_cult_mark_of_slaanesh'
add('effect_bundles_tables', **dict(template_bundle, key=MARK_BUNDLE, localised_title='Mark of Slaanesh',
                                     localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{MARK_BUNDLE}'] = 'Mark of Slaanesh'
loc[f'effect_bundles_localised_description_{MARK_BUNDLE}'] = 'The Dark Prince has marked the Cult as his own.'
MARK_SET = 'druchii_cult_mark_units'
unit_set(MARK_SET, [u for u, _ in mark_units])
MARK_LINE = 'druchii_cult_effect_mark_of_slaanesh'
for attribute, effect, visible in [('mark_slaanesh', MARK_LINE, True),
                                   ('immune_to_psychology', 'druchii_cult_effect_mark_immune_to_psychology', False),
                                   ('strider', 'druchii_cult_effect_mark_strider', False)]:
    units = [u for u, attrs in mark_units if attribute not in attrs]
    set_key = MARK_SET if len(units) == len(mark_units) else f'druchii_cult_mark_units_{attribute}'
    if set_key != MARK_SET:
        unit_set(set_key, units)
    add('unit_set_unit_attribute_junctions_tables', key=effect, unit_attribute=attribute, unit_set=set_key)
    add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=effect,
        unit_set_attribute=effect)
    add('effects_tables', effect=effect, icon='corruption_slaanesh.png', priority=3,
        icon_negative='corruption_slaanesh.png', category='battle', is_positive_value_good=True)
    loc[f'effects_description_{effect}'] = 'Mark of Slaanesh for all Cult units'
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=BUNDLE if visible else MARK_BUNDLE,
        effect_key=effect, effect_scope='faction_to_force_own' if visible else 'faction_to_force_own_unseen',
        value=1.0, advancement_stage='start_turn_completed')

for bonus_value, effect, icon, value in [
        ('unit_damage_resistance_physical_mod', 'druchii_cult_effect_mark_physical_resistance', 'resistance_physical.png', 5.0),
        ('mod_land_movement_battle', 'druchii_cult_effect_mark_speed', 'battle_movement.png', 10.0)]:
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=bonus_value, effect=effect, unit_set=MARK_SET)
    add('effects_tables', effect=effect, icon=icon, priority=3, icon_negative=icon, category='battle',
        is_positive_value_good=True)
    loc[f'effects_description_{effect}'] = 'Mark of Slaanesh: %+n%'
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=MARK_BUNDLE, effect_key=effect,
        effect_scope='faction_to_force_own_unseen', value=value, advancement_stage='start_turn_completed')
print('Mark of Slaanesh units:', len(mark_units))

# --------------------------------------------------------------------------
# 5. The Cult's own Conscription Halls chain. Vanilla rows can't be deleted and
#    building_units_allowed can only ADD units per faction, so the Cult gets a copy of the chain
#    (druchii_cult_barracks_1-3) with its own units, and the vanilla chain is disabled for the
#    Cult only (building_culture_variants: faction row with disables=True). The copy is disabled
#    for everyone else and enabled for the Cult (CA's pattern for the Gork & Mork idols).
#      Tier 1 Conscription Halls   Bleakswords
#      Tier 2 Halls of Mustering   + Darkshards (no Shields)
#      Tier 3 Halls of Ravaging    + Dreadspears, Sisters of Slaughter, the Master (hero)
#    The campaign script converts vanilla Halls in Cult settlements into the copy.
# --------------------------------------------------------------------------
VANILLA_CHAIN, CULT_CHAIN = 'wh2_main_def_barracks', 'druchii_cult_barracks'
lvl = lambda chain, n: f'{chain}_{n}'

# chain + levels (same building instance as vanilla, so still one Halls per settlement)
for r in table(db, 'building_chains_tables'):
    if r['key'] == VANILLA_CHAIN:
        add('building_chains_tables', **dict(r, key=CULT_CHAIN))
for r in table(db, 'building_levels_tables'):
    if r['chain'] == VANILLA_CHAIN:
        add('building_levels_tables', **dict(r, level_name=r['level_name'].replace(VANILLA_CHAIN, CULT_CHAIN),
                                             chain=CULT_CHAIN))
for r in table(db, 'building_upgrades_junction_tables'):
    if r['from'].startswith(VANILLA_CHAIN):
        add('building_upgrades_junction_tables', **{'from': r['from'].replace(VANILLA_CHAIN, CULT_CHAIN),
                                                    'to': r['to'].replace(VANILLA_CHAIN, CULT_CHAIN)})
for r in table(db, 'building_chain_availability_sets_tables'):
    if r['building_chain'] == VANILLA_CHAIN and r['id'] == 'wh2_main_bas_def':
        add('building_chain_availability_sets_tables', **dict(r, building_chain=CULT_CHAIN))
for r in table(db, 'building_chain_set_items_tables'):
    if r['chain'] == VANILLA_CHAIN:
        add('building_chain_set_items_tables', **dict(r, chain=CULT_CHAIN))
for r in table(db, 'building_set_to_building_junctions_tables'):
    if r['building_chain'] == VANILLA_CHAIN:
        add('building_set_to_building_junctions_tables', **dict(r, building_chain=CULT_CHAIN))
# AI: build and value it like the vanilla Halls
for r in table(db, 'cai_construction_system_building_values_tables'):
    if r['building_chain'] == VANILLA_CHAIN:
        add('cai_construction_system_building_values_tables', **dict(r, building_chain=CULT_CHAIN))
for r in table(db, 'cai_construction_system_synergies_tables'):
    if r['potential_buiding_chain_key'] == VANILLA_CHAIN:
        add('cai_construction_system_synergies_tables', **dict(
            r, potential_buiding_chain_key=CULT_CHAIN,
            potential_building_level_inclusive_start=r['potential_building_level_inclusive_start'].replace(VANILLA_CHAIN, CULT_CHAIN),
            potential_building_level_inclusive_end=r['potential_building_level_inclusive_end'].replace(VANILLA_CHAIN, CULT_CHAIN)))
for r in table(db, 'cai_construction_system_unblocking_buildings_tables'):
    if r['building_start'].startswith(VANILLA_CHAIN):
        add('cai_construction_system_unblocking_buildings_tables', **dict(
            r, building_start=r['building_start'].replace(VANILLA_CHAIN, CULT_CHAIN),
            building_end=r['building_end'].replace(VANILLA_CHAIN, CULT_CHAIN)))

# names, icons, availability per faction
for n in (1, 2, 3):
    v = next(r for r in table(db, 'building_culture_variants_tables')
             if r['building'] == lvl(VANILLA_CHAIN, n) and not r['faction'] and not r['culture'] and not r['subculture'])
    add('building_culture_variants_tables', **dict(v, building=lvl(CULT_CHAIN, n), disables=True))
    add('building_culture_variants_tables', **dict(v, building=lvl(CULT_CHAIN, n), faction=FACTION, disables=False))
    add('building_culture_variants_tables', **dict(v, building=lvl(VANILLA_CHAIN, n), faction=FACTION, disables=True))
    for key in (f'building_culture_variants_name_{lvl(CULT_CHAIN, n)}',
                f'building_culture_variants_name_{lvl(CULT_CHAIN, n)}{FACTION}'):
        loc[key] = ['Conscription Halls', 'Halls of Mustering', 'Halls of Ravaging'][n - 1]
loc[f'building_chains_chain_tooltip_{CULT_CHAIN}'] = 'Barracks'
loc[f'building_chains_encyclopedia_name_{CULT_CHAIN}'] = 'Barracks'

# units (each level lists everything it allows, as CA does)
BLEAKSWORDS, DARKSHARDS, DREADSPEARS = ('wh2_main_def_inf_bleakswords_0', 'wh2_main_def_inf_darkshards_0',
                                        'wh2_main_def_inf_dreadspears_0')
SISTERS = 'wh2_dlc10_def_inf_sisters_of_slaughter'
tier_units = {1: [BLEAKSWORDS], 2: [BLEAKSWORDS, DARKSHARDS], 3: [BLEAKSWORDS, DARKSHARDS, DREADSPEARS, SISTERS]}
unit_row = next(r for r in allowed if r['building'] == 'wh2_main_def_barracks_1' and r['unit'] == BLEAKSWORDS)
for n, units in tier_units.items():
    for u in units:
        add('building_units_allowed_tables', **dict(unit_row, building=lvl(CULT_CHAIN, n), unit=u,
                                                    key=new_key(lvl(CULT_CHAIN, n) + u, taken)))
# the Master: only from tier 3 (vanilla: tiers 2-3)
for r in table(db, 'building_effects_junction_tables'):
    if r['building'] == lvl(VANILLA_CHAIN, 3):
        add('building_effects_junction_tables', **dict(r, building=lvl(CULT_CHAIN, 3)))

# --------------------------------------------------------------------------
# 6. Levy caps (v17, user 2026-11-25; was 2/1/1 per whole province): 1 Bleaksword per settlement,
#    1 Darkshards per tier 2+ settlement, 1 Dreadspears per tier 3+ settlement (settlement tier =
#    level of the main settlement building). Values set by the campaign script on a custom copy of
#    this bundle; the limits themselves are the script's recruitment locks (section 5).
#    2026-12-09 (author): fixed faction caps instead, 6 Bleakswords, 6 Darkshards, 3 Coven Guard (the Dreadspears
#    copy, section 42); the script still sets them on the custom bundle (druchii_cult_recruitment.lua section 6).
# --------------------------------------------------------------------------
PROV_BUNDLE = 'druchii_cult_province_unit_caps'
add('effect_bundles_tables', **dict(template_bundle, key=PROV_BUNDLE, localised_title='Cult Levies',
                                     localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{PROV_BUNDLE}'] = 'Cult Levies'
loc[f'effect_bundles_localised_description_{PROV_BUNDLE}'] = (
    'The Cult keeps only a few drilled regiments of Druchii levies under arms at once.')
for unit, name in [(BLEAKSWORDS, 'Bleakswords'), (DARKSHARDS, 'Darkshards'), (DREADSPEARS, 'Dreadspears')]:
    effect = f'druchii_cult_effect_unit_cap_{name.lower()}'
    add('effects_tables', effect=effect, icon='unit_capacity.png', priority=1, icon_negative='unit_capacity.png',
        category='campaign', is_positive_value_good=True)
    add('effect_bonus_value_unit_record_junctions_tables', bonus_value_id='unit_cap', effect=effect, unit_record_key=unit)
    loc[f'effects_description_{effect}'] = f'Unit capacity: %+n\n{name}'
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=PROV_BUNDLE, effect_key=effect,
        effect_scope='faction_to_faction_own', value=1.0, advancement_stage='start_turn_completed')
# Dreadspears also come from the Dark Elf settlement building itself (vanilla, every tier), so the
# script locks them unless the selected army's province has the Cult's Halls of Ravaging (tier 3).
loc['campaign_localised_strings_string_druchii_cult_requires_halls_of_ravaging'] = (
    '[[col:red]]Dreadspears are only raised in provinces with Halls of Ravaging.[[/col]]')
loc['campaign_localised_strings_string_druchii_cult_province_cap_full'] = (
    '[[col:red]]The Cult already has as many regiments of this kind as it will keep under arms.[[/col]]')
loc['campaign_localised_strings_string_druchii_cult_no_whole_province'] = (
    '[[col:red]]The Cult needs a greater settlement to raise this regiment.[[/col]]')

# --------------------------------------------------------------------------
# 7. (Removed 2026-11-25: v1-v13 disabled the Dread Manse / Palace of Dread Knights for the Cult;
#    the vanilla chain came back in v14; since v16 the Cult has its own copy, section 25c.)
# --------------------------------------------------------------------------

# --------------------------------------------------------------------------
# 8. No Har Ganeth Executioners for the Cult (they'd come from the Executioner's Hall and the
#    Temple of Khaine). A faction-wide exclusion set (CA's table; CA only uses it for lords and
#    heroes), and the campaign script also locks the unit on every load (event restriction, the
#    same lock the province caps use), so it's blocked even if the exclusion doesn't cover units.
# --------------------------------------------------------------------------
EXCLUSION_SET = 'druchii_cult_exclusions'
add('factionwide_recruitment_unit_exclusions_sets_tables', set=EXCLUSION_SET)
add('factionwide_recruitment_unit_exclusions_units_sets_junctions_tables', set=EXCLUSION_SET,
    unit='wh2_main_def_inf_har_ganeth_executioners_0')
# Kharibdyss (user 2026-11-26): out of the Cult's roster (also dropped from its Beastmasters chain, and
# locked by the campaign script like the Executioners).
add('factionwide_recruitment_unit_exclusions_units_sets_junctions_tables', set=EXCLUSION_SET,
    unit='wh2_dlc10_def_mon_kharibdyss_0')
add('factionwide_recruitment_unit_exclusions_units_sets_junctions_tables', set=EXCLUSION_SET,
    unit='wh2_dlc10_def_mon_feral_manticore_0')   # Feral Manticore (user 2026-11-27), script-locked too
loc['campaign_localised_strings_string_druchii_cult_no_feral_manticore'] = (
    '[[col:red]]The Cult of Pleasure does not keep Feral Manticores.[[/col]]')
# Preytons (author 2026-12-14): no longer an option for the Cult at all (also its Regiment of Renown, Scourge of Arden);
# script-locked too (druchii_cult_core.lua "no_executioners"). Every Preyton CA has: Slaanesh, Beastmen (allied
# recruitment) and the Monstrous Arcanum ones, and the Regiments of Renown.
CULT_NO_PREYTONS = ['wh3_dlc27_bst_mon_preyton', 'wh3_dlc27_bst_mon_preyton_ror', 'wh3_dlc27_sla_mon_preyton',
                    'wh3_dlc27_sla_mon_preyton_monst_arcanum', 'wh3_dlc27_sla_mon_preyton_monst_arcanum_reward',
                    'wh3_dlc27_sla_mon_preyton_ror']
assert sorted(CULT_NO_PREYTONS) == sorted(r['unit'] for r in table(db, 'main_units_tables') if 'preyton' in r['unit'])
for _u in CULT_NO_PREYTONS:
    add('factionwide_recruitment_unit_exclusions_units_sets_junctions_tables', set=EXCLUSION_SET, unit=_u)
loc['campaign_localised_strings_string_druchii_cult_no_preyton'] = (
    '[[col:red]]The Cult of Pleasure does not keep Preytons.[[/col]]')
loc['campaign_localised_strings_string_druchii_cult_no_kharibdyss'] = (
    '[[col:red]]The Cult of Pleasure does not keep Kharibdysses.[[/col]]')
# The four Khaine Regiments of Renown (author 2026-12-11): CA gives them to every Dark Elf faction; out for the Cult
# like the Executioners (exclusion set + the script's lock, druchii_cult_core.lua "no_executioners").
KHAINE_RORS = ['wh2_dlc10_def_inf_sisters_of_the_singing_doom_ror_0', 'wh2_dlc10_def_inf_blades_of_the_blood_queen_ror_0',
               'wh2_dlc14_def_inf_harpies_ror_0', 'wh2_dlc10_def_inf_the_hellebronai_ror_0']
for _u in KHAINE_RORS:
    assert any(r['unit'] == _u for r in table(db, 'main_units_tables')), _u
    add('factionwide_recruitment_unit_exclusions_units_sets_junctions_tables', set=EXCLUSION_SET, unit=_u)
loc['campaign_localised_strings_string_druchii_cult_no_khaine_ror'] = (
    '[[col:red]]This regiment serves Khaine, not the Cult of Pleasure.[[/col]]')
add('faction_factionwide_recruitment_unit_exclusions_set_junctions_tables', faction=FACTION, set=EXCLUSION_SET)
loc['campaign_localised_strings_string_druchii_cult_no_executioners'] = (
    '[[col:red]]The Cult of Pleasure does not raise Executioners.[[/col]]')

# --------------------------------------------------------------------------
# 9. The Cult's own House of Assassins chain (wh2_main_def_murder: House of Assassins, Executioner's
#    Hall), same method as the Conscription Halls. Vanilla, this chain only exists for the Cult and
#    its two offshoots (faction-only culture variant rows, no general row), so the copy gets a Cult
#    row only, and the vanilla Cult row is overridden with disables=True.
#      House of Assassins   unchanged
#      Executioner's Hall   no Har Ganeth Executioners; +2 Khainite Assassins (vanilla +1)
#    The campaign script converts vanilla ones the Cult owns. (The Temple of Khaine, the other
#    Executioner source, is already disabled for the Cult by CA.)
# --------------------------------------------------------------------------
#    2026-12-06 (author): Coven Assassins instead of Khainite Assassins (Druchii_Cult-Characters_MOD section 3f).
#      House of Assassins   -> COVEN_HOUSE (name + lore), settlement tier 3 (was 4)
#      Executioner's Hall   gone from the Cult's chain (v1 kept it as an unreachable level 1 with no upgrade
#                           leading to it: CRASH 12, new campaigns crashed while loading). The chain has one level;
#                           the script turns a vanilla House of Assassins or Executioner's Hall into the Sanctum.
#                           The vanilla Cult rows of both stay disabled.
#    Its effects use the Cult's own effect keys worded for Coven Assassins (same agent-type bonuses as CA's
#    Khainite ones: cap and availability for the "spy" type; the Coven Assassin is the Cult's only spy subtype).
VANILLA_MURDER, CULT_MURDER = 'wh2_main_def_murder', 'druchii_cult_murder'
COVEN_HOUSE = 'Veiled Sanctum'
COVEN_HOUSE_LORE = ('Behind silk curtains and perfumed smoke, the Coven teaches its daughters to kill with a kiss, a '
                    'needle or a word. Its blades answer to Morathi alone.')
COVEN_CAP = 'druchii_cult_effect_agent_cap_increase_coven_assassin'
COVEN_RECRUIT = 'druchii_cult_effect_agent_enable_recruitment_coven_assassin'   # the subtype link: characters pack
COVEN_EFFECTS = {'wh2_main_effect_agent_cap_increase_def_khainite_assassin': COVEN_CAP,
                 'wh2_main_effect_agent_enable_recruitment_spy_def': COVEN_RECRUIT}
_effect_rows = {r['effect']: r for r in table(db, 'effects_tables')}
for old, new in COVEN_EFFECTS.items():
    add('effects_tables', **dict(_effect_rows[old], effect=new))
add('effect_bonus_value_agent_junction_tables', effect=COVEN_CAP, bonus_value_id='cap', agent='spy')
add('effect_bonus_value_agent_junction_tables', effect=COVEN_RECRUIT, bonus_value_id='availability', agent='spy')
loc[f'effects_description_{COVEN_CAP}'] = 'Hero capacity: %+n for Coven Assassins'
loc[f'effects_description_{COVEN_RECRUIT}'] = 'Unlocks [[img:icon_hero]][[/img]]Hero recruitment: Coven Assassin'
murder_levels = [r for r in table(db, 'building_levels_tables') if r['chain'] == VANILLA_MURDER]
rn = lambda v: v.replace(VANILLA_MURDER, CULT_MURDER, 1) if isinstance(v, str) and v.startswith(VANILLA_MURDER + '_') else v
for r in table(db, 'building_chains_tables'):
    if r['key'] == VANILLA_MURDER:
        add('building_chains_tables', **dict(r, key=CULT_MURDER))
MURDER_GONE = VANILLA_MURDER + '_2'       # the Executioner's Hall: not copied at all
for r in murder_levels:
    if r['level_name'] == MURDER_GONE:
        continue
    row = dict(r, level_name=rn(r['level_name']), chain=CULT_MURDER)
    if r['level_name'] == VANILLA_MURDER + '_1':
        assert r['primary_slot_building_building_level_requirement'] == 4, r
        row['primary_slot_building_building_level_requirement'] = 3
    add('building_levels_tables', **row)
for r in table(db, 'building_upgrades_junction_tables'):
    if r['from'].startswith(VANILLA_MURDER + '_') and MURDER_GONE not in (r['from'], r['to']):
        add('building_upgrades_junction_tables', **{'from': rn(r['from']), 'to': rn(r['to'])})
for r in table(db, 'building_chain_availability_sets_tables'):
    if r['building_chain'] == VANILLA_MURDER and r['id'] == 'wh2_main_bas_def':
        add('building_chain_availability_sets_tables', **dict(r, building_chain=CULT_MURDER))
for t, col in [('building_chain_set_items_tables', 'chain'), ('building_set_to_building_junctions_tables', 'building_chain'),
               ('cai_construction_system_building_values_tables', 'building_chain')]:
    for r in table(db, t):
        if r[col] == VANILLA_MURDER:
            add(t, **dict(r, **{col: CULT_MURDER}))
for r in table(db, 'building_culture_variants_tables'):
    if r['building'].startswith(VANILLA_MURDER + '_') and r['faction'] == FACTION:
        add('building_culture_variants_tables', **dict(r, disables=True))                    # vanilla off for the Cult
        if r['building'] == MURDER_GONE:
            continue
        copy = dict(r, building=rn(r['building']))
        name = loc_vanilla.get(f"building_culture_variants_name_{r['building']}{FACTION}", '')
        if r['building'] == VANILLA_MURDER + '_1':
            name = COVEN_HOUSE
            copy['short_description'] = rn(r['building'])
            loc[f"building_short_description_texts_short_description_{rn(r['building'])}"] = COVEN_HOUSE_LORE
        add('building_culture_variants_tables', **copy)                                       # Cult-only copy
        loc[f"building_culture_variants_name_{rn(r['building'])}{FACTION}"] = name
        loc[f"building_culture_variants_name_{rn(r['building'])}"] = name
for r in table(db, 'building_units_allowed_tables'):
    if r['building'].startswith(VANILLA_MURDER + '_') and r['building'] != MURDER_GONE and             r['unit'] != 'wh2_main_def_inf_har_ganeth_executioners_0':
        add('building_units_allowed_tables', **dict(r, building=rn(r['building']), key=new_key(rn(r['building']) + r['unit'], taken)))
for r in table(db, 'building_effects_junction_tables'):
    if r['building'].startswith(VANILLA_MURDER + '_') and r['building'] != MURDER_GONE:
        row = dict(r, building=rn(r['building']))
        row['effect'] = COVEN_EFFECTS.get(r['effect'], r['effect'])
        add('building_effects_junction_tables', **row)
assert sum(1 for r in out_tables['building_effects_junction_tables'] if r['effect'] in COVEN_EFFECTS.values()) == 2
assert not any(CULT_MURDER + '_2' in str(r) for rows in out_tables.values() for r in rows)

# --------------------------------------------------------------------------
# 10. The Cult's own rites: Sacrifice to Mathlann -> a Slaanesh rite (placeholder: no effects yet)
# --------------------------------------------------------------------------
# Each Dark Elf faction gets its rites from a campaign group (campaign_group_rituals) whose member
# names the faction. The Cult shares the default group wh2_main_ritual_def with Naggarond, so it
# gets its own group (Atharti, Hekarti, Khaine + the new rite) and its one member row
# (wh2_main_ritual_def_cult_of_pleasure, keyed on id) is overridden to point at it - the only
# vanilla row touched; Naggarond keeps the default group. The Cult's victory objectives don't use
# Mathlann (Har Ganeth's do). Probably needs a new campaign.
CULT_RITE_GROUP = 'druchii_cult_rites'
VANILLA_RITE_GROUP = 'wh2_main_ritual_def'
MATHLANN = 'wh2_main_ritual_def_mathlann'
SLAANESH_RITE = 'druchii_cult_ritual_slaanesh'
SLAANESH_RITE_SLAVES = 600

add('campaign_groups_tables', id=CULT_RITE_GROUP)
member = next(r for r in table(db, 'campaign_group_members_tables') if r['id'] == 'wh2_main_ritual_def_cult_of_pleasure')
add('campaign_group_members_tables', **dict(member, group=CULT_RITE_GROUP))
for r in table(db, 'campaign_group_rituals_tables'):
    if r['campaign_group'] == VANILLA_RITE_GROUP:
        ritual = SLAANESH_RITE if r['ritual'] == MATHLANN else r['ritual']
        add('campaign_group_rituals_tables', **dict(r, campaign_group=CULT_RITE_GROUP, ritual=ritual))
        unlock = loc_vanilla.get(f"campaign_group_rituals_unlock_text_{VANILLA_RITE_GROUP}{r['ritual']}")
        if unlock is not None and ritual != SLAANESH_RITE:
            loc[f'campaign_group_rituals_unlock_text_{CULT_RITE_GROUP}{ritual}'] = unlock

# The rite: Mathlann's row (cooldowns, category) with its own payload and cost.
# Icon: none (user, 2026-11-25). v1-v13 used N'Kari's faction symbol, which the rites panel drew
# behind the rite's effects. An empty icon is what CA leaves on many rituals (two STANDARD_RITUALs).
mathlann = next(r for r in table(db, 'rituals_tables') if r['key'] == MATHLANN)
add('rituals_tables', **dict(mathlann, key=SLAANESH_RITE, completion_payload=SLAANESH_RITE,
                             expended_resources=SLAANESH_RITE,
                             icon=''))
# Empty payload: no effects yet.
payload = next(r for r in table(db, 'ritual_payloads_tables') if r['key'] == MATHLANN)
add('ritual_payloads_tables', **dict(payload, key=SLAANESH_RITE))
# Cost: 600 slaves (Mathlann: 800), same resource and factor as the vanilla rites.
cost = next(r for r in table(db, 'resource_costs_tables') if r['id'] == MATHLANN)
add('resource_costs_tables', **dict(cost, id=SLAANESH_RITE))
cost_slaves = next(r for r in table(db, 'resource_cost_pooled_resource_junctions_tables') if r['resource_cost'] == MATHLANN)
add('resource_cost_pooled_resource_junctions_tables', **dict(cost_slaves, resource_cost=SLAANESH_RITE,
                                                              amount=-SLAANESH_RITE_SLAVES))
# Rite cost reductions (techs, skills, ...) apply to it like to the other rites; Rakarth's
# Mathlann-specific cooldown effect isn't copied.
for r in table(db, 'effect_bonus_value_ritual_junctions_tables'):
    if r['ritual'] == MATHLANN and r['effect'] in ('wh2_main_effect_def_rite_cost_mod', 'wh2_main_effect_rite_slave_cost_mod'):
        add('effect_bonus_value_ritual_junctions_tables', **dict(r, ritual=SLAANESH_RITE))
loc[f'rituals_display_name_{SLAANESH_RITE}'] = 'Sacrifice to Slaanesh'
# Locked until the Cult has a House of Pleasure (Pleasure Cult tier 3) or better (script, section 12,
# the way CA's wh2_campaign_rites.lua locks/unlocks the Dark Elf rites); CA's text format.
loc[f'campaign_group_rituals_unlock_text_{CULT_RITE_GROUP}{SLAANESH_RITE}'] = (
    '[[col:red]]This rite will unlock after constructing a House of Pleasure.[[/col]]')
loc[f'rituals_description_{SLAANESH_RITE}'] = (
    "The Cult organises massive gatherings to please the Dark Prince through sacrifice and debauchery.")

# --------------------------------------------------------------------------
# 11. The Cult's own Channelling stance: the Dark Elf one + 66% campaign line of sight
# --------------------------------------------------------------------------
# A stance's effects come from campaign_stance_effects_junctions, which can name a single
# faction (as CA does for Valkia's and the Masque of Slaanesh's Channelling, Rakarth's Raiding).
# The stance type, its button and icon stay vanilla. The vision effect is the one CA made for
# stances (the Lizardmen's Astromancy, +150%): "Campaign line of sight (subsequent turn)", scope
# force_to_general_own. Available to every Cult army, like the vanilla Dark Elf Channelling.
CHANNELLING = 'MILITARY_FORCE_ACTIVE_STANCE_TYPE_CHANNELING'
VANILLA_CHANNEL_BUNDLE = 'wh_main_bundle_stance_army_channelling_def'
CULT_CHANNEL_BUNDLE = 'druchii_cult_bundle_stance_channelling'
STANCE_SIGHT = 66

vanilla_channel = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == VANILLA_CHANNEL_BUNDLE)
add('effect_bundles_tables', **dict(vanilla_channel, key=CULT_CHANNEL_BUNDLE))
loc[f'effect_bundles_localised_title_{CULT_CHANNEL_BUNDLE}'] = vanilla_channel['localised_title']
loc[f'effect_bundles_localised_description_{CULT_CHANNEL_BUNDLE}'] = (
    vanilla_channel['localised_description'][:-1] + ", lets the army see further across the land and improves "
    "the chance of finding magic items in battle.")
for r in table(db, 'effect_bundles_to_effects_junctions_tables'):
    if r['effect_bundle_key'] == VANILLA_CHANNEL_BUNDLE:
        add('effect_bundles_to_effects_junctions_tables', **dict(r, effect_bundle_key=CULT_CHANNEL_BUNDLE))
sight = next(r for r in table(db, 'effect_bundles_to_effects_junctions_tables')
             if r['effect_bundle_key'] == 'wh2_main_bundle_stance_army_astromancy'
             and r['effect_key'] == 'wh2_main_effect_stance_line_of_sight_mod')
add('effect_bundles_to_effects_junctions_tables', **dict(sight, effect_bundle_key=CULT_CHANNEL_BUNDLE, value=float(STANCE_SIGHT)))
# +15% magic item drop chance from battle (the effect lords/heroes and items like the Circlet of
# Iron give; in army bundles CA scopes it force_to_general_own).
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=CULT_CHANNEL_BUNDLE,
    effect_key='wh_main_effect_character_mod_ancillary_drop', effect_scope='force_to_general_own', value=15.0,
    advancement_stage='start_turn_completed')
add('campaign_stance_effects_junctions_tables', stance=CHANNELLING, effect_bundle=CULT_CHANNEL_BUNDLE, culture='',
    subculture='', faction=FACTION, force_type='', resource_cost='')

# --------------------------------------------------------------------------
# 12. The pact with N'Kari (Seducers of Slaanesh): relations and Allegiance (applied by script)
# --------------------------------------------------------------------------
# Relations: permanent "Diplomatic relations: +n with <faction>" effects (bonus value
# diplomatic_mod, effect_bonus_value_faction_junctions), the way faction traits do it (Harkon's
# +60 towards the Followers of Nagash). Both directions, since it isn't certain which side's
# attitude an effect moves: the Cult gets CA's own N'Kari effect, N'Kari a new one towards the
# Cult. They sit in their own bundles (applied by the script on a new campaign), not in the
# faction bundle, which the faction-select screen would list.
# Allegiance: there's no direct setter; CA grants it with the payload favour_points(faction, n),
# so the script sends this incident with it.
NKARI = 'wh3_main_sla_seducers_of_slaanesh'
PACT_RELATIONS = 75          # ~45 at the start -> ~120
PACT_CULT_BUNDLE = 'druchii_cult_pact_nkari'
PACT_NKARI_BUNDLE = 'druchii_cult_pact_nkari_seducers'
NKARI_DIPLO_EFFECT = 'wh3_main_ie_faction_political_diplomacy_mod_nkari'       # vanilla, towards the Seducers
CULT_DIPLO_EFFECT = 'druchii_cult_effect_diplomacy_mod_cult_of_pleasure'      # new, towards the Cult
PACT_INCIDENT = 'druchii_cult_incident_pact_nkari'

nkari_effect = next(r for r in table(db, 'effects_tables') if r['effect'] == NKARI_DIPLO_EFFECT)
add('effects_tables', **dict(nkari_effect, effect=CULT_DIPLO_EFFECT))
add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=CULT_DIPLO_EFFECT, faction=FACTION)
loc[f'effects_description_{CULT_DIPLO_EFFECT}'] = 'Diplomatic relations: %+n with the Cult of Pleasure'
for bundle, effect, title in [(PACT_CULT_BUNDLE, NKARI_DIPLO_EFFECT, "Pact with N'Kari"),
                              (PACT_NKARI_BUNDLE, CULT_DIPLO_EFFECT, 'Pact with the Cult of Pleasure')]:
    add('effect_bundles_tables', **dict(template_bundle, key=bundle, localised_title=title, localised_description='',
                                         ui_icon='diplomacy.png'))
    loc[f'effect_bundles_localised_title_{bundle}'] = title
    loc[f'effect_bundles_localised_description_{bundle}'] = 'Bound in worship of the Dark Prince.'
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=bundle, effect_key=effect,
        effect_scope='faction_to_faction_own', value=float(PACT_RELATIONS), advancement_stage='start_turn_completed')

# The Cult of Excess (Dark Elves) starts as the Cult's vassal with the same pact: relations +75
# both ways and +66 Allegiance both ways. No vanilla diplomacy effect targets it, so a new one.
EXCESS = 'wh2_main_def_cult_of_excess'
EXCESS_DIPLO_EFFECT = 'druchii_cult_effect_diplomacy_mod_cult_of_excess'   # new, towards the Cult of Excess
PACT_EXCESS_BUNDLE = 'druchii_cult_pact_excess'                            # on the Cult
PACT_EXCESS_VASSAL_BUNDLE = 'druchii_cult_pact_excess_vassal'              # on the Cult of Excess
add('effects_tables', **dict(nkari_effect, effect=EXCESS_DIPLO_EFFECT))
add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=EXCESS_DIPLO_EFFECT, faction=EXCESS)
loc[f'effects_description_{EXCESS_DIPLO_EFFECT}'] = 'Diplomatic relations: %+n with the Cult of Excess'
for bundle, effect, title in [(PACT_EXCESS_BUNDLE, EXCESS_DIPLO_EFFECT, 'Pact with the Cult of Excess'),
                              (PACT_EXCESS_VASSAL_BUNDLE, CULT_DIPLO_EFFECT, 'Pact with the Cult of Pleasure')]:
    add('effect_bundles_tables', **dict(template_bundle, key=bundle, localised_title=title, localised_description='',
                                         ui_icon='diplomacy.png'))
    loc[f'effect_bundles_localised_title_{bundle}'] = title
    loc[f'effect_bundles_localised_description_{bundle}'] = 'Bound in worship of the Dark Prince.'
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=bundle, effect_key=effect,
        effect_scope='faction_to_faction_own', value=float(PACT_RELATIONS), advancement_stage='start_turn_completed')

# Ghrond (wh2_main_def_ghrond) less dismissive of the Cult. A "Diplomatic relations +n with X" effect
# on faction A raises X's attitude towards A (v1 put "with the Cult" on Ghrond, and the log showed the
# Cult's attitude towards Ghrond go to 60 while Ghrond's stayed at -10). So the bonus is on the Cult:
# "with Ghrond", a custom value set by the script so Ghrond lands at about 60.
# v1's bundle (on Ghrond) is kept defined so the script can remove it from older saves.
GHROND_BUNDLE = 'druchii_cult_ghrond_courtship'
add('effect_bundles_tables', **dict(template_bundle, key=GHROND_BUNDLE, localised_title='Courted by the Cult',
                                    localised_description='', ui_icon='diplomacy.png'))
loc[f'effect_bundles_localised_title_{GHROND_BUNDLE}'] = 'Courted by the Cult'
loc[f'effect_bundles_localised_description_{GHROND_BUNDLE}'] = "Morathi's agents have been whispering in Ghrond."
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=GHROND_BUNDLE, effect_key=CULT_DIPLO_EFFECT,
    effect_scope='faction_to_faction_own', value=40.0, advancement_stage='start_turn_completed')
GHROND_DIPLO_EFFECT = 'druchii_cult_effect_diplomacy_mod_ghrond'
CULT_GHROND_BUNDLE = 'druchii_cult_courting_ghrond'          # on the Cult
add('effects_tables', **dict(nkari_effect, effect=GHROND_DIPLO_EFFECT))
add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=GHROND_DIPLO_EFFECT,
    faction='wh2_main_def_ghrond')
loc[f'effects_description_{GHROND_DIPLO_EFFECT}'] = 'Diplomatic relations: %+n with Ghrond'
add('effect_bundles_tables', **dict(template_bundle, key=CULT_GHROND_BUNDLE, localised_title='Whispers in Ghrond',
                                    localised_description='', ui_icon='diplomacy.png'))
loc[f'effect_bundles_localised_title_{CULT_GHROND_BUNDLE}'] = 'Whispers in Ghrond'
loc[f'effect_bundles_localised_description_{CULT_GHROND_BUNDLE}'] = "Morathi's agents have been whispering in Ghrond."
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=CULT_GHROND_BUNDLE, effect_key=GHROND_DIPLO_EFFECT,
    effect_scope='faction_to_faction_own', value=40.0, advancement_stage='start_turn_completed')

# Incidents carrying the Allegiance (payload favour_points): one to the Cult (+66 with N'Kari and
# +66 with the Cult of Excess), and one sent to N'Kari and to the Cult of Excess (+66 with the
# Cult each), so the AI allies can use allied recruitment of Dark Elf units early on.
PACT_ALLY_INCIDENT = 'druchii_cult_incident_pact_ally'
incident_template = next(r for r in table(db, 'incidents_tables') if r['key'] == 'wh2_main_incident_intercontinental_diplomacy')
add('incidents_tables', **dict(incident_template, key=PACT_INCIDENT))
loc[f'incidents_localised_title_{PACT_INCIDENT}'] = "The Dark Prince's Pact"
loc[f'incidents_localised_description_{PACT_INCIDENT}'] = (
    "The Seducers of Slaanesh and the Cult of Excess stand with the Cult of Pleasure in the Dark Prince's name.")
add('incidents_tables', **dict(incident_template, key=PACT_ALLY_INCIDENT))
loc[f'incidents_localised_title_{PACT_ALLY_INCIDENT}'] = "The Dark Prince's Pact"
loc[f'incidents_localised_description_{PACT_ALLY_INCIDENT}'] = (
    "The Cult of Pleasure stands with us in the Dark Prince's name.")
loc[f'incidents_button_text_{PACT_ALLY_INCIDENT}'] = loc_vanilla.get(
    'incidents_button_text_wh2_main_incident_intercontinental_diplomacy', 'Continue')
loc[f'incidents_button_text_{PACT_INCIDENT}'] = loc_vanilla.get(
    'incidents_button_text_wh2_main_incident_intercontinental_diplomacy', 'Continue')

# --------------------------------------------------------------------------
# 13. Expendable for units the Cult gets from its allies (Allegiance)
# --------------------------------------------------------------------------
# The game has no "recruited with Allegiance" filter for effects. CA's own "for units recruited via
# allied recruitment" effects (Kislev's Ice Court) simply target every unit outside the faction's
# own roster (unit set all_units_excluding_kislev). Here: every unit allied recruitment can offer,
# minus the Cult's own roster (Morathi's military group, so Dark Elf units, Devotees and
# Daemonettes stay normal) and characters.
# Can't be told apart: allied units that are also in the Cult roster (N'Kari's Daemonettes, Dark
# Elf allies' units). In its own bundle, applied by the script on load (not on the faction screen).
EXPENDABLE_SET = 'druchii_cult_allied_units'
EXPENDABLE_EFFECT = 'druchii_cult_effect_allied_expendable'
EXPENDABLE_BUNDLE = 'druchii_cult_allied_expendable'
# v2: an explicit list of units (as 528 of CA's 559 attribute unit sets are). v1 used CA's
# all-classes set minus 68 exclusions; the game crashed after loading into turn 1.
# Source: the game's own list of units that allied recruitment can offer
# (allied_recruitment_unit_permissions), minus the Cult roster and characters.
cult_roster = {r['unit'] for r in table(db, 'units_to_groupings_military_permissions_tables')
               if r['military_group'] == 'wh3_main_def_morathi'}
# + the Slaanesh units added to the Cult roster (section 2b), so the Cult's own aren't Expendable.
cult_roster |= set(ROSTER_ADDITIONS)
castes = {r['unit']: r['caste'] for r in table(db, 'main_units_tables')}
allied_units = sorted(r['unit'] for r in table(db, 'allied_recruitment_unit_permissions_tables')
                      if r['unit'] not in cult_roster and castes.get(r['unit']) not in ('lord', 'hero', None))
unit_set(EXPENDABLE_SET, allied_units)
add('unit_set_unit_attribute_junctions_tables', key=EXPENDABLE_EFFECT, unit_attribute='expendable', unit_set=EXPENDABLE_SET)
add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=EXPENDABLE_EFFECT,
    unit_set_attribute=EXPENDABLE_EFFECT)
add('effects_tables', effect=EXPENDABLE_EFFECT, icon='attribute_expendable.png', priority=3, icon_negative='attribute_expendable.png',
    category='battle', is_positive_value_good=True)
loc[f'effects_description_{EXPENDABLE_EFFECT}'] = 'Attribute: Expendable for units from allies'
add('effect_bundles_tables', **dict(template_bundle, key=EXPENDABLE_BUNDLE, localised_title='Borrowed Blades',
                                    localised_description='', ui_icon='attribute_expendable.png'))
loc[f'effect_bundles_localised_title_{EXPENDABLE_BUNDLE}'] = 'Borrowed Blades'
loc[f'effect_bundles_localised_description_{EXPENDABLE_BUNDLE}'] = "The Cult spends its allies' warriors freely."
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=EXPENDABLE_BUNDLE, effect_key=EXPENDABLE_EFFECT,
    effect_scope='faction_to_force_own', value=1.0, advancement_stage='start_turn_completed')
print('Expendable: allied-unit set lists', len(allied_units), 'units')

# --------------------------------------------------------------------------
# 14. Witch Elves: Frenzy -> Pleasure Through Pain (Slaangors' passive), Cult only
# --------------------------------------------------------------------------
# (Death Hags had it too until 2026-11-25; the user undid every Death Hag change.)
# Frenzy is on the land units (land_units_to_unit_abilites_junctions has no faction column), so a
# Cult faction effect switches it off (bonus value 'disable', as CA disables Malus' Tzarkan or the
# High Elf passives) and switches Pleasure Through Pain on ('enable'), for an explicit unit set.
# No tech touches Frenzy for Dark Elves (theirs only change Witch Elf stats). The Witch Elves RoR
# (Sisters of the Singing Doom) keeps Frenzy. In its own bundle, applied by the script on load.
PTP_UNITS = ['wh2_main_def_inf_witch_elves_0']
PTP_SET = 'druchii_cult_pleasure_through_pain_units'
PTP_BUNDLE = 'druchii_cult_pleasure_through_pain'
FRENZY_OFF = 'druchii_cult_effect_frenzy_off'
PTP_ON = 'druchii_cult_effect_pleasure_through_pain'
unit_set(PTP_SET, PTP_UNITS)
for effect, ability, bonus in [(FRENZY_OFF, 'wh_main_unit_passive_frenzy', 'disable'),
                               (PTP_ON, 'wh3_dlc27_unit_passive_pleasure_through_pain', 'enable')]:
    add('unit_set_unit_ability_junctions_tables', key=effect, unit_ability=ability, unit_set=PTP_SET)
    add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id=bonus, effect=effect,
        unit_set_ability=effect)
    add('effects_tables', effect=effect, icon='general_ability.png', priority=3, icon_negative='general_ability.png',
        category='battle', is_positive_value_good=True)
loc[f'effects_description_{FRENZY_OFF}'] = 'Passive ability "Frenzy" removed for Witch Elves'
loc[f'effects_description_{PTP_ON}'] = 'Passive ability: "Pleasure Through Pain" for Witch Elves (instead of Frenzy)'
add('effect_bundles_tables', **dict(template_bundle, key=PTP_BUNDLE, localised_title='Pleasure Through Pain',
                                    localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{PTP_BUNDLE}'] = 'Pleasure Through Pain'
loc[f'effect_bundles_localised_description_{PTP_BUNDLE}'] = "The Cult's blades revel in pain rather than rage."
# 2026-12-10: both unseen (the Anointed Blade Maidens have Pleasure Through Pain themselves; this covers only vanilla
# Witch Elves left in older saves).
for effect, scope in [(FRENZY_OFF, 'faction_to_force_own_unseen'), (PTP_ON, 'faction_to_force_own_unseen')]:
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=PTP_BUNDLE, effect_key=effect,
        effect_scope=scope, value=1.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 15. The Cult's "How they play" popup without the Black Ark paragraph
# --------------------------------------------------------------------------
# The popup's text for the Cult has its own key (Morathi's part + the shared Dark Elf part). The
# Cult can't summon Black Arks (no Sacrifice to Mathlann), so the Cult's version inlines the shared
# part minus that paragraph; other Dark Elf factions keep the shared text.
HTP_KEY = 'event_feed_strings_text_wh2_scripted_event_how_they_play_cult_of_pleasure_secondary_detail'
shared = loc_vanilla['ui_text_replacements_localised_text_how_they_play_dark_elves']
paragraphs = [p for p in shared.split('\n\n') if 'black_ark' not in p.lower()]
assert len(paragraphs) == len(shared.split('\n\n')) - 1, 'expected exactly one Black Ark paragraph'
loc[HTP_KEY] = '{{tr:how_they_play_dark_elves_morathi}}' + '\n\n'.join(paragraphs)

# The faction's mechanics list (faction-select screen and the campaign loading screen; user
# 2026-11-26): vanilla lists Black Arks, Slaves and Murderous Prowess. The Cult's own version: no
# Black Arks, limited Druchii levies filled out with daemons and allied units, stronger sorcery and
# the Sacrifice to Slaanesh rite, the pact with N'Kari and the Cult of Excess, agents abroad. Same
# "[[img:bullet_...]][[/img]]Title: text" items joined by "||" as CA's; icons are CA's bullets. The
# file sorts before frontend_factions__.loc, so the vanilla key is overridden from this loc file.
loc['frontend_factions_localised_mechanics_wh2_main_def_cult_of_pleasure'] = '||'.join([
    "[[img:bullet_sla_promise_of_perfection]][[/img]]Cult of the Dark Prince: No Black Arks sail for Morathi. "
    "Her power lies in the temples of Slaanesh, which spread corruption and draw daemons to the Cult.",
    "[[img:bullet_sla_summon_disciple_armies]][[/img]]Daemons and Allies: Druchii regiments are levied in limited "
    "numbers. Fill your hosts with Daemons of Slaanesh, the Devoted and the warriors of your allies.",
    "[[img:bullet_tze_grimoires]][[/img]]Sorcery of Excess: The Cult's sorceresses wield potent magic, and the "
    "Sacrifice to Slaanesh rite pours the Dark Prince's favour into your armies.",
    "[[img:bullet_dae_daemonic_gifts]][[/img]]Pact of Pleasure: Begin allied with N'Kari and the Seducers of "
    "Slaanesh, with the Cult of Excess sworn to you as vassals.",
    "[[img:bullet_hef_espionage]][[/img]]Agents Abroad: Morathi's servants already walk distant lands, from the "
    "towers of Saphery to the shadows of Ghrond.",
])

# --------------------------------------------------------------------------
# 16. No Dreadlords (Sword & Crossbow, and the female Sword & Shield) as Cult lords
# --------------------------------------------------------------------------
# Lord types a faction can recruit are its faction_agent_permitted_subtypes rows (agent general).
# The table has a mod_disabled column for exactly this; the Cult's two Dreadlord rows are
# overridden with it set. Their captain (colonel) and politics (minister) rows stay.
for r in table(db, 'faction_agent_permitted_subtypes_tables'):
    if r['faction'] == FACTION and r['agent'] == 'general' and r['subtype'] in ('wh2_main_def_dreadlord', 'wh2_main_def_dreadlord_fem'):
        add('faction_agent_permitted_subtypes_tables', **dict(r, mod_disabled=True))
# No High Beastmaster either (user 2026-11-29): Cult and separatists. The Cult of Excess keeps him; the Cult's
# Slaver hero (characters pack) is a separate subtype.
_hb = [r for r in table(db, 'faction_agent_permitted_subtypes_tables') if r['subtype'] == 'wh2_dlc14_def_high_beastmaster'
       and r['faction'] in (FACTION, FACTION + '_separatists')]
assert len(_hb) == 2, _hb
for r in _hb:
    add('faction_agent_permitted_subtypes_tables', **dict(r, mod_disabled=True))
# Sorceresses and Supreme Sorceresses (user 2026-11-28): only Lore of Dark Magic, Shadows and Slaanesh
# (the Slaanesh ones come from Druchii_Cult-Characters_MOD). Fire, Death and Beasts are disabled for the
# Cult and its separatists, every agent row (hero and lord).
NO_LORES = ('_sorceress_fire', '_sorceress_death', '_sorceress_beasts')
for r in table(db, 'faction_agent_permitted_subtypes_tables'):
    if r['faction'] in (FACTION, FACTION + '_separatists') and 'sorceress' in r['subtype'] and r['subtype'].endswith(NO_LORES):
        add('faction_agent_permitted_subtypes_tables', **dict(r, mod_disabled=True))
# ...and +6 Sorceress hero capacity (+2 per remaining lore; heroes share one capacity across lores): a
# permanent faction bundle the campaign script applies on load if missing, as the Mark of Slaanesh one.
# CA's capacity effect, visible scope (CA uses the _unseen one in buildings).
COVEN_BUNDLE = 'druchii_cult_sorceress_coven'
add('effect_bundles_tables', **dict(template_bundle, key=COVEN_BUNDLE, localised_title='Coven of the Dark Prince',
                                     localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{COVEN_BUNDLE}'] = 'Coven of the Dark Prince'
loc[f'effect_bundles_localised_description_{COVEN_BUNDLE}'] = (
    "Only the sorceries of darkness, shadow and excess are taught in the Cult's coven, and more of its daughters "
    "answer Morathi's call.")
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=COVEN_BUNDLE,
    effect_key='wh2_main_effect_agent_cap_increase_def_sorceress', effect_scope='faction_to_faction_own',
    value=6.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 17. Cultist of Slaanesh instead of the Death Hag (Cult only)
# --------------------------------------------------------------------------
# Both are the dignitary agent type. The Cult's Death Hag row in faction_agent_permitted_subtypes is
# overridden with mod_disabled (as section 16 does for the Dreadlords) and the Slaanesh Cultist gets
# a Cult row. (v1-v13 gave the Cult's Death Hags a skill tree without the Cauldron of Blood mount;
# undone 2026-11-25 with the Hags' Mark of Slaanesh and Pleasure Through Pain.)
# Recruitment in the Pleasure Cult chain, the Death Hag's building, one tier earlier: Death Hag
# capacity +1 at tiers 3-5 and recruit rank +2 (tier 4) / +4 (tier 5) -> Cultist capacity +1 at
# tiers 2-5, rank +2 at tier 3 and +4 at tiers 4-5. The Cultist also needs CA's per-province
# "enable recruitment" effect (as on the Slaanesh Devotee buildings). Same effects and scopes as
# CA's rows. The Cultist's own unit goes into the Cult roster (section 2b) like the Druchii Anointed.
# Druchii_Cult-Characters_MOD replaces this vanilla Cultist with the Cult's own (female art sets,
# own skill tree) and disables this permission; the Den effects below then apply to that one.
CULTIST = 'wh3_main_sla_cultist'
for r in table(db, 'faction_agent_permitted_subtypes_tables'):
    if r['faction'] == FACTION and r['subtype'] == 'wh2_main_def_death_hag':
        add('faction_agent_permitted_subtypes_tables', **dict(r, mod_disabled=True))
        add('faction_agent_permitted_subtypes_tables', **dict(r, subtype=CULTIST, mod_disabled=False))
hag_cap = next(r for r in table(db, 'building_effects_junction_tables')
               if r['building'] == 'wh2_main_def_pleasure_cult_3' and r['effect'] == 'wh2_main_effect_agent_cap_increase_def_death_hag')
hag_xp = next(r for r in table(db, 'building_effects_junction_tables')
              if r['building'] == 'wh2_main_def_pleasure_cult_4' and r['effect'] == 'wh2_main_effect_agent_recruitment_xp_def_death_hag')
CULTIST_RANK = {3: 2.0, 4: 4.0, 5: 4.0}
for tier in (2, 3, 4, 5):
    building = f'wh2_main_def_pleasure_cult_{tier}'
    add('building_effects_junction_tables', **dict(hag_cap, building=building, effect='wh3_main_effect_agent_cap_increase_sla_cultist'))
    add('building_effects_junction_tables', **dict(hag_cap, building=building, effect='wh3_main_effect_agent_enable_recruitment_sla_cultist',
                                                   effect_scope='province_to_province_own_unseen'))
    if tier in CULTIST_RANK:
        rank = CULTIST_RANK[tier]
        add('building_effects_junction_tables', **dict(hag_xp, building=building, effect='wh3_main_effect_agent_recruitment_xp_sla_cultist',
                                                       value=rank, value_damaged=rank / 2))

# --------------------------------------------------------------------------
# 18. Sacrifice to Slaanesh: what the rite does
# --------------------------------------------------------------------------
# Like CA's Dark Elf rites (Atharti, Khaine...): the completion payload applies a faction bundle for
# a number of turns (ritual_payload_effect_bundles). In it: unit-set stat effects (the same bonus
# values CA uses, scope faction_to_force_own). The parts data can't do are scripted (Lua section
# 12) while the bundle is active: extra Winds only for armies in the Channelling stance (a force
# bundle) and a chance of pleasure-themed followers for lords, shown as one text-only line.
# Relations are data (below). (The +3 allied units per rite was removed in v19, user 2026-11-25:
# the Cult has a flat 6 allied units per army instead, ALLIED_HOST_BUNDLE.)
RITE_BUNDLE = 'druchii_cult_rite_slaanesh_bundle'
RITE_TURNS = 6
RITE_CHANNEL_BUNDLE = 'druchii_cult_rite_slaanesh_channelling'   # force bundle, script
RITE_ALLIED_CAP_BUNDLE = 'druchii_cult_rite_slaanesh_allied_cap'  # legacy (v5-v18): script removes it from saves
RITE_UPKEEP_SET = 'druchii_cult_rite_upkeep_units'
# v19 (user 2026-11-25): only Devotees of Slaanesh (both) and every Daemonic unit (attribute
# "daemonic", non-characters, any faction's version: allied Daemons count too).
DAEMONIC_UNITS = [u for u, m in main_units.items() if m['caste'] not in ('lord', 'hero')
                  and 'daemonic' in groups.get(land_units[m['land_unit']]['attribute_group'], set())]
RITE_UPKEEP_UNITS = ['wh3_dlc27_sla_inf_devotees_of_slaanesh', 'wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows']
unit_set(RITE_UPKEEP_SET, sorted(set(RITE_UPKEEP_UNITS) | set(DAEMONIC_UNITS)))
print('Rite upkeep set:', len(RITE_UPKEEP_UNITS), 'Devotees +', len(DAEMONIC_UNITS), 'Daemonic units')

add('effect_bundles_tables', **dict(template_bundle, key=RITE_BUNDLE, localised_title='Sacrifice to Slaanesh',
                                    localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{RITE_BUNDLE}'] = 'Sacrifice to Slaanesh'
loc[f'effect_bundles_localised_description_{RITE_BUNDLE}'] = 'The Dark Prince is pleased with his Cult.'
add('ritual_payload_effect_bundles_tables', effect_bundle=RITE_BUNDLE, payload=SLAANESH_RITE, duration=RITE_TURNS,
    scale_effects_by_ritual_uses=0.0)


def rite_effect(key, text, icon, unit_set_key=None, bonus=None, value=1.0, category='battle'):
    add('effects_tables', effect=key, icon=icon, priority=2, icon_negative=icon, category=category,
        is_positive_value_good=True)
    loc[f'effects_description_{key}'] = text
    if bonus:
        add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=bonus, effect=key, unit_set=unit_set_key)
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=RITE_BUNDLE, effect_key=key,
        effect_scope='faction_to_force_own' if bonus else 'faction_to_faction_own', value=float(value),
        advancement_stage='start_turn_completed')


rite_effect('druchii_cult_rite_upkeep', 'Upkeep: %+n% for Devotees of Slaanesh and Daemonic units',
            'military_spending.png', RITE_UPKEEP_SET, 'upkeep_mod', -50, 'campaign')
# Slaanesh corruption: +10 in the Cult's provinces, +5 in provinces adjacent to them (corruption is
# per province). The adjacent part is CA's "Slaanesh corruption in adjacent provinces" effect, which
# 39 Slaanesh buildings use; the own-province part CA's event/seduction corruption effect.
for effect, value in [('wh3_main_effect_corruption_slaanesh_events', 10.0),
                      ('wh3_main_effect_corruption_slaanesh_adjacent_provinces', 5.0)]:
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=RITE_BUNDLE, effect_key=effect,
        effect_scope='faction_to_province_own', value=value, advancement_stage='start_turn_completed')
# Text-only lines for the scripted parts (no bonus value).
rite_effect('druchii_cult_rite_channelling_text', 'Lords may attract followers; Morathi receives a gift',
            'slaanesh_points.png', category='campaign')

# Relations while the rite lasts, as data (diplomatic_mod, like Mannfred's "Vampiric factions and
# Followers of Nagash": one effect with subculture and faction junctions). v1 scripted them per turn
# with apply_dilemma_diplomatic_bonus and the game crashed at the Cult's turn-2 start, twice.
RITE_DIPLOMACY = [
    ('druchii_cult_rite_diplomacy_slaanesh', 10, 'Diplomatic relations: %+n with Slaanesh factions',
     ['wh3_main_sc_sla_slaanesh'], ['wh3_dlc20_chs_sigvald', 'wh3_dlc20_chs_azazel']),
    ('druchii_cult_rite_diplomacy_others', 5, 'Diplomatic relations: %+n with Elves, Chaos and Norsca',
     ['wh2_main_sc_def_dark_elves', 'wh2_main_sc_hef_high_elves', 'wh_main_sc_chs_chaos', 'wh3_main_sc_dae_daemons',
      'wh3_main_sc_kho_khorne', 'wh3_main_sc_nur_nurgle', 'wh3_main_sc_tze_tzeentch', 'wh_dlc08_sc_nor_norsca'], []),
]
for effect, value, text, subcultures, factions in RITE_DIPLOMACY:
    add('effects_tables', **dict(nkari_effect, effect=effect))
    loc[f'effects_description_{effect}'] = text
    for sc in subcultures:
        add('effect_bonus_value_subculture_junctions_tables', bonus_value_id='diplomatic_mod', effect=effect, subculture=sc)
    for f in factions:
        add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=effect, faction=f)
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=RITE_BUNDLE, effect_key=effect,
        effect_scope='faction_to_faction_own', value=float(value), advancement_stage='start_turn_completed')

# Force bundle from the "Sacrifice Slaves" dilemma (section 20): +15 Winds for one turn on top of
# the Channelling stance's own +15 (the stance effect is a per-army reserve). The key still says
# "rite" (v1 gave it for the rite's duration).
add('effect_bundles_tables', **dict(vanilla_channel, key=RITE_CHANNEL_BUNDLE))
loc[f'effect_bundles_localised_title_{RITE_CHANNEL_BUNDLE}'] = 'Sacrifice of Slaves'
loc[f'effect_bundles_localised_description_{RITE_CHANNEL_BUNDLE}'] = 'Slaves were sacrificed to strengthen the Channelling.'
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=RITE_CHANNEL_BUNDLE,
    effect_key='wh3_main_effect_winds_of_magic_channelling_stance', effect_scope='force_to_force_own', value=15.0,
    advancement_stage='start_turn_completed')

# Legacy (v5-v18) allied cap bundle, +3 per rite performed; no longer applied, kept in the DB only so
# the script can remove it from older saves ("Allied unit cap in armies", allied_recruitment_unit_cap_mod).
add('effect_bundles_tables', **dict(template_bundle, key=RITE_ALLIED_CAP_BUNDLE, localised_title="The Dark Prince's Host",
                                    localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{RITE_ALLIED_CAP_BUNDLE}'] = "The Dark Prince's Host"
loc[f'effect_bundles_localised_description_{RITE_ALLIED_CAP_BUNDLE}'] = 'Granted by the Sacrifice to Slaanesh.'
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=RITE_ALLIED_CAP_BUNDLE,
    effect_key='wh3_main_effect_allied_recruitment_unit_cap', effect_scope='faction_to_faction_own', value=3.0,
    advancement_stage='start_turn_completed')
# Base allied units per army 4 -> 6 for the Cult (user 2026-11-25): +2 with the same effect, a DB bundle
# the script applies on every load (not in the starting bundle, so the faction screen stays as it is).
ALLIED_HOST_BUNDLE = 'druchii_cult_allied_host'
add('effect_bundles_tables', **dict(template_bundle, key=ALLIED_HOST_BUNDLE, localised_title='Sworn Allies',
                                    localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{ALLIED_HOST_BUNDLE}'] = 'Sworn Allies'
loc[f'effect_bundles_localised_description_{ALLIED_HOST_BUNDLE}'] = (
    "The Cult's allies march gladly beside its armies.")
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=ALLIED_HOST_BUNDLE,
    effect_key='wh3_main_effect_allied_recruitment_unit_cap', effect_scope='faction_to_faction_own', value=2.0,
    advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 19. Dreadspears get Guardian (Cult only)
# --------------------------------------------------------------------------
# Same 'enable' unit-set ability effect CA uses to give Guardian to Orion, Greatswords and Marauder
# Champions. In its own bundle, applied by the script on load (not on the faction-select screen).
GUARDIAN_SET = 'druchii_cult_guardian_units'
GUARDIAN_EFFECT = 'druchii_cult_effect_guardian_dreadspears'
GUARDIAN_BUNDLE = 'druchii_cult_guardian'
unit_set(GUARDIAN_SET, ['wh2_main_def_inf_dreadspears_0'])
add('unit_set_unit_ability_junctions_tables', key=GUARDIAN_EFFECT, unit_ability='wh2_dlc09_unit_passive_guardian',
    unit_set=GUARDIAN_SET)
add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id='enable', effect=GUARDIAN_EFFECT,
    unit_set_ability=GUARDIAN_EFFECT)
add('effects_tables', effect=GUARDIAN_EFFECT, icon='general_ability.png', priority=3, icon_negative='general_ability.png',
    category='battle', is_positive_value_good=True)
loc[f'effects_description_{GUARDIAN_EFFECT}'] = 'Passive ability: "Guardian" for Dreadspears'
add('effect_bundles_tables', **dict(template_bundle, key=GUARDIAN_BUNDLE, localised_title='Shieldwall of the Cult',
                                    localised_description='', ui_icon='general_ability.png'))
loc[f'effect_bundles_localised_title_{GUARDIAN_BUNDLE}'] = 'Shieldwall of the Cult'
loc[f'effect_bundles_localised_description_{GUARDIAN_BUNDLE}'] = "The Cult's spearmen guard its revels."
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=GUARDIAN_BUNDLE, effect_key=GUARDIAN_EFFECT,
    effect_scope='faction_to_force_own', value=1.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 20. "Sacrifice Slaves" when a Cult army enters the Channelling stance (dilemma, script-triggered)
# --------------------------------------------------------------------------
# Same footprint as the Naggarond mod's Decrees dilemma (which works in game). The first choice's
# payload takes the 36 slaves (FACTION_POOLED_RESOURCE_TRANSACTION, as CA's dilemmas do it) and
# shows what it does; the script then gives that army the Sacrifice of Slaves bundle for a turn.
SACRIFICE_DILEMMA = 'druchii_cult_dilemma_channelling_sacrifice'
SACRIFICE_SLAVES = 36
title = 'Sacrifice Slaves'
desc = ('The army has begun Channelling. The Cult could offer slaves to the Dark Prince to draw the Winds of '
        'Magic more strongly for a turn.')
add('dilemmas_tables', generate=False, key=SACRIFICE_DILEMMA, localised_description=desc, localised_title=title,
    ui_image='politics', prioritized=False, event_category='Event', sound_popup_override='UI_CAM_EVENT_Dilemma',
    sound_click_override='', override_icon='', is_large_dilemma=False)
loc[f'dilemmas_localised_title_{SACRIFICE_DILEMMA}'] = title
loc[f'dilemmas_localised_description_{SACRIFICE_DILEMMA}'] = desc
for component, text, state in [('dummy_druchii_cult_sacrifice_winds', 'This army: +15 Winds of Magic next turn (+30 in total)', 'positive'),
                               ('dummy_druchii_cult_sacrifice_decline', 'The slaves are spared', 'default')]:
    add('campaign_payload_ui_details_tables', component=component, icon='ui/campaign ui/effect_bundles/wizard.png',
        state=state, sort_order=0)
    loc[f'campaign_payload_ui_details_description_{component}'] = text
CHOICES = [
    ('FIRST', 'Sacrifice', 'Let their blood feed the Winds.',
     [('FACTION_POOLED_RESOURCE_TRANSACTION', f'RESOURCE[def_slaves];FACTOR[rites];AMOUNT[-{SACRIFICE_SLAVES}];CONTEXT[absolute]'),
      ('TEXT_DISPLAY', 'LOOKUP[dummy_druchii_cult_sacrifice_winds]')]),
    ('SECOND', 'Spare them', 'The slaves have other uses.',
     [('TEXT_DISPLAY', 'LOOKUP[dummy_druchii_cult_sacrifice_decline]')]),
]
for choice, label, text, payloads in CHOICES:
    add('cdir_events_dilemma_choice_details_tables', choice_key=choice, dilemma_key=SACRIFICE_DILEMMA,
        audio_event_hover='', audio_choice_vo='')
    for n, (payload_key, value) in enumerate(payloads):
        add('cdir_events_dilemma_payloads_tables', choice_key=choice, dilemma_key=SACRIFICE_DILEMMA,
            id=zlib.crc32((SACRIFICE_DILEMMA + choice + str(n)).encode()) & 0x7fffffff, payload_key=payload_key,
            value=value, target_key='default')
    loc[f'cdir_events_dilemma_choice_details_localised_choice_label_{SACRIFICE_DILEMMA}{choice}'] = label
    loc[f'cdir_events_dilemma_choice_details_localised_choice_title_{SACRIFICE_DILEMMA}{choice}'] = text
for option, value in [('VAR_CHANCE', '100'), ('GEN_TARGET_NONE', '')]:
    add('cdir_events_dilemma_option_junctions_tables', dilemma_key=SACRIFICE_DILEMMA,
        id=zlib.crc32((SACRIFICE_DILEMMA + option).encode()) & 0x7fffffff, option_key=option, value=value,
        target='default')

# --------------------------------------------------------------------------
# 21. Cultist garrisons: Pleasure Cult buildings add Devotees, Anointed Blade Maidens and Daemonettes
# --------------------------------------------------------------------------
# Settlement garrisons come from the shared Dark Elf settlement and walls chains (no faction column,
# and no effect can add garrison units); since 2026-12-11 the Cult has its own copies of those chains with
# cultist garrisons (section 43). The Pleasure Cult chain is in practice the
# Cult's own (plus its separatists and Ssildra Tor), so its levels get cultist garrison units on top
# (add-only rows). The Conscription Halls and the Dread Manse give no garrison units in vanilla.
def garrison_group(key, unit):
    add('armed_citizenry_unit_groups_tables', unit_group=key)
    add('armed_citizenry_units_to_unit_groups_junctions_tables', id=zlib.crc32(key.encode()) & 0x7fffffff,
        priority=450, unit=unit, unit_group=key)
    return key


G_DEVOTEES = garrison_group('druchii_cult_garrison_devotees', 'wh3_dlc27_sla_inf_devotees_of_slaanesh')
G_DEVOTEES_XBOW = garrison_group('druchii_cult_garrison_devotees_crossbows', 'wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows')
# 2026-12-11 (author): the Cult's own copies (Anointed Blade Maidens, Daemonettes; cult_unit_copies.py) instead of
# CA's groups wh2_main_def_inf_witch_elves_0 / wh3_main_sla_inf_daemonette_0 (units the Cult can't recruit).
# Reverse: point these two back at those vanilla group keys. Log: docs/COP_GARRISON_LOG.md.
from cult_unit_copies import COPIES as _GARRISON_COPIES
G_WITCH_ELVES = garrison_group('druchii_cult_garrison_blade_maidens', _GARRISON_COPIES['wh2_main_def_inf_witch_elves_0'])
G_DAEMONETTES = garrison_group('druchii_cult_garrison_daemonettes', _GARRISON_COPIES['wh3_main_sla_inf_daemonette_0'])
CULT_GARRISONS = {
    1: [G_DEVOTEES],
    2: [G_DEVOTEES, G_DEVOTEES],
    3: [G_DEVOTEES, G_DEVOTEES, G_WITCH_ELVES],
    4: [G_DEVOTEES, G_DEVOTEES, G_DEVOTEES_XBOW, G_WITCH_ELVES],
    5: [G_DEVOTEES, G_DEVOTEES, G_DEVOTEES_XBOW, G_DEVOTEES_XBOW, G_WITCH_ELVES, G_DAEMONETTES],
}
for tier, groups_list in CULT_GARRISONS.items():
    level = f'wh2_main_def_pleasure_cult_{tier}'
    for n, group in enumerate(groups_list):
        add('building_level_armed_citizenry_junctions_tables', building_level=level,
            id=zlib.crc32(f'druchii_cult_garrison_{level}_{n}'.encode()) & 0x7fffffff, unit_group=group)

# --------------------------------------------------------------------------
# 22. The Cult's own allied outpost (in allied settlements): Devotees instead of Corsairs / Black Guard
# --------------------------------------------------------------------------
# wh3_main_def_allied_outpost is an ordinary chain in the allied foreign-slot set, offered to Dark
# Elves through the chain availability set. Same method as the Conscription Halls: a copy
# (druchii_cult_allied_outpost_1-3) disabled for everyone but the Cult, and the vanilla chain
# disabled for the Cult (culture variant faction rows). Everything else is copied as is (allied
# recruitment, effects, settlement types, diplomatic stance requirements); in the garrison
# Black Ark Corsairs -> Devotees of Slaanesh, Black Guard -> Devotees (Crossbows), Bleakswords stay.
# Outposts the Cult built before keep the vanilla garrison.
VANILLA_OUTPOST, CULT_OUTPOST = 'wh3_main_def_allied_outpost', 'druchii_cult_allied_outpost'
ro = lambda v: v.replace(VANILLA_OUTPOST, CULT_OUTPOST, 1) if isinstance(v, str) and v.startswith(VANILLA_OUTPOST) else v
for r in table(db, 'building_chains_tables'):
    if r['key'] == VANILLA_OUTPOST:
        add('building_chains_tables', **dict(r, key=CULT_OUTPOST))
for r in table(db, 'building_levels_tables'):
    if r['chain'] == VANILLA_OUTPOST:
        add('building_levels_tables', **dict(r, level_name=ro(r['level_name']), chain=CULT_OUTPOST))
for r in table(db, 'building_upgrades_junction_tables'):
    if r['from'].startswith(VANILLA_OUTPOST + '_'):
        add('building_upgrades_junction_tables', **{'from': ro(r['from']), 'to': ro(r['to'])})
for t_name, col in [('building_chain_availability_sets_tables', 'building_chain'), ('building_chain_set_items_tables', 'chain'),
                    ('building_set_to_building_junctions_tables', 'building_chain'),
                    ('cai_construction_system_building_values_tables', 'building_chain'),
                    ('settlement_type_to_building_chains_junctions_tables', 'building_chain')]:
    for r in table(db, t_name):
        if r[col] == VANILLA_OUTPOST and (t_name != 'building_chain_availability_sets_tables' or r['id'] == 'wh2_main_bas_def'):
            add(t_name, **dict(r, **{col: CULT_OUTPOST}))
for t_name, col in [('building_effects_junction_tables', 'building'), ('building_allied_units_tables', 'building'),
                    ('foreign_building_level_diplomatic_stance_requirements_tables', 'building_level')]:
    for r in table(db, t_name):
        if r[col].startswith(VANILLA_OUTPOST + '_'):
            add(t_name, **dict(r, **{col: ro(r[col])}))
OUTPOST_SWAP = {'wh2_main_def_inf_black_ark_corsairs_0': G_DEVOTEES, 'wh2_main_def_inf_black_guard_0': G_DEVOTEES_XBOW}
for r in table(db, 'building_level_armed_citizenry_junctions_tables'):
    if r['building_level'].startswith(VANILLA_OUTPOST + '_'):
        add('building_level_armed_citizenry_junctions_tables', building_level=ro(r['building_level']),
            id=zlib.crc32(f"druchii_cult_outpost_{r['id']}".encode()) & 0x7fffffff,
            unit_group=OUTPOST_SWAP.get(r['unit_group'], r['unit_group']))
for r in table(db, 'building_culture_variants_tables'):
    if r['building'].startswith(VANILLA_OUTPOST + '_') and not r['faction']:
        add('building_culture_variants_tables', **dict(r, building=ro(r['building']), disables=True))
        add('building_culture_variants_tables', **dict(r, building=ro(r['building']), faction=FACTION, disables=False))
        add('building_culture_variants_tables', **dict(r, faction=FACTION, disables=True))
        name = loc_vanilla.get(f"building_culture_variants_name_{r['building']}{r['culture']}{r['subculture']}", '')
        for key in (f"building_culture_variants_name_{ro(r['building'])}{r['culture']}{r['subculture']}",
                    f"building_culture_variants_name_{ro(r['building'])}{r['culture']}{r['subculture']}{FACTION}"):
            loc[key] = name
        for f in ('description', 'short_description'):
            src = f"building_culture_variants_{f}_{r['building']}{r['culture']}{r['subculture']}"
            if src in loc_vanilla:
                for suffix in ('', FACTION):
                    loc[f"building_culture_variants_{f}_{ro(r['building'])}{r['culture']}{r['subculture']}{suffix}"] = loc_vanilla[src]

# --------------------------------------------------------------------------
# 23. +1 Sorceress capacity from the Cult's major settlements (tier 2 and up), Cult only
# --------------------------------------------------------------------------
# Only the capacity (v1 also unlocked recruitment, like the Sorceress' Abode; the user undid that,
# so the Abode / Tower stay the way to unlock it, and Morathi's skill The First Sorceress unlocks it
# in all provinces). Effect rows with CA's context requirement IsFactionMorathi (Owner is the Cult),
# so other Dark Elves are unaffected. On tiers 2-5 so it stays after upgrading (a building's effects
# belong to its current tier); minor settlements get nothing.
abode_cap = next(r for r in table(db, 'building_effects_junction_tables')
                 if r['building'] == 'wh2_main_def_sorcery_1' and r['effect'] == 'wh2_main_effect_agent_cap_increase_def_sorceress')
for tier in (2, 3, 4, 5):
    add('building_effects_junction_tables', **dict(abode_cap, building=f'wh2_main_def_settlement_major_{tier}',
                                                   context_requirement='IsFactionMorathi'))

# --------------------------------------------------------------------------
# 24. The Cult's own slave diktats: all last 5 turns (6 until 2026-12-14; +1 with Thralls of Desire); Open Markets gives gold per turn (user, 2026-11-25)
# --------------------------------------------------------------------------
# Same method as the rites (section 10): the diktats come from the campaign group
# wh3_main_feature_dark_elves_not_lokhir, which has one member row per faction; the Cult's row
# (keyed on id) is pointed at the Cult's own group with copies of the three diktats. The province
# panel lists a faction's rituals by category (SLAVE_RITUAL), and the "other diktats cannot be
# performed" effect blocks by category too, so the copies behave like the originals.
# Costs stay the same (the vanilla resource costs are reused, and the diktat cost effects are copied).
#   Fights to the Death   +10 public order, 5 turns (as vanilla)
#   Slave-Drive           +50 growth, 5 turns (as vanilla)
#   Open Markets          +600 gold per turn for 5 turns (vanilla: 1500 once). There's no flat
#                         income effect for a region bundle in CA's data, so the bundle carries a
#                         text line and the campaign script pays the gold (section 14 of the Lua).
DIKTAT_GROUP_VANILLA = 'wh3_main_feature_dark_elves_not_lokhir'
CULT_DIKTAT_GROUP = 'druchii_cult_slave_diktats'
DIKTAT_TURNS = 5                                 # author 2026-12-14: 5 as the original (6 with Thralls of Desire)
OPEN_MARKETS = 'druchii_cult_ritual_slave_c'
OPEN_MARKETS_BUNDLE = 'druchii_cult_slave_open_markets'
OPEN_MARKETS_GOLD = 600
OPEN_MARKETS_TEXT = 'druchii_cult_effect_open_markets_income'
add('campaign_groups_tables', id=CULT_DIKTAT_GROUP)
diktat_member = next(r for r in table(db, 'campaign_group_members_tables')
                     if r['id'] == DIKTAT_GROUP_VANILLA + '_def_cult_of_pleasure')
add('campaign_group_members_tables', **dict(diktat_member, group=CULT_DIKTAT_GROUP))
rituals_by_key = {r['key']: r for r in table(db, 'rituals_tables')}
payload_bundles = table(db, 'ritual_payload_effect_bundles_tables')
for gr in table(db, 'campaign_group_rituals_tables'):
    if gr['campaign_group'] != DIKTAT_GROUP_VANILLA:
        continue
    vanilla_key = gr['ritual']                                   # wh3_main_ritual_def_slave_a/b/c
    letter = vanilla_key[-1]
    key = f'druchii_cult_ritual_slave_{letter}'
    v = rituals_by_key[vanilla_key]
    payload_key = f'druchii_cult_slave_action_{letter}'
    add('campaign_group_rituals_tables', **dict(gr, campaign_group=CULT_DIKTAT_GROUP, ritual=key))
    loc[f'campaign_group_rituals_unlock_text_{CULT_DIKTAT_GROUP}{key}'] = ''
    add('rituals_tables', **dict(v, key=key, completion_payload=payload_key))      # same cost (expended_resources)
    add('ritual_payloads_tables', key=payload_key, human_only=False, payload_base='')
    loc[f'rituals_display_name_{key}'] = loc_vanilla[f'rituals_display_name_{vanilla_key}']
    loc[f'rituals_description_{key}'] = loc_vanilla[f'rituals_description_{vanilla_key}']
    for r in table(db, 'effect_bonus_value_ritual_junctions_tables'):
        if r['ritual'] == vanilla_key:
            add('effect_bonus_value_ritual_junctions_tables', **dict(r, ritual=key))
    vanilla_bundle = next(r['effect_bundle'] for r in payload_bundles if r['payload'] == v['completion_payload'])
    if key != OPEN_MARKETS:
        # The vanilla bundle (its own effects and text), just for DIKTAT_TURNS turns. The vanilla payload has no
        # other parts (Open Markets' 1500 gold is a resource transaction, not copied).
        add('ritual_payload_effect_bundles_tables', effect_bundle=vanilla_bundle, payload=payload_key,
            duration=DIKTAT_TURNS, scale_effects_by_ritual_uses=0.0)
        continue
    vb = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == vanilla_bundle)
    add('effect_bundles_tables', **dict(vb, key=OPEN_MARKETS_BUNDLE))
    loc[f'effect_bundles_localised_title_{OPEN_MARKETS_BUNDLE}'] = loc_vanilla[f'rituals_display_name_{vanilla_key}']
    loc[f'effect_bundles_localised_description_{OPEN_MARKETS_BUNDLE}'] = loc_vanilla[f'rituals_description_{vanilla_key}']
    add('ritual_payload_effect_bundles_tables', effect_bundle=OPEN_MARKETS_BUNDLE, payload=payload_key,
        duration=DIKTAT_TURNS, scale_effects_by_ritual_uses=0.0)
    for r in table(db, 'effect_bundles_to_effects_junctions_tables'):
        if r['effect_bundle_key'] == vanilla_bundle and r['effect_key'] == 'wh3_main_ritual_target_block_slave_actions':
            add('effect_bundles_to_effects_junctions_tables', **dict(r, effect_bundle_key=OPEN_MARKETS_BUNDLE))
    dummy = next(r for r in table(db, 'effects_tables') if r['effect'] == 'wh3_main_ritual_def_slave_action_1_reward_dummy')
    add('effects_tables', **dict(dummy, effect=OPEN_MARKETS_TEXT))
    loc[f'effects_description_{OPEN_MARKETS_TEXT}'] = (
        f'Generates [[img:icon_treasury]][[/img]] {OPEN_MARKETS_GOLD} for the treasury each turn while active')
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=OPEN_MARKETS_BUNDLE, effect_key=OPEN_MARKETS_TEXT,
        effect_scope='region_to_region_own', value=1.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 25. Cult-only copies of vanilla chains (same method as the allied outpost, section 22): a copy
#     (druchii_cult_<name>_n, same building instance as vanilla) disabled for everyone but the
#     Cult, the vanilla chain disabled for the Cult (culture variant faction rows), and every other
#     row copied as is (effects, tower visuals, AI values, slots, units). The campaign script
#     converts the vanilla ones the Cult owns or captures (same tier).
#   25a Slave Gate (wh2_main_def_defence_major: Slave Gate, Blackstone Walls, Dread Bulwark):
#       garrison Shades -> Devotees of Slaanesh, Shades (Additional Hand Weapons) -> Devotees of
#       Slaanesh (Crossbows); the Darkshards and Dark Riders stay.
#   25b Beastmasters (wh2_main_def_beasts, user 2026-11-25): Harpies -> Chaos Furies (Slaanesh) at
#       every level, Black Dragon -> Preyton (Slaanesh) at the top level; tier 1 "Furies' Roost"
#       (was Harpy Roost), tier 3 "Preyton's Pen" (was Dragon Hatchery), with new short texts.
#   25c Dread Manse (wh2_main_def_coldones, user 2026-11-25): Control +3/+5 -> Slaanesh corruption
#       +3/+5; tier 4 Dread Manse recruits Cold One Knights + Chaos Warriors of Slaanesh (hand
#       weapon & shield), tier 5 "Palace of Pleasure" (was Palace of Dread Knights) adds
#       Pleasureseekers + Chaos Knights of Slaanesh. Chariots, Dread Knights, Black Guard dropped.
#   units = {level: [unit, ...]} replaces a level's whole vanilla unit list;
#   effect_swap = {vanilla effect: (new effect, new scope)} keeps the value.
# --------------------------------------------------------------------------
def cult_chain_copy(vanilla, cult, garrison_swap=None, unit_swap=None, names=None, short_texts=None,
                    units=None, effect_swap=None, garrisons=None, twin=False):
    # twin=True: a second Cult copy of a chain that already has one (section 43b); the vanilla chain's Cult-disable
    # rows exist already, so they aren't added again.
    rc = lambda v: v.replace(vanilla, cult, 1) if isinstance(v, str) and v.startswith(vanilla + '_') else v
    for r in table(db, 'building_chains_tables'):
        if r['key'] == vanilla:
            add('building_chains_tables', **dict(r, key=cult))
    for r in table(db, 'building_levels_tables'):
        if r['chain'] == vanilla:
            add('building_levels_tables', **dict(r, level_name=rc(r['level_name']), chain=cult))
    for r in table(db, 'building_upgrades_junction_tables'):
        if r['from'].startswith(vanilla + '_'):
            add('building_upgrades_junction_tables', **{'from': rc(r['from']), 'to': rc(r['to'])})
    for t_name, col in [('building_chain_availability_sets_tables', 'building_chain'), ('building_chain_set_items_tables', 'chain'),
                        ('building_set_to_building_junctions_tables', 'building_chain'),
                        ('cai_construction_system_building_values_tables', 'building_chain')]:
        for r in table(db, t_name):
            if r[col] == vanilla and (t_name != 'building_chain_availability_sets_tables' or r['id'] == 'wh2_main_bas_def'):
                add(t_name, **dict(r, **{col: cult}))
    for r in table(db, 'cai_construction_system_synergies_tables'):
        if r['potential_buiding_chain_key'] == vanilla:
            add('cai_construction_system_synergies_tables', **dict(
                r, potential_buiding_chain_key=cult,
                potential_building_level_inclusive_start=rc(r['potential_building_level_inclusive_start']),
                potential_building_level_inclusive_end=rc(r['potential_building_level_inclusive_end'])))
    for t_name, col in [('building_effects_junction_tables', 'building'),
                        ('building_levels_campaign_bmd_layer_group_junctions_tables', 'building_level')]:
        for r in table(db, t_name):
            if r[col].startswith(vanilla + '_'):
                row = dict(r, **{col: rc(r[col])})
                if t_name == 'building_effects_junction_tables' and r['effect'] in (effect_swap or {}):
                    row['effect'], row['effect_scope'] = effect_swap[r['effect']]
                add(t_name, **row)
    seen = set()
    if units:
        template = next(r for r in table(db, 'building_units_allowed_tables')
                        if r['building'].startswith(vanilla + '_') and not r['faction'])
        for building, unit_list in units.items():
            for unit in unit_list:
                add('building_units_allowed_tables', **dict(template, building=building, unit=unit,
                                                             key=new_key(building + unit, taken)))
    for r in table(db, 'building_units_allowed_tables'):
        if units:
            break
        if r['building'].startswith(vanilla + '_') and not r['faction']:
            building, unit = rc(r['building']), (unit_swap or {}).get(r['unit'], r['unit'])
            if unit is None:                      # unit_swap value None: dropped from the Cult's chain
                continue
            if (building, unit) not in seen:      # CA lists a few units twice on one level
                seen.add((building, unit))
                add('building_units_allowed_tables', **dict(r, building=building, unit=unit, key=new_key(building + unit, taken)))
    if garrisons is not None:
        # garrisons = {cult level: [(unit, count), ...]} (the level's own group) or {cult level: group key}
        # (shares that group); replaces the vanilla garrison rows (section 43).
        vanilla_levels = {rc(r['building_level']) for r in table(db, 'building_level_armed_citizenry_junctions_tables')
                          if r['building_level'].startswith(vanilla + '_')}
        assert set(garrisons) == vanilla_levels, (sorted(garrisons), sorted(vanilla_levels))
        for level, comp in garrisons.items():
            group = comp if isinstance(comp, str) else level
            if not isinstance(comp, str):
                add('armed_citizenry_unit_groups_tables', unit_group=group)
                for unit, count in comp:
                    for n in range(count):
                        add('armed_citizenry_units_to_unit_groups_junctions_tables', unit=unit, unit_group=group,
                            priority=GARRISON_PRIORITY[unit],
                            id=zlib.crc32(f'druchii_cult_garrison_{group}_{unit}_{n}'.encode()) & 0x7fffffff)
            add('building_level_armed_citizenry_junctions_tables', building_level=level, unit_group=group,
                id=zlib.crc32(f'druchii_cult_garrison_level_{level}'.encode()) & 0x7fffffff)
    for r in table(db, 'building_level_armed_citizenry_junctions_tables'):
        if garrisons is not None:
            break
        if r['building_level'].startswith(vanilla + '_'):
            group = rc(r['unit_group'])
            if group == r['unit_group']:          # a shared group (not named after the level): keep it
                add('building_level_armed_citizenry_junctions_tables', building_level=rc(r['building_level']),
                    id=zlib.crc32(f"druchii_cult_{cult}_{r['id']}".encode()) & 0x7fffffff, unit_group=group)
                continue
            add('armed_citizenry_unit_groups_tables', unit_group=group)
            # (ids: "druchii_cult_gate_..." kept from the first version so the Slave Gate rows don't change)
            tag = 'gate' if vanilla == 'wh2_main_def_defence_major' else cult
            add('building_level_armed_citizenry_junctions_tables', building_level=rc(r['building_level']),
                id=zlib.crc32(f"druchii_cult_{tag}_{r['id']}".encode()) & 0x7fffffff, unit_group=group)
            for u in table(db, 'armed_citizenry_units_to_unit_groups_junctions_tables'):
                if u['unit_group'] == r['unit_group']:
                    add('armed_citizenry_units_to_unit_groups_junctions_tables', **dict(
                        u, unit_group=group, unit=(garrison_swap or {}).get(u['unit'], u['unit']),
                        id=zlib.crc32(f"druchii_cult_{tag}_unit_{u['id']}".encode()) & 0x7fffffff))
    for r in table(db, 'building_culture_variants_tables'):
        if r['building'].startswith(vanilla + '_') and not r['faction']:
            new_building = rc(r['building'])
            row = dict(r, building=new_building)
            if short_texts and new_building in short_texts:
                row['short_description'] = new_building
                loc[f'building_short_description_texts_short_description_{new_building}'] = short_texts[new_building]
            add('building_culture_variants_tables', **dict(row, disables=True))
            add('building_culture_variants_tables', **dict(row, faction=FACTION, disables=False))
            if not twin:
                add('building_culture_variants_tables', **dict(r, faction=FACTION, disables=True))
            suffix_key = f"{r['culture']}{r['subculture']}"
            name = (names or {}).get(new_building) or loc_vanilla.get(f"building_culture_variants_name_{r['building']}{suffix_key}", '')
            for suffix in ('', FACTION):
                loc[f"building_culture_variants_name_{new_building}{suffix_key}{suffix}"] = name
            for f in ('description', 'short_description'):
                src = f"building_culture_variants_{f}_{r['building']}{suffix_key}"
                if src in loc_vanilla:
                    for suffix in ('', FACTION):
                        loc[f"building_culture_variants_{f}_{new_building}{suffix_key}{suffix}"] = loc_vanilla[src]
    for f in ('chain_tooltip', 'encyclopedia_name'):
        src = f'building_chains_{f}_{vanilla}'
        if src in loc_vanilla:
            loc[f'building_chains_{f}_{cult}'] = loc_vanilla[src]


cult_chain_copy('wh2_main_def_defence_major', 'druchii_cult_defence_major',
                garrison_swap={'wh2_main_def_inf_shades_0': 'wh3_dlc27_sla_inf_devotees_of_slaanesh',
                               'wh2_main_def_inf_shades_1': 'wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows',
                               # 2026-12-11 (author, seen in Quintex): the Cult's shieldless Darkshards instead of
                               # CA's Darkshards (Shields). Reverse: delete this line. Log: docs/COP_GARRISON_LOG.md.
                               'wh2_main_def_inf_darkshards_1': _GARRISON_COPIES['wh2_main_def_inf_darkshards_0']})
cult_chain_copy('wh2_main_def_beasts', 'druchii_cult_beasts',
                # Kharibdyss dropped (user 2026-11-26: not in the Cult's roster; also excluded, section 8).
                unit_swap={'wh2_main_def_inf_harpies': FURIES, 'wh2_main_def_mon_black_dragon': None,   # was the Preyton (2026-12-14)
                           'wh2_dlc10_def_mon_kharibdyss_0': None,
                           # Feral Manticore dropped too (user 2026-11-27: not a Cult unit; also excluded, section 8).
                           'wh2_dlc10_def_mon_feral_manticore_0': None},
                names={'druchii_cult_beasts_1': "Furies' Roost", 'druchii_cult_beasts_3': 'Hydra Pens'},   # was Preyton's Pen
                short_texts={
                    'druchii_cult_beasts_1': "Daemonic Furies of the Dark Prince gather to roost above the Cult's temples.",
                    'druchii_cult_beasts_3': "In the steaming pens beneath the temples, the Cult's Beastmasters raise War Hydras for the "
                                             "Dark Prince's pleasure."})
# 2026-12-11 (author): Slaanesh's monster-chain picture (Sensuous Caress, the chain that recruits Preytons) on all
# three Cult levels instead of CA's Dark Elf dragon (dark_elves_beasts). Reverse: delete these lines.
BEASTS_ICON = 'slaanesh_military_support_sensuous_caress'
_beasts_rows = [r for r in out_tables['building_culture_variants_tables'] if r['building'].startswith('druchii_cult_beasts_')]
assert len({r['building'] for r in _beasts_rows}) == 3 and all(r['icon'] == 'dark_elves_beasts' for r in _beasts_rows), _beasts_rows
for _r in _beasts_rows:
    _r['icon'] = BEASTS_ICON
# 25d (2026-11-28, removed the same day): a Cult copy of the Sorcery chain (Sorceress' Abode) with its own
#     Sorceress recruitment effect made the Abode disappear for the Cult in game (author), so it's gone;
#     the vanilla Abode stays. The disabled lores (section 16) aren't permitted for the Cult anyway.
SLAANESH_CORRUPTION = ('wh3_main_effect_corruption_slaanesh_buildings', 'region_to_region_own')
cult_chain_copy('wh2_main_def_coldones', 'druchii_cult_coldones',
                effect_swap={'wh_main_effect_public_order_base': SLAANESH_CORRUPTION},
                units={'druchii_cult_coldones_1': [COLD_ONE_KNIGHTS, CHAOS_WARRIORS_SLA],
                       'druchii_cult_coldones_2': [COLD_ONE_KNIGHTS, CHAOS_WARRIORS_SLA, PLEASURESEEKERS, CHAOS_KNIGHTS_SLA]},
                names={'druchii_cult_coldones_2': 'Palace of Pleasure'},
                short_texts={
                    'druchii_cult_coldones_2': "Cold-blooded knights and Chaos-sworn champions revel in the Dark Prince's palace."})

# --------------------------------------------------------------------------
# 26. Slaanesh followers and items for the Cult (user, 2026-11-25)
# --------------------------------------------------------------------------
# Who can get an ancillary is its faction_set. CA's follower triggers (wh3_campaign_followers.lua)
# listen for every faction and only grant what the character's faction may have (drop chance from
# the faction set), and magic items drop the same way. So the Cult gets copies of the Slaanesh
# sets (same members + the Cult) and the ancillaries below are pointed at the copies; everyone who
# had them keeps them. Left out on purpose:
#  - anything tied to one character (N'Kari's Witstealer Sword, Dechala's / the Masque's / Styrkaar's
#    items, the Slaanesh mounts of Chaos heroes): quest items and subtype-locked ancillaries;
#  - followers that only work with Slaanesh's own mechanics: Dominatrix (Disciple armies), Enticer
#    and Great Tempter (Seduce Units);
#  - the Banner of Depravity (no way to get it outside its owner's skill/quest);
#  - shared Chaos-gods sets (Khorne/Nurgle/Tzeentch too): not Slaanesh's own.
CULT_SLAANESH_ANCILLARIES = [
    # magic items (randomly dropped)
    'wh3_main_anc_arcane_item_rod_of_command', 'wh3_main_anc_talisman_jewel_of_denial',
    'wh3_main_anc_talisman_ring_of_sensation', 'wh3_main_anc_weapon_lash_of_despair',
    'wh3_main_anc_magic_standard_banner_of_ecstacy', 'wh3_main_anc_magic_standard_siren_standard',
    # followers (CA's triggers)
    'wh3_main_anc_follower_sla_agent_of_temptation', 'wh3_main_anc_follower_sla_card_shark',
    'wh3_main_anc_follower_sla_courtesan', 'wh3_main_anc_follower_sla_cult_neophyte',
    'wh3_main_anc_follower_sla_cult_treasurer', 'wh3_main_anc_follower_sla_epicurean',
    'wh3_main_anc_follower_sla_gourmand', 'wh3_main_anc_follower_sla_master_musician',
    'wh3_main_anc_follower_sla_master_painter', 'wh3_main_anc_follower_sla_master_poet',
    'wh3_main_anc_follower_sla_paramour', 'wh3_main_anc_follower_sla_slaaneshi_familiar',
    'wh3_main_anc_follower_sla_slaaneshi_mutant', 'wh3_main_anc_follower_sla_slaaneshi_zealot',
]
set_items = table(db, 'faction_set_items_tables')
taken_set_ids = {r['id'] for r in set_items}
cult_sets = {}
for r in table(db, 'ancillaries_tables'):
    if r['key'] not in CULT_SLAANESH_ANCILLARIES:
        continue
    old_set = r['faction_set']
    if old_set not in cult_sets:
        new_set = f'druchii_cult_{old_set}'
        cult_sets[old_set] = new_set
        add('faction_sets_tables', key=new_set)
        for it in set_items:
            if it['set'] == old_set:
                add('faction_set_items_tables', **dict(it, set=new_set, id=new_key(new_set + str(it['id']), taken_set_ids)))
        add('faction_set_items_tables', culture='', faction=FACTION, remove=False, set=new_set, subculture='',
            id=new_key(new_set + FACTION, taken_set_ids))
    add('ancillaries_tables', **dict(r, faction_set=cult_sets[old_set]))
assert len(out_tables['ancillaries_tables']) == len(CULT_SLAANESH_ANCILLARIES), 'an ancillary key is missing'
print('Slaanesh ancillaries for the Cult:', len(CULT_SLAANESH_ANCILLARIES), 'via sets', sorted(cult_sets))

# --------------------------------------------------------------------------
# 27. Regiments of Renown (user 2026-11-25, list cult_ror_list.md)
# --------------------------------------------------------------------------
# RoR are hired from mercenary pools (the Dark Elf pool wh2_main_def_units_of_renown_pool is offered
# by subculture) and every RoR has units_to_exclusive_faction_permissions rows (key + faction):
# only the listed factions may hire it. Removed for the Cult: its own allowed=True row overridden
# to allowed=False. Added: a Cult row in the Dark Elf pool (faction_requirement), an allowed row and
# the Cult's military group. Lord level requirements stay vanilla.
CULT_ROR_REMOVED = [
    'wh2_dlc10_def_inf_the_hellebronai_ror_0',            # The Hellebronai (Dreadspears)
    'wh2_dlc10_def_inf_sisters_of_the_singing_doom_ror_0',  # Sisters of the Singing Doom (Witch Elves)
    'wh2_dlc10_def_inf_the_bolt_fiends_ror_0',            # The Bolt-fiends (Darkshards, Shields)
    'wh2_dlc14_def_inf_harpies_ror_0',                    # The Crows of Khaine (Harpies)
    'wh2_dlc10_def_cav_knights_of_the_ebon_claw_ror_0',   # Knights of the Ebon Claw (Dread Knights)
    'wh2_dlc10_def_inf_blades_of_the_blood_queen_ror_0',  # Blades of the Blood Queen (Executioners)
]
CULT_ROR_ADDED = [
    'wh3_twa06_sla_inf_daemonette_ror_0',   # Bringers of Beguilement (Exalted Daemonettes)
    # 2026-11-26 (user): four more from the Slaanesh pool (Lua section 16, second batch).
    'wh3_dlc27_sla_mon_champions_of_slaanesh_ror',      # Pleasure Guard (Champions of Slaanesh)
    'wh3_twa10_sla_inf_marauders_spears_ror',           # The Princes of Perfection (Devoted Marauders, Spears)
    'wh3_dlc27_nor_cav_marauder_horsemen_ror',          # Riders of the Mighty Serpent (Marauder Horsemen)
    'wh3_twa07_sla_cav_heartseekers_of_slaanesh_ror_0', # Eternal Entourage (Heartseekers of Slaanesh)
]
CULT_ROR_POOL = 'wh2_main_def_units_of_renown_pool'
exclusive = table(db, 'units_to_exclusive_faction_permissions_tables')
for u in CULT_ROR_REMOVED:
    assert any(r['key'] == u and r['faction'] == FACTION for r in exclusive), u
    add('units_to_exclusive_faction_permissions_tables', key=u, faction=FACTION, allowed=False)
pool_rows = table(db, 'mercenary_pool_to_groups_junctions_tables')
taken_pool_keys = {r['key'] for r in pool_rows}
groups_by_unit = {r['unit_record']: r['key'] for r in table(db, 'mercenary_unit_groups_tables')}
for u in CULT_ROR_ADDED:
    template = next(r for r in pool_rows if r['group'] == groups_by_unit[u])
    add('mercenary_pool_to_groups_junctions_tables', **dict(
        template, pool=CULT_ROR_POOL, faction_requirement=FACTION, subculture_requirement='', tech_requirement='',
        key=new_key(f'druchii_cult_ror_{u}', taken_pool_keys)))
    add('units_to_exclusive_faction_permissions_tables', key=u, faction=FACTION, allowed=True)
    add('units_to_groupings_military_permissions_tables', military_group='wh3_main_def_morathi', unit=u)
# v23 moved the removed regiments' pool rows to a second pool: no effect in a new campaign either (the
# Cult's pool comes from the campaign's starting state), so it was taken out again in v24. The pool is
# now set by the campaign script (Lua section 16); these rows only add the lock tooltip text.
loc['campaign_localised_strings_string_druchii_cult_ror_not_for_cult'] = (
    '[[col:red]]This regiment does not serve the Cult of Pleasure.[[/col]]')
print('Regiments of Renown: removed', len(CULT_ROR_REMOVED), 'added', len(CULT_ROR_ADDED), '(pool set by script)')

# --------------------------------------------------------------------------
# 28. (Removed 2026-11-25.) v21 tried female Cultist art sets here (portrait file named with one
#     underscore, so likely never loaded). The Cult's Cultist is now its own subtype in
#     Druchii_Cult-Characters_MOD (build_cult_characters.py), which also disables the vanilla
#     Cultist permitted below (section 17) for the Cult; without that pack it stays as a fallback.
# --------------------------------------------------------------------------

# --------------------------------------------------------------------------
# 29. Summoned Daemon Prince of Slaanesh (user 2026-11-26): a monster unit, not a lord
# --------------------------------------------------------------------------
# A non-character copy of the custom-battle Daemon Prince of Slaanesh (the Champions of Chaos lord
# unit wh3_dlc20_chs_cha_daemon_prince_msla): same model (look 3, as the Slaanesh custom-battle
# roster), stats, attributes and unit abilities, but caste monster / class inf_mel like the Preyton,
# no spells, skills or items, and it gains unit ranks. Key named "summoned" so a lord version can
# be added later under its own key. Recruited at the Pleasure Cult tier 5 (Cult only, faction row),
# cap 1 per Pleasure Cult tier 5 the Cult owns (scripted like the Daemonettes, Lua section 4/5).
# Card picture: the lord's own 60x130 card picture (ui/portraits/units/...msla 3), copied to
# ui/units/icons. No ownership rows (they crash the game at startup; see ENGINE_LESSONS).
# Seekers of Slaanesh get a cap line here too (scripted: 3 +1 per House of Pleasure, tier 3+).
PRINCE_SRC = 'wh3_dlc20_chs_cha_daemon_prince_msla'
PRINCE = 'druchii_cult_mon_daemon_prince_slaanesh_summoned'
PRINCE_VARIANT = 'wh3_dlc20_chs_cha_daemon_prince_msla_3'
PRINCE_CARD_SRC = 'ui/portraits/units/no_culture/dae_sla_daemon_prince_3_0.png'
preyton_mu = main_units['wh3_dlc27_sla_mon_preyton']
# 2026-11-29 (user): armour 30 -> 50, Perfect Vigour (own attribute group: the lord's attributes +
# fatigue_immune), and datacard lines (the lord's override rows had not been copied, so the card showed none).
PRINCE_ATTRS = PRINCE
add('unit_attributes_groups_tables', group_name=PRINCE_ATTRS)
for r in table(db, 'unit_attributes_to_groups_junctions_tables'):
    if r['attribute_group'] == land_units[PRINCE_SRC]['attribute_group']:
        add('unit_attributes_to_groups_junctions_tables', attribute=r['attribute'], attribute_group=PRINCE_ATTRS)
add('unit_attributes_to_groups_junctions_tables', attribute='fatigue_immune', attribute_group=PRINCE_ATTRS)
add('land_units_tables', **dict(land_units[PRINCE_SRC], key=PRINCE, armour='wh2_main_body_50', attribute_group=PRINCE_ATTRS,
                                **{'class': 'inf_mel'}))
# Datacard lines: the lord's own (Armour-Piercing, Daemon Prince, Soporific Musk) without Spellcaster (this one only
# has bound spells), plus Perfect Vigour.
for bullet in ('armour_piercing', 'daemon_prince', 'soporific_musk', 'perfect_vigour'):
    add('ui_unit_bullet_point_unit_overrides_tables', bullet_point=bullet, unit_key=PRINCE)
add('main_units_tables', **dict(main_units[PRINCE_SRC], unit=PRINCE, land_unit=PRINCE, caste='monster',
                                 ui_unit_group_land=preyton_mu['ui_unit_group_land'], tier=4,
                                 create_time=preyton_mu['create_time'], restrict_xp_gain_in_campaign=False,
                                 # campaign_cap 0 (2026-11-29): the game's own cap, from the Temples
                                 # of Excess bundle's unit_cap value (was -1: scripted cap only).
                                 campaign_cap=0, in_encyclopedia=False, is_renown=False,
                                 # 2026-11-26 (user): 2000 / 500, a Keeper of Secrets' cost (briefly
                                 # 2600 / 550; the lord unit is 2000 / 400).
                                 recruitment_cost=2000, multiplayer_cost=2000, upkeep_cost=500))
add('unit_variants_tables', faction='', name=PRINCE, unit=PRINCE, variant=PRINCE_VARIANT, unit_card=PRINCE)
for r in table(db, 'land_units_to_unit_abilites_junctions_tables'):
    if r['land_unit'] == PRINCE_SRC:
        add('land_units_to_unit_abilites_junctions_tables', **dict(r, land_unit=PRINCE))
# 2026-11-26 (user): + Obsessive Adoration (Eternal Entourage), Feasting on Fear (Pleasureseekers), and
# two bound spells as on regular units (2 uses each, no Winds cost): Okkam's Mindrazor (the Lahmian
# Handmaidens' version) and The Enfeebling Foe (the Keeper of Secrets RoR's version). Fiendish Musk
# (key ..._soporific_musk) comes with the lord unit. Blissful Rapture is a Lore of Slaanesh skill
# of the lord, so this unit never had it.
for ability in ['wh3_twa07_unit_passive_obsessive_adoration', 'wh3_main_unit_passive_feasting_on_fear',
                'wh3_dlc29_spell_bound_okkams_mindrazor', 'wh3_twa08_spell_bound_enfeebling_foe_keeper_of_secrets_ror']:
    add('land_units_to_unit_abilites_junctions_tables', ability=ability, land_unit=PRINCE, culture='*')
loc[f'land_units_onscreen_name_{PRINCE}'] = 'Summoned Daemon Prince of Slaanesh'
prince_row = next(r for r in allowed if r['building'] == 'wh2_main_def_pleasure_cult_4' and r['unit'] == DEVOTEES)
add('building_units_allowed_tables', **dict(prince_row, building='wh2_main_def_pleasure_cult_5', unit=PRINCE,
                                            faction=FACTION, enabled=True,
                                            key=new_key('wh2_main_def_pleasure_cult_5' + PRINCE, taken)))
add('units_to_groupings_military_permissions_tables', unit=PRINCE, military_group='wh3_main_def_morathi')
# Daemonic: the rite's upkeep cut covers it like the other Daemonic units.
add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
    unit_record=PRINCE, unit_set=RITE_UPKEEP_SET)
# Cap lines in the Temples of Excess bundle (the values are set by the script).
CAP_S = 'druchii_cult_effect_unit_cap_seekers'
CAP_P = 'druchii_cult_effect_unit_cap_daemon_prince'
for effect, unit, name in [(CAP_S, SEEKERS, 'Seekers of Slaanesh'), (CAP_P, PRINCE, 'Summoned Daemon Prince of Slaanesh')]:
    add('effects_tables', effect=effect, icon='unit_capacity.png', priority=1, icon_negative='unit_capacity.png',
        category='campaign', is_positive_value_good=True)
    add('effect_bonus_value_unit_record_junctions_tables', bonus_value_id='unit_cap', effect=effect, unit_record_key=unit)
    loc[f'effects_description_{effect}'] = f'Unit capacity: %+n\n{name}'
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=DEN_BUNDLE, effect_key=effect,
        effect_scope='faction_to_faction_own', value=1.0, advancement_stage='start_turn_completed')
# The army cap now counts Seekers too (Lua section 5).
loc['campaign_localised_strings_string_druchii_cult_cancel_army'] = (
    'This army can hold no more daemon units (Daemonettes, Exalted Daemonettes and Seekers of Slaanesh together).')
ui_pack = Pack(DATA + r'\ui.pack')
card_file = next(f for f in ui_pack.files if f.lower() == PRINCE_CARD_SRC)
card_out = os.path.join(root, 'ui', 'units', 'icons', f'{PRINCE}.png')
os.makedirs(os.path.dirname(card_out), exist_ok=True)
open(card_out, 'wb').write(ui_pack.read(card_file))
print('Summoned Daemon Prince of Slaanesh:', PRINCE, '(card', card_out, ')')

# --------------------------------------------------------------------------
# 30. Morathi's sorcery grows with Slaanesh corruption (user 2026-11-26)
# --------------------------------------------------------------------------
# A character bundle on Morathi whose values the campaign script sets (Lua section 17) to half the
# Slaanesh corruption of the region she's in: spell targeting range %, spell intensity % and barrier
# hit points %. Refreshed at turn start, after she moves and at every PendingBattle she's in (then
# cm:update_pending_battle(), as CA's chaos invasion script does after changing effects there).
# Own effects, because CA's "all spells" targeting-range effect lists every lore group except
# Morathi's own (wh2_main_lore_morathi). The barrier effect uses battle_barrier_health_mod (CA defines
# it but never uses it, so whether it's a percentage is unproven; Morathi has no barrier now).
M_RANGE = 'druchii_cult_effect_morathi_spell_range'
M_INTENSITY = 'druchii_cult_effect_morathi_spell_intensity'
M_BARRIER = 'druchii_cult_effect_morathi_barrier'
M_BUNDLE = 'druchii_cult_morathi_corruption_sorcery'
effects_by_key = {r['effect']: r for r in table(db, 'effects_tables')}
add('effects_tables', **dict(effects_by_key['wh3_main_effect_spell_targeting_range_all'], effect=M_RANGE))
add('effects_tables', **dict(effects_by_key['wh3_main_effect_spell_mastery'], effect=M_INTENSITY))
add('effects_tables', **dict(effects_by_key['wh3_dlc27_effect_force_stat_barrier'], effect=M_BARRIER))
range_groups = {r['special_ability_group'] for r in table(db, 'effect_bonus_value_special_ability_group_junctions_tables')
                if r['effect'] == 'wh3_main_effect_spell_targeting_range_all'} | {'wh2_main_lore_morathi'}
for group in sorted(range_groups):
    add('effect_bonus_value_special_ability_group_junctions_tables', bonus_value_id='target_intercept_range_mod',
        effect=M_RANGE, special_ability_group=group)
add('effect_bonus_value_basic_junction_tables', effect=M_INTENSITY, bonus_value_id='spell_mastery_percentage_mod')
add('effect_bonus_value_basic_junction_tables', effect=M_BARRIER, bonus_value_id='battle_barrier_health_mod')
loc[f'effects_description_{M_RANGE}'] = 'Targeting range: %+n% for spells (Slaanesh corruption)'
loc[f'effects_description_{M_INTENSITY}'] = 'Spell intensity: %+n% (Slaanesh corruption)'
loc[f'effects_description_{M_BARRIER}'] = 'Barrier hit points: %+n% (Slaanesh corruption)'
char_bundle_template = next(r for r in table(db, 'effect_bundles_tables')
                            if r['key'] == 'wh2_dlc09_bundle_anc_magic_standard_banner_of_the_hidden_dead')
add('effect_bundles_tables', **dict(char_bundle_template, key=M_BUNDLE, localised_title='Sorcery of Excess',
                                     localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{M_BUNDLE}'] = 'Sorcery of Excess'
loc[f'effect_bundles_localised_description_{M_BUNDLE}'] = (
    "The more the land surrenders to the Dark Prince, the further and fiercer Morathi's sorcery reaches.")
for effect in (M_RANGE, M_INTENSITY, M_BARRIER):
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=M_BUNDLE, effect_key=effect,
        effect_scope='character_to_character_own', value=0.0, advancement_stage='start_turn_completed')
print("Morathi's corruption sorcery:", len(range_groups), 'lore groups for the range effect')
# 30b. LEGACY (v56, 2026-11-30): the Convent Black Staff's corruption bonus was dropped after CRASH 10 (the scripted
#      turn-start check crashed the game); the staff now has flat effects (section 36b) and nothing applies this
#      bundle. The row stays so saves that already hold the bundle still load.
STAFF_BUNDLE = 'druchii_cult_black_staff_sorcery'
add('effect_bundles_tables', **dict(char_bundle_template, key=STAFF_BUNDLE, localised_title='Black Staff',
                                     localised_description='', ui_icon='slaanesh_points.png'))
loc[f'effect_bundles_localised_title_{STAFF_BUNDLE}'] = 'Black Staff'
loc[f'effect_bundles_localised_description_{STAFF_BUNDLE}'] = (
    "In the hands of the Cult's Sorceresses, the Black Staff drinks from the land's surrender to the Dark Prince.")
for effect in (M_RANGE, M_INTENSITY, M_BARRIER):
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=STAFF_BUNDLE, effect_key=effect,
        effect_scope='character_to_character_own', value=0.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 31. Morathi's Will: campaign line of sight per unit (user 2026-11-26)
# --------------------------------------------------------------------------
# The red-line skill Morathi's Will (cult_army_skills.py, in the Morathi and characters packs) shows a
# text line; the bonus itself is this character bundle, which the campaign script (Lua section 18) keeps
# on every Cult general with that skill: +6% campaign line of sight per Morathi's Will unit in the army,
# up to +100% (an army sees as far as its general; CA's character line-of-sight effect).
WILL_SIGHT_BUNDLE = 'druchii_cult_morathis_will_sight'
add('effect_bundles_tables', **dict(char_bundle_template, key=WILL_SIGHT_BUNDLE, localised_title="Morathi's Will",
                                     localised_description='', ui_icon='agent.png'))
loc[f'effect_bundles_localised_title_{WILL_SIGHT_BUNDLE}'] = "Morathi's Will"
loc[f'effect_bundles_localised_description_{WILL_SIGHT_BUNDLE}'] = (
    "Morathi's scouts and raiders range far ahead of the host.")
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=WILL_SIGHT_BUNDLE,
    effect_key='wh_main_effect_agent_field_line_of_sight_mod', effect_scope='character_to_character_own', value=0.0,
    advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 32. Offer to the Dark Prince: the Cult's Raze (user 2026-11-27)
# --------------------------------------------------------------------------
# Capture options belong to campaign groups; a group with a higher member priority replaces another
# group's option of the same type (CA's Rakarth Raze rows, priority 1 over the Dark Elf 0). So a Cult-only
# group (faction = the Cult as ACTOR) gives the Cult its own "raze_without_occupy": captives enslaved
# (Dark Elf post-battle slaves, 1 per 2 captured men) instead of killed, no gold. The script (Lua section
# 19) adds 30 slaves per settlement level (45 for a major settlement) and +10 +5 per level Slaanesh
# corruption in the province, recognising the option by its id (OFFER_OPTION_ID, also in the Lua).
OFFER_GROUP = 'druchii_cult_occupation_decision_offer_to_the_dark_prince'
OFFER_OPTION_ID = 1918302745
occupation_rows = table(db, 'culture_settlement_occupation_options_tables')
assert OFFER_OPTION_ID not in {r['id'] for r in occupation_rows}
de_raze = next(r for r in occupation_rows if r['group'] == 'wh2_main_sc_def_dark_elves_occupation_decision_raze_without_occupy')
add('campaign_groups_tables', id=OFFER_GROUP)
add('campaign_group_members_tables', group=OFFER_GROUP, id=OFFER_GROUP, priority=1.0)
add('campaign_group_member_criteria_factions_tables', faction=FACTION, member=OFFER_GROUP, context='ACTOR')
add('culture_settlement_occupation_options_tables', **dict(
    de_raze, group=OFFER_GROUP, id=OFFER_OPTION_ID, captive_option_outcome='enslave', base_loot=0.0, building_loot_mod=0.0,
    tooltip='Offer to the Dark Prince||The settlement is burned in a final revel of excess.'))
# v31 test (2026-11-27): priority alone did NOT replace the Dark Elf Raze (the screen still showed it).
# CA's working faction-specific options (Aislinn) instead keep that faction OUT of the default group: the
# High Elf group lists every High Elf faction one by one, except Aislinn. Same here: the Dark Elf Raze row
# (id 1032) is pointed at a new group whose members are every Dark Elf faction except the Cult, one member
# per faction (base game + MIXER's Dark Elf factions, read from the installed MIXER pack). Their Raze is
# unchanged; a Dark Elf faction added by another mod would lose Raze (not crash).
DE_RAZE_GROUP = 'druchii_cult_occupation_decision_raze_dark_elves_except_cult'
de_factions = [r['key'] for r in table(db, 'factions_tables') if r['subculture'] == 'wh2_main_sc_def_dark_elves']
import glob   # MIXER is a Workshop pack: steamapps/workshop/content/1142710/<id>/ next to steamapps/common
mixer_paths = [os.path.join(DATA, '!b_mixer.pack')] + glob.glob(os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(DATA))), 'workshop', 'content', '1142710', '*', '!b_mixer.pack'))
mixer_paths = [m for m in mixer_paths if os.path.exists(m)]
if mixer_paths:
    de_factions += [r['key'] for r in table(Pack(mixer_paths[0]), 'factions_tables') if r['subculture'] == 'wh2_main_sc_def_dark_elves']
else:
    print('WARNING: MIXER pack not found; its Dark Elf factions get no Raze')
de_factions = sorted(set(de_factions) - {FACTION})
add('campaign_groups_tables', id=DE_RAZE_GROUP)
for f in de_factions:
    member = f'{DE_RAZE_GROUP}_{f}'
    add('campaign_group_members_tables', group=DE_RAZE_GROUP, id=member, priority=0.0)
    add('campaign_group_member_criteria_factions_tables', faction=f, member=member, context='ACTOR')
add('culture_settlement_occupation_options_tables', **dict(de_raze, group=DE_RAZE_GROUP))
print('Offer to the Dark Prince: Dark Elf Raze regrouped for', len(de_factions), 'factions (all but the Cult)')
# Tooltip A (author 2026-11-27): the extras (script) don't show in the capture preview, so the text names
# them without numbers; the post-offering incident below shows the exact slaves.
loc[f'culture_settlement_occupation_options_tooltip_{OFFER_OPTION_ID}'] = (
    "Offer to the Dark Prince||The settlement is burned in a final revel of excess. Its people are dragged off in "
    "chains or given to Slaanesh, and the Dark Prince's taint lingers over the land.\n\nThe Dark Prince rewards the "
    "offering with more slaves the greater the settlement, and his corruption surges through the province. The "
    "previous owners will like you a lot less.")
# Post-offering message: an incident whose payload grants the extra slaves (so the event shows the exact
# number; event messages take fixed texts only), sent by the script (Lua section 19) from turn 2.
OFFER_INCIDENT = 'druchii_cult_incident_offer_to_the_dark_prince'
add('incidents_tables', **dict(incident_template, key=OFFER_INCIDENT))
loc[f'incidents_localised_title_{OFFER_INCIDENT}'] = 'The Dark Prince Is Pleased'
loc[f'incidents_localised_description_{OFFER_INCIDENT}'] = (
    "The offering pleases Slaanesh. The settlement's people fill the Cult's slave pens, and the Dark Prince's taint "
    "deepens across the province.")
loc[f'incidents_button_text_{OFFER_INCIDENT}'] = loc_vanilla.get(
    'incidents_button_text_wh2_main_incident_intercontinental_diplomacy', 'Continue')

# --------------------------------------------------------------------------
# 33. Ghrond (user 2026-11-29)
# --------------------------------------------------------------------------
# The landmark (Tower of Prophecy / Dark Convent of Sorcery) stays vanilla for everyone. Its "Sorceress"
# unlock covers every lore, but for the Cult it already gives only Dark, Shadow and Slaanesh Sorceresses:
# Fire, Death and Beasts aren't permitted for the Cult (section 16), and the Slaanesh Sorceress
# (Druchii_Cult-Characters_MOD) is linked to the same unlock. Only addition: +200% campaign line of sight
# for the Ghrond settlement while the Cult holds it, a region bundle the script applies and removes (Lua
# section 20). CA's settlement sight effect with CA's scope (as in the Cathay / Chaos Dwarf buildings).
GHROND_SIGHT_BUNDLE = 'druchii_cult_ghrond_sight'
add('effect_bundles_tables', **dict(template_bundle, key=GHROND_SIGHT_BUNDLE, bundle_target='region', localised_title='Eyes of the Black Tower',
                                    localised_description='', ui_icon='agent.png'))
loc[f'effect_bundles_localised_title_{GHROND_SIGHT_BUNDLE}'] = 'Eyes of the Black Tower'
loc[f'effect_bundles_localised_description_{GHROND_SIGHT_BUNDLE}'] = (
    "From the heights of Ghrond, the Cult's seers watch over the Land of Chill and beyond.")
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=GHROND_SIGHT_BUNDLE,
    effect_key='wh2_dlc14_effect_line_of_sight_mod_region', effect_scope='region_to_character_own',
    value=200.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 34. Fixes after the tier 5 test (user 2026-11-29)
# --------------------------------------------------------------------------
# Open Markets -> Flesh Markets (the Cult's copy of the diktat, section 24): name and its bundle's title.
loc[f'rituals_display_name_{OPEN_MARKETS}'] = 'Flesh Markets'
loc[f'effect_bundles_localised_title_{OPEN_MARKETS_BUNDLE}'] = 'Flesh Markets'
loc[f'rituals_description_{OPEN_MARKETS}'] = (
    "The Cult throws open its flesh markets, and slaves are sold to any who can pay, filling the treasury turn after turn.")
loc[f'effect_bundles_localised_description_{OPEN_MARKETS_BUNDLE}'] = loc[f'rituals_description_{OPEN_MARKETS}']
# Sacrifice to Slaanesh: the "Rite Unlocked" popup body. CA's show_rite_unlocked_event (wh2_campaign_rites.lua)
# reads event_feed_..._rite_unlocked_secondary_detail_<rite>, which the Cult's rite never had (empty popup).
# Same layout as CA's: the rite's description, then CA's shared "how to perform rites" line.
loc[f'rituals_description_{SLAANESH_RITE}'] = (
    "The Cult stages vast revels in the Dark Prince's honour, offering slaves to Slaanesh in an orgy of sacrifice "
    "and debauchery. For a time, Devotees and Daemons cost far less to maintain, the Dark Prince's taint spreads "
    "through the Cult's lands and beyond, and his servants and the elder races look more kindly on the Cult. "
    "Morathi receives a gift from the Dark Prince, and the Cult's lords may draw his devotees into their retinues.")
loc['event_feed_strings_text_wh2_event_feed_string_scripted_event_rite_unlocked_secondary_detail_' + SLAANESH_RITE] = (
    loc[f'rituals_description_{SLAANESH_RITE}'] + '\n\n{{tr:event_feed_rite_unlocked_instructions}}')
loc[f'effect_bundles_localised_description_{RITE_BUNDLE}'] = (
    "The Dark Prince is pleased with his Cult. His favour lightens the cost of his servants and spreads his taint.")
# Regiments of Renown: the six the Cult must never get (Lua section 16) unlock by lord level
# (campaign_mercenary_unit_character_level_restrictions; Hellebronai: level 10), and the level-30 test lords
# unlocked them on turn 2 despite the script lock. CA's per-faction override (as for the Host of Nagash):
# level 99 for the Cult and its separatists, which no lord reaches.
ROR_NEVER = ['wh2_dlc10_def_inf_the_hellebronai_ror_0', 'wh2_dlc10_def_inf_sisters_of_the_singing_doom_ror_0',
             'wh2_dlc10_def_inf_the_bolt_fiends_ror_0', 'wh2_dlc14_def_inf_harpies_ror_0',
             'wh2_dlc10_def_cav_knights_of_the_ebon_claw_ror_0', 'wh2_dlc10_def_inf_blades_of_the_blood_queen_ror_0']
assert all(u in main_units for u in ROR_NEVER), [u for u in ROR_NEVER if u not in main_units]
for unit in ROR_NEVER:
    for f in (FACTION, FACTION + '_separatists'):
        add('campaign_mercenary_unit_character_level_restrictions_tables', character_level=99, unit=unit,
            faction_override=f)

# --------------------------------------------------------------------------
# 35. Unit limits as card locks (user 2026-11-29, Lua v42, druchii_cult_recruitment.lua section 5): recruiting
#     works as normal up to the limit, then the card is locked with these tooltips (campaign_localised_strings,
#     as the event-restriction tooltips need). The auto-cancel stays only as a silent backstop.
# --------------------------------------------------------------------------
_MAX = '[[col:red]]Current maximum reached.[[/col]]\n'
loc['campaign_localised_strings_string_druchii_cult_max_temples'] = (
    _MAX + "The Cult's temples can bind no more of these daemons. Build or upgrade Pleasure Cult temples "
    'to summon more.')
loc['campaign_localised_strings_string_druchii_cult_max_army'] = (
    _MAX + 'This army can hold no more daemon units (Daemonettes, Exalted Daemonettes and Seekers of Slaanesh '
    'together, including the recruitment queue).')
loc['campaign_localised_strings_string_druchii_cult_max_levies'] = (
    _MAX + "The Cult already has as many regiments of this kind as it will keep under arms.")

# --------------------------------------------------------------------------
# 36. Banner of Ghrond (user 2026-11-29): Morathi's starting item (given by druchii_cult_start.lua on a new
#     campaign). v51 (user): a real magic standard, as CA's (the Dark Elf Blood Banner is the template): a "general"
#     ancillary of subcategory banner (a follower-type slot, lords only), whose banner the lord assigns to a unit of
#     his army; that unit gets range +20%, reload time reduction +20% and Formation Attack (Cathay's formed_attack
#     attribute) through the banner's bundle (scope character_to_character_own_banner, as CA's standards). One in
#     the world, Cult and its rebels only. (v42-v50: an enchanted item affecting its carrier.)
# --------------------------------------------------------------------------
BANNER = 'druchii_cult_anc_enchanted_item_banner_of_ghrond'
BANNER_SET = 'druchii_cult_anc_set_cult_only'
FORMED_ATTACK = 'druchii_cult_effect_attribute_enable_formed_attack'
add('faction_sets_tables', key=BANNER_SET)
for f in (FACTION, FACTION + '_separatists'):
    add('faction_set_items_tables', culture='', faction=f, remove=False, set=BANNER_SET, subculture='',
        id=new_key(BANNER_SET + f, taken_set_ids))
BANNER_STANDARD = 'druchii_cult_banner_magic_standard_banner_of_ghrond'
BANNER_BUNDLE = 'druchii_cult_bundle_anc_magic_standard_banner_of_ghrond'
_blood = next(r for r in table(db, 'ancillaries_tables') if r['key'] == 'wh2_main_anc_magic_standard_the_blood_banner')
_blood_type = next(r for r in table(db, 'ancillary_types_tables') if r['type'] == _blood['type'])
add('ancillary_types_tables', type=BANNER, ui_icon=_blood_type['ui_icon'])
add('ancillaries_tables', **dict(_blood, key=BANNER, type=BANNER, provided_banner=BANNER_STANDARD, transferrable=True,
                                 unique_to_world=True, unique_to_faction=True, randomly_dropped=False, can_be_stolen=False,
                                 can_be_destroyed=False, uniqueness_score=200, faction_set=BANNER_SET))
add('ancillary_info_tables', ancillary=BANNER)
for r in table(db, 'ancillary_to_included_agents_tables'):
    if r['ancillary'] == 'wh2_main_anc_magic_standard_the_blood_banner':
        add('ancillary_to_included_agents_tables', **dict(r, ancillary=BANNER))
add('banners_tables', banner=BANNER_STANDARD, effect_bundle=BANNER_BUNDLE)
for r in table(db, 'banners_permitted_unit_sets_tables'):
    if r['banner'] == 'wh2_main_banner_magic_standard_the_blood_banner':
        add('banners_permitted_unit_sets_tables', **dict(r, banner=BANNER_STANDARD))
_blood_bundle = next(r for r in table(db, 'effect_bundles_tables') if r['key'] == 'wh2_main_bundle_anc_magic_standard_the_blood_banner')
add('effect_bundles_tables', **dict(_blood_bundle, key=BANNER_BUNDLE, localised_title='Banner of Ghrond', localised_description=''))
loc[f'effect_bundles_localised_title_{BANNER_BUNDLE}'] = 'Banner of Ghrond'
loc[f'effect_bundles_localised_description_{BANNER_BUNDLE}'] = ''
_fx = {r['effect']: r for r in table(db, 'effects_tables')}
add('effects_tables', **dict(_fx['wh_main_effect_attribute_enable_vanguard_deployment'], effect=FORMED_ATTACK,
                             icon='formed_attack.png', icon_negative='formed_attack.png'))
add('effect_bonus_value_unit_attribute_junctions_tables', bonus_value_id='enable', effect=FORMED_ATTACK,
    unit_attribute='formed_attack')
loc[f'effects_description_{FORMED_ATTACK}'] = 'Attribute: Formation Attack'
# 2026-11-29 (user): range +20% and reload time reduction +20% (as the Eagle Quiver's top level; vanilla items
# give 15-20%) instead of melee attack / melee defence +6. Formation Attack stays.
for effect, value in (('wh_main_effect_character_stat_range', 20.0), ('wh_main_effect_character_stat_reload_time_reduction', 20.0),
                      (FORMED_ATTACK, 1.0)):
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=BANNER_BUNDLE, effect_key=effect,
        effect_scope='character_to_character_own_banner', value=value, advancement_stage='start_turn_completed')
loc[f'ancillaries_onscreen_name_{BANNER}'] = 'Banner of Ghrond'
loc[f'ancillaries_colour_text_{BANNER}'] = (
    'The Banner of Ghrond was long ago created by Morathi herself to aid her garrison against the superior '
    'numbers of her enemies in the north.')
loc[f'ancillaries_explanation_text_{BANNER}'] = ''

# --------------------------------------------------------------------------
# 36b. LEGACY (v58, 2026-12-02, author): the Cult's former "Convent Black Staff" copy. Its stats and the Morathi
#      whitelist now live on CA's own Black Staff in Druchii_Magic-Items_MOD (build_magic_items.py), and the Sacrifice
#      to Slaanesh rite gives CA's Black Staff. This copy stays in the data only so saves that own one still load; it
#      is named "Black Staff" too. (History: user 2026-11-29, Cult-only and never dropped; flat bonuses since v56.)
# --------------------------------------------------------------------------
CONVENT_STAFF = 'druchii_cult_anc_arcane_item_convent_black_staff'
_staff = next(r for r in table(db, 'ancillaries_tables') if r['key'] == 'wh2_main_anc_arcane_item_black_staff')
# v51 (user): blue (rare: CA's rare items score 130-150; the Black Staff is 100, uncommon) and barrier +200.
add('ancillaries_tables', **dict(_staff, key=CONVENT_STAFF, faction_set=BANNER_SET, randomly_dropped=False,
                                 can_be_stolen=False, can_be_destroyed=False, uniqueness_score=150))
add('ancillary_info_tables', ancillary=CONVENT_STAFF)
# v57 (author 2026-12-01): Morathi may not carry it. ancillaries_included_agent_subtypes is CA's whitelist (the Staff of
# Nagash is Arkhan-only that way): every Sorceress and Supreme Sorceress lore, not Morathi. The Slaanesh copies of the
# characters pack add their own rows there (build_cult_characters.py). The rite gift goes to the faction's items.
STAFF_SUBTYPES = ['wh2_main_def_sorceress_dark', 'wh2_main_def_sorceress_fire', 'wh2_main_def_sorceress_shadow',
                  'wh2_dlc10_def_sorceress_death', 'wh2_dlc10_def_sorceress_beasts',
                  'wh2_dlc10_def_supreme_sorceress_dark', 'wh2_dlc10_def_supreme_sorceress_fire',
                  'wh2_dlc10_def_supreme_sorceress_shadow', 'wh2_dlc10_def_supreme_sorceress_death',
                  'wh2_dlc10_def_supreme_sorceress_beasts']
_subtypes = {r['key'] for r in table(db, 'agent_subtypes_tables')}
assert all(s in _subtypes for s in STAFF_SUBTYPES), [s for s in STAFF_SUBTYPES if s not in _subtypes]
assert 'wh2_main_def_morathi' not in STAFF_SUBTYPES
for _s in STAFF_SUBTYPES:
    add('ancillaries_included_agent_subtypes_tables', agent_subtype=_s, ancillary=CONVENT_STAFF)
# 2026-12-03 (author): the legacy copy IS the modded Black Staff now: exactly the effects CA's Black Staff has with
# Druchii_Magic-Items_MOD (CA's rows, with that pack's overrides, plus its own rows: per-spell intensity +25% for the
# Dark Magic and Slaanesh lores, spell range +25%, barrier +200), and CA's text. Read from the installed pack, so
# build Druchii_Magic-Items_MOD first. (v56's flat intensity +25 and its own range effect are gone.)
_items_pack = Pack(os.path.join(DATA, 'Druchii_Magic-Items_MOD.pack'))
_STAFF = 'wh2_main_anc_arcane_item_black_staff'
_mod_rows = [r for r in table(_items_pack, 'ancillary_to_effects_tables') if r['ancillary'] == _STAFF]
assert _mod_rows, 'install Druchii_Magic-Items_MOD first (no Black Staff effects in it)'
_staff_effects = {(r['effect'], r['effect_scope']): r for r in table(db, 'ancillary_to_effects_tables') if r['ancillary'] == _STAFF}
_staff_effects.update({(r['effect'], r['effect_scope']): r for r in _mod_rows})
for r in _staff_effects.values():
    add('ancillary_to_effects_tables', **dict(r, ancillary=CONVENT_STAFF))
loc[f'ancillaries_onscreen_name_{CONVENT_STAFF}'] = 'Black Staff'          # v58: was "Convent Black Staff"
loc[f'ancillaries_colour_text_{CONVENT_STAFF}'] = loc_vanilla.get(f'ancillaries_colour_text_{_STAFF}', '')
loc[f'ancillaries_explanation_text_{CONVENT_STAFF}'] = ''

# --------------------------------------------------------------------------
# 36c. Depraved Cultists (author 2026-12-09): the Cult's early-game horde of novice devotees. A new unit built on the
#      Devotees of Slaanesh (their model, card, voices, Mark of Slaanesh attributes); the Devotees themselves are
#      untouched. Dark Elf infantry: Bleakswords' melee attack/defence, charge and sword (Druchii_Units_MOD's
#      Bleakswords where that pack changes them, asserted equal to CA's), Murderous Prowess; no shield, light armour
#      (leather 15), lower morale. Expendable and (v2) Feral Rage on top of the Devotees' attributes. A bit faster than the
#      Bleakswords: own battle entity (the Devotees' one with run 3.9 / walk 1.7 / charge 4.7; Bleakswords 3.3/1.5/4.1,
#      Devotees 4.4/2.0/5.2). A loose horde: 160 men, 8 ranks deep, CA's chaotic loose spacing (as Clanrats).
#      Cost 400 / upkeep 100 (Bleakswords 450 / 113). Recruited from Pleasure Cult tier 1 up (every level, Cult only),
#      no cap. Joins the Cult roster before section 38 builds it.
#      v2 (author 2026-12-09, after the first test): the 'rampage' attribute is the rampaging state itself, so both
#      units rampaged from the start of the battle. Rampage now as CA's rampaging units (Squig Herds, Feral
#      Manticores): the Feral Rage passives (40 s of rampage once below 75% health, again below 25%). Own card
#      (unit_card DEPRAVED): the Devotees' card and info picture, mirrored, violet turned crimson and darkened
#      (card_art.py, variant CARD_VARIANT), so the card no longer looks like the Devotees'; datacard lines
#      Expendable and Rampage.
#      v3 (author 2026-12-09): physical resistance 6% (drugged, they barely feel pain).
#      v4 (author 2026-12-09): a faction cap of 6, in section 41's Regiments of the Cult bundle (campaign_cap 0).
#      v5 (author 2026-12-09): no cap after all; cost 400/100 -> 550/138 (Savage Orc Boyz' price). Against Bleakswords
#      (450/113: same melee attack/defence and sword, 120 men, plate 40 and a shield) they have a third more men, so
#      a third more attacks and about 23% more total health, 6% physical resistance, a faster run, the Mark (Immune to
#      Psychology, Strider) and Expendable; their costs are the missing armour and shield, morale 50 and Rampage taking
#      control away once hurt. Slaanesh Marauders (450) and Clanrats (300, 160 men at 24/18) are clearly weaker.
# --------------------------------------------------------------------------
DEPRAVED = 'druchii_cult_inf_depraved_cultists'
BLEAKSWORDS = 'wh2_main_def_inf_bleakswords_0'
_dev_land, _bleak_land = land_units[DEVOTEES], land_units[BLEAKSWORDS]
assert (_bleak_land['melee_attack'], _bleak_land['melee_defence'], _bleak_land['primary_melee_weapon']) == (36, 32, 'wh2_main_def_sword')
DEPRAVED_ENTITY = DEPRAVED
_ent = next(r for r in table(db, 'battle_entities_tables') if r['key'] == _dev_land['man_entity'])
add('battle_entities_tables', **dict(_ent, key=DEPRAVED_ENTITY, walk_speed=1.7, run_speed=3.9, charge_speed=4.7))
DEPRAVED_ATTRS = DEPRAVED
add('unit_attributes_groups_tables', group_name=DEPRAVED_ATTRS)
for _attr in sorted(groups[_dev_land['attribute_group']] | {'expendable'}):
    add('unit_attributes_to_groups_junctions_tables', attribute=_attr, attribute_group=DEPRAVED_ATTRS)
DEPRAVED_SHORT = 'druchii_cult_unit_short_text_inf_depraved_cultists'
DEPRAVED_LONG = 'druchii_cult_unit_long_text_inf_depraved_cultists'
add('unit_description_short_texts_tables', key=DEPRAVED_SHORT)
add('unit_description_historical_texts_tables', key=DEPRAVED_LONG)
add('land_units_tables', **dict(_dev_land, key=DEPRAVED, man_entity=DEPRAVED_ENTITY, attribute_group=DEPRAVED_ATTRS,
                                melee_attack=_bleak_land['melee_attack'], melee_defence=_bleak_land['melee_defence'],
                                charge_bonus=_bleak_land['charge_bonus'], primary_melee_weapon=_bleak_land['primary_melee_weapon'],
                                armour='wh2_main_leather_15', shield='none', morale=50, bonus_hit_points=50,
                                damage_mod_physical=6, damage_mod_missile=0,   # v3: +6% physical resistance
                                rank_depth=8, spacing='wh2_main_inf_chaotic_formation_loose',
                                short_description_text=DEPRAVED_SHORT, historical_description_text=DEPRAVED_LONG))
add('main_units_tables', **dict(main_units[DEVOTEES], unit=DEPRAVED, land_unit=DEPRAVED, num_men=160, max_men_per_ship=160,
                                 recruitment_cost=550, multiplayer_cost=550, upkeep_cost=138, tier=1, melee_cp=550.0,
                                 campaign_cap=-1, in_encyclopedia=False, is_renown=False))   # v5: no cap
add('unit_variants_tables', faction='', name=DEPRAVED, unit=DEPRAVED, variant=DEVOTEES, unit_card=DEPRAVED)
import io
import card_art
Image = card_art.Image
CARD_VARIANT = 'B'
_ui_files = {f.lower(): f for f in ui_pack.files}
for _folder in ('icons', 'infopics'):
    _src = Image.open(io.BytesIO(ui_pack.read(_ui_files[f'ui/units/{_folder}/{DEVOTEES}.png'])))
    _out = os.path.join(root, 'ui', 'units', _folder, f'{DEPRAVED}.png')
    os.makedirs(os.path.dirname(_out), exist_ok=True)
    card_art.variant(_src, CARD_VARIANT).save(_out)
for _bullet in ('expendable', 'rampage'):
    add('ui_unit_bullet_point_unit_overrides_tables', bullet_point=_bullet, unit_key=DEPRAVED)
for _ability in ('wh2_main_faction_abilities_murderous_prowess', 'wh2_main_faction_abilities_murderous_prowess_indicator',
                 'wh3_dlc24_unit_passive_feral_rage_i', 'wh3_dlc24_unit_passive_feral_rage_ii'):
    add('land_units_to_unit_abilites_junctions_tables', ability=_ability, land_unit=DEPRAVED, culture='*')
for r in table(db, 'campaign_map_attrition_unit_immunities_tables'):
    if r['unit'] == BLEAKSWORDS:
        add('campaign_map_attrition_unit_immunities_tables', **dict(r, unit=DEPRAVED))
for r in table(db, 'unit_banner_unit_height_offsets_tables'):
    if r['unit_record'] == DEVOTEES:
        add('unit_banner_unit_height_offsets_tables', **dict(r, unit_record=DEPRAVED))
for r in table(db, 'battle_currency_units_cost_values_tables'):
    if r['item_type'] == BLEAKSWORDS:
        add('battle_currency_units_cost_values_tables', **dict(r, item_type=DEPRAVED, cost_value=550.0))
for r in table(db, 'cdir_military_generator_unit_qualities_tables'):
    if r['unit_key'] == BLEAKSWORDS:
        add('cdir_military_generator_unit_qualities_tables', **dict(r, unit_key=DEPRAVED))
loc[f'land_units_onscreen_name_{DEPRAVED}'] = 'Depraved Cultists'
loc[f'land_units_concealed_name_{DEPRAVED}'] = ''
loc[f'unit_description_short_texts_text_{DEPRAVED_SHORT}'] = (
    'Fresh converts drunk on their first taste of excess, thrown at the foe in a howling mob.')
loc[f'unit_description_historical_texts_text_{DEPRAVED_LONG}'] = (
    "Every Druchii city hides those who have grown bored of Khaine's cold rites. When the Cult of Pleasure comes "
    "calling, they flock to its temples by the hundred: young nobles, slavers and failed acolytes, armed with "
    "whatever blade they could steal. They have none of the discipline of a Druchii regiment and none of the "
    "devotion of the Cult's true faithful, but they are many, they are eager, and the Cult cares little how many "
    "of them come back.")
# Section 2's Devotees row (CA's, Pleasure Cult tier 4) as the template ('template' is reused by section 27).
_dev_row = next(r for r in allowed if r['building'] == 'wh2_main_def_pleasure_cult_4' and r['unit'] == DEVOTEES)
for _n in range(1, 6):
    _building = f'wh2_main_def_pleasure_cult_{_n}'
    add('building_units_allowed_tables', **dict(_dev_row, building=_building, unit=DEPRAVED, faction=FACTION, enabled=True,
                                                key=new_key(_building + DEPRAVED, taken)))
add('units_to_groupings_military_permissions_tables', unit=DEPRAVED, military_group='wh3_main_def_morathi')
# Skills (author 2026-12-10). Devoted Murderers (CA's Druchii Anointed skill, which the Cult uses as it is): its Frenzy
# effect gets a second unit-set ability row, for a Cult set holding only the Depraved Cultists, so they get the Frenzy
# without joining CA's Devotees set (every other Devotees effect reads that set). Its text names both units; the
# Depraved Cultists exist only in the Cult. Line Breaker (cult_army_skills.py, the Cult's copy in Morathi's and the
# Cult characters' trees): the Cult's units join its set here, with the set row defined identically, as section 37.
DEPRAVED_SET = 'druchii_cult_set_depraved_cultists'
DM_FRENZY = 'wh3_dlc27_effect_enable_frenzy_sla_devotees'
DM_FRENZY_DEPRAVED = 'druchii_cult_effect_enable_frenzy_depraved_cultists'
assert any(r['character_skill_key'] == 'wh3_dlc27_skill_sla_druchii_anointed_unique_7' and r['effect_key'] == DM_FRENZY
           for r in table(db, 'character_skill_level_to_effects_junctions_tables'))
_frenzy = next(r for r in table(db, 'unit_set_unit_ability_junctions_tables') if r['key'] == DM_FRENZY)
from cult_army_skills import EXTRA_SETS as _ARMY_SETS
_LB_SET = _ARMY_SETS['wh2_main_skill_def_army_buff_basic_infantry'][0]
for _set in (DEPRAVED_SET, _LB_SET):
    add('unit_sets_tables', key=_set, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
        max_unit_exp_level_inclusive=-1, special_category='')
    add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
        unit_record=DEPRAVED, unit_set=_set)
add('unit_set_unit_ability_junctions_tables', **dict(_frenzy, key=DM_FRENZY_DEPRAVED, unit_set=DEPRAVED_SET))
add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id='enable', effect=DM_FRENZY,
    unit_set_ability=DM_FRENZY_DEPRAVED)
loc[f'effects_description_{DM_FRENZY}'] = 'Passive ability: "Frenzy" for Devotees of Slaanesh and Depraved Cultists units'
# The Umbral Pall (CA's Druchii Anointed skill, unique_8; author 2026-12-12): its Evasion effect gets the same second
# row for the Depraved Cultists set (the effect is used by that skill only).
UP_EVASION = 'wh3_cp1_effect_ability_enable_evasion_sla_devotees'
UP_EVASION_DEPRAVED = 'druchii_cult_effect_enable_evasion_depraved_cultists'
assert [r['character_skill_key'] for r in table(db, 'character_skill_level_to_effects_junctions_tables')
        if r['effect_key'] == UP_EVASION] == ['wh3_dlc27_skill_sla_druchii_anointed_unique_8']
_evasion = next(r for r in table(db, 'unit_set_unit_ability_junctions_tables') if r['key'] == UP_EVASION)
add('unit_set_unit_ability_junctions_tables', **dict(_evasion, key=UP_EVASION_DEPRAVED, unit_set=DEPRAVED_SET))
add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id='enable', effect=UP_EVASION,
    unit_set_ability=UP_EVASION_DEPRAVED)
loc[f'effects_description_{UP_EVASION}'] = 'Passive ability: "Evasion" for Devotees of Slaanesh and Depraved Cultists units'
# The Cult's own tech tree (Druchii_Tech-Tree_MOD, cult_tech_tree.py, 2026-12-10): its sets of the Cult's own units (Depraved
# Cultists and the unit copies, cult_unit_copies.COPIES) are empty in that pack (the units live here); the members are
# added here, with the set row identical to that pack's.
from cult_tech_tree import CULT_SET_MEMBERS, E as _TREE_E
from cult_unit_copies import COPIES as _TREE_COPIES
# Two of that tree's effects work on this pack's rituals (2026-12-14, author): Secrets of the Convent's rite cost for
# Sacrifice to Slaanesh, and Thralls of Desire's +1 turn for the three slave diktats. The effect rows are in the
# Tech-Tree pack; the ritual junctions here, with CA's bonus ids (its rite cost and Dechala's payload duration effects).
_vrj = table(db, 'effect_bonus_value_ritual_junctions_tables')
_cost_bonus = next(r['bonus_value_id'] for r in _vrj if r['effect'] == 'wh2_main_effect_def_rite_cost_mod')
_dur_bonus = next(r['bonus_value_id'] for r in _vrj
                  if r['effect'] == 'wh3_dlc27_effect_payload_duration_mod_dechala_caress_of_slaanesh')
add('effect_bonus_value_ritual_junctions_tables', bonus_value_id=_cost_bonus, effect=_TREE_E + 'slaanesh_rite_cost',
    ritual=SLAANESH_RITE)
for _letter in 'abc':
    add('effect_bonus_value_ritual_junctions_tables', bonus_value_id=_dur_bonus, effect=_TREE_E + 'diktat_duration',
        ritual=f'druchii_cult_ritual_slave_{_letter}')
# Endless Debauchery (2026-12-16, author): Sacrifice to Slaanesh cooldown -5 turns (CA's ritual cooldown bonus id)
from cult_tech_tree import RITE_COOLDOWN_EFFECT as _RITE_CD
_cd_bonus = next(r['bonus_value_id'] for r in _vrj if r['effect'] == 'wh2_twa03_effect_cooldown_mod_ritual_def_hekarti')
add('effect_bonus_value_ritual_junctions_tables', bonus_value_id=_cd_bonus, effect=_RITE_CD, ritual=SLAANESH_RITE)
print('ritual bonuses:', _cost_bonus, _dur_bonus)
for _set, _members in CULT_SET_MEMBERS.items():
    add('unit_sets_tables', key=_set, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
        max_unit_exp_level_inclusive=-1, special_category='')
    for _u in _members:
        assert _u == DEPRAVED or _u in _TREE_COPIES.values(), _u
        add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
            unit_record=_u, unit_set=_set)
print('Depraved Cultists:', DEPRAVED)

# --------------------------------------------------------------------------
# 37. Cult copies of the capped units (user 2026-11-29): Daemonettes, Exalted Daemonettes, Seekers, Bleakswords,
#     Darkshards and Dreadspears, capped by the game itself (x/y on the card, the game's own lock). Details in
#     cult_unit_copies.py. Runs last, so every earlier section's rows for the originals are mirrored.
# --------------------------------------------------------------------------
from cult_unit_copies import add_cult_unit_copies
_units_pack = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Druchii_Units_MOD.pack')
UNIT_COPIES, _moved, _offered = add_cult_unit_copies(add, out_tables, loc, loc_vanilla, db, table, new_key, FACTION,
                                                     EXCLUSION_SET, Pack(_units_pack) if os.path.exists(_units_pack) else None)
assert _moved == 6, _moved      # the Daemonette, Exalted and Seekers caps and the three levy caps
assert all(_offered.get(c) for c in UNIT_COPIES.values()), _offered
assert _offered[UNIT_COPIES[DREADSPEARS]] == ['druchii_cult_barracks_3'], _offered[UNIT_COPIES[DREADSPEARS]]
# The daemon sets of the characters pack (Daemonologist, Names of Power) and the Morathi pack (A Dark Dalliance)
# are built from vanilla data there; the copies join them here. The set rows are defined here as well, identical
# to those packs' rows (as cult_army_skills.py does between those two packs), so no pack needs another.
_set_keys = {r['key'] for r in out_tables.get('unit_sets_tables', [])}
for _set in ('druchii_cult_set_daemonologist', 'druchii_cult_nop_daemons', 'druchii_morathi_slaanesh_daemons'):
    if _set not in _set_keys:
        add('unit_sets_tables', key=_set, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
            max_unit_exp_level_inclusive=-1, special_category='')
    _members = (['wh3_main_sla_cav_seekers_of_slaanesh_0'] if _set == 'druchii_morathi_slaanesh_daemons' else
                ['wh3_main_sla_inf_daemonette_0', 'wh3_main_sla_inf_daemonette_1', 'wh3_main_sla_cav_seekers_of_slaanesh_0'])
    for _u in _members:
        add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
            unit_record=UNIT_COPIES[_u], unit_set=_set)
# 2026-12-10: Druchii_Tech-Tree_MOD's own Bloodwrack Shrine set (Arenas techs; its other sets are vanilla ones, which
# the copies mirror) gets the Cult's Shrine copy the same way, with the set row identical to that pack's.
_TECH_SHRINE_SET = 'druchii_tech_set_bloodwrack_shrine'
if _TECH_SHRINE_SET not in {r['key'] for r in out_tables.get('unit_sets_tables', [])}:
    add('unit_sets_tables', key=_TECH_SHRINE_SET, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
        max_unit_exp_level_inclusive=-1, special_category='')
add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
    unit_record=UNIT_COPIES['wh2_dlc14_def_veh_bloodwrack_shrine_0'], unit_set=_TECH_SHRINE_SET)
print('Cult unit copies:', {c: len(b) for c, b in _offered.items()}, 'buildings')
# 38. The Cult's own roster group (user 2026-11-29: the vanilla Daemonettes / Exalted showed next to the copies);
#     details in cult_unit_copies.add_cult_roster. A Cult copy of the Pleasure Cult chain was ruled out: CA's
#     short victory objective for the Cult asks for wh2_main_def_pleasure_cult_4 and five CA followers check that
#     chain's key, so the temples stay CA's (and so do their unused Death Hag lines).
from cult_unit_copies import add_cult_roster
print('Cult roster group:', add_cult_roster(add, out_tables, db, table, FACTION), 'units')
# 38b. Royal Hydra (author 2026-12-06): Druchii_Units_MOD's War Hydra clone (royal_hydra.py) joins the Cult's roster
#      and its Hydra Pens (the Cult's copy of the Dragon Hatchery, which offers the War Hydra), capped at 0 until
#      Pit-Blooded like everywhere else. Needs Druchii_Units_MOD built first and enabled with this pack.
from royal_hydra import UNIT as ROYAL_HYDRA
from twpack import parse_db as _parse_db
assert os.path.exists(_units_pack), 'build Druchii_Units_MOD first (Royal Hydra)'
_up = Pack(_units_pack)
assert any(r['unit'] == ROYAL_HYDRA for f in _up.files if f.replace('\\', '/').split('/')[1:2] == ['main_units_tables']
           for r in _parse_db('main_units_tables', _up.read(f))[1]), 'Royal Hydra missing from Druchii_Units_MOD.pack'
assert any(r['building'] == 'druchii_cult_beasts_3' and r['unit'] == UNIT_COPIES['wh2_main_def_mon_war_hydra']
           for r in out_tables['building_units_allowed_tables'])   # the Cult's War Hydra copy since 2026-12-10
add('units_to_groupings_military_permissions_tables', unit=ROYAL_HYDRA, military_group='druchii_cult_roster')
_taken = {r['key'] for r in table(db, 'building_units_allowed_tables')} | {r['key'] for r in out_tables['building_units_allowed_tables']}
add('building_units_allowed_tables', building='druchii_cult_beasts_3', unit=ROYAL_HYDRA, XP=0,
    key=new_key('druchii_cult_beasts_3' + ROYAL_HYDRA, _taken), conditions=0, faction='', enabled=False)

# --------------------------------------------------------------------------
# 39. Cult of Pleasure Minor Cult in Ghrond (user 2026-11-30): the Cult script (druchii_cult_start.lua) places
#     CA's Minor Cult "Cult of Pleasure" in Ghrond on a new campaign and sends this event to the Cult. A copy of
#     CA's Minor Cult intro event (its picture), with the author's text. v54: no target (GEN_TARGET_NONE, as the
#     Cult's other events; v53 aimed it at Ghrond and the game crashed).
# --------------------------------------------------------------------------
GHROND_CULT_INCIDENT = 'druchii_cult_incident_ghrond_minor_cult'
_intro = next(r for r in table(db, 'incidents_tables') if r['key'] == 'wh3_main_minor_cult_intro')
add('incidents_tables', **dict(_intro, key=GHROND_CULT_INCIDENT))
for r in table(db, 'cdir_events_incident_option_junctions_tables'):
    if r['incident_key'] == 'wh3_main_minor_cult_intro':
        option = 'GEN_TARGET_NONE' if r['option_key'] == 'GEN_TARGET_MODEL' else r['option_key']
        add('cdir_events_incident_option_junctions_tables', **dict(r, id=zlib.crc32((GHROND_CULT_INCIDENT + option).encode()) & 0x7fffffff,
                                                                   incident_key=GHROND_CULT_INCIDENT, option_key=option))
loc[f'incidents_localised_title_{GHROND_CULT_INCIDENT}'] = 'The Faithful of Ghrond'
loc[f'incidents_localised_description_{GHROND_CULT_INCIDENT}'] = (
    'Some of the followers you left in Ghrond have started their work in preparing for your return...')
loc[f'incidents_button_text_{GHROND_CULT_INCIDENT}'] = ''

# --------------------------------------------------------------------------
# 41. Fixed faction caps of 6 (author 2026-12-08): Chaos Warriors of Slaanesh, Chaos Knights of Slaanesh, Cold One
#     Knights, Preytons and Pleasureseekers, 6 each (2026-12-10: and the Witch Elves copy, Anointed Blade Maidens). These units have no cap in their data (campaign_cap -1), where
#     the game ignores unit_cap effects, so the Cult recruits its own copies of them (cult_unit_copies.py,
#     FIXED_CAP_SOURCES: campaign_cap 0, offered by the Cult's own buildings instead of the originals). Their caps
#     are in their own bundle, put on the Cult by the campaign script (druchii_cult_recruitment.lua, section 5c),
#     as the Dens of Indulgence bundle (a faction-start effect would show on the faction-select screen).
# --------------------------------------------------------------------------
# 2026-12-10 (author): per-unit values (FIXED_CAPS): Sisters of Slaughter and Bloodwrack Medusa 6; Bloodwrack Shrine,
#     War Hydra, Pleasureseekers and Preytons 3.
from cult_unit_copies import FIXED_CAP_SOURCES, FIXED_CAPS, COPIES as _COPIES
FIXED_CAPS_BUNDLE = 'druchii_cult_regiment_caps'
add('effect_bundles_tables', **dict(template_bundle, key=FIXED_CAPS_BUNDLE, localised_title='Regiments of the Cult',
                                     localised_description='', ui_icon='unit_capacity.png'))
loc[f'effect_bundles_localised_title_{FIXED_CAPS_BUNDLE}'] = 'Regiments of the Cult'
loc[f'effect_bundles_localised_description_{FIXED_CAPS_BUNDLE}'] = (
    "The Cult keeps only so many of its warriors, knights and beasts under arms at once.")
for _src in FIXED_CAP_SOURCES:
    _copy = _COPIES[_src]
    _effect = 'druchii_cult_effect_unit_cap_' + _copy[len('druchii_cult_'):]
    add('effects_tables', effect=_effect, icon='unit_capacity.png', priority=1, icon_negative='unit_capacity.png',
        category='campaign', is_positive_value_good=True)
    add('effect_bonus_value_unit_record_junctions_tables', bonus_value_id='unit_cap', effect=_effect, unit_record_key=_copy)
    loc[f'effects_description_{_effect}'] = 'Unit capacity: %+n\n' + loc_vanilla[f"land_units_onscreen_name_{main_units[_src]['land_unit']}"]
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=FIXED_CAPS_BUNDLE, effect_key=_effect,
        effect_scope='faction_to_faction_own', value=float(FIXED_CAPS[_src]), advancement_stage='start_turn_completed')
    assert any(r['unit'] == _copy and r['campaign_cap'] == 0 for r in out_tables['main_units_tables']), _copy
print('fixed caps:', {_COPIES[s]: FIXED_CAPS[s] for s in FIXED_CAP_SOURCES})
# Night of a Thousand Pleasures (the Cult's tech, 2026-12-16, author): each Sacrifice to Slaanesh performed after the
# research raises the caps of Chaos Warriors of Slaanesh and the Summoned Daemon Prince by 1, for good. A custom bundle
# (druchii_cult_recruitment.lua apply_night_caps) with these two cap effects at the count; the script's own Daemon
# Prince limit adds the same count.
NIGHT_CAPS_BUNDLE = 'druchii_cult_night_caps'
add('effect_bundles_tables', **dict(template_bundle, key=NIGHT_CAPS_BUNDLE, localised_title='Night of a Thousand Pleasures',
                                     localised_description='', ui_icon='unit_capacity.png'))
loc[f'effect_bundles_localised_title_{NIGHT_CAPS_BUNDLE}'] = 'Night of a Thousand Pleasures'
loc[f'effect_bundles_localised_description_{NIGHT_CAPS_BUNDLE}'] = (
    "Every great sacrifice draws more of the Dark Prince's champions to the Cult, and none of them ever leave.")
for _effect in ('druchii_cult_effect_unit_cap_' + _COPIES['wh3_dlc20_chs_inf_chaos_warriors_msla'][len('druchii_cult_'):], CAP_P):
    assert any(r['effect'] == _effect for r in out_tables['effects_tables']), _effect
    add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=NIGHT_CAPS_BUNDLE, effect_key=_effect,
        effect_scope='faction_to_faction_own', value=1.0, advancement_stage='start_turn_completed')

# --------------------------------------------------------------------------
# 42. Coven Guard (author 2026-12-09): the Cult's Dreadspears copy (cult_unit_copies.py) is named Coven Guard, and so
#     are the Dreadspears in this pack's Cult-only texts (cap line, Halls of Ravaging messages, Guardian). Texts shared
#     with other packs or other Dark Elves (tech tree, the army-wide melee lines also defined by the Morathi pack) keep
#     "Dreadspears". The vanilla Dreadspears are untouched.
# --------------------------------------------------------------------------
COVEN_GUARD = 'Coven Guard'
# 2026-12-10 (author): the Cult's Witch Elves copy (a fixed cap of 6, section 41) is named Anointed Blade Maidens, with
# its cap line. Shared texts (the army-wide melee lines the Morathi pack also defines) keep "Witch Elves".
BLADE_MAIDENS = 'Anointed Blade Maidens'
_we_copy = UNIT_COPIES['wh2_main_def_inf_witch_elves_0']
loc[f'land_units_onscreen_name_{_we_copy}'] = BLADE_MAIDENS
_k = 'effects_description_druchii_cult_effect_unit_cap_' + _we_copy[len('druchii_cult_'):]
assert loc[_k].endswith('Witch Elves'), loc[_k]
loc[_k] = loc[_k].replace('Witch Elves', BLADE_MAIDENS)
# v2 (author 2026-12-10): no Frenzy, Witchbrew or Khaine references; Pleasure Through Pain on the unit itself (so the
# copy leaves section 14's set, whose effects stay for any vanilla Witch Elves an old save still has); melee attack +4
# and melee defence +4; own texts; own card (the Witch Elves' art mirrored, the blue sky turned violet: card_art.py E).
_we_land = next(r for r in out_tables['land_units_tables'] if r['key'] == _we_copy)
assert (_we_land['melee_attack'], _we_land['melee_defence']) == (38, 26), (_we_land['melee_attack'], _we_land['melee_defence'])
_we_land.update(melee_attack=42, melee_defence=30)
_drop = {'wh_main_unit_passive_frenzy', 'wh3_dlc24_unit_abilities_witchbrew'}
_rows = out_tables['land_units_to_unit_abilites_junctions_tables']
_n = len(_rows)
_rows[:] = [r for r in _rows if not (r['land_unit'] == _we_copy and r['ability'] in _drop)]
assert _n - len(_rows) == 2, _n - len(_rows)
add('land_units_to_unit_abilites_junctions_tables', ability='wh3_dlc27_unit_passive_pleasure_through_pain', land_unit=_we_copy, culture='*')
_rows = out_tables['unit_set_to_unit_junctions_tables']
_n = len(_rows)
_rows[:] = [r for r in _rows if not (r['unit_set'] == PTP_SET and r['unit_record'] == _we_copy)]
assert _n - len(_rows) == 1
_rows = out_tables['ui_unit_bullet_point_unit_overrides_tables']
_n = len(_rows)
_rows[:] = [r for r in _rows if not (r['unit_key'] == _we_copy and r['bullet_point'] == 'madness_of_khaine')]
assert _n - len(_rows) == 1
BM_SHORT = 'druchii_cult_unit_short_text_inf_anointed_blade_maidens'
BM_LONG = 'druchii_cult_unit_long_text_inf_anointed_blade_maidens'
add('unit_description_short_texts_tables', key=BM_SHORT)
add('unit_description_historical_texts_tables', key=BM_LONG)
_we_land.update(short_description_text=BM_SHORT, historical_description_text=BM_LONG)
loc[f'unit_description_short_texts_text_{BM_SHORT}'] = (
    'Sworn to the Cult in blood and pleasure, they dance through the enemy and savour every wound.')
loc[f'unit_description_historical_texts_text_{BM_LONG}'] = (
    "Once they danced for the Lord of Murder. Now they dance for Morathi, and for the Prince who whispers behind her. "
    "The Anointed Blade Maidens are the Cult's chosen warrior-priestesses, anointed with the oils of its temples and "
    "taught that pain, given or taken, is only another kind of pleasure. They fight half-naked and laughing, their "
    "consecrated blades a blur, and the deeper they are cut the more eagerly they press on. In the thick of battle "
    "they open themselves to the Prince's daemons, and for a few heartbeats something far older fights in their skin.")

# v3 (author 2026-12-10): no Poisoned Attacks (their own copy of the weapon), and Possession: Witchbrew's timing
# (active, self, one use, 24 s) with its own icon (CA's Daemonic Possession) and Slaanesh-daemon buffs (Daemonettes:
# fast, armour-piercing, hard to hurt). Magical Attacks only while possessed (author): the phase's imbue_magical.
BM_WEAPON = 'druchii_cult_def_dual_swords_anointed_blade_maidens'
_w_src = _we_land['primary_melee_weapon']
_w_row = next((r for r in out_tables.get('melee_weapons_tables', []) if r['key'] == _w_src), None)     or next(r for r in table(db, 'melee_weapons_tables') if r['key'] == _w_src)
assert _w_row['contact_phase'] == 'wh_main_unit_contact_poison' and not _w_row['is_magical'], _w_row
add('melee_weapons_tables', **dict(_w_row, key=BM_WEAPON, contact_phase=''))
_we_land['primary_melee_weapon'] = BM_WEAPON
POSSESSION = 'druchii_cult_unit_abilities_possession'
POSSESSION_STATS = [                                    # (stat, value, how)
    ('scalar_speed', 1.25, 'mult'),                     # speed +25%
    ('scalar_charge_speed', 1.25, 'mult'),
    ('stat_melee_damage_base', 1.5, 'mult'),            # base damage +50% (author 2026-12-11)
    ('stat_melee_damage_ap', 2.0, 'mult'),              # armour-piercing damage x2 (author 2026-12-11; was x1.5)
    ('stat_resistance_physical', 10.0, 'add'),          # physical resistance 20% -> 30%
    ('stat_resistance_all', 15.0, 'add'),               # ward save 15%
]
POSSESSION_ATTRS = ['unbreakable', 'fatigue_immune']    # fatigue_immune = Perfect Vigour
_WB = 'wh3_dlc24_unit_abilities_witchbrew'
_uids = {r['unique_id'] for r in table(db, 'unit_special_abilities_tables')} |     {r['unique_id'] for r in out_tables.get('unit_special_abilities_tables', [])}
_uid = zlib.crc32(POSSESSION.encode()) & 0x7fffffff
while _uid in _uids:
    _uid += 1
add('unit_abilities_tables', **dict(next(r for r in table(db, 'unit_abilities_tables') if r['key'] == _WB),
                                    key=POSSESSION, icon_name='wh3_main_army_abilities_daemonic_possession'))
add('unit_special_abilities_tables', **dict(next(r for r in table(db, 'unit_special_abilities_tables') if r['key'] == _WB),
                                            key=POSSESSION, unique_id=_uid))
_link = next(r for r in table(db, 'special_ability_to_special_ability_phase_junctions_tables') if r['special_ability'] == _WB)
add('special_ability_phases_tables', **dict(next(r for r in table(db, 'special_ability_phases_tables') if r['id'] == _link['phase']),
                                            id=POSSESSION, imbue_magical=True))
add('special_ability_to_special_ability_phase_junctions_tables', **dict(_link, special_ability=POSSESSION, phase=POSSESSION))
for _r in table(db, 'special_ability_to_auto_deactivate_flags_tables'):
    if _r['special_ability'] == _WB:
        add('special_ability_to_auto_deactivate_flags_tables', **dict(_r, special_ability=POSSESSION))
for _stat, _value, _how in POSSESSION_STATS:
    add('special_ability_phase_stat_effects_tables', phase=POSSESSION, stat=_stat, value=_value, how=_how)
for _attr in POSSESSION_ATTRS:
    add('special_ability_phase_attribute_effects_tables', phase=POSSESSION, attribute=_attr, attribute_type='positive')
add('land_units_to_unit_abilites_junctions_tables', ability=POSSESSION, land_unit=_we_copy, culture='*')
loc[f'unit_abilities_onscreen_name_{POSSESSION}'] = 'Possession'
loc[f'unit_abilities_tooltip_text_{POSSESSION}'] = (
    "The Maidens open themselves to the Prince's daemons. For a short while they move faster, cut deeper, strike "
    "with daemonic power and neither tire nor break, and wounds that would fell them slide off flesh that is no longer only theirs.")
loc[f'special_ability_phases_onscreen_name_{POSSESSION}'] = 'Possessed!'
# Daemonic Hosts (Tech-Tree, author 2026-12-16): weapon strength +20% while possessed. CA's upgrade pattern (Zhangu
# war drum): the tech's effect disables Possession and enables an upgraded copy on a unit set of the Maidens.
from cult_tech_tree import POSSESSION_UPGRADE_EFFECT as _POSS_FX
POSSESSION_UP = POSSESSION + '_upgraded'
POSSESSION_UP_WS = 1.2
_uid = zlib.crc32(POSSESSION_UP.encode()) & 0x7fffffff
while _uid in _uids or _uid == next(r['unique_id'] for r in out_tables['unit_special_abilities_tables'] if r['key'] == POSSESSION):
    _uid += 1
add('unit_abilities_tables', **dict(next(r for r in out_tables['unit_abilities_tables'] if r['key'] == POSSESSION),
                                    key=POSSESSION_UP))
add('unit_special_abilities_tables', **dict(next(r for r in out_tables['unit_special_abilities_tables'] if r['key'] == POSSESSION),
                                            key=POSSESSION_UP, unique_id=_uid))
add('special_ability_phases_tables', **dict(next(r for r in out_tables['special_ability_phases_tables'] if r['id'] == POSSESSION),
                                            id=POSSESSION_UP))
add('special_ability_to_special_ability_phase_junctions_tables', **dict(_link, special_ability=POSSESSION_UP, phase=POSSESSION_UP))
for _r in table(db, 'special_ability_to_auto_deactivate_flags_tables'):
    if _r['special_ability'] == _WB:
        add('special_ability_to_auto_deactivate_flags_tables', **dict(_r, special_ability=POSSESSION_UP))
for _stat, _value, _how in POSSESSION_STATS:
    if _stat in ('stat_melee_damage_base', 'stat_melee_damage_ap'):
        _value = round(_value * POSSESSION_UP_WS, 3)
    add('special_ability_phase_stat_effects_tables', phase=POSSESSION_UP, stat=_stat, value=_value, how=_how)
for _attr in POSSESSION_ATTRS:
    add('special_ability_phase_attribute_effects_tables', phase=POSSESSION_UP, attribute=_attr, attribute_type='positive')
loc[f'unit_abilities_onscreen_name_{POSSESSION_UP}'] = 'Possession'
loc[f'unit_abilities_tooltip_text_{POSSESSION_UP}'] = loc[f'unit_abilities_tooltip_text_{POSSESSION}']
loc[f'special_ability_phases_onscreen_name_{POSSESSION_UP}'] = 'Possessed!'
POSSESSION_SET = 'druchii_cult_set_possession'
add('unit_sets_tables', key=POSSESSION_SET, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
    max_unit_exp_level_inclusive=-1, special_category='')
add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
    unit_record=_we_copy, unit_set=POSSESSION_SET)
for _ability, _bonus in ((POSSESSION, 'disable'), (POSSESSION_UP, 'enable')):
    _jk = f'druchii_cult_possession_{_bonus}'
    add('unit_set_unit_ability_junctions_tables', key=_jk, unit_ability=_ability, unit_set=POSSESSION_SET)
    add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id=_bonus, effect=_POSS_FX,
        unit_set_ability=_jk)

# Brides of Ecstasy (author 2026-12-11): the Cult's Sisters of Slaughter copy. Name, Cult texts; the whip's poison
# becomes CA's Charmed contact effect (the Exalted Daemonettes' claws: melee attack -8 for 10 s); Trial of Blades
# (Khaine's arena) becomes Exquisite Torment, an Allure of Slaanesh-style passive (enemies close by lose leadership
# and melee defence); and an active Dance of the Seven Veils (Witchbrew's timing: one use, 24 s): they become hard
# to touch while every enemy around them falters.
BRIDES_OF_ECSTASY = 'Brides of Ecstasy'
_si_copy = UNIT_COPIES[SISTERS]
loc[f'land_units_onscreen_name_{_si_copy}'] = BRIDES_OF_ECSTASY
_k = 'effects_description_druchii_cult_effect_unit_cap_' + _si_copy[len('druchii_cult_'):]
assert loc[_k].endswith('Sisters of Slaughter'), loc[_k]
loc[_k] = loc[_k].replace('Sisters of Slaughter', BRIDES_OF_ECSTASY)
_si_land = next(r for r in out_tables['land_units_tables'] if r['key'] == _si_copy)
BE_SHORT = 'druchii_cult_unit_short_text_inf_brides_of_ecstasy'
BE_LONG = 'druchii_cult_unit_long_text_inf_brides_of_ecstasy'
add('unit_description_short_texts_tables', key=BE_SHORT)
add('unit_description_historical_texts_tables', key=BE_LONG)
_si_land.update(short_description_text=BE_SHORT, historical_description_text=BE_LONG)
loc[f'unit_description_short_texts_text_{BE_SHORT}'] = (
    'Dancers of the temple pits who fight with lash and buckler; their foes forget to strike back.')
loc[f'unit_description_historical_texts_text_{BE_LONG}'] = (
    "In the pleasure-pits beneath the Cult's temples the Brides of Ecstasy dance for Morathi's court, and those who "
    "are thrown in with them rarely know whether they scream from pain or from delight. The Brides fight as they "
    "dance: barely touched, never hurried, their silken lashes leaving foes dazed and aching for the next stroke. "
    "Where they stand, the line holds, for no one who has seen them dance can bear to look away.")
# the whip: no poison, CA's Charmed instead
BE_WEAPON = 'druchii_cult_def_sisters_of_slaughter_silken_lash'
_w_src = _si_land['primary_melee_weapon']
_w_row = next((r for r in out_tables.get('melee_weapons_tables', []) if r['key'] == _w_src), None) \
    or next(r for r in table(db, 'melee_weapons_tables') if r['key'] == _w_src)
assert _w_row['contact_phase'] == 'wh_main_unit_contact_poison', _w_row
add('melee_weapons_tables', **dict(_w_row, key=BE_WEAPON, contact_phase='wh2_dlc11_unit_contact_charmed'))
_si_land['primary_melee_weapon'] = BE_WEAPON
# Trial of Blades -> Exquisite Torment
_rows = out_tables['land_units_to_unit_abilites_junctions_tables']
_n = len(_rows)
_rows[:] = [r for r in _rows if not (r['land_unit'] == _si_copy and r['ability'] == 'wh2_dlc10_unit_passive_the_trial_of_blades')]
assert _n - len(_rows) == 1, _n - len(_rows)
_V_UA = {r['key']: r for r in table(db, 'unit_abilities_tables')}
_V_USA = {r['key']: r for r in table(db, 'unit_special_abilities_tables')}
_V_PH = {r['id']: r for r in table(db, 'special_ability_phases_tables')}
_V_J = table(db, 'special_ability_to_special_ability_phase_junctions_tables')
def _uid_for(key):
    taken = {r['unique_id'] for r in _V_USA.values()} | {r['unique_id'] for r in out_tables.get('unit_special_abilities_tables', [])}
    u = zlib.crc32(key.encode()) & 0x7fffffff
    while u in taken:
        u += 1
    return u
def _phase(key, template, stats, attrs=(), **override):
    add('special_ability_phases_tables', **dict(_V_PH[template], id=key, **override))
    for _stat, _value, _how in stats:
        add('special_ability_phase_stat_effects_tables', phase=key, stat=_stat, value=_value, how=_how)
    for _attr in attrs:
        add('special_ability_phase_attribute_effects_tables', phase=key, attribute=_attr, attribute_type='positive')
TORMENT = 'druchii_cult_unit_passive_exquisite_torment'
TORMENT_RANGE = 20.0                                    # Allure of Slaanesh: 35 m; the Brides' reach is close combat
TORMENT_STATS = [('stat_morale', -6.0, 'add'), ('stat_melee_defence', -6.0, 'add')]
_ALLURE = 'wh3_main_lord_passive_allure_of_slaanesh'
add('unit_abilities_tables', **dict(_V_UA[_ALLURE], key=TORMENT, requires_effect_enabling=False, is_unit_upgrade=False,
                                    icon_name='wh3_main_spell_slaanesh_lash_of_slaanesh'))
add('unit_special_abilities_tables', **dict(_V_USA[_ALLURE], key=TORMENT, unique_id=_uid_for(TORMENT), effect_range=TORMENT_RANGE))
_link = next(j for j in _V_J if j['special_ability'] == _ALLURE)
_phase(TORMENT, _link['phase'], TORMENT_STATS)
add('special_ability_to_special_ability_phase_junctions_tables', **dict(_link, special_ability=TORMENT, phase=TORMENT))
add('land_units_to_unit_abilites_junctions_tables', ability=TORMENT, land_unit=_si_copy, culture='*')
loc[f'unit_abilities_onscreen_name_{TORMENT}'] = 'Exquisite Torment'
loc[f'unit_abilities_tooltip_text_{TORMENT}'] = (
    "Every kiss of the Brides' lashes is agony and delight at once. Foes who fight them lose their nerve and their guard.")
loc[f'special_ability_phases_onscreen_name_{TORMENT}'] = 'Exquisite Torment'
# Dance of the Seven Veils: Witchbrew's timing; self phase + enemies-around phase (Plaguereaper's layout)
DANCE = 'druchii_cult_unit_abilities_dance_of_the_seven_veils'
DANCE_RANGE = 25.0
DANCE_SELF = [('stat_melee_defence', 15.0, 'add'), ('stat_missile_block_chance', 25.0, 'add')]
DANCE_ENEMY = [('stat_morale', -8.0, 'add'), ('stat_melee_attack', -6.0, 'add')]
_WB = 'wh3_dlc24_unit_abilities_witchbrew'
_PR = _V_USA['wh3_dlc29_item_abilities_plaguereaper']
add('unit_abilities_tables', **dict(_V_UA[_WB], key=DANCE, icon_name='wh3_dlc27_lord_abilities_the_dance_of_dreaming'))
add('unit_special_abilities_tables', **dict(_V_USA[_WB], key=DANCE, unique_id=_uid_for(DANCE), effect_range=DANCE_RANGE,
                                            num_effected_enemy_units=-1, update_targets_every_frame=True,
                                            always_affect_self=True, targetting_aoe=_PR['targetting_aoe']))
_wb_link = next(j for j in _V_J if j['special_ability'] == _WB)
_phase(DANCE, _wb_link['phase'], DANCE_SELF)
add('special_ability_to_special_ability_phase_junctions_tables', **dict(_wb_link, special_ability=DANCE, phase=DANCE, order=1))
DANCE_HEX = DANCE + '_enemies'
_phase(DANCE_HEX, _link['phase'], DANCE_ENEMY, duration=_V_PH[_wb_link['phase']]['duration'])
add('special_ability_to_special_ability_phase_junctions_tables', order=2, phase=DANCE_HEX, special_ability=DANCE,
    target_self=False, target_friends=False, target_enemies=True)
add('land_units_to_unit_abilites_junctions_tables', ability=DANCE, land_unit=_si_copy, culture='*')
loc[f'unit_abilities_onscreen_name_{DANCE}'] = 'Dance of the Seven Veils'
loc[f'unit_abilities_tooltip_text_{DANCE}'] = (
    "The Brides shed veil after veil as they dance. Blows slide past them, and every foe nearby falters, "
    "unable to tear their eyes away.")
loc[f'special_ability_phases_onscreen_name_{DANCE}'] = 'Seven Veils!'
loc[f'special_ability_phases_onscreen_name_{DANCE_HEX}'] = '[[col:red]]Entranced![[/col]]'
print('Brides of Ecstasy:', _si_copy)

# The Cult's medicine chain (author 2026-12-11: building trees should name the Blade Maidens and Brides): CA's
# Herb Gatherer's Camp -> Exotic Hothouse -> Alchemy Workshop is shared by every Dark Elf faction, and its unit lines
# say Witch Elves and Sisters of Slaughter. A Cult-only copy of the chain (same levels, costs, slots and effects; the
# Coven House pattern: vanilla levels disabled for the Cult, the copy disabled for everyone else) whose three unit
# effects are copies on the tech tree's Blade Maidens + Brides set (cult_tech_tree, filled in section 36c); the
# Alchemy Workshop's Death Hag recruit rank goes to the Cultist (the Cult's Death Hag, section 17).
from cult_tech_tree import S as _TS
VANILLA_MEDICINE = 'wh2_main_def_resource_medicine'
CULT_MEDICINE = 'druchii_cult_resource_medicine'
CULT_BRIDES_SET = _TS + 'cult_brides'
MEDICINE_EFFECTS = {   # vanilla effect -> (Cult effect, text)
    'wh2_main_effect_building_recruitment_cost_reduction_def_resource_medicine':
        ('druchii_cult_effect_building_recruitment_cost_brides', 'Recruitment cost: %+n% for Anointed Blade Maidens and Brides of Ecstasy units'),
    'wh2_main_effect_building_unit_xp_levels_def_resource_medicine':
        ('druchii_cult_effect_building_unit_xp_levels_brides', 'Recruit rank: %+n for Anointed Blade Maidens and Brides of Ecstasy units'),
    'wh2_main_effect_buildling_upkeep_reduction_def_resource_medicine':
        ('druchii_cult_effect_building_upkeep_brides', 'Upkeep: %+n% for Anointed Blade Maidens and Brides of Ecstasy units'),
}
_eff_rows = {r['effect']: r for r in table(db, 'effects_tables')}
_bonus_ids = {}
for r in table(db, 'effect_bonus_value_ids_unit_sets_tables'):
    if r['effect'] in MEDICINE_EFFECTS:
        _bonus_ids.setdefault(r['effect'], set()).add(r['bonus_value_id'])
for _v, (_c, _txt) in MEDICINE_EFFECTS.items():
    add('effects_tables', **dict(_eff_rows[_v], effect=_c))
    assert len(_bonus_ids[_v]) == 1, _bonus_ids[_v]
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=_bonus_ids[_v].pop(), effect=_c, unit_set=CULT_BRIDES_SET)
    loc[f'effects_description_{_c}'] = _txt
_rm = lambda v: v.replace(VANILLA_MEDICINE, CULT_MEDICINE, 1) if isinstance(v, str) and v.startswith(VANILLA_MEDICINE + '_') else v
for r in table(db, 'building_chains_tables'):
    if r['key'] == VANILLA_MEDICINE:
        add('building_chains_tables', **dict(r, key=CULT_MEDICINE))
for r in table(db, 'building_levels_tables'):
    if r['chain'] == VANILLA_MEDICINE:
        add('building_levels_tables', **dict(r, level_name=_rm(r['level_name']), chain=CULT_MEDICINE))
for r in table(db, 'building_upgrades_junction_tables'):
    if r['from'].startswith(VANILLA_MEDICINE + '_'):
        add('building_upgrades_junction_tables', **{'from': _rm(r['from']), 'to': _rm(r['to'])})
for r in table(db, 'building_chain_availability_sets_tables'):
    if r['building_chain'] == VANILLA_MEDICINE and r['id'] == 'wh2_main_bas_def':
        add('building_chain_availability_sets_tables', **dict(r, building_chain=CULT_MEDICINE))
for t, col in [('building_chain_set_items_tables', 'chain'), ('building_set_to_building_junctions_tables', 'building_chain'),
               ('cai_construction_system_building_values_tables', 'building_chain')]:
    for r in table(db, t):
        if r[col] == VANILLA_MEDICINE:
            add(t, **dict(r, **{col: CULT_MEDICINE}))
_n_var = 0
for r in table(db, 'building_culture_variants_tables'):
    if r['building'].startswith(VANILLA_MEDICINE + '_'):
        assert r['faction'] == '' and not r['disables'], r
        _new = _rm(r['building'])
        add('building_culture_variants_tables', **dict(r, faction=FACTION, disables=True))           # vanilla off for the Cult
        add('building_culture_variants_tables', **dict(r, building=_new, disables=True))             # copy off for others
        add('building_culture_variants_tables', **dict(r, building=_new, faction=FACTION, disables=False))
        _name = loc_vanilla[f"building_culture_variants_name_{r['building']}"]
        loc[f"building_culture_variants_name_{_new}"] = _name
        loc[f"building_culture_variants_name_{_new}{FACTION}"] = _name
        _n_var += 1
assert _n_var == 3, _n_var
for r in table(db, 'building_effects_junction_tables'):
    if r['building'].startswith(VANILLA_MEDICINE + '_'):
        _e = MEDICINE_EFFECTS.get(r['effect'], (r['effect'],))[0]
        if _e == 'wh2_main_effect_agent_recruitment_xp_def_death_hag':        # the Cult has the Cultist instead
            _e = 'wh3_main_effect_agent_recruitment_xp_sla_cultist'
        add('building_effects_junction_tables', **dict(r, building=_rm(r['building']), effect=_e))
assert not any(r['building'].startswith(VANILLA_MEDICINE + '_') for r in table(db, 'building_units_allowed_tables'))
print('Cult medicine chain:', CULT_MEDICINE)

# The Cult's own landmarks (author 2026-12-11): instead of Hellebron's Palace (Har Ganeth) and the Dark Elves' Warden's
# Tower (Tor Yvresse), the Cult builds The Rapture Pits and The Veiled Pavilion in the same landmark slots. Each is a
# one-level chain copied from the vanilla one (cost, time, settlement level, one per world, slot set, AI values),
# with the vanilla landmark disabled for the Cult and the Cult one disabled for everyone else (Coven House pattern).
# Effects: CA's (effect, scope) pairs as CA's own buildings use them; damaged = half (whole numbers), ruined = 0.
_FS, _FF, _PP = 'faction_to_faction_own_unseen', 'faction_to_force_own', 'province_to_province_own_unseen'
# 2026-12-11 (author): Ghrond's levies. While the Cult owns Ghrond (Morathi's own city) with its Convent of Sorcery
# standing: faction limit +9 Coven Guard, +6 Bleakswords, +6 Darkshards. The levy caps are set by the campaign script
# (druchii_cult_recruitment.lua, GHROND_LEVY_BONUS), so this effect is the tooltip line only (a copy of CA's dummy
# text effect, no bonus value), on CA's Dark Elf Convent levels for the Cult only (IsFactionMorathi, as section 23).
# (First on the Rapture Pits, Har Ganeth, the same day; moved by the author.) Reverse: drop this and the Lua part.
GHROND_LEVY_TEXT = 'druchii_cult_effect_ghrond_levies'
add('effects_tables', **dict(next(r for r in table(db, 'effects_tables')
                                  if r['effect'] == 'wh3_main_ritual_def_slave_action_1_reward_dummy'),
                             effect=GHROND_LEVY_TEXT, icon='unit_capacity.png', icon_negative='unit_capacity.png'))
loc[f'effects_description_{GHROND_LEVY_TEXT}'] = (
    'Faction limit while the Cult holds Ghrond: +9 Coven Guard, +6 Bleakswords, +6 Darkshards')
for _lvl in ('wh2_main_special_ghrond_convent_of_sorcery_1', 'wh2_main_special_ghrond_convent_of_sorcery_2'):
    assert any(r['level_name'] == _lvl for r in table(db, 'building_levels_tables')), _lvl
    add('building_effects_junction_tables', building=_lvl, effect=GHROND_LEVY_TEXT, effect_scope=_FS, value=2.0,
        value_damaged=1.0, value_ruined=0.0, context_requirement='IsFactionMorathi')
CULT_LANDMARKS = {
    'wh2_main_special_har_ganeth_hellebron_palace': dict(
        key='druchii_cult_special_har_ganeth_rapture_pits', name='The Rapture Pits',
        icon='slaanesh_military_support_devine_circus',
        lore=("Hellebron's killing-floors now host other rites. In the Rapture Pits the Brides of Ecstasy dance and the "
              "Blade Maidens are anointed, and the screams that rise from them are not all of pain."),
        effects=[('druchii_cult_effect_building_recruitment_cost_brides', _PP, -30.0),
                 ('druchii_cult_effect_building_unit_xp_levels_brides', _PP, 3.0),
                 ('druchii_cult_effect_building_upkeep_brides', _FF, -5.0),
                 ('wh3_main_effect_agent_cap_increase_sla_cultist', _FS, 1.0),
                 ('wh3_main_effect_corruption_slaanesh_buildings', 'region_to_province_own_unseen', 5.0),
                 ('wh3_main_effect_economy_gdp_mod_slaves', 'region_to_region_own_text', 15.0),
                 ('wh_main_effect_public_order_base', _PP, 10.0)]),
    'wh2_main_special_yvresse_amphitheatre_def': dict(
        key='druchii_cult_special_tor_yvresse_veiled_pavilion', name='The Veiled Pavilion',
        icon='slaanesh_military_scented_pavilion',
        lore=("Yvresse's mists have been woven into dream-silk. Behind its veils Morathi's sorceresses keep court on "
              "Ulthuan's own shore, and envoys of every realm come to bargain, and to linger."),
        effects=[('wh2_main_effect_agent_cap_increase_def_sorceress', _FS, 1.0),
                 ('wh2_main_effect_agent_recruitment_xp_def_sorceress', _PP, 3.0),
                 ('wh3_main_effect_winds_of_magic_pool_cap', 'building_to_force_in_region_and_adjacent_regions', 15.0),
                 ('wh_main_faction_political_diplomacy_mod', 'building_to_faction_own', 10.0),
                 ('wh_main_effect_public_order_base', _PP, 10.0)]),
    # 2026-12-16 (author): the Fiery Pits of Sacrifice (Har Ganeth) and the Corrupted Flame of Asuryan get Cult
    # versions too. Fiery Pits: CA's Executioner lines (the Cult has none) on the Coven Guard instead (not the Blade
    # Maidens and Brides: the Rapture Pits in the same city already give theirs), Death Hag / Khainite Assassin rank to
    # the Cultist / Coven Assassin, CA's corruption reduction to Slaanesh corruption; loot kept.
    'wh2_main_special_har_ganeth_temple_of_khaine_1': dict(
        key='druchii_cult_special_har_ganeth_pits_of_agony', name='The Pits of Exquisite Agony', icon=None,
        lore=("The fires of Khaine's altar still burn, but the Cult has taught its victims to beg for them. The Coven "
              "Guard are blooded at the pits' rim, and every offering is savoured to the last."),
        effects=[('druchii_cult_effect_building_recruitment_cost_coven_guard', _PP, -30.0),
                 ('druchii_cult_effect_building_upkeep_coven_guard', _FF, -5.0),
                 ('druchii_cult_effect_building_unit_xp_levels_coven_guard', _PP, 4.0),
                 ('wh3_main_effect_agent_recruitment_xp_sla_cultist', 'faction_to_province_own', 1.0),
                 ('druchii_cult_effect_agent_recruitment_xp_coven_assassin', 'faction_to_province_own', 1.0),
                 ('wh3_main_effect_corruption_slaanesh_buildings', 'region_to_province_own_unseen', 2.0),
                 ('wh_main_effect_force_all_campaign_post_battle_loot_mod', 'faction_to_faction_own', 10.0)]),
    # Corrupted Flame: Slaanesh corruption only (CA's seven kinds at +6 each), stronger; relations and order kept.
    'wh2_main_special_shrine_of_asuryan_1_def': dict(
        key='druchii_cult_special_shrine_of_asuryan_flame_of_excess', name='The Flame of Excess', icon=None,
        lore=("Asuryan's flame burns pink and gold now, and its warmth is a caress. Pilgrims still come to the "
              "shrine, though few of them remember why, and none of them want to leave."),
        effects=[('wh2_main_faction_political_diplomacy_mod_dark_elves', _FS, 50.0),
                 ('wh2_main_faction_political_diplomacy_mod_high_elves', _FS, 100.0),
                 ('wh3_main_effect_corruption_slaanesh_buildings', 'region_to_province_own_unseen', 15.0),
                 ('wh_main_effect_public_order_base', _PP, 5.0)]),
    # 2026-12-16 (author's picks): Itza, the Black Pyramid and Nagashizzar, in place of the landmark Dark Elves build
    # there (CA's shared "other cultures" ones). CA's general lines kept; vampiric corruption and the anti-Undead
    # lines dropped.
    'wh2_main_special_itza_emerald_pools': dict(
        key='druchii_cult_special_itza_desecrated_altar', name='The Desecrated Altar of the Old Ones', icon=None,
        lore=("Where the Slann once read the will of the Old Ones, the Cult reads the desires of the Dark Prince. The "
              "altar's glyphs have been chiselled into new shapes, and the jungle itself sighs at night."),
        effects=[('wh3_main_effect_corruption_slaanesh_buildings', 'region_to_province_own_unseen', 20.0),
                 ('wh3_main_effect_winds_of_magic_pool_cap', 'faction_to_force_own', 15.0),
                 ('wh2_main_faction_political_diplomacy_mod_lizardmen', _FS, -50.0),
                 ('wh_main_effect_province_growth_building', 'faction_to_province_own', 10.0),
                 ('wh_main_effect_force_all_campaign_replenishment_rate', 'faction_to_force_own', 5.0)]),
    'wh2_main_special_pyramid_of_nagash_other': dict(
        key='druchii_cult_special_pyramid_of_bound_souls', name='The Pyramid of Bound Souls', icon=None,
        lore=("Nagash built his pyramid to drink the winds of death. The Cult's sorceresses have taught it a sweeter "
              "thirst, and the souls bound within it now pour out their power at a mistress's whim."),
        effects=[('wh3_main_effect_winds_of_magic_pool_cap', 'faction_to_force_own', 30.0),
                 ('wh3_main_effect_winds_of_magic_buildings', 'faction_to_force_own', 5.0),
                 ('wh_main_effect_agent_recruitment_xp_all_agents', 'faction_to_province_own', 3.0),
                 ('wh_main_effect_force_stat_magic_resistance', 'faction_to_force_own', 10.0),
                 ('wh_main_faction_xp_increase_generals', 'province_to_province_own_factionwide', 3.0),
                 ('wh_main_faction_xp_increase_generals_hidden', 'faction_to_force_own', 3.0),
                 ('wh3_main_effect_corruption_slaanesh_buildings', 'region_to_province_own_unseen', 10.0)]),
    'wh2_dlc14_special_nagashizzar_other': dict(
        key='druchii_cult_special_nagashizzar_cursed_pit_rites', name='The Rites of the Cursed Pit', icon=None,
        lore=("Deep beneath Nagashizzar, where the Great Necromancer's warpstone fell, the Cult holds rites that "
              "even Nagash never dared. What crawls out of the Cursed Pit afterwards is lovely, and hungry."),
        effects=[('druchii_cult_effect_building_unit_xp_levels_spawn', 'province_to_province_own_factionwide', 2.0),
                 ('druchii_cult_effect_recruitment_cost_daemonic', 'faction_to_force_own', -10.0),
                 ('wh_main_effect_economy_gdp_subsistance', 'building_to_building_own', 200.0),
                 ('wh3_main_effect_corruption_slaanesh_buildings', 'region_to_province_own_unseen', 10.0)]),
}
# Spawn of Slaanesh rank (CA's Darkshards rank effect on a Spawn set) and Daemonic recruitment cost (CA's Slaanesh
# mortal-units cost effect, as the Temple of Desires uses it, on the Cult's Daemonic units) for the Cursed Pit.
_eff_rows_all = {r['effect']: r for r in table(db, 'effects_tables')}
_SPAWN_SET, _DAEMONIC_SET = 'druchii_cult_set_spawn', 'druchii_cult_set_daemonic'
unit_set(_SPAWN_SET, [SPAWN])
unit_set(_DAEMONIC_SET, sorted(DAEMONIC_UNITS))
for _v, _c, _set, _txt in [
        ('wh2_main_effect_tech_unit_xp_levels_def_darkshards', 'druchii_cult_effect_building_unit_xp_levels_spawn',
         _SPAWN_SET, 'Recruit rank: %+n for Spawn of Slaanesh units'),
        ('wh3_dlc27_effect_recruitment_cost_reduction_sla_mortal_units', 'druchii_cult_effect_recruitment_cost_daemonic',
         _DAEMONIC_SET, 'Recruitment cost: %+n% for Daemonic units')]:
    _ids = {r['bonus_value_id'] for r in table(db, 'effect_bonus_value_ids_unit_sets_tables') if r['effect'] == _v}
    assert len(_ids) == 1, (_v, _ids)
    add('effects_tables', **dict(_eff_rows_all[_v], effect=_c))
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=_ids.pop(), effect=_c, unit_set=_set)
    loc[f'effects_description_{_c}'] = _txt
# The Coven Guard's unit lines for the Pits (copies of CA's Executioner landmark effects on a Coven Guard set) and
# the Coven Assassin's recruit rank (CA's Khainite one: the same "spy" agent type, Coven wording).
_COVEN_GUARD_SET = 'druchii_cult_set_coven_guard'
unit_set(_COVEN_GUARD_SET, [UNIT_COPIES[DREADSPEARS]])
for _v, _c, _txt in [
        ('wh2_main_effect_building_recruitment_cost_reduction_def_executioners',
         'druchii_cult_effect_building_recruitment_cost_coven_guard', 'Recruitment cost: %+n% for Coven Guard units'),
        ('wh2_main_effect_building_upkeep_reduction_def_executioners',
         'druchii_cult_effect_building_upkeep_coven_guard', 'Upkeep: %+n% for Coven Guard units'),
        ('wh2_main_effect_tech_unit_xp_levels_def_executioners',
         'druchii_cult_effect_building_unit_xp_levels_coven_guard', 'Recruit rank: %+n for Coven Guard units')]:
    _ids = {r['bonus_value_id'] for r in table(db, 'effect_bonus_value_ids_unit_sets_tables') if r['effect'] == _v}
    assert len(_ids) == 1, (_v, _ids)
    add('effects_tables', **dict(_eff_rows_all[_v], effect=_c))
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=_ids.pop(), effect=_c, unit_set=_COVEN_GUARD_SET)
    loc[f'effects_description_{_c}'] = _txt
_COVEN_XP = 'druchii_cult_effect_agent_recruitment_xp_coven_assassin'
add('effects_tables', **dict(_eff_rows_all['wh2_main_effect_agent_recruitment_xp_def_khainite_assassin'], effect=_COVEN_XP))
add('effect_bonus_value_agent_junction_tables', effect=_COVEN_XP, bonus_value_id='recruitment_level', agent='spy')
loc[f'effects_description_{_COVEN_XP}'] = 'Recruit rank: %+n for Coven Assassins'
_proven = {(r['effect'], r['effect_scope']) for r in table(db, 'building_effects_junction_tables')}
_proven |= {(r['effect'], r['effect_scope']) for r in out_tables['building_effects_junction_tables']}   # the Cult's own uses (Cultist rank)
for _van, _lm in CULT_LANDMARKS.items():
    _new = _lm['key']
    _lvl = next(r for r in table(db, 'building_levels_tables') if r['level_name'] == _van)
    _vch = _lvl['chain']          # the level's chain (2026-12-16: not always named like the level)
    assert sum(r['chain'] == _vch for r in table(db, 'building_levels_tables')) == 1, _van
    add('building_chains_tables', **dict(next(r for r in table(db, 'building_chains_tables') if r['key'] == _vch), key=_new))
    add('building_levels_tables', **dict(_lvl, level_name=_new, chain=_new))
    for r in table(db, 'building_chain_availability_sets_tables'):
        if r['building_chain'] == _vch and r['id'] == 'wh2_main_bas_def':
            add('building_chain_availability_sets_tables', **dict(r, building_chain=_new))
    for t, col in [('building_chain_set_items_tables', 'chain'), ('building_set_to_building_junctions_tables', 'building_chain'),
                   ('cai_construction_system_building_values_tables', 'building_chain')]:
        for r in table(db, t):
            if r[col] == _vch:
                add(t, **dict(r, **{col: _new}))
    _var = [r for r in table(db, 'building_culture_variants_tables') if r['building'] == _van and r['faction'] == '']
    assert len(_var) == 1 and not _var[0]['disables'], _var
    _v = dict(_var[0], icon=_lm['icon'] or _var[0]['icon'], short_description=_new)
    add('building_culture_variants_tables', **dict(_var[0], faction=FACTION, disables=True))      # vanilla off for the Cult
    add('building_culture_variants_tables', **dict(_v, building=_new, disables=True))              # Cult's off for others
    add('building_culture_variants_tables', **dict(_v, building=_new, faction=FACTION, disables=False))
    loc[f'building_culture_variants_name_{_new}'] = _lm['name']
    loc[f'building_culture_variants_name_{_new}{FACTION}'] = _lm['name']
    loc[f'building_short_description_texts_short_description_{_new}'] = _lm['lore']
    for _eff, _scope, _value in _lm['effects']:
        assert (_eff, _scope) in _proven or _eff.startswith('druchii_cult_'), (_eff, _scope)
        add('building_effects_junction_tables', building=_new, effect=_eff, effect_scope=_scope, value=_value,
            value_damaged=float(int(_value / 2)), value_ruined=0.0, context_requirement='')
    print('Cult landmark:', _lm['name'], _new)
# Region landmarks (author 2026-12-16): Zlatlan and Sorcerers' Islands have no landmark slot (slots come from the
# start position), so their Cult landmarks are region bundles the campaign script puts on the city while the Cult owns
# it at settlement tier 3+ (druchii_cult_recruitment.lua, REGION_LANDMARKS; the jungle bundle's method). Effects are
# faction-wide (faction_to_* scopes, as CA's region bundles use them) unless noted.
# Reverse: delete this block and REGION_LANDMARKS / region_landmark_refresh in the Lua.
_COLDBLOOD_SET = 'druchii_cult_set_coldblood_pens'
unit_set(_COLDBLOOD_SET, sorted({COLD_ONE_KNIGHTS, FURIES} | {UNIT_COPIES[u] for u in (COLD_ONE_KNIGHTS, FURIES) if u in UNIT_COPIES}))
for _v, _c, _txt in [
        ('wh2_main_effect_building_recruitment_cost_reduction_def_executioners',
         'druchii_cult_effect_recruitment_cost_coldblood', 'Recruitment cost: %+n% for Cold One Knights and Chaos Furies units'),
        ('wh2_main_effect_tech_unit_xp_levels_def_executioners',
         'druchii_cult_effect_unit_xp_levels_coldblood', 'Recruit rank: %+n for Cold One Knights and Chaos Furies units')]:
    _ids = {r['bonus_value_id'] for r in table(db, 'effect_bonus_value_ids_unit_sets_tables') if r['effect'] == _v}
    assert len(_ids) == 1, (_v, _ids)
    add('effects_tables', **dict(_eff_rows_all[_v], effect=_c))
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=_ids.pop(), effect=_c, unit_set=_COLDBLOOD_SET)
    loc[f'effects_description_{_c}'] = _txt
REGION_LANDMARKS = {
    'druchii_cult_landmark_zlatlan': dict(
        name='The Coldblood Pens',
        lore=("In the steaming pens of Zlatlan the Cult breeds Cold Ones fat on jungle prey, and the Furies roost above "
              "them, shrieking at every feeding."),
        effects=[('druchii_cult_effect_recruitment_cost_coldblood', 'faction_to_force_own', -20.0),
                 ('druchii_cult_effect_unit_xp_levels_coldblood', 'faction_to_force_own', 2.0)]),
    'druchii_cult_landmark_sorcerers_islands': dict(
        name='The Tower of Siren Song',
        lore=("From the tallest tower of the Sorcerers' Islands, the Cult's sorceresses sing to every ship that passes. "
              "Some captains steer for the rocks; the clever ones steer for the tower."),
        effects=[('wh2_main_effect_agent_cap_increase_def_sorceress', 'faction_to_faction_own_unseen', 1.0),
                 ('wh3_main_effect_winds_of_magic_pool_cap', 'region_to_force_own_provincewide', 20.0)]),   # this province
}
for _key, _lm in REGION_LANDMARKS.items():
    add('effect_bundles_tables', **dict(template_bundle, key=_key, localised_title=_lm['name'], localised_description='',
                                        bundle_target='region', ui_icon='slaanesh_points.png'))
    loc[f'effect_bundles_localised_title_{_key}'] = _lm['name']
    loc[f'effect_bundles_localised_description_{_key}'] = _lm['lore']
    for _i, (_eff, _scope, _value) in enumerate(_lm['effects']):
        add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=_key, effect_key=_eff, effect_scope=_scope,
            value=_value, advancement_stage='start_turn_completed')
    print('Cult region landmark:', _lm['name'], _key)
_we_variant = next(r for r in out_tables['unit_variants_tables'] if r['unit'] == _we_copy)
_we_variant['unit_card'] = _we_copy
for _folder in ('icons', 'infopics'):
    _src = Image.open(io.BytesIO(ui_pack.read(_ui_files[f'ui/units/{_folder}/wh2_main_def_witch_elves.png'])))
    _out = os.path.join(root, 'ui', 'units', _folder, f'{_we_copy}.png')
    os.makedirs(os.path.dirname(_out), exist_ok=True)
    card_art.variant(_src, 'E').save(_out)
print('Anointed Blade Maidens:', _we_copy)
loc[f'land_units_onscreen_name_{UNIT_COPIES[DREADSPEARS]}'] = COVEN_GUARD
for _k in ('effects_description_druchii_cult_effect_unit_cap_dreadspears',
           'campaign_localised_strings_string_druchii_cult_cancel_halls',
           'campaign_localised_strings_string_druchii_cult_requires_halls_of_ravaging',
           'effects_description_druchii_cult_effect_guardian_dreadspears'):
    assert 'Dreadspears' in loc[_k], _k
    loc[_k] = loc[_k].replace('Dreadspears', COVEN_GUARD)
print('Coven Guard:', UNIT_COPIES[DREADSPEARS])
# Coven Guard stats (author 2026-12-11): the Cult's specialists, halfway between CA's Dreadspears and the High Elves'
# Silverin Guard in stats and in cost/upkeep (rounded). Keeps the Dreadspears' anti-large charge defence and charge
# reflection, their shield and formation. Own weapon copy for the spear values. Reverse: delete this block.
COVEN_GUARD_STATS = dict(armour='wh2_main_plate_55', melee_attack=27, melee_defence=42, morale=70, charge_bonus=6,
                         bonus_hit_points=57, damage_mod_magic=15)          # Dreadspears / Silverin: 40/75 plate,
COVEN_GUARD_WEAPON = dict(damage=21, ap_damage=7, bonus_v_large=17)        # 26/28, 42/42, 66/75, 8/4, 55/60, 0/30;
COVEN_GUARD_COST = dict(recruitment_cost=650, upkeep_cost=163, multiplayer_cost=650)   # spear 19/24, 6/8, 14/20;
#                                                                             cost 450/850, upkeep 113/213
_cg = UNIT_COPIES[DREADSPEARS]
_cg_land = next(r for r in out_tables['land_units_tables'] if r['key'] == _cg)
assert (_cg_land['armour'], _cg_land['melee_attack'], _cg_land['morale']) == ('wh2_main_plate_40', 26, 66), _cg_land
_cg_land.update(COVEN_GUARD_STATS)
_w_src = _cg_land['primary_melee_weapon']
_w_row = next((r for r in out_tables.get('melee_weapons_tables', []) if r['key'] == _w_src), None)     or next(r for r in table(db, 'melee_weapons_tables') if r['key'] == _w_src)
assert (_w_row['damage'], _w_row['ap_damage'], _w_row['bonus_v_large']) == (19, 6, 14), _w_row
CG_WEAPON = 'druchii_cult_def_spear_coven_guard'
add('melee_weapons_tables', **dict(_w_row, key=CG_WEAPON, **COVEN_GUARD_WEAPON))
_cg_land['primary_melee_weapon'] = CG_WEAPON
_cg_main = next(r for r in out_tables['main_units_tables'] if r['unit'] == _cg)
assert (_cg_main['recruitment_cost'], _cg_main['upkeep_cost']) == (450, 113), _cg_main
_cg_main.update(COVEN_GUARD_COST)
for _r in out_tables.get('battle_currency_units_cost_values_tables', []):
    if _r['item_type'] == _cg:
        print('Coven Guard battle cost', _r['cost_value'], '->', float(COVEN_GUARD_COST['recruitment_cost']))
        _r['cost_value'] = float(COVEN_GUARD_COST['recruitment_cost'])

# --------------------------------------------------------------------------
# 43. The Cult's own settlement and walls chains with cultist garrisons (author 2026-12-11)
# --------------------------------------------------------------------------
# A settlement's garrison is the sum of its buildings' garrison groups (no faction column), so the Cult got
# CA's Dark Elf garrison (Dreadspears, shield Darkshards, Shades, Executioners, Dark Riders: units it can't
# recruit). Same method as section 25: Cult-only copies of the major and minor settlement chains and of the
# walls (minor and Norscan), the vanilla chains disabled for the Cult, the campaign script swapping the vanilla
# buildings it owns or captures (same tier; the primary slot in place, as CA's Vermintide endgame does) and
# swapping them back if another Dark Elf faction takes the settlement. The primary chains also need their slot
# unlocks, city models, downgrade rows and AI synergies (cult_primary_extras). Garrisons keep CA's size per tier:
# the Cult's Bleakswords and (shieldless) Darkshards as the line, Devotees and Depraved Cultists as the cult, and
# a few specialists from tier 2-3 up (Coven Guard, Anointed Blade Maidens, Brides of Ecstasy, Daemonettes).
# Dreadspears recruitment rows of the settlement levels are dropped (the Coven Guard come from the Halls).
# Special settlements (Naggarond, Har Ganeth...) keep their vanilla chains and garrisons.
# Reverse: delete this section and the Lua block "Cult settlement chains"; log docs/COP_GARRISON_LOG.md.
G_BLEAK = _GARRISON_COPIES['wh2_main_def_inf_bleakswords_0']
G_DARK = _GARRISON_COPIES['wh2_main_def_inf_darkshards_0']
G_COVEN = _GARRISON_COPIES['wh2_main_def_inf_dreadspears_0']
G_MAIDENS = _GARRISON_COPIES['wh2_main_def_inf_witch_elves_0']
G_BRIDES = _GARRISON_COPIES['wh2_dlc10_def_inf_sisters_of_slaughter']
G_DAEMON = _GARRISON_COPIES['wh3_main_sla_inf_daemonette_0']
G_DEV, G_XBOW = DEVOTEES, 'wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows'
G_DEPRAVED = DEPRAVED
# CA's priorities where the unit replaces one of theirs (Bleakswords 450, Darkshards 550, Shades 950,
# Executioners 1200, Witch Elves 850)
GARRISON_PRIORITY = {G_DEPRAVED: 400, G_BLEAK: 450, G_DEV: 500, G_DARK: 550, G_XBOW: 600, G_COVEN: 700,
                     G_MAIDENS: 850, G_BRIDES: 950, G_DAEMON: 1200}
_known = {r['unit'] for r in out_tables['main_units_tables']} | {r['unit'] for r in table(db, 'main_units_tables')}
assert set(GARRISON_PRIORITY) <= _known, set(GARRISON_PRIORITY) - _known
SETTLEMENT_GARRISONS = {
    # vanilla: 2 Bleakswords, 1 Darkshards, 2 Dreadspears
    'druchii_cult_settlement_minor_1': [(G_BLEAK, 2), (G_DARK, 1), (G_DEV, 1), (G_DEPRAVED, 1)],
    # vanilla: 2 Bleakswords, 2 Darkshards, 2 Dreadspears
    'druchii_cult_settlement_minor_2': [(G_BLEAK, 2), (G_DARK, 2), (G_DEV, 1), (G_DEPRAVED, 1)],
    # vanilla: 2 Bleakswords, 2 Darkshards, 2 Dreadspears, 1 Witch Elves
    'druchii_cult_settlement_minor_3': [(G_BLEAK, 2), (G_DARK, 2), (G_DEV, 1), (G_DEPRAVED, 1), (G_MAIDENS, 1)],
    # vanilla: 3 Bleakswords, 3 Darkshards, 2 Dreadspears
    'druchii_cult_settlement_major_1': [(G_BLEAK, 3), (G_DARK, 3), (G_DEV, 1), (G_DEPRAVED, 1)],
    # vanilla: 3 Bleakswords, 3 Darkshards (shields), 4 Dreadspears
    'druchii_cult_settlement_major_2': [(G_BLEAK, 3), (G_DARK, 3), (G_DEV, 2), (G_DEPRAVED, 1), (G_COVEN, 1)],
    # vanilla: 3 Bleakswords, 4 Darkshards (shields), 3 Dreadspears, 1 Shades
    'druchii_cult_settlement_major_3': [(G_BLEAK, 3), (G_DARK, 3), (G_DEV, 2), (G_XBOW, 1), (G_COVEN, 1), (G_MAIDENS, 1)],
    # vanilla: 2 Bleakswords, 4 Darkshards (shields), 3 Dreadspears, 1 Shades, 1 Executioners
    'druchii_cult_settlement_major_4': [(G_BLEAK, 2), (G_DARK, 3), (G_DEV, 2), (G_XBOW, 1), (G_COVEN, 1), (G_MAIDENS, 1),
                                        (G_BRIDES, 1)],
    # vanilla: 2 Bleakswords, 4 Darkshards (shields), 3 Dreadspears, 2 Shades, 1 Executioners
    'druchii_cult_settlement_major_5': [(G_BLEAK, 2), (G_DARK, 3), (G_DEV, 2), (G_XBOW, 1), (G_COVEN, 1), (G_MAIDENS, 1),
                                        (G_BRIDES, 1), (G_DAEMON, 1)],
    # walls, vanilla: 2 Bleakswords, 2 Darkshards, 1 Dark Riders
    'druchii_cult_defence_minor_1': [(G_BLEAK, 2), (G_DARK, 2), (G_DEPRAVED, 1)],
    # walls, vanilla: 2 Bleakswords, 1 Darkshards, 2 Shades, 1 Dark Riders
    'druchii_cult_defence_minor_2': [(G_BLEAK, 2), (G_DARK, 1), (G_XBOW, 1), (G_DEV, 1), (G_DEPRAVED, 1)],
    # Norscan walls share the walls' level-1 group, as in vanilla
    'druchii_cult_defence_norsca_1': 'druchii_cult_defence_minor_1',
}
# Counts per tier stay CA's
for _lvl, _comp in SETTLEMENT_GARRISONS.items():
    if not isinstance(_comp, str):
        print('garrison', _lvl, sum(c for _, c in _comp))


def cult_primary_extras(vanilla, cult):
    """The rows a settlement / walls chain has that cult_chain_copy doesn't copy."""
    rc = lambda v: v.replace(vanilla, cult, 1) if isinstance(v, str) and v.startswith(vanilla + '_') else v
    for r in table(db, 'campaign_building_chain_slot_unlocks_tables'):
        if r['building_chain'] == vanilla:
            add('campaign_building_chain_slot_unlocks_tables', **dict(r, building_chain=cult))
    for r in table(db, 'campaign_settlement_display_building_ids_tables'):
        if r['building_level_key'].startswith(vanilla + '_'):
            add('campaign_settlement_display_building_ids_tables', **dict(
                r, building_level_key=rc(r['building_level_key']), key=rc(r['key'])))
    for r in table(db, 'building_downgrade_junctions_tables'):
        if r['from'].startswith(vanilla + '_'):
            add('building_downgrade_junctions_tables', **{'from': rc(r['from']), 'to': rc(r['to'])})
    for r in table(db, 'cai_construction_system_synergies_tables'):
        if r['existing_building_chain_key'] == vanilla:
            add('cai_construction_system_synergies_tables', **dict(
                r, existing_building_chain_key=cult,
                existing_building_level_inclusive_start=rc(r['existing_building_level_inclusive_start']),
                existing_building_level_inclusive_end=rc(r['existing_building_level_inclusive_end'])))


SETTLEMENT_COPIES = {'wh2_main_def_settlement_major': 'druchii_cult_settlement_major',
                     'wh2_main_def_settlement_minor': 'druchii_cult_settlement_minor',
                     'wh2_main_def_defence_minor': 'druchii_cult_defence_minor',
                     'wh2_main_def_defence_norsca': 'druchii_cult_defence_norsca'}
for _v, _c in SETTLEMENT_COPIES.items():
    cult_chain_copy(_v, _c, unit_swap={'wh2_main_def_inf_dreadspears_0': None},
                    garrisons={k: g for k, g in SETTLEMENT_GARRISONS.items() if k.startswith(_c + '_')})
    cult_primary_extras(_v, _c)
# Section 23's Sorceress capacity on the Cult's own major settlements too (tiers 2-5)
for tier in (2, 3, 4, 5):
    add('building_effects_junction_tables', **dict(abode_cap, building=f'druchii_cult_settlement_major_{tier}',
                                                   context_requirement='IsFactionMorathi'))
print('Cult settlement chains:', list(SETTLEMENT_COPIES.values()))

# 43b. Coven garrisons (author 2026-12-12): once the Cult has researched The Verdant Covens (its Era 2 head,
#      druchii_tech_cult_def_1_0_0), every Cult settlement gets up to one extra Depraved Cultists unit per tier
#      (minor 1-3, major 1-5): cheap defenders, as the Cult has no Black Arks. Author: the cultists must never push
#      other units out, only add to the total where there is room. A garrison can't depend on a tech (only building
#      levels give garrisons) and stops at 20 units (seen in Quintex), so: twins of the Cult's settlement chains for
#      every extra count k (druchii_cult_coven<k>_settlement_major / _minor, same everything, garrison + min(k, tier)
#      Depraved Cultists), and druchii_cult_recruitment.lua (coven_adjust) puts in the twin with the largest k that
#      keeps the settlement's whole garrison at or below 20, using the garrison size of every building level
#      (generated below into script/campaign/mod/druchii_cult_garrison_sizes.lua). No room: the plain Cult chain.
#      Reverse: delete this block, that Lua file and the Lua Coven part; log docs/COP_GARRISON_LOG.md.
COVEN_TECH = 'druchii_tech_cult_def_1_0_0'
COVEN_MAX_TIER = {'wh2_main_def_settlement_major': 5, 'wh2_main_def_settlement_minor': 3}
for _v, _max in COVEN_MAX_TIER.items():
    _base = SETTLEMENT_COPIES[_v]
    for _k in range(1, _max + 1):
        _c = _base.replace('druchii_cult_', f'druchii_cult_coven{_k}_', 1)
        _garrisons = {}
        for _lvl, _comp in SETTLEMENT_GARRISONS.items():
            if _lvl.startswith(_base + '_'):
                _extra = min(_k, int(_lvl.rsplit('_', 1)[1]))
                _comp = [(u, c + _extra if u == G_DEPRAVED else c) for u, c in _comp]
                if G_DEPRAVED not in dict(_comp):
                    _comp.append((G_DEPRAVED, _extra))
                _garrisons[_c + _lvl[len(_base):]] = _comp
        cult_chain_copy(_v, _c, unit_swap={'wh2_main_def_inf_dreadspears_0': None}, garrisons=_garrisons, twin=True)
        cult_primary_extras(_v, _c)
        if _v.endswith('major'):
            for tier in (2, 3, 4, 5):
                add('building_effects_junction_tables', **dict(abode_cap, building=f'{_c}_{tier}',
                                                               context_requirement='IsFactionMorathi'))
# Garrison size of every building level (game data, the other Druchii packs, this pack; later sources override
# earlier rows by id), for the script's room check.
import collections, glob as _glob
_masters_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_sources = [db] + [Pack(_p) for _p in sorted(_glob.glob(os.path.join(_masters_dir, 'Druchii_*.pack')))
                   if not _p.endswith('Druchii_Cult-of-Pleasure_MOD.pack')]
_units_by_id, _levels_by_id = {}, {}
for _src in _sources:
    for _r in table(_src, 'armed_citizenry_units_to_unit_groups_junctions_tables'):
        _units_by_id[_r['id']] = _r['unit_group']
    for _r in table(_src, 'building_level_armed_citizenry_junctions_tables'):
        _levels_by_id[_r['id']] = (_r['building_level'], _r['unit_group'])
for _r in out_tables['armed_citizenry_units_to_unit_groups_junctions_tables']:
    _units_by_id[_r['id']] = _r['unit_group']
for _r in out_tables['building_level_armed_citizenry_junctions_tables']:
    _levels_by_id[_r['id']] = (_r['building_level'], _r['unit_group'])
_group_size = collections.Counter(_units_by_id.values())
GARRISON_SIZES = collections.Counter()
for _lvl, _grp in _levels_by_id.values():
    GARRISON_SIZES[_lvl] += _group_size[_grp]
for _lvl in ('druchii_cult_settlement_major_5', 'druchii_cult_coven5_settlement_major_5', 'druchii_cult_defence_major_3'):
    print('garrison size', _lvl, GARRISON_SIZES[_lvl])
assert GARRISON_SIZES['druchii_cult_coven5_settlement_major_5'] == GARRISON_SIZES['druchii_cult_settlement_major_5'] + 5
_lua = ['-- Generated by build_cult.py section 43b: garrison units per building level (Coven garrisons room check).',
        '-- Do not edit by hand; rebuild instead.',
        'setfenv(1, druchii_cult_env)', 'GARRISON_SIZES = {']
_lua += [f'\t["{_k}"] = {_n},' for _k, _n in sorted(GARRISON_SIZES.items()) if _n]
_lua.append('}')
_lua_path = os.path.join(root, 'script', 'campaign', 'mod', 'druchii_cult_garrison_sizes.lua')
open(_lua_path, 'w', encoding='utf-8', newline='\n').write('\n'.join(_lua) + '\n')
print('Coven garrisons: twins written;', len(GARRISON_SIZES), 'garrison sizes ->', _lua_path)

# 43c. Jungle acclimatisation (author 2026-12-12): with The Verdant Covens (COVEN_TECH) the jungle climate has no
#      penalties for the Cult. Climate suitability can't depend on a tech (campaign groups check faction and climate
#      only), so CA's way (Cathay's tech wh3_main_tech_cth_39: a tooltip line and a script): druchii_cult_recruitment.lua
#      puts this region bundle on every Cult region whose climate is jungle, with each effect of CA's
#      unsuitable-jungle bundle at the opposite value (read from the game data, so it follows CA's numbers), and takes
#      it off when the region is lost. The climate still reads "Unsuitable"; the bundle cancels it.
#      Reverse: delete this block and the Lua jungle part.
JUNGLE_BUNDLE = 'druchii_cult_jungle_acclimatised'
_jungle = [r for r in table(db, 'effect_bundles_to_effects_junctions_tables')
           if r['effect_bundle_key'] == 'wh3_dlc20_climate_unsuitable_jungle']
assert _jungle, 'CA unsuitable-jungle bundle not found'
add('effect_bundles_tables', **dict(template_bundle, key=JUNGLE_BUNDLE, localised_title='Verdant Covens',
                                    localised_description='', bundle_target='region',
                                    ui_icon=next(r['ui_icon'] for r in table(db, 'effect_bundles_tables')
                                                 if r['key'] == 'wh3_dlc20_climate_suitable_jungle')))   # CA's suitable-climate icon
loc[f'effect_bundles_localised_title_{JUNGLE_BUNDLE}'] = 'Verdant Covens'
loc[f'effect_bundles_localised_description_{JUNGLE_BUNDLE}'] = (
    'The Cult thrives in the heat and perfume of the jungle, and the jungle has nothing to fear from it.')
for _r in _jungle:
    if _r['effect_key'].endswith('_hidden'):
        continue                                        # CA's hidden mercenary-pool lines aren't penalties
    add('effect_bundles_to_effects_junctions_tables', **dict(_r, effect_bundle_key=JUNGLE_BUNDLE, value=-_r['value']))
print('Jungle acclimatisation:', [(r['effect_key'], -r['value']) for r in _jungle if not r['effect_key'].endswith('_hidden')])
# 43d. Savanna acclimatisation (author 2026-12-16): the same for the savanna climate with Empire of Pleasure
#      (druchii_tech_cult_def_3_0_0, Era 4): CA's unsuitable-savanna penalties at the opposite value, put on by the same
#      script part (jungle_refresh). Reverse: delete this block and the savanna lines in jungle_refresh.
SAVANNA_BUNDLE = 'druchii_cult_savanna_acclimatised'
_savanna = [r for r in table(db, 'effect_bundles_to_effects_junctions_tables')
            if r['effect_bundle_key'] == 'wh3_dlc20_climate_unsuitable_savannah']
assert _savanna, 'CA unsuitable-savanna bundle not found'
add('effect_bundles_tables', **dict(template_bundle, key=SAVANNA_BUNDLE, localised_title='Empire of Pleasure',
                                    localised_description='', bundle_target='region',
                                    ui_icon=next(r['ui_icon'] for r in table(db, 'effect_bundles_tables')
                                                 if r['key'] == 'wh3_dlc20_climate_suitable_savannah')))
loc[f'effect_bundles_localised_title_{SAVANNA_BUNDLE}'] = 'Empire of Pleasure'
loc[f'effect_bundles_localised_description_{SAVANNA_BUNDLE}'] = (
    'Sun-baked grasslands hold no terrors for a Cult that has learned to love the heat.')
for _r in _savanna:
    if _r['effect_key'].endswith('_hidden'):
        continue
    add('effect_bundles_to_effects_junctions_tables', **dict(_r, effect_bundle_key=SAVANNA_BUNDLE, value=-_r['value']))
print('Savanna acclimatisation:', [(r['effect_key'], -r['value']) for r in _savanna if not r['effect_key'].endswith('_hidden')])

# --------------------------------------------------------------------------
# 44. The Cult's short-victory follower (author 2026-12-11): CA gives every Dark Elf lord the Black Ark Privateer
#     (wh3_dlc29_anc_follower_def_ruthless_captor, victory_objectives_config.lua). Same effects for the Cult (none
#     needs a Black Ark), only a Cult name and quote: a copy for the Cult and its rebels (the Banner of Ghrond's
#     set), swapped in by druchii_cult_events.lua when a Cult character gains the Privateer.
#     Reverse: delete this section and the Lua listener "druchii_cult_purveyor_swap".
# --------------------------------------------------------------------------
PRIVATEER = 'wh3_dlc29_anc_follower_def_ruthless_captor'
PURVEYOR = 'druchii_cult_anc_follower_purveyor_of_excess'
_priv = next(r for r in table(db, 'ancillaries_tables') if r['key'] == PRIVATEER)
add('ancillaries_tables', **dict(_priv, key=PURVEYOR, faction_set=BANNER_SET))
add('ancillary_info_tables', ancillary=PURVEYOR)
for t_name in ('ancillary_to_effects_tables', 'ancillary_to_included_agents_tables'):
    for r in table(db, t_name):
        if r['ancillary'] == PRIVATEER:
            add(t_name, **dict(r, ancillary=PURVEYOR))
loc[f'ancillaries_onscreen_name_{PURVEYOR}'] = 'Purveyor of Excess'
loc[f'ancillaries_colour_text_{PURVEYOR}'] = (
    '"Slaves for the silk-lords of Cathay, Black Lotus for the merchant princes of Marienburg, a draught of Dark Nectar '
    'for any tribe with gold to spend. Every port in the world has a hunger, highborn, and the Cult has a cure for it."')
loc[f'ancillaries_explanation_text_{PURVEYOR}'] = ''
print('Cult short-victory follower:', PURVEYOR)

# 44b. The Cult's long-victory objectives (author 2026-12-16; druchii_cult_events.lua section 17, new campaigns): the
#      Shrine of Widowmaker -> the Dark Library of Hoeth, the Sword of Khaine -> Itza with 100 Slaanesh corruption.
#      Texts in CA's landmark objective format.
loc['mission_text_text_druchii_cult_victory_hoeth_long'] = (
    '{{tr:mission_text_text_wh3_dlc29_build_single_landmark_objective_template_prefix}}'
    '{{tr:building_culture_variants_name_wh2_main_special_tower_of_hoeth_1_def}}'
    '{{tr:mission_text_text_wh3_dlc29_build_single_landmark_objective_template_suffix}}')
loc['mission_text_text_druchii_cult_victory_itza_long'] = (
    'Own the settlement of Itza and raise [[img:icon_corruption_sla]][[/img]]Slaanesh corruption in its province '
    'to 100%:')
# Nagarythe -> Gaean Vale (author 2026-12-16): CA's region-control objective, the settlement listed after the colon.
loc['mission_text_text_druchii_cult_victory_gaean_vale_long'] = (
    'Control Gaean Vale, the heart of Avelorn, either by direct ownership or through [[img:icon_vassal]][[/img]]vassals '
    'and [[img:icon_military_alliance]][[/img]]military allies:')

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
print('cult data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
