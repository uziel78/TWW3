"""The Royal Hydra (author 2026-12-06): a War Hydra clone for every Dark Elf faction, built into Druchii_Units_MOD.

  Name       Royal Hydra (own unit, land unit, battle entity, variant, weapon, breath ability; same model and card)
  Size       model scale +20% (variant 1.2 -> 1.44; +5% at first, too hard to see); body radius and height +20%
             (collision and missile hitbox); mass +50% (5000 -> 7500)
  Health     +10% (10,400 -> 11,440: land unit bonus hit points)
  Damage     +5% melee (own weapon copy: base and armour-piercing) and +5% Fiery Breath (own ability copy with its own
             projectile and explosion, base and armour-piercing)
  Armour     +20 (wh2_main_body_60 -> wh2_main_body_80)
  Cap        main_units campaign_cap 0 = locked; Pit-Blooded (wh2_main_tech_def_3_2_1, the vanilla key the tech tree keeps)
             adds a unit_cap effect of 3, faction-wide (CA's tech pattern: wh3_dlc25_tech_emp_state_troops_1)
  Recruited  where Black Dragons are: Dragon Hatchery (wh2_main_def_beasts_3) and the Black Arks' Dragon Towers
             (wh2_main_horde_def_beasts_3, wh3_main_horde_def_lokhir_beasts_3); the Cult's Preyton's Pen is added by
             build_cult.py (the Cult's copy of the Hatchery, Black Dragon swapped for the Preyton)
  Bonuses    joins every vanilla unit set and unit-record effect of the War Hydra (skills, techs, items: def_beasts,
             def_hydra, def_monsters, ...); sets by caste/class reach it on their own. Druchii packs with their own
             War Hydra rows add the Royal Hydra themselves (Cult roster and Preyton's Pen in build_cult.py, Names of
             Power beasts in cult_names_of_power.py), so those packs now need this pack enabled.
  Rosters    wh2_main_def (every Dark Elf faction) and wh3_main_def_morathi (the Cult's rebels; the Cult's own roster
             comes from build_cult.py). Rogue armies, mercenary pools, rites and garrisons keep the plain War Hydra.
  Cost       +25% (author 2026-12-06): recruitment 1600 -> 2000, upkeep 400 -> 500; custom battles 1550 -> 1938
No ownership rows (crash, see cult_unit_copies.py).
"""
import zlib

SRC_UNIT = 'wh2_main_def_mon_war_hydra'
SRC_LAND = 'wh2_main_def_mon_war_hydra_0'
UNIT = 'druchii_units_def_mon_royal_hydra'
LAND = 'druchii_units_def_mon_royal_hydra_0'
ENTITY = 'druchii_units_def_monster_royal_hydra'
WEAPON = 'druchii_units_def_royal_hydra'
VARIANT = 'druchii_units_def_mon_royal_hydra'
SRC_BREATH = 'wh2_main_unit_abilities_fiery_breath'
BREATH = 'druchii_units_royal_hydra_fiery_breath'
PROJECTILE = 'druchii_units_def_royal_hydra_breath'
EXPLOSION = 'druchii_units_def_royal_hydra_explosion'
CAP_EFFECT = 'druchii_units_effect_unit_cap_royal_hydra'
PIT_BLOODED = 'wh2_main_tech_def_3_2_1'
CAP = 3
MASS = 50                       # % heavier than the War Hydra (author 2026-12-06: 5000 -> 7500)
SIZE = 20                       # % bigger: model scale and body (author 2026-12-06: 5% was hard to see)
COST = 1.25                     # recruitment cost, upkeep, custom-battle and battle-currency cost +25% (author 2026-12-06)
BUILDINGS = ['wh2_main_def_beasts_3', 'wh2_main_horde_def_beasts_3', 'wh3_main_horde_def_lokhir_beasts_3']
GROUPS = ['wh2_main_def', 'wh3_main_def_morathi']
NAME = 'Royal Hydra'

