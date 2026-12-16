"""Cult-only Gates of Slaanesh and Favour of the Dark Prince, shared by Druchii_Cult-Characters_MOD
(build_cult_characters.py) and Druchii_Morathi_MOD (build_morathi.py). Both packs write identical rows,
so neither needs the other (same pattern as cult_army_skills.py).

Gates (author, 2026-11-29): CA's Gate of Slaanesh / Greater Gate of Slaanesh only recharge while the
caster is engaged in melee (special_ability_to_recharge_contexts: engaged_in_melee). That suits the
Slaanesh Cultist, but Morathi and the Sorceresses stay out of melee, so the countdown never started.
The Cult's copies have no recharge context: they count down from the start of the battle (initial
recharge 60 s / 120 s, as CA's). Same summons, uses, cooldowns, icons and UI lines. New abilities,
effects and skills; CA's Gate cooldown effect (dlc27) is linked to the copies as well.

Favour of the Dark Prince (author, 2026-11-29): replaces Ward of Khaine (missile resistance +10%) in
every Cult tree: physical resistance +10% instead.
"""
import zlib

GATE_SKILL = 'wh3_main_skill_sla_cultist_unique_gate_of_slaanesh'
GREATER_GATE_SKILL = 'wh3_main_skill_sla_cultist_unique_greater_gate_of_slaanesh'
GATE_SINGLE = 'druchii_cult_skill_gate_of_slaanesh_single'     # Sorceresses: one level, one use (key kept)
ABILITIES = {'wh3_main_character_abilities_gate_of_slaanesh': 'druchii_cult_character_abilities_gate_of_slaanesh',
             'wh3_main_character_abilities_greater_gate_of_slaanesh': 'druchii_cult_character_abilities_greater_gate_of_slaanesh'}
EFFECTS = {'wh3_main_effect_ability_enable_gate_of_slaanesh': 'druchii_cult_effect_ability_enable_gate_of_slaanesh',
           'wh3_main_effect_ability_uses_gate_of_slaanesh': 'druchii_cult_effect_ability_uses_gate_of_slaanesh',
           'wh3_main_effect_ability_enable_greater_gate_of_slaanesh': 'druchii_cult_effect_ability_enable_greater_gate_of_slaanesh'}
SKILLS = {GATE_SKILL: 'druchii_cult_skill_gate_of_slaanesh', GREATER_GATE_SKILL: 'druchii_cult_skill_greater_gate_of_slaanesh'}
TOOLTIPS = {
    'druchii_cult_character_abilities_gate_of_slaanesh':
        "The gate to the Dark Prince's realm is held open, and alluring Daemonettes surge through to have at the foe, "
        "as if starved of sustenance for an eternity.",
    'druchii_cult_character_abilities_greater_gate_of_slaanesh':
        'The gate is forced wide, and a Keeper of Secrets bounds through to savage the uncomprehending enemy.',
}
SKILL_TABLES = {'character_skills_tables': 'key', 'character_skill_level_details_tables': 'skill_key',
                'character_skill_level_to_effects_junctions_tables': 'character_skill_key',
                'character_skill_utilization_hints_junctions_tables': 'key'}

WARD = 'wh2_main_skill_def_generic_ward_of_khaine'
FAVOUR = 'druchii_cult_skill_def_favour_of_the_dark_prince'


def _rows(db, table, name, col, value):
    return [r for r in table(db, name) if r[col] == value]


def _copy_skill(add, loc, db, table, loc_vanilla, src, new, effect_map, levels=None):
    for t, col in SKILL_TABLES.items():
        for r in _rows(db, table, t, col, src):
            if levels is not None and 'level' in r and r['level'] not in levels:
                continue
            row = dict(r, **{col: new})
            if t == 'character_skill_level_to_effects_junctions_tables':
                row['effect_key'] = effect_map.get(r['effect_key'], r['effect_key'])
            add(t, **row)
    for kind in ('name', 'description'):
        loc[f'character_skills_localised_{kind}_{new}'] = loc_vanilla.get(f'character_skills_localised_{kind}_{src}', '')


