"""Write Lizardmen_Hexoatl_MOD's DB tables and loc file into a pack source folder (Faction_Lizardmen).

Mazdamundi / Hexoatl changes (author 2026-12-20):

1. Corruption is against the Great Plan: diplomatic relations -150 in total (v2, author 2026-12-20; was -100) with
   every faction that spreads corruption,
   plus Morathi's Cult of Pleasure. Vanilla Mazdamundi already has -20 with all non-Lizardmen
   (wh3_main_faction_trait_diplomacy_mod_mazdamundi, one effect_bonus_value_subculture_junctions row per subculture),
   so the new effect adds CORRUPTION_EXTRA on top for these factions and the total comes to -150. Vanilla rows are
   left as they are.
   The subcultures were picked from the game data (2026-12-20): every culture whose own buildings raise a corruption
   (Chaos, Undivided, Khorne, Nurgle, Slaanesh, Tzeentch, skaven, vampiric), plus the Chaos Dwarfs (author
   2026-12-20; in data only two of their resource buildings give Chaos corruption). Left out: Dark Elves (only foreign
   slots / the Everqueen's court; the Cult of Pleasure is added by faction instead; the Cult of Excess stays out,
   author 2026-12-20), rogue armies, and the prologue's pro_ subcultures.
2. Cobra Mace (wh2_main_anc_weapon_cobra_mace_of_mazdamundi): poison removed, "Dampened" attacks instead (author's
   option A, 2026-12-20): hits strip the target's Magical Attacks and lower its spell resistance for a short time
   (CA's wh2_dlc16 effect, contact phase wh2_pro08_unit_contact_dampen, as on the Talisman of Saphery). Vanilla rows
   can't be deleted, only overridden by ancillary + effect, so the poison row is set to 0 (CA has 0-value item rows
   of its own). The other effects stay as they are.
3. Faction effect (author 2026-12-20): Star Chamber construction cost -40% replaced by upkeep -20% for armies led by a
   Slann Mage-Priest or Mazdamundi. A copy of Kroq-Gar's "armies led by Saurus Oldbloods" effect (bonus upkeep_mod,
   agent-subtype junctions), with every Slann subtype (each lore + _horde) and Mazdamundi. Kroak is left out (he is a
   hero and can't lead an army). The Star Chamber line is simply not in his new bundle.
4. Lord effect (author 2026-12-20): Temple Guard upkeep -30% replaced by Barrier +1000 (was +500) for Temple Guard in his army. A
   copy of CA's Saurus barrier effect (bonus battle_barrier_health) on CA's own unit set lzd_templeguard (Temple Guard,
   Blessed, Nakai's, the RoR), same scope as the upkeep row (general_to_force_own), in his new innate skill (no upkeep line).
5. Slann Channelling (author 2026-12-20), replaces the faction's Rite cost -30% (not in the new bundle): a Hexoatl army
   led by a Slann or Mazdamundi in the Channelling stance gets the force bundle SLANN_CHANNEL_BUNDLE on top of the
   normal stance: Winds of Magic reserve +10 per turn (the stance's own effect), corruption -1 (all types) in the
   province it stands in (force_to_province_any, as CA's Morghur raiding bundle uses for corruption), Geomantic Web
   strength +1 in that province if it is ours (CA's hidden geomancy value, force_to_province_own; whether a force
   scope feeds the web is UNTESTED). Strength above 5 only matters once levels 6..10 exist (pending the web test).
   The script script/campaign/mod/lizardmen_hexoatl.lua adds / removes the bundle (data can't check the leader).
   A text-only effect on the faction bundle explains it on the faction screen.
   v2 (author 2026-12-20: "the vanilla Channelling stance appears"): Hexoatl gets its own Channelling stance bundle
   (campaign_stance_effects_junctions with a faction, as CA does for Valkia and the Masque, and as the Cult of Pleasure
   in Druchii_Cult-of-Pleasure_MOD): the vanilla Channelling effects plus a text-only line on the Slann bonus, so the
   stance's own tooltip shows it. The real bonus is still the script's force bundle (data can't check the leader).
   v3 (author 2026-12-20): the stance's Winds of Magic line is an own copy naming the Slann extra, and the text line
   states only the web strength and corruption values (numbers come from the same constants as the force bundle).
   v4 (author 2026-12-21): Mazdamundi himself gives Geomantic Web +2 (SLANN_WEB_MAZDA) when he channels; other Slann
   still +1. He gets his own copy of the force bundle (SLANN_CHANNEL_BUNDLE_MAZDA, otherwise identical); the script
   picks the bundle by the general's subtype. The faction-screen and stance texts name both values.
6. Cobra Mace item theft (author 2026-12-20): +50% -> +25%.
7. Lord effects v2 (author 2026-12-20): spell range +50% -> +25% plus spell cooldown -15%; enemy miscast +25% ->
   Winds of Magic cost +15% for enemy spells.
8. Faction effects (author 2026-12-20): Slann Mage-Priests (not Mazdamundi) spell targeting range +25% (character
   bundle put on by the script); Rite of Awakening cooldown -5 turns; Rite of Sotek effect duration -5 turns.
   v2 (author 2026-12-20): the Sotek duration change did not work in game; the Rite of Sotek is now locked for
   Hexoatl by the script instead (lore: the Slann hold to the Great Plan), and the faction screen says so.
   v3 (author 2026-12-20): the locked Sotek still sat in the rites panel. Hexoatl now has its own rite group (as
   Gor-Rok's Itza, and the Cult of Pleasure in build_cult.py): Awakening, Ferocity, Primeval Glory and a new Rite of
   Tepok in place of Sotek. The Awakening cooldown -5 is dropped.

The bonus value is diplomatic_mod, the same as the vanilla effect; the faction junction table also takes it.
The new effect goes into Mazdamundi's own faction bundle (NEW_BUNDLE), next to the vanilla -20.

2026-12-20 (author: "lots of red lines" from the 0-value overrides): Mazdamundi now points at his OWN faction bundle
(NEW_BUNDLE, via an override of his faction_starting_general_effects row, key agent_subtype) and his OWN innate skill
(NEW_INNATE, via an override of his innate node wh2_main_skill_node_lzd_mazdamundi_innate_01, key = node). Both hold
only the lines wanted, so no "+0" lines show; CA's bundle and skill are left untouched. Only the Cobra Mace still uses
a 0-value row (the item is tied to CA's quest chain; a copy would need the quest's mission, payload and UI rows).

Usage: build_lizardmen_hexoatl.py <pack source folder>
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twpack import Pack, DATA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Lizardmen_Hexoatl_MOD'

db = Pack(DATA + r'\db.pack')
out_tables, loc = {}, {}


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def one(table_name, **match):
    rows = [r for r in table(db, table_name) if all(r[k] == v for k, v in match.items())]
    assert len(rows) == 1, (table_name, match, len(rows))
    return rows[0]


# --------------------------------------------------------------------------
# 1. Diplomacy: -150 in total with corruption factions and the Cult of Pleasure (v2, author 2026-12-20: was -100;
#    the aim is that they never get better than about -80 with him). The same factions also cannot offer him
#    settlements or payments (lizardmen_hexoatl.lua, cm:force_diplomacy; its lists must match the two below).
# --------------------------------------------------------------------------
MAZDA_BUNDLE = 'wh2_main_lord_trait_lzd_lord_mazdamundi'
VANILLA_DIPLO = 'wh3_main_faction_trait_diplomacy_mod_mazdamundi'   # -20, all non-Lizardmen
VANILLA_VALUE = -20.0
TOTAL = -150.0
CORRUPTION_EXTRA = TOTAL - VANILLA_VALUE                            # -130 on top of the vanilla -20
DIPLO = 'lizardmen_hexoatl_diplomacy_corruption'

CORRUPTING_SUBCULTURES = [
    'wh_main_sc_chs_chaos',             # Warriors of Chaos
    'wh3_main_sc_dae_daemons',          # Daemons of Chaos (Undivided)
    'wh3_main_sc_kho_khorne',
    'wh3_main_sc_nur_nurgle',
    'wh3_main_sc_sla_slaanesh',
    'wh3_main_sc_tze_tzeentch',
    'wh_dlc08_sc_nor_norsca',
    'wh_dlc03_sc_bst_beastmen',
    'wh2_main_sc_skv_skaven',
    'wh_main_sc_vmp_vampire_counts',
    'wh2_dlc11_sc_cst_vampire_coast',
    'wh3_dlc29_sc_nag_undead_legions',  # Nagash
    'wh3_dlc23_sc_chd_chaos_dwarfs',    # author 2026-12-20
]
CORRUPTING_FACTIONS = [
    'wh2_main_def_cult_of_pleasure',    # Morathi (Dark Elf subculture, so added by faction)
]

vanilla_bundle_row = one('effect_bundles_to_effects_junctions_tables',
                         effect_bundle_key=MAZDA_BUNDLE, effect_key=VANILLA_DIPLO)
assert vanilla_bundle_row['value'] == VANILLA_VALUE, vanilla_bundle_row

# Mazdamundi's own faction bundle (same title, description and icon as CA's), with the vanilla -20 line kept.
MAZDA_SUBTYPE = 'wh2_main_lzd_lord_mazdamundi'
NEW_BUNDLE = 'lizardmen_hexoatl_mazdamundi_faction_effects'
one('faction_starting_general_effects_tables', agent_subtype=MAZDA_SUBTYPE, effect_bundle=MAZDA_BUNDLE)
vanilla_bundle = one('effect_bundles_tables', key=MAZDA_BUNDLE)
add('effect_bundles_tables', **dict(vanilla_bundle, key=NEW_BUNDLE))
loc[f'effect_bundles_localised_title_{NEW_BUNDLE}'] = vanilla_bundle['localised_title']
loc[f'effect_bundles_localised_description_{NEW_BUNDLE}'] = vanilla_bundle['localised_description']
add('faction_starting_general_effects_tables', agent_subtype=MAZDA_SUBTYPE, effect_bundle=NEW_BUNDLE)
add('effect_bundles_to_effects_junctions_tables', **dict(vanilla_bundle_row, effect_bundle_key=NEW_BUNDLE))

known_sc = {r['subculture'] for r in table(db, 'cultures_subcultures_tables')}
known_f = {r['key'] for r in table(db, 'factions_tables')}
assert not set(CORRUPTING_SUBCULTURES) - known_sc, set(CORRUPTING_SUBCULTURES) - known_sc
assert not set(CORRUPTING_FACTIONS) - known_f, set(CORRUPTING_FACTIONS) - known_f

add('effects_tables', **dict(one('effects_tables', effect=VANILLA_DIPLO), effect=DIPLO))
for sc in CORRUPTING_SUBCULTURES:
    add('effect_bonus_value_subculture_junctions_tables', bonus_value_id='diplomatic_mod', effect=DIPLO, subculture=sc)
for f in CORRUPTING_FACTIONS:
    add('effect_bonus_value_faction_junctions_tables', bonus_value_id='diplomatic_mod', effect=DIPLO, faction=f)
add('effect_bundles_to_effects_junctions_tables',
    **dict(vanilla_bundle_row, effect_bundle_key=NEW_BUNDLE, effect_key=DIPLO, value=CORRUPTION_EXTRA))
loc[f'effects_description_{DIPLO}'] = (
    'Diplomatic relations: %+n with factions that spread corruption')
# Text-only line for the script's diplomacy block (no bonus value junction, no number in the text).
NO_GIFTS = 'lizardmen_hexoatl_effect_no_gifts_from_corruption'
add('effects_tables', **dict(one('effects_tables', effect=VANILLA_DIPLO), effect=NO_GIFTS, is_positive_value_good=True))
add('effect_bundles_to_effects_junctions_tables',
    **dict(vanilla_bundle_row, effect_bundle_key=NEW_BUNDLE, effect_key=NO_GIFTS, value=1.0))
loc[f'effects_description_{NO_GIFTS}'] = (
    'Factions that spread corruption cannot offer settlements or payments: the Great Plan is not for sale')

# --------------------------------------------------------------------------
# 2. Cobra Mace: Dampened attacks instead of poison
# --------------------------------------------------------------------------
MACE = 'wh2_main_anc_weapon_cobra_mace_of_mazdamundi'
POISON = 'wh_main_effect_character_stat_enable_poison_attacks'
DAMPEN = 'wh2_dlc16_effect_character_stat_enable_dampening_attacks'
poison_row = one('ancillary_to_effects_tables', ancillary=MACE, effect=POISON)
assert poison_row['value'] == 1.0, poison_row
assert not [r for r in table(db, 'ancillary_to_effects_tables') if r['ancillary'] == MACE and r['effect'] == DAMPEN]
template = one('ancillary_to_effects_tables', ancillary='wh2_main_anc_talisman_talisman_of_saphery', effect=DAMPEN)
add('ancillary_to_effects_tables', **dict(poison_row, value=0.0))
add('ancillary_to_effects_tables', **dict(template, ancillary=MACE))
STEAL = 'wh_main_effect_character_mod_ancillary_steal'
steal_row = one('ancillary_to_effects_tables', ancillary=MACE, effect=STEAL)
assert steal_row['value'] == 50.0, steal_row
add('ancillary_to_effects_tables', **dict(steal_row, value=25.0))

# --------------------------------------------------------------------------
# 3. Faction effect: Slann-led armies upkeep -20% instead of Star Chamber cost -40%
# --------------------------------------------------------------------------
STAR_CHAMBER = 'wh2_main_effect_building_construction_cost_mod_lzd_starchamber'
OLDBLOOD_UPKEEP = 'wh3_main_effect_upkeep_lzd_old_blood_armies'   # Kroq-Gar's
SLANN_UPKEEP = 'lizardmen_hexoatl_effect_upkeep_slann_armies'
one('effect_bundles_to_effects_junctions_tables', effect_bundle_key=MAZDA_BUNDLE, effect_key=STAR_CHAMBER)  # not copied
kroq_row = one('effect_bundles_to_effects_junctions_tables', effect_bundle_key='wh2_main_lord_trait_lzd_kroq_gar',
               effect_key=OLDBLOOD_UPKEEP)
add('effects_tables', **dict(one('effects_tables', effect=OLDBLOOD_UPKEEP), effect=SLANN_UPKEEP))
slann = sorted(r['key'] for r in table(db, 'agent_subtypes_tables')
               if 'slann_mage_priest' in r['key'] or r['key'] == 'wh2_main_lzd_lord_mazdamundi')
assert len(slann) == 19 and 'wh2_main_lzd_lord_mazdamundi' in slann, slann
for st in slann:
    add('effect_bonus_value_agent_subtype_junctions_tables', bonus_value_id='upkeep_mod', effect=SLANN_UPKEEP, subtype=st)
add('effect_bundles_to_effects_junctions_tables',
    **dict(kroq_row, effect_bundle_key=NEW_BUNDLE, effect_key=SLANN_UPKEEP, value=-20.0))
loc[f'effects_description_{SLANN_UPKEEP}'] = 'Upkeep: %+n% for armies led by Slann Mage-Priests'

# --------------------------------------------------------------------------
# 4. Lord effect: Temple Guard Barrier in his army instead of Temple Guard upkeep
# --------------------------------------------------------------------------
INNATE = 'wh2_main_skill_innate_lzd_mazdamundi_venerated'
TG_UPKEEP = 'wh2_main_effect_upkeep_reduction_lzd_temple_guard'
SAURUS_BARRIER = 'wh3_dlc29_effect_barrier_strength_saurus'
TG_BARRIER = 'lizardmen_hexoatl_effect_barrier_temple_guard'
NEW_INNATE = 'lizardmen_hexoatl_skill_innate_mazdamundi'
INNATE_NODE = 'wh2_main_skill_node_lzd_mazdamundi_innate_01'
tg_row = one('character_skill_level_to_effects_junctions_tables', character_skill_key=INNATE, effect_key=TG_UPKEEP)
assert tg_row['value'] == -30.0, tg_row
vanilla_skill = one('character_skills_tables', key=INNATE)
add('character_skills_tables', **dict(vanilla_skill, key=NEW_INNATE))
loc[f'character_skills_localised_name_{NEW_INNATE}'] = vanilla_skill['localised_name']
loc[f'character_skills_localised_description_{NEW_INNATE}'] = vanilla_skill['localised_description']
add('character_skill_nodes_tables', **dict(one('character_skill_nodes_tables', key=INNATE_NODE, character_skill_key=INNATE),
                                           character_skill_key=NEW_INNATE))
innate_rows = [r for r in table(db, 'character_skill_level_to_effects_junctions_tables') if r['character_skill_key'] == INNATE]
assert len(innate_rows) == 4, innate_rows
# v2 (author 2026-12-20): spell range +50% -> +25% (same effect, it lists his own spells) plus spell cooldown -15%
# (CA's "Cooldown: to all spells", same scope); enemy miscast +25% -> Winds of Magic cost +15% for enemy spells (CA's
# effect, same enemy-army scope as the miscast row; CA uses +15 with it on skills). Winds of Magic chance as CA's.
RANGE = 'wh3_main_effect_targeting_range_mazdamundi'
MISCAST = 'wh3_main_effect_force_stat_miscast_enemy'
COOLDOWN = 'wh2_dlc12_effect_magic_cooldown_all_lores'
ENEMY_WOM_COST = 'wh2_dlc16_effect_magic_cost_all_lores_enemy'
for r in innate_rows:
    if r['effect_key'] == TG_UPKEEP:
        continue
    elif r['effect_key'] == RANGE:
        assert r['value'] == 50.0, r
        add('character_skill_level_to_effects_junctions_tables', **dict(r, character_skill_key=NEW_INNATE, value=25.0))
        one('effects_tables', effect=COOLDOWN)
        add('character_skill_level_to_effects_junctions_tables',
            **dict(r, character_skill_key=NEW_INNATE, effect_key=COOLDOWN, value=-15.0))
    elif r['effect_key'] == MISCAST:
        assert r['value'] == 25.0, r
        one('effects_tables', effect=ENEMY_WOM_COST)
        add('character_skill_level_to_effects_junctions_tables',
            **dict(r, character_skill_key=NEW_INNATE, effect_key=ENEMY_WOM_COST, value=15.0))
    else:
        add('character_skill_level_to_effects_junctions_tables', **dict(r, character_skill_key=NEW_INNATE))
assert any(r['unit_set'] == 'lzd_templeguard' for r in table(db, 'unit_set_to_unit_junctions_tables'))
add('effects_tables', **dict(one('effects_tables', effect=SAURUS_BARRIER), effect=TG_BARRIER))
add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id='battle_barrier_health', effect=TG_BARRIER,
    unit_set='lzd_templeguard')
add('character_skill_level_to_effects_junctions_tables',
    **dict(tg_row, character_skill_key=NEW_INNATE, effect_key=TG_BARRIER, value=1000.0))
loc[f'effects_description_{TG_BARRIER}'] = 'Barrier hit points: %+n for Temple Guard units'

# --------------------------------------------------------------------------
# 5. Slann Channelling: force bundle (applied by the script) + faction-screen line, instead of Rite cost -30%
# --------------------------------------------------------------------------
RITE = 'wh2_main_effect_lzd_rite_cost_mod'
SLANN_CHANNEL_BUNDLE = 'lizardmen_hexoatl_slann_channelling'      # key must match the script
SLANN_CHANNEL_BUNDLE_MAZDA = 'lizardmen_hexoatl_slann_channelling_mazdamundi'  # v4, key must match the script
SLANN_CHANNEL_TEXT = 'lizardmen_hexoatl_effect_slann_channelling_dummy'
rite_row = one('effect_bundles_to_effects_junctions_tables', effect_bundle_key=MAZDA_BUNDLE, effect_key=RITE)  # not copied

stance_bundle = one('effect_bundles_tables', key='wh_main_bundle_stance_army_channelling')
SLANN_WOM, SLANN_CORRUPTION, SLANN_WEB = 10, -1, 1     # also written into the stance tooltip text below
SLANN_WEB_MAZDA = 2                                    # v4: Mazdamundi himself
for bundle_key, web, desc in (
        (SLANN_CHANNEL_BUNDLE, SLANN_WEB,
         'The Slann Mage-Priest draws the Winds of Magic through the Geomantic Web, purging the taint of corruption '
         'from the land as the Great Plan demands.'),
        (SLANN_CHANNEL_BUNDLE_MAZDA, SLANN_WEB_MAZDA,
         'Lord Mazdamundi, eldest of the living Slann, bends the Geomantic Web to his will as no other Mage-Priest '
         'can, purging the taint of corruption from the land as the Great Plan demands.')):
    add('effect_bundles_tables', **dict(stance_bundle, key=bundle_key, localised_title='', localised_description=''))
    for effect, scope, value in (
            ('wh3_main_effect_winds_of_magic_channelling_stance', 'force_to_force_own', float(SLANN_WOM)),
            ('wh3_main_effect_corruption_reduction_characters', 'force_to_province_any', float(SLANN_CORRUPTION)),
            ('wh2_main_effect_geomancy_building_dummy', 'force_to_province_own', float(web))):
        one('effects_tables', effect=effect)
        add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=bundle_key, effect_key=effect,
            effect_scope=scope, value=value, advancement_stage='start_turn_completed')
    loc[f'effect_bundles_localised_title_{bundle_key}'] = 'Slann Channelling'
    loc[f'effect_bundles_localised_description_{bundle_key}'] = desc

add('effects_tables', **dict(one('effects_tables', effect='wh3_main_effect_kroqgar_saurus_building_effects_dummy'),
                             effect=SLANN_CHANNEL_TEXT, icon='geomantic_web.png', icon_negative='geomantic_web.png'))
add('effect_bundles_to_effects_junctions_tables',
    **dict(rite_row, effect_bundle_key=NEW_BUNDLE, effect_key=SLANN_CHANNEL_TEXT, value=1.0))
loc[f'effects_description_{SLANN_CHANNEL_TEXT}'] = (
    'Armies led by Slann Mage-Priests in the Channelling stance gather more Winds of Magic, cleanse corruption and '
    f'strengthen the Geomantic Web in their province (+{SLANN_WEB}, or +{SLANN_WEB_MAZDA} when Lord Mazdamundi '
    'channels himself)')

# Hexoatl's own Channelling stance: the vanilla stance + a text line on the Slann bonus.
CHANNELLING = 'MILITARY_FORCE_ACTIVE_STANCE_TYPE_CHANNELING'
VANILLA_CHANNEL = 'wh_main_bundle_stance_army_channelling'
HEXOATL_CHANNEL = 'lizardmen_hexoatl_bundle_stance_channelling'
HEXOATL = 'wh2_main_lzd_hexoatl'
SLANN_STANCE_TEXT = 'lizardmen_hexoatl_effect_stance_slann_dummy'
generic = [r for r in table(db, 'campaign_stance_effects_junctions_tables')
           if r['stance'] == CHANNELLING and not (r['culture'] or r['subculture'] or r['faction'])]
assert len(generic) == 1 and generic[0]['effect_bundle'] == VANILLA_CHANNEL, generic
assert not [r for r in table(db, 'campaign_stance_effects_junctions_tables')
            if r['stance'] == CHANNELLING and 'lzd' in (r['culture'] + r['subculture'] + r['faction'])]
add('effect_bundles_tables', **dict(stance_bundle, key=HEXOATL_CHANNEL))
loc[f'effect_bundles_localised_title_{HEXOATL_CHANNEL}'] = stance_bundle['localised_title']
loc[f'effect_bundles_localised_description_{HEXOATL_CHANNEL}'] = stance_bundle['localised_description']
# v3 (author 2026-12-20): the stance's Winds of Magic line names the Slann bonus too. It is an own copy of CA's
# effect (same pooled-resource factor junction) with its own text; the other vanilla lines are copied as they are.
WOM = 'wh3_main_effect_winds_of_magic_channelling_stance'
HEXOATL_WOM = 'lizardmen_hexoatl_effect_winds_of_magic_channelling_stance'
wom_factor = [r for r in table(db, 'effect_bonus_value_pooled_resource_factor_junctions_tables') if r['effect'] == WOM]
assert len(wom_factor) == 1, wom_factor
add('effects_tables', **dict(one('effects_tables', effect=WOM), effect=HEXOATL_WOM))
add('effect_bonus_value_pooled_resource_factor_junctions_tables', **dict(wom_factor[0], effect=HEXOATL_WOM))
loc[f'effects_description_{HEXOATL_WOM}'] = (
    f'Winds of Magic power reserve: %+n per turn (+{SLANN_WOM} more when led by a Slann Mage-Priest)')
for r in table(db, 'effect_bundles_to_effects_junctions_tables'):
    if r['effect_bundle_key'] == VANILLA_CHANNEL:
        add('effect_bundles_to_effects_junctions_tables',
            **dict(r, effect_bundle_key=HEXOATL_CHANNEL, effect_key=HEXOATL_WOM if r['effect_key'] == WOM else r['effect_key']))
add('effects_tables', **dict(one('effects_tables', effect='wh3_main_effect_kroqgar_saurus_building_effects_dummy'),
                             effect=SLANN_STANCE_TEXT, icon='geomantic_web.png', icon_negative='geomantic_web.png'))
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=HEXOATL_CHANNEL, effect_key=SLANN_STANCE_TEXT,
    effect_scope='force_to_force_own', value=1.0, advancement_stage='start_turn_completed')
loc[f'effects_description_{SLANN_STANCE_TEXT}'] = (
    f'When led by a Slann Mage-Priest: Geomantic Web strength +{SLANN_WEB} (+{SLANN_WEB_MAZDA} for Lord Mazdamundi) '
    f'and corruption {SLANN_CORRUPTION} in this province')
add('campaign_stance_effects_junctions_tables', **dict(generic[0], effect_bundle=HEXOATL_CHANNEL, faction=HEXOATL))

# --------------------------------------------------------------------------
# 7. Faction effect (author 2026-12-20): Slann Mage-Priests' spell targeting range +25%
# --------------------------------------------------------------------------
# Data can't limit a faction effect to one kind of lord, so the script (lizardmen_hexoatl.lua) puts the character
# bundle SLANN_RANGE_BUNDLE on every Hexoatl Slann Mage-Priest. Mazdamundi is left out: his own innate has the range.
# The effect is CA's "Targeting range: for spells" (special ability group junctions, all lores). A text line on the
# faction bundle shows it on the faction screen.
SLANN_RANGE = 25.0
SPELL_RANGE = 'wh3_main_effect_spell_targeting_range_all'
SLANN_RANGE_BUNDLE = 'lizardmen_hexoatl_slann_spell_range'          # key must match the script
SLANN_RANGE_TEXT = 'lizardmen_hexoatl_effect_slann_spell_range_dummy'
one('effects_tables', effect=SPELL_RANGE)
add('effect_bundles_tables', **dict(vanilla_bundle, key=SLANN_RANGE_BUNDLE, localised_title='', localised_description='',
                                    bundle_target='character'))
loc[f'effect_bundles_localised_title_{SLANN_RANGE_BUNDLE}'] = 'Mage-Priests of Hexoatl'
loc[f'effect_bundles_localised_description_{SLANN_RANGE_BUNDLE}'] = (
    'Under the guidance of Lord Mazdamundi, the Slann of Hexoatl reach further across the battlefield with their '
    'spells.')
add('effect_bundles_to_effects_junctions_tables', effect_bundle_key=SLANN_RANGE_BUNDLE, effect_key=SPELL_RANGE,
    effect_scope='character_to_character_own', value=SLANN_RANGE, advancement_stage='start_turn_completed')
add('effects_tables', **dict(one('effects_tables', effect=SPELL_RANGE), effect=SLANN_RANGE_TEXT))
add('effect_bundles_to_effects_junctions_tables',
    **dict(rite_row, effect_bundle_key=NEW_BUNDLE, effect_key=SLANN_RANGE_TEXT, value=SLANN_RANGE))
loc[f'effects_description_{SLANN_RANGE_TEXT}'] = 'Targeting range: %+n% for spells of Slann Mage-Priests'

# --------------------------------------------------------------------------
# 8. Hexoatl's own rites (v3, author 2026-12-20): Rite of Tepok replaces the Rite of Sotek
# --------------------------------------------------------------------------
# Each Lizardmen faction gets its rites from a campaign group whose member row names it. Hexoatl's member row
# (wh2_ritual_main_lzd_hexoatl, keyed on id) is overridden to point at an own group: the vanilla group's rites
# with Sotek swapped for the new rite (the only vanilla row touched; the other Lizardmen keep Sotek). v1/v2 (Sotek
# duration -5, then Sotek locked; Awakening cooldown -5) are gone: neither the effects nor their text lines remain.
# The Rite of Tepok: 5 turns of sight over every jungle region of Lustria and the Southlands. Data gives the rite,
# its cost and a faction bundle with a text-only line; the script (lizardmen_hexoatl.lua) reveals the regions while
# the bundle is active (make_region_visible_in_shroud each round, as CA's Bloodgrounds do) and keeps the rite
# locked for a human Hexoatl until it owns a Scrying Pool (CA's "Rite unlocked" message on unlock).
import pickle
loc_vanilla = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loc_en.pkl'), 'rb'))
VANILLA_RITE_GROUP = 'wh2_main_ritual_lzd'
HEX_RITE_GROUP = 'lizardmen_hexoatl_rites'
HEX_RITE_MEMBER = 'wh2_ritual_main_lzd_hexoatl'
SOTEK = 'wh2_main_ritual_lzd_sotek'
TEPOK = 'lizardmen_hexoatl_ritual_tepok'          # key must match the script
TEPOK_BUNDLE = 'lizardmen_hexoatl_ritual_tepok'   # key must match the script
TEPOK_TURNS = 5
TEPOK_COOLDOWN = 20
TEPOK_COST = 3000                                  # gold (Ferocity 2000, Sotek 6000)
SCRYING_CHAIN = 'wh2_main_lzd_scrying'             # Scrying Pool (one level); the script checks the chain

assert one('campaign_group_members_tables', id=HEX_RITE_MEMBER)['group'] == VANILLA_RITE_GROUP
assert one('building_chains_tables', key=SCRYING_CHAIN)
add('campaign_groups_tables', id=HEX_RITE_GROUP)
add('campaign_group_members_tables', **dict(one('campaign_group_members_tables', id=HEX_RITE_MEMBER), group=HEX_RITE_GROUP))
group_rites = [r for r in table(db, 'campaign_group_rituals_tables') if r['campaign_group'] == VANILLA_RITE_GROUP]
assert SOTEK in [r['ritual'] for r in group_rites], group_rites
for gr in group_rites:
    ritual = TEPOK if gr['ritual'] == SOTEK else gr['ritual']
    add('campaign_group_rituals_tables', **dict(gr, campaign_group=HEX_RITE_GROUP, ritual=ritual))
    unlock = loc_vanilla.get(f"campaign_group_rituals_unlock_text_{VANILLA_RITE_GROUP}{gr['ritual']}")
    if unlock is not None and ritual != TEPOK:
        loc[f'campaign_group_rituals_unlock_text_{HEX_RITE_GROUP}{ritual}'] = unlock
loc[f'campaign_group_rituals_unlock_text_{HEX_RITE_GROUP}{TEPOK}'] = (
    '[[col:red]]This rite will unlock after constructing a {{tr:building_culture_variants_name_wh2_main_lzd_scrying_1}}.'
    '[[/col]]')

# The rite: Sotek's row (category, global cooldown) with its own payload, cost, cooldown and icon.
sotek = one('rituals_tables', key=SOTEK)
add('rituals_tables', **dict(sotek, key=TEPOK, completion_payload=TEPOK, expended_resources=TEPOK,
                             cooldown_time=TEPOK_COOLDOWN, icon='UI\\skins\\warhammer2\\rites_liz_mastery.png'))
add('ritual_payloads_tables', **dict(one('ritual_payloads_tables', key=SOTEK), key=TEPOK))
add('resource_costs_tables', **dict(one('resource_costs_tables', id=SOTEK), id=TEPOK, treasury_cost=-TEPOK_COST))
for r in table(db, 'effect_bonus_value_ritual_junctions_tables'):   # general Lizardmen rite cost reductions
    if r['ritual'] == SOTEK and r['effect'] == 'wh2_main_effect_lzd_rite_cost_mod':
        add('effect_bonus_value_ritual_junctions_tables', **dict(r, ritual=TEPOK))
loc[f'rituals_display_name_{TEPOK}'] = 'Rite of Tepok'
TEPOK_LORE = ("Gazing into the still waters of the Scrying Pools, the Mage-Priests of Hexoatl send their minds along "
              "the Geomantic Web, and Tepok, the Feathered Serpent, lends them his far sight. For a time no jungle of "
              "Lustria or the Southlands can hide the warm-blooded from the Great Plan.")
loc[f'rituals_description_{TEPOK}'] = TEPOK_LORE
# "Rite Unlocked" popup body (author 2026-12-21: it was empty). CA's show_rite_unlocked_event (wh2_campaign_rites.lua)
# reads event_feed_..._rite_unlocked_secondary_detail_<rite>; same fix as the Cult of Pleasure's rite (build_cult.py).
loc['event_feed_strings_text_wh2_event_feed_string_scripted_event_rite_unlocked_secondary_detail_' + TEPOK] = (
    "The waters of the new Scrying Pool lie still as obsidian, and in their depths the Mage-Priests see the stars "
    "wheel as they did when the Old Ones walked the world. Lord Mazdamundi has decreed that the eyes of Tepok shall "
    "open over the jungles once more, so that no ratman burrow and no warm-blooded host escapes the Great Plan.\n\n"
    + TEPOK_LORE + "\n\n{{tr:event_feed_rite_unlocked_instructions}}")

# The payload: a faction bundle for TEPOK_TURNS turns with one text-only line (copy of CA's Wood Elf
# "line of sight over all Magical Forest regions" effect row; no bonus value).
add('effect_bundles_tables', **dict(one('effect_bundles_tables', key=SOTEK), key=TEPOK_BUNDLE,
                                    localised_title='Rite of Tepok', localised_description=''))
loc[f'effect_bundles_localised_title_{TEPOK_BUNDLE}'] = 'Rite of Tepok'
loc[f'effect_bundles_localised_description_{TEPOK_BUNDLE}'] = TEPOK_LORE
add('ritual_payload_effect_bundles_tables', effect_bundle=TEPOK_BUNDLE, payload=TEPOK, duration=TEPOK_TURNS,
    scale_effects_by_ritual_uses=0.0)
TEPOK_VISION = 'lizardmen_hexoatl_effect_tepok_vision'
add('effects_tables', **dict(one('effects_tables', effect='wh2_dlc16_effect_provides_vision_on_all_glade_regions'),
                             effect=TEPOK_VISION))
add('effect_bundles_to_effects_junctions_tables',
    **dict(rite_row, effect_bundle_key=TEPOK_BUNDLE, effect_key=TEPOK_VISION, effect_scope='faction_to_faction_own_unseen',
           value=1.0))
loc[f'effects_description_{TEPOK_VISION}'] = 'Provides line of sight over every jungle region of Lustria and the Southlands'
# v2 (author 2026-12-20: Skaven settlements revealed for what they are; enemy armies fully revealed). No script call
# or data lifts the "ruin" disguise of a Skaven settlement (only a Hero's Scout Settlement action or an attempt to
# colonise does, engine side). What the script can do: reveal Skaven Under-Cities (cm:foreign_slot_set_reveal_to_faction,
# as CA's Vermintide) every round, and when the rite is performed put a located event message on every Skaven-held
# settlement in the area (clicking it moves the camera there). Armies inside visible regions show their units as for
# any army in sight; armies hidden in Ambush stance stay hidden (no API found).
TEPOK_SKAVEN = 'lizardmen_hexoatl_effect_tepok_skaven'
add('effects_tables', **dict(one('effects_tables', effect='wh2_dlc16_effect_provides_vision_on_all_glade_regions'),
                             effect=TEPOK_SKAVEN))
add('effect_bundles_to_effects_junctions_tables',
    **dict(rite_row, effect_bundle_key=TEPOK_BUNDLE, effect_key=TEPOK_SKAVEN, effect_scope='faction_to_faction_own_unseen',
           value=1.0))
loc[f'effects_description_{TEPOK_SKAVEN}'] = ('Reveals Skaven Under-Cities and marks every Skaven settlement in these '
                                              'jungles, whatever ruin it hides behind')
TMSG = 'campaign_localised_strings_string_lizardmen_hexoatl_tepok_skaven_'       # prefix must match the script
loc[TMSG + 'title'] = 'Rite of Tepok'
loc[TMSG + 'primary'] = 'Skaven lair revealed'
loc[TMSG + 'secondary'] = ("Tepok's far sight pierces the ratmen's deceit: what passes for an abandoned ruin here is a "
                           "Skaven settlement. The map may still show a ruin, but the Scrying Pools are not deceived.")
# Event group as Lizardmen_Geomancy_MOD's reminder (list-only located message), with CA's Skaven picture from the
# vanilla "hidden settlement exposed" event. TEPOK_MSG_INDEX must match the script.
TEPOK_MSG_GROUP = 'lizardmen_hexoatl_event_feed_tepok_skaven'
TEPOK_MSG_INDEX = 47852
assert TEPOK_MSG_INDEX not in {r['value'] for r in table(db, 'campaign_group_member_criteria_values_tables')}
add('campaign_groups_tables', id=TEPOK_MSG_GROUP)
add('campaign_group_members_tables', group=TEPOK_MSG_GROUP, id=TEPOK_MSG_GROUP, priority=0.0)
add('campaign_group_member_criteria_values_tables', member=TEPOK_MSG_GROUP, value=TEPOK_MSG_INDEX)
msg_template = one('event_feed_message_events_tables', event='scripted_persistent_located_event',
                   group='wh3_dlc29_event_feed_scripted_glottkin_garden_plague_spawned')
assert msg_template['instant_open'] is False, msg_template
skaven_image = one('event_feed_message_events_tables', event='hidden_settlement_exposed')['image']
add('event_feed_message_events_tables', **dict(msg_template, group=TEPOK_MSG_GROUP, image=skaven_image))

# Faction screen: one text-only line (red Sotek line and Awakening line of v1/v2 removed).
TEPOK_TEXT = 'lizardmen_hexoatl_effect_rite_tepok'
add('effects_tables', **dict(one('effects_tables', effect='wh3_dlc29_effect_lzd_ritual_cooldown_reduction_rite_of_sotek'),
                             effect=TEPOK_TEXT, is_positive_value_good=True))
add('effect_bundles_to_effects_junctions_tables',
    **dict(rite_row, effect_bundle_key=NEW_BUNDLE, effect_key=TEPOK_TEXT, effect_scope='faction_to_faction_own_unseen',
           value=1.0))
loc[f'effects_description_{TEPOK_TEXT}'] = (
    'The {{tr:rituals_display_name_wh2_main_ritual_lzd_sotek}} is replaced by the Rite of Tepok: line of sight over the '
    'jungles of Lustria and the Southlands, and their Skaven unmasked (unlocked by a '
    '{{tr:building_culture_variants_name_wh2_main_lzd_scrying_1}})')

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
print('hexoatl data:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