# Tables of the War Hydra's own definition rows: column holding the unit key, and the copy's key.
PER_UNIT = {
    'ui_unit_bullet_point_unit_overrides_tables': 'unit_key',
    'campaign_map_attrition_unit_immunities_tables': 'unit',
    'unit_banner_unit_height_offsets_tables': 'unit_record',
    'battle_currency_units_cost_values_tables': 'item_type',
    'cdir_military_generator_unit_qualities_tables': 'unit_key',   # missing ones closed the game (Cult copies)
    'units_custom_battle_permissions_tables': 'unit',
}


def pct(v, p):
    return round(v * (1 + p / 100.0), 3)


def add_royal_hydra(add, loc, loc_vanilla, db, table):
    one = lambda t, col, key: next(r for r in table(db, t) if r[col] == key)
    mu = one('main_units_tables', 'unit', SRC_UNIT)
    lu = one('land_units_tables', 'key', SRC_LAND)
    assert mu['land_unit'] == SRC_LAND and mu['campaign_cap'] == -1, mu
    assert lu['armour'] == 'wh2_main_body_60' and not lu['primary_missile_weapon'], lu

    # Battle entity: +5% body
    be = one('battle_entities_tables', 'key', lu['man_entity'])
    add('battle_entities_tables', **dict(be, key=ENTITY, radius=pct(be['radius'], SIZE), height=pct(be['height'], SIZE),
                                         mass=pct(be['mass'], MASS)))
    # Melee weapon: +5%
    mw = one('melee_weapons_tables', 'key', lu['primary_melee_weapon'])
    add('melee_weapons_tables', **dict(mw, key=WEAPON, damage=round(mw['damage'] * 1.05), ap_damage=round(mw['ap_damage'] * 1.05)))
    # Land unit: armour +20, health +10%
    total = be['hit_points'] + lu['bonus_hit_points']
    add('land_units_tables', **dict(lu, key=LAND, man_entity=ENTITY, primary_melee_weapon=WEAPON, armour='wh2_main_body_80',
                                    bonus_hit_points=round(total * 1.10) - be['hit_points']))
    assert any(r['key'] == 'wh2_main_body_80' for r in table(db, 'unit_armour_types_tables'))
    # Main unit: capped at 0 until Pit-Blooded
    add('main_units_tables', **dict(mu, unit=UNIT, land_unit=LAND, campaign_cap=0, in_encyclopedia=False,
                                    recruitment_cost=round(mu['recruitment_cost'] * COST), upkeep_cost=round(mu['upkeep_cost'] * COST),
                                    multiplayer_cost=round(mu['multiplayer_cost'] * COST)))
    # Model: +5% scale
    uv = one('unit_variants_tables', 'unit', SRC_LAND)
    va = one('variants_tables', 'variant_name', uv['variant'])
    add('variants_tables', **dict(va, variant_name=VARIANT, scale=pct(va['scale'], SIZE)))
    add('unit_variants_tables', **dict(uv, name=VARIANT, unit=LAND, variant=VARIANT))

    # Fiery Breath copy: +5% projectile and explosion damage
    pr = one('projectiles_tables', 'key', one('unit_special_abilities_tables', 'key', SRC_BREATH)['activated_projectile'])
    ex = one('projectiles_explosions_tables', 'key', pr['explosion_type'])
    add('projectiles_explosions_tables', **dict(ex, key=EXPLOSION, detonation_damage=pct(ex['detonation_damage'], 5),
                                                detonation_damage_ap=pct(ex['detonation_damage_ap'], 5)))
    add('projectiles_tables', **dict(pr, key=PROJECTILE, explosion_type=EXPLOSION, damage=round(pr['damage'] * 1.05),
                                     ap_damage=round(pr['ap_damage'] * 1.05)))
    usa = one('unit_special_abilities_tables', 'key', SRC_BREATH)
    uids = {r['unique_id'] for r in table(db, 'unit_special_abilities_tables')}
    uid = zlib.crc32(BREATH.encode()) & 0x7fffffff
    while uid in uids:
        uid += 1
    add('unit_abilities_tables', **dict(one('unit_abilities_tables', 'key', SRC_BREATH), key=BREATH))
    add('unit_special_abilities_tables', **dict(usa, key=BREATH, unique_id=uid, activated_projectile=PROJECTILE))
    for t, col in (('special_ability_to_invalid_usage_flags_tables', 'special_ability'),
                   ('special_ability_to_auto_deactivate_flags_tables', 'special_ability'),
                   ('special_ability_to_special_ability_phase_junctions_tables', 'special_ability'),
                   ('unit_abilities_to_additional_ui_effects_juncs_tables', 'ability')):
        for r in table(db, t):
            if r[col] == SRC_BREATH:
                add(t, **dict(r, **{col: BREATH}))
    assert not [r for r in table(db, 'effect_bonus_value_unit_ability_junctions_tables') if r['unit_ability'] == SRC_BREATH]
    for f in ('onscreen_name', 'tooltip_text'):
        if f'unit_abilities_{f}_{SRC_BREATH}' in loc_vanilla:
            loc[f'unit_abilities_{f}_{BREATH}'] = loc_vanilla[f'unit_abilities_{f}_{SRC_BREATH}']
    for r in table(db, 'land_units_to_unit_abilites_junctions_tables'):
        if r['land_unit'] == SRC_LAND:
            add('land_units_to_unit_abilites_junctions_tables',
                **dict(r, land_unit=LAND, ability=BREATH if r['ability'] == SRC_BREATH else r['ability']))
    for r in table(db, 'land_units_to_battle_personalities_junctions_tables'):
        if r['land_unit'] == SRC_LAND:
            add('land_units_to_battle_personalities_junctions_tables', **dict(r, land_unit=LAND))

    # Other definition rows
    for t, col in PER_UNIT.items():
        for r in table(db, t):
            if r[col] == SRC_UNIT:
                row = dict(r, **{col: UNIT})
                if t == 'battle_currency_units_cost_values_tables':
                    row['cost_value'] = round(r['cost_value'] * COST, 1)
                add(t, **row)
    loc[f'land_units_onscreen_name_{LAND}'] = NAME
    if f'land_units_concealed_name_{SRC_LAND}' in loc_vanilla:
        loc[f'land_units_concealed_name_{LAND}'] = loc_vanilla[f'land_units_concealed_name_{SRC_LAND}']

    # Bonuses: every unit set and unit-record effect of the War Hydra
    sets = 0
    for r in table(db, 'unit_set_to_unit_junctions_tables'):
        if r['unit_record'] == SRC_UNIT:
            add('unit_set_to_unit_junctions_tables', **dict(r, unit_record=UNIT))
            sets += 1
    for r in table(db, 'effect_bonus_value_unit_record_junctions_tables'):
        if r['unit_record_key'] == SRC_UNIT and r['bonus_value_id'] != 'unit_cap':
            add('effect_bonus_value_unit_record_junctions_tables', **dict(r, unit_record_key=UNIT))

    # Cap from Pit-Blooded
    assert any(r['key'] == PIT_BLOODED for r in table(db, 'technologies_tables'))
    add('effects_tables', effect=CAP_EFFECT, icon='unit_capacity.png', priority=5, icon_negative='unit_capacity.png',
        category='campaign', is_positive_value_good=True)
    loc[f'effects_description_{CAP_EFFECT}'] = 'Unit capacity: %+n\n' + NAME
    add('effect_bonus_value_unit_record_junctions_tables', bonus_value_id='unit_cap', effect=CAP_EFFECT, unit_record_key=UNIT)
    add('technology_effects_junction_tables', technology=PIT_BLOODED, effect=CAP_EFFECT,
        effect_scope='faction_to_faction_own_unseen', value=float(CAP))

    # Recruitment: the Black Dragon buildings; rosters
    taken = {r['key'] for r in table(db, 'building_units_allowed_tables')}
    for b in BUILDINGS:
        assert any(r['building'] == b and r['unit'] == 'wh2_main_def_mon_black_dragon'
                   for r in table(db, 'building_units_allowed_tables')), b
        k = zlib.crc32((b + UNIT).encode()) & 0x7fffffff
        while k in taken:
            k += 1
        taken.add(k)
        add('building_units_allowed_tables', building=b, unit=UNIT, XP=0, key=k, conditions=0, faction='', enabled=False)
    for g in GROUPS:
        add('units_to_groupings_military_permissions_tables', unit=UNIT, military_group=g)
    return {'unit': UNIT, 'unit sets': sets, 'buildings': len(BUILDINGS)}