def add_cult_gates(add, loc, db, table, loc_vanilla):
    """Defines the Cult's Gate abilities, effects and skills (+ GATE_SINGLE). Returns
    (skill map {CA skill: Cult skill}, ability map {CA ability: Cult ability})."""
    taken = {r['unique_id'] for r in table(db, 'unit_special_abilities_tables')}
    for old, new in ABILITIES.items():
        for r in _rows(db, table, 'unit_abilities_tables', 'key', old):
            add('unit_abilities_tables', **dict(r, key=new))
        for r in _rows(db, table, 'unit_special_abilities_tables', 'key', old):
            uid = zlib.crc32(new.encode()) & 0x7fffffff
            while uid in taken:
                uid = (uid + 1) & 0x7fffffff
            taken.add(uid)
            add('unit_special_abilities_tables', **dict(r, key=new, unique_id=uid))
        for r in _rows(db, table, 'unit_abilities_to_additional_ui_effects_juncs_tables', 'ability', old):
            add('unit_abilities_to_additional_ui_effects_juncs_tables', **dict(r, ability=new))
        for r in _rows(db, table, 'special_ability_to_invalid_target_flags_tables', 'special_ability', old):
            add('special_ability_to_invalid_target_flags_tables', **dict(r, special_ability=new))
        # No special_ability_to_recharge_contexts row: that's the fix.
        loc[f'unit_abilities_onscreen_name_{new}'] = loc_vanilla.get(f'unit_abilities_onscreen_name_{old}', '')
        loc[f'unit_abilities_tooltip_text_{new}'] = TOOLTIPS[new]
    effects = {r['effect']: r for r in table(db, 'effects_tables')}
    for old, new in EFFECTS.items():
        add('effects_tables', **dict(effects[old], effect=new))
        loc[f'effects_description_{new}'] = loc_vanilla.get(f'effects_description_{old}', '')
        for r in _rows(db, table, 'effect_bonus_value_unit_ability_junctions_tables', 'effect', old):
            add('effect_bonus_value_unit_ability_junctions_tables', **dict(r, effect=new, unit_ability=ABILITIES[r['unit_ability']]))
    # CA's Gate cooldown reduction (dlc27) works on the Cult's copies too.
    for r in _rows(db, table, 'effect_bonus_value_unit_ability_junctions_tables', 'effect', 'wh3_dlc27_effect_cooldown_mod_cultist_sla_gates'):
        add('effect_bonus_value_unit_ability_junctions_tables', **dict(r, unit_ability=ABILITIES[r['unit_ability']]))
    # Sorcerous Supremacy (the Cult's tech, 2026-12-16): +1 use of the Gate of Slaanesh. The effect row is in the
    # Tech-Tree pack (cult_tech_tree.py GATE_USES_EFFECT); the ability junction here, with CA's bonus id (uses_mod).
    from cult_tech_tree import GATE_USES_EFFECT, GATE_ABILITY
    assert GATE_ABILITY == ABILITIES['wh3_main_character_abilities_gate_of_slaanesh']
    add('effect_bonus_value_unit_ability_junctions_tables', effect=GATE_USES_EFFECT, bonus_value_id='uses_mod',
        unit_ability=GATE_ABILITY)
    for old, new in SKILLS.items():
        _copy_skill(add, loc, db, table, loc_vanilla, old, new, EFFECTS)
    _copy_skill(add, loc, db, table, loc_vanilla, GATE_SKILL, GATE_SINGLE, EFFECTS, levels={1})
    return dict(SKILLS), dict(ABILITIES)


def add_favour_skill(add, loc, db, table, loc_vanilla):
    """Favour of the Dark Prince: Ward of Khaine's skill with physical resistance +10% for its missile
    resistance. Returns (CA skill, Cult skill)."""
    for t, col in SKILL_TABLES.items():
        for r in _rows(db, table, t, col, WARD):
            row = dict(r, **{col: FAVOUR})
            if t == 'character_skill_level_to_effects_junctions_tables':
                assert r['effect_key'] == 'wh_main_effect_character_stat_missile_resistance', r
                row['effect_key'] = 'wh_main_effect_character_stat_physical_resistance'
            add(t, **row)
    loc[f'character_skills_localised_name_{FAVOUR}'] = 'Favour of the Dark Prince'
    loc[f'character_skills_localised_description_{FAVOUR}'] = (
        "The Dark Prince's gaze lingers on his chosen, and blades turn aside from the flesh he covets.")
    return WARD, FAVOUR
