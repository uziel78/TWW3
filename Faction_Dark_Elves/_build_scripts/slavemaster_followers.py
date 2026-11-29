"""Followers for the Slavemaster (author 2026-11-29), shared by Druchii_Cult-Characters_MOD (the Cult's Slavemaster)
and Druchii_Units_MOD (the vanilla Dark Elf one). Both packs write identical rows, so neither needs the other.

The Slavemaster is an "engineer" hero, and CA lets almost no Dark Elf follower go to that agent type (only the High
Elf Slave). So:
  - five Dark Elf followers that suit him may now go to engineers too: Slaver, Overseer, Organ Merchant,
    Gravedigger, Rhetorician (one ancillary_to_included_agents row each; they still come from CA's triggers, mostly
    for lords, so he gets them handed over);
  - three captives of his own, granted by his skills (character_skill_level_to_ancillaries_junctions, as CA's mount
    skills grant mounts), engineer only, Dark Elves only (CA's Dark Elf item set):
      Dawi Slave       Master of Works level 2   construction cost -10% (province), Reaper Bolt Throwers reload +10%
      Collared Hung    Slave Pens level 2        campaign movement range +10%, slaves +5 per turn
      Caged Skink      Slaver's Net              hero action success chance +10%, campaign line of sight +20%
"""

ENGINEER_FOLLOWERS = ['wh2_main_anc_follower_def_slave_trader', 'wh2_main_anc_follower_def_overseer',
                      'wh2_main_anc_follower_def_organ_merchant', 'wh2_main_anc_follower_def_gravedigger',
                      'wh2_main_anc_follower_def_propagandist']
DAWI = 'druchii_slavemaster_anc_follower_dawi_slave'
HUNG = 'druchii_slavemaster_anc_follower_collared_hung'
SKINK = 'druchii_slavemaster_anc_follower_caged_skink'
RELOAD_BOLTS = 'druchii_slavemaster_effect_reload_time_reduction_bolt_throwers'
SLAVES_PER_TURN = 'wh3_main_effect_agent_action_passive_def_slaves_effect'
# CA's slaves effect only exists with an unseen scope, so its line never shows: a display-only twin (no bonus value,
# text only) sits next to it wherever it's used (Collared Hung here, the Slave Pens skill in the characters builder).
SLAVES_DISPLAY = 'druchii_slavemaster_effect_slaves_per_turn_display'
ME = 'character_to_character_own'
CAPTIVES = {
    DAWI: ('Dawi Slave', 'ui/campaign ui/ancillaries/wh_main_anc_dwarfs_dwarf.png',
           'A Dawi engineer taken in chains. He builds what he is told to build, and builds it well: the lash is never '
           'far away.',
           [('wh_main_effect_building_construction_cost_mod', 'character_to_region_own_provincewide', -10.0),
            (RELOAD_BOLTS, 'character_to_force_own', 10.0)]),
    HUNG: ('Collared Hung', 'ui/campaign ui/ancillaries/wh_dlc08_anc_norsca_man.png',
           'A horseman of the Hung steppes, kept on a chain. He knows every trail between here and the Wastes, and every '
           'herd worth taking.',
           [('wh_main_effect_agent_movement_range_mod', ME, 10.0),
            (SLAVES_PER_TURN, 'character_to_faction_when_on_map_unseen', 5.0), (SLAVES_DISPLAY, ME, 5.0)]),
    SKINK: ('Caged Skink', 'ui/campaign ui/ancillaries/wh2_dlc12_lzd_anc_follower_skink.png',
            'Netted in the jungles of Lustria and kept in a cage too small to turn in. Its eyes miss nothing, and it '
            'squeals what it sees for scraps.',
            [('wh_main_effect_agent_action_success_chance', ME, 10.0),
             ('wh_main_effect_agent_field_line_of_sight_mod', ME, 20.0)]),
}


def add_slavemaster_followers(add, loc, db, table):
    """Defines the rows above. Returns {follower key: name}."""
    anc = {r['key']: r for r in table(db, 'ancillaries_tables')}
    for k in ENGINEER_FOLLOWERS:
        assert k in anc, k
        add('ancillary_to_included_agents_tables', ancillary=k, agent='engineer')
    fx = {r['effect']: r for r in table(db, 'effects_tables')}
    add('effects_tables', **dict(fx['wh2_main_effect_force_stat_reload_time_reduction_crossbow_boltthrower_corsair'],
                                 effect=RELOAD_BOLTS))
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id='reload', effect=RELOAD_BOLTS, unit_set='def_boltthrowers')
    loc[f'effects_description_{RELOAD_BOLTS}'] = 'Reload time reduction: %+n% for Reaper Bolt Throwers'
    add('effects_tables', **dict(fx[SLAVES_PER_TURN], effect=SLAVES_DISPLAY))
    loc[f'effects_description_{SLAVES_DISPLAY}'] = 'Slaves: %n per turn'
    template = anc['wh2_main_anc_follower_def_slave_trader']
    icons = {r['ui_icon'].lower().rsplit('/', 1)[-1]: r['ui_icon'] for r in table(db, 'ancillary_types_tables')}
    for key, (name, icon, text, effects) in CAPTIVES.items():
        icon = icons[icon.lower().rsplit('/', 1)[-1]]          # CA's exact path (fails if the picture isn't CA's)
        add('ancillary_types_tables', type=key, ui_icon=icon)
        add('ancillaries_tables', **dict(template, key=key, type=key, randomly_dropped=False,
                                         faction_set='anc_set_exclusive_dark_elves'))
        add('ancillary_info_tables', ancillary=key)
        add('ancillary_to_included_agents_tables', ancillary=key, agent='engineer')
        for effect, scope, value in effects:
            assert effect in fx or effect in (RELOAD_BOLTS, SLAVES_DISPLAY), effect
            add('ancillary_to_effects_tables', ancillary=key, effect=effect, effect_scope=scope, value=value)
        loc[f'ancillaries_onscreen_name_{key}'] = name
        loc[f'ancillaries_colour_text_{key}'] = text
        loc[f'ancillaries_explanation_text_{key}'] = ''
    return {k: v[0] for k, v in CAPTIVES.items()}
