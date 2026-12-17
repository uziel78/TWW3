"""Cult of Pleasure Names of Power (user 2026-11-29): the Cult's own copies of the three Names of Power
skills for its Supreme Sorceresses, each with 6 dilemmas of 2 names (12 names per category, as vanilla).

Vanilla wiring, copied here: skill -> character_skill_level_to_dilemmas_junctions (6 random dilemmas) ->
dilemma choice FIRST / SECOND -> payload GIVE_TRAIT -> trait (effects + a title effect) -> title effect ->
effect_bonus_value_name_record_junctions -> names_tables (family name, frequency 0; one m and one f row).
CA gives AI lords a random name by script (wh2_campaign_names_of_power.lua, matched on the vanilla skill
keys only); the Cult's AI version is NOP_LUA below (from turn 2, scans the AI Cult's lords).

Category names: Arcane (was Martial: her own spellcasting), Revered (her army), Aristocratic (province and
faction). Names kept from vanilla reuse CA's title effects and effects; new ones get Cult effects.
"""

ARC, REV, ARI = 'wh2_main_skill_def_names_of_power_1', 'wh2_main_skill_def_names_of_power_2', 'wh2_main_skill_def_names_of_power_3'
SKILL_KEYS = {ARC: 'druchii_cult_skill_names_of_power_arcane', REV: 'druchii_cult_skill_names_of_power_revered',
              ARI: 'druchii_cult_skill_names_of_power_aristocratic'}
SKILL_TEXT = {
    ARC: ('Arcane Name of Power', 'This one has taken a name earned in the art of sorcery, whispered by those who fear what she can summon.',
          'Choose a Name of Power that improves the [[img:icon_general]][[/img]]Lord\'s spellcasting'),
    REV: (None, None, None),
    ARI: (None, None, None),
}

# Units -------------------------------------------------------------------------------------------
DEVOTEES = ['wh3_dlc27_sla_inf_devotees_of_slaanesh', 'wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows']
DAEMONS = ['wh3_main_sla_inf_daemonette_0', 'wh3_main_sla_inf_daemonette_1', 'wh3_twa06_sla_inf_daemonette_ror_0',
           'wh3_main_sla_cav_seekers_of_slaanesh_0', 'wh3_twa07_sla_cav_heartseekers_of_slaanesh_ror_0',
           'wh3_main_sla_inf_chaos_furies_0', 'wh3_dlc27_sla_cav_pleasureseekers',
           # summoned (Summoned from Beyond, Gate of Slaanesh, ...)
           'wh3_main_sla_inf_daemonette_summoned_0', 'wh3_dlc27_sla_inf_chaos_furies_summoned',
           'wh3_dlc27_sla_inf_vengeful_furies_summoned', 'wh3_main_sla_mon_keeper_of_secrets_summoned_0']
BEASTS = ['wh3_main_sla_inf_chaos_furies_0', 'wh2_main_def_mon_war_hydra',
          'druchii_units_def_mon_royal_hydra',   # Royal Hydra (Druchii_Units_MOD, 2026-12-06)
          'wh2_dlc10_def_mon_chill_of_sontar_ror_0',
          'wh2_dlc14_def_mon_bloodwrack_medusa_0',   # 2026-12-14 (author): no Preytons for the Cult
          'wh2_dlc14_def_mon_bloodwrack_medusa_ror_0']
SPAWN = ['wh3_main_sla_mon_spawn_of_slaanesh_0']
CHAMPIONS = ['wh3_dlc20_chs_inf_chaos_warriors_msla', 'wh3_dlc20_chs_inf_chaos_warriors_msla_hellscourges',
             'wh3_dlc27_chs_inf_chaos_warriors_msla_hellscourges', 'wh3_dlc20_chs_cav_chaos_knights_msla',
             'wh3_dlc20_chs_cav_chaos_knights_msla_lances']
# 2026-12-17: no Sisters of the Singing Doom (the Cult script takes that regiment out of its pool)
FLAYED = ['wh2_main_def_inf_witch_elves_0'] + DEVOTEES
UNIT_SETS = {'devotees': (DEVOTEES, 'Devotees of Slaanesh'), 'daemons': (DAEMONS, 'Daemons of Slaanesh (not the Daemon Prince)'),
             'beasts': (BEASTS, 'Chaos Furies, War Hydra and Bloodwrack Medusa'),
             'spawn': (SPAWN, 'Spawn of Slaanesh'), 'champions': (CHAMPIONS, 'Chaos Warriors and Chaos Knights of Slaanesh'),
             'flayed': (FLAYED, 'Anointed Blade Maidens and Devotees of Slaanesh')}

# New effects -------------------------------------------------------------------------------------
# kind 'set': (template effect, bonus_value_id, unit set, text)  -> effect_bonus_value_ids_unit_sets
# kind 'ability': (template, unit ability, unit set, text)        -> unit_set_unit_ability_junctions
# kind 'attribute': (template, unit attribute, unit set, text)    -> unit_set_unit_attribute_junctions
# kind 'phase': (template, special ability phase, unit set, text) -> unit_set_special_ability_phase_junctions
# kind 'groups': (template, bonus_value_id, [ability groups], text)
# kind 'uses': (template, unit ability, text)                      -> +n uses for one ability
P = 'druchii_cult_nop_'
NEW_EFFECTS = {
    P + 'wom_cost_cult_lores': ('groups', 'wh3_dlc27_effect_ability_wom_cost_pct_slaanesh_spells', 'cost_percentage_mod',
                                ['wh3_main_lore_slaanesh', 'wh3_main_lore_slaanesh_upgraded', 'wh2_main_lore_dark_magic',
                                 'wh2_main_lore_dark_magic_upgraded', 'wh_dlc05_lore_shadows', 'wh_dlc05_lore_shadows_upgraded'],
                                'Winds of Magic cost: %+n% for Lore of Slaanesh, Lore of Dark Magic and Lore of Shadows spells'),
    P + 'uses_bound_wind_of_death': ('uses', 'wh2_dlc10_effect_ability_uses_witchbrew', 'wh2_dlc15_spell_bound_wind_of_death',
                                     'Ability number of uses: %+n for "Wind of Death"'),
    P + 'uses_bound_fate_of_bjuna': ('uses', 'wh2_dlc10_effect_ability_uses_witchbrew', 'wh3_main_spell_bound_the_fate_of_bjuna',
                                     'Ability number of uses: %+n for "The Fate of Bjuna"'),
    # Revered
    P + 'rank_devotees': ('set', 'wh2_main_effect_tech_unit_xp_levels_def_shades', 'unit_xp_mod', 'devotees', 'Recruit rank: %+n for {u} units'),
    P + 'relish_devotees': ('ability', 'wh3_dlc27_effect_ability_enable_relish_the_pain_all_infantry', 'wh3_dlc27_unit_passive_relish_the_pain',
                            'devotees', 'Passive ability: "Relish the Pain" for {u} units'),
    P + 'upkeep_devotees': ('set', 'wh2_main_effect_tech_upkeep_cost_reduction_def_beasts', 'upkeep_mod', 'devotees', 'Upkeep: %+n% for {u} units'),
    P + 'poison_devotees': ('phase', 'wh3_dlc27_effect_enable_poison_attacks_hef_shadow_warriors', 'wh_main_unit_contact_poison', 'devotees',
                            'Enables poison attacks for {u} units'),
    P + 'speed_daemons': ('set', 'wh_main_effect_force_stat_speed', 'mod_land_movement_battle', 'daemons', 'Speed: %+n% for {u} units'),
    P + 'charge_daemons': ('set', 'wh2_main_effect_force_stat_charge_bonus_add_def_monsters', 'charge_add', 'daemons', 'Charge bonus: %+n for {u} units'),
    P + 'charge_beasts': ('set', 'wh2_main_effect_force_stat_charge_bonus_add_def_monsters', 'charge_add', 'beasts', 'Charge bonus: %+n for {u} units'),
    P + 'leadership_beasts': ('set', 'wh2_main_effect_force_stat_leadership_def_beasts', 'morale', 'beasts', 'Leadership: %+n for {u} units'),
    P + 'upkeep_beasts': ('set', 'wh2_main_effect_tech_upkeep_cost_reduction_def_beasts', 'upkeep_mod', 'beasts', 'Upkeep: %+n% for {u} units'),
    P + 'resist_spawn': ('set', 'wh2_main_effect_force_stat_physical_resistance_def_bleakswords_dreadspears_darkshsld',
                         'unit_damage_resistance_physical_mod', 'spawn', 'Physical resistance: %n% for {u} units'),
    P + 'defence_spawn': ('set', 'wh_main_effect_force_stat_melee_defence', 'melee_defence_mod', 'spawn', 'Melee defence: %+n for {u} units'),
    P + 'upkeep_spawn': ('set', 'wh2_main_effect_tech_upkeep_cost_reduction_def_beasts', 'upkeep_mod', 'spawn', 'Upkeep: %+n% for {u} units'),
    P + 'rank_champions': ('set', 'wh2_main_effect_tech_unit_xp_levels_def_shades', 'unit_xp_mod', 'champions', 'Recruit rank: %+n for {u} units'),
    P + 'armour_champions': ('set', 'wh2_main_effect_force_stat_armour_shade_darkrider', 'armour_mod', 'champions', 'Armour: %+n for {u} units'),
    P + 'vigour_champions': ('attribute', 'wh2_main_effect_attribute_enable_causes_fear_shades', 'fatigue_immune', 'champions',
                             'Attribute: Perfect Vigour for {u} units'),
    P + 'vs_infantry_flayed': ('set', 'wh2_dlc10_effect_force_stat_bonus_vs_infantry_witchelves_executioners', 'damage_vs_infantry', 'flayed',
                               'Bonus vs Infantry: %+n for {u} units'),
    P + 'fear_flayed': ('attribute', 'wh2_main_effect_attribute_enable_causes_fear_shades', 'causes_fear', 'flayed', 'Attribute: Causes Fear for {u} units'),
    # Aristocratic
    P + 'cost_devotees': ('set', 'wh2_dlc10_effect_recruitment_cost_reduction_hef_shadow_warriors', 'cost_mod', 'devotees',
                          'Recruitment cost: %+n% for {u} units'),
    P + 'recruit_time_devotees': ('set', 'wh2_dlc10_effect_skills_unit_recruitment_duration_hef_sisters_of_avelorn', 'recruit_time_mod', 'devotees',
                                  'Recruitment duration: %+n turn for {u} units (minimum 1 turn)'),
}

# Names: (slug, name, effects [(effect, scope, value)], title effect or None (= new title))
CH, FO, FU = 'character_to_character_own', 'general_to_force_own', 'character_to_force_own_unseen'
ARCANE = [
    ('soulsipper', 'Soulsipper', [('wh3_main_effect_winds_of_magic_character', FU, 3), ('wh3_main_effect_winds_of_magic_pool_cap', FU, 5)]),
    ('soulreaver', 'Soulreaver', [('wh3_main_effect_ability_enable_bound_spirit_leech', CH, 1)]),
    ('silvertongue', 'Silvertongue', [(P + 'wom_cost_cult_lores', CH, -10)]),
    ('pyrelust', 'Pyrelust', [('wh_main_effect_ability_enable_bound_fireball', CH, 1)]),
    ('the_endless_rapture', 'the Endless Rapture', [('wh2_dlc12_effect_magic_cooldown_all_lores', CH, -15)]),
    ('deathsigh', 'Deathsigh', [('wh2_dlc15_effect_ability_enable_bound_wind_of_death', CH, 1), (P + 'uses_bound_wind_of_death', CH, 1)]),
    ('daemonkissed', 'Daemonkissed', [('wh_main_effect_character_stat_miscast', CH, -25), ('wh_main_effect_character_stat_magic_resistance', CH, 15)]),
    ('witherkiss', 'Witherkiss', [('wh3_main_effect_ability_enable_bound_the_fate_of_bjuna', CH, 1), (P + 'uses_bound_fate_of_bjuna', CH, 1)]),
    ('witchbane', 'Witchbane', [('wh3_main_effect_force_stat_miscast_enemy', 'character_to_force_enemy_provincewide', 20),
                                ('wh3_main_effect_winds_of_magic_enemy_character', 'character_to_force_enemy_provincewide', -3)]),
    ('frostkiss', 'Frostkiss', [('wh3_main_effect_ability_enable_ice_maidens_kiss', CH, 1)]),
    ('the_silken_veil', 'the Silken Veil', [('wh3_main_effect_battle_barrier_health_add', CH, 600),
                                            ('wh_main_effect_character_stat_physical_resistance', CH, 10)]),
    ('the_burning_embrace', 'the Burning Embrace', [('wh3_main_effect_ability_enable_bound_cascading_fire_cloak', CH, 1)]),
]
REVERED = [
    ('lifequencher', 'Lifequencher', 'vanilla:wh2_main_trait_def_name_of_power_ar_01_lifequencher'),
    ('the_exquisite_agony', 'the Exquisite Agony', [(P + 'rank_devotees', FO, 2), (P + 'relish_devotees', FO, 1), (P + 'upkeep_devotees', FO, -15)]),
    ('shadowdart', 'Shadowdart', 'vanilla:wh2_main_trait_def_name_of_power_ar_03_shadowdart'),
    ('dark_alchymist', 'Dark Alchymist', [(P + 'poison_devotees', FO, 1)]),
    ('the_grey_vanquisher', 'the Grey Vanquisher', 'vanilla:wh2_main_trait_def_name_of_power_ar_10_the_grey_vanquisher'),
    ('the_swift_delight', 'the Swift Delight', [(P + 'speed_daemons', FO, 12), (P + 'charge_daemons', FO, 12)]),
    ('beastbinder', 'Beastbinder', [(P + 'charge_beasts', FO, 20), (P + 'leadership_beasts', FO, 10), (P + 'upkeep_beasts', FO, -20)],
     'wh2_main_title_name_of_power_beastbinder'),
    ('spawnmother', 'Spawnmother', [(P + 'resist_spawn', FO, 10), (P + 'defence_spawn', FO, 6), (P + 'upkeep_spawn', FO, -50)]),
    ('velvetvoice', 'Velvetvoice', [(P + 'rank_champions', FO, 2), (P + 'armour_champions', FO, 10), (P + 'vigour_champions', FO, 1)]),
    ('painbound', 'Painbound', [('wh_main_effect_force_stat_physical_resistance', FO, 5), ('wh_main_effect_force_stat_leadership', FO, 5)]),
    ('the_sirens_call', "the Siren's Call", [('wh3_main_effect_ability_enable_allure_of_slaanesh', CH, 1),
                                             ('wh_main_effect_character_stat_leadership_aura_size', CH, 50)]),
    ('the_flayed_smile', 'the Flayed Smile', [(P + 'vs_infantry_flayed', FO, 10), (P + 'fear_flayed', FO, 1)]),
]
ARISTOCRATIC = [
    ('the_plunderer_of_pleasures', 'the Plunderer of Pleasures', 'effects:wh2_main_trait_def_name_of_power_ca_04_the_black_conqueror'),
    ('the_tormentor', 'the Tormentor', 'vanilla:wh2_main_trait_def_name_of_power_ca_12_the_tormentor'),
    ('darkpath', 'Darkpath', 'vanilla:wh2_main_trait_def_name_of_power_ca_02_darkpath'),
    ('the_endless_revel', 'the Endless Revel', 'effects:wh2_main_trait_def_name_of_power_ca_08_pathguard'),
    ('the_fleshmonger', 'the Fleshmonger', [('wh2_main_effect_economy_gdp_mod_slaves_def', 'character_to_faction', 15),
                                            ('wh3_main_pooled_resource_def_slaves_characters_gained', 'character_to_faction', 10)]),
    ('the_velvet_chain', 'the Velvet Chain', [('wh3_main_pooled_resource_def_slaves_buildings_used_mod', 'character_to_faction', -15),
                                              ('wh_main_effect_public_order_characters', 'character_to_province_own', 4)]),
    ('the_feastmistress', 'the Feastmistress', [('wh2_main_effect_agent_action_passive_stimulate_growth_effect_positive', 'character_to_province_own', 20),
                                                ('wh_main_effect_public_order_characters', 'character_to_province_own', 4)]),
    ('the_silken_purse', 'the Silken Purse', [('wh_main_effect_economy_trade_good_commodity_mod', 'character_to_faction', 10),
                                              ('wh_main_effect_economy_trade_tariff_mod', 'character_to_faction', 5)]),
    ('the_temptress_of_kings', 'the Temptress of Kings', [('wh3_main_faction_political_diplomacy_mod_slaanesh', 'character_to_faction_unseen', 10),
                                                          ('wh2_main_faction_political_diplomacy_mod_dark_elves', 'character_to_faction_unseen', 10),
                                                          ('wh2_main_faction_political_diplomacy_mod_high_elves', 'character_to_faction_unseen', 10)]),
    ('the_painwright', 'the Painwright', [('wh_main_effect_technology_research_rate_mod', 'character_to_faction_unseen', 5)]),
    ('the_unsated', 'the Unsated', [(P + 'cost_devotees', FO, -15), (P + 'recruit_time_devotees', 'character_to_province_own', -1)]),
    ('the_herald_of_excess', 'the Herald of Excess', [('wh3_main_effect_army_ability_enable_summoned_from_beyond_slaanesh', FU, 1)]),
]

# Dilemmas: (slug, title, description, (label, text) FIRST, (label, text) SECOND); names in list order, two per dilemma.
DILEMMAS = {
    ARC: [
        ('soul_well', 'The Soul-Well', 'Beneath a ruined shrine lies a well of trapped souls. Its power can be drunk slowly, swelling her reserves, or torn out in a single draught of stolen life.',
         ('Drink deep', 'The Winds gather to her more readily, and she can hold more of them.'),
         ('Tear the souls free', 'She learns to rip the life from her foes and take it for her own.')),
        ('whispering_scroll', 'The Whispering Scroll', 'A scroll stolen from Hoeth sings of shortcuts in the casting of spells, and of a fire that answers a single word.',
         ('Learn its whispers', 'Her spells of Slaanesh, Dark Magic and Shadows cost her less.'),
         ('Speak the burning word', 'She can hurl a ball of fire, bound to her will.')),
        ('endless_night', 'The Endless Night of Revels', 'The revel has lasted a week and shows no sign of ending. Its rhythm can quicken her sorcery, or its dying breath can be woven into a killing wind.',
         ('Dance to the rhythm', 'Her spells are ready again sooner.'),
         ('Gather the last breaths', 'She can call down a Wind of Death, twice in each battle.')),
        ('daemons_kiss', "The Daemon's Kiss", 'A daemonette offers a kiss: one that steadies the hand that wields the Winds, or one that withers all it touches.',
         ('The gentle kiss', 'She miscasts less often and shrugs off enemy spells.'),
         ('The withering kiss', 'She can curse a foe with The Fate of Bjuna, twice in each battle.')),
        ('captured_witch', 'The Captured Witch', 'A Kislevite Ice Witch has been taken in a raid. She can be broken to reveal how the foe draws on the Winds, or made to share her frozen kiss.',
         ('Break her', 'Enemy wizards miscast more and gather the Winds more slowly.'),
         ('Take her kiss', 'She learns the Ice spell "Ice Maiden\'s Kiss".')),
        ('silk_and_flame', 'The Silk and the Flame', 'Two gifts arrive from the Cult: a veil of enchanted silk, and a cloak woven of living flame.',
         ('Wear the veil', 'A shimmering barrier shields her from harm.'),
         ('Wear the cloak', 'Flames lash out at all who come too close.')),
    ],
    REV: [
        ('the_faithful', 'The Faithful', "Two of the Cult's congregations vie to serve her: the Anointed with blade and lash, or the Devotees who find rapture in every wound.",
         ('The Anointed', 'Anointed Blade Maidens and Brides of Ecstasy fight for her.'),
         ('The Devotees', 'Devotees of Slaanesh join her as veterans and revel in pain.')),
        ('the_poisoners', 'The Poisoners', 'The assassins of the Cult offer her their art: the arrow from the dark, or the poison on the blade.',
         ('The arrow', 'Her Shades become feared marksmen.'),
         ('The poison', "Her Devotees' weapons drip with poison.")),
        ('the_hunt', 'The Hunt', 'Her outriders ask how she would hunt: with the grey riders of the old Druchii, or the swift daemons of the Dark Prince.',
         ('The grey riders', 'Shades and Dark Riders strike harder and cost less.'),
         ('The daemon steeds', 'Her daemons run faster and charge harder.')),
        ('the_menagerie', 'The Menagerie', "The Cult's beast pens hold both bound monsters and the spawn of those the Dark Prince has blessed.",
         ('Bind the beasts', 'Her monsters charge harder, hold firmer and cost less.'),
         ('Breed the spawn', 'Her Spawn of Slaanesh are tougher and cost far less.')),
        ('the_chosen', 'The Chosen', 'The champions of Slaanesh offer their swords, but the Cult whispers that true devotion is found in pain shared by all.',
         ('Accept the champions', 'Chaos Warriors and Knights of Slaanesh serve her as tireless veterans.'),
         ('Share the pain', 'Her whole army fights through its wounds.')),
        ('the_masque', 'The Masque', 'For the great masque, she may wear the face of the siren, or the smile of the flayed.',
         ("The siren's face", 'Her beauty distracts the foe, and her presence carries further.'),
         ('The flayed smile', 'Her Blade Maidens and Devotees terrify and butcher infantry.')),
    ],
    ARI: [
        ('spoils', 'The Spoils', 'After the sack, she must choose what to take: the treasures of the city, or its people.',
         ('The treasures', 'Sacking, looting and raiding bring her more.'),
         ('The people', 'More captives are taken after her battles.')),
        ('the_march', 'The March', 'Her procession may travel by the hidden paths of the Druchii, or as an endless revel that no hardship can touch.',
         ('The hidden paths', 'Her army moves further and ambushes more often.'),
         ('The endless revel', 'Her army is immune to attrition.')),
        ('the_pens', 'The Slave Pens', 'The slave masters of the Cult offer her their services: to fill the pens, or to bind the slaves with silk rather than chains.',
         ('Fill the pens', 'Slaves bring more income, and more of them arrive each turn.'),
         ('Bind them with silk', 'Buildings use fewer slaves, and her province is calmer.')),
        ('the_feast', 'The Feast', 'She may hold a great feast for the people of her province, or invite the merchants instead.',
         ('Feast the people', 'Her province grows faster and is calmer.'),
         ('Feast the merchants', 'Trade brings her faction more.')),
        ('the_court', 'The Court', 'Envoys and scholars both seek her favour: the first to carry her charms abroad, the second to learn from her captives.',
         ('Receive the envoys', 'Slaanesh, Dark Elf and High Elf factions look on her more kindly.'),
         ('Receive the scholars', 'Her faction researches faster.')),
        ('the_summons', 'The Summons', 'She may call upon the faithful of her province, or upon the daemons of the Dark Prince himself.',
         ('The faithful', 'Devotees of Slaanesh are cheaper and quicker to recruit.'),
         ('The daemons', 'Her army can summon daemons of Slaanesh into battle.')),
    ],
}

NOP_LUA = r'''-- Cult of Pleasure Names of Power for the AI (built by cult_names_of_power.py).
-- CA's script gives AI lords a random Name of Power for the vanilla skills only. From turn 2, at the start
-- of an AI Cult faction's turn, any lord who has one of the Cult's Names of Power skills but none of its
-- names gets a random one. (No character work on turn 1: see the Cult mod's script rule.)
local CULT = { wh2_main_def_cult_of_pleasure = true, wh2_main_def_cult_of_pleasure_separatists = true }
local NAMES = %s

local function has_any(char, list)
    for _, t in ipairs(list) do
        if char:has_trait(t) then return true end
    end
    return false
end

core:add_listener("druchii_cult_names_of_power_ai", "FactionTurnStart",
    function(context)
        local f = context:faction()
        return CULT[f:name()] and not f:is_human() and cm:model():turn_number() >= 2
    end,
    function(context)
        local award = {}
        local chars = context:faction():character_list()
        for i = 0, chars:num_items() - 1 do
            local char = chars:item_at(i)
            if char:character_type("general") then
                for skill, list in pairs(NAMES) do
                    if char:has_skill(skill) and not has_any(char, list) then
                        table.insert(award, { cm:char_lookup_str(char:cqi()), list[cm:random_number(#list)] })
                    end
                end
            end
        end
        for _, a in ipairs(award) do
            cm:force_add_trait(a[1], a[2], false)
        end
    end,
    true)
'''


def add_names_of_power(add, loc, T, loc_vanilla, new_key):
    """Adds the Cult's three Names of Power skills; returns ({vanilla skill: cult skill}, AI script text)."""
    effects = {r['effect']: r for r in T('effects_tables')}
    tle = T('trait_level_effects_tables')

    # unit sets
    for key, (units, _) in UNIT_SETS.items():
        add('unit_sets_tables', key=f'druchii_cult_nop_{key}', use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
            max_unit_exp_level_inclusive=-1, special_category='')
        for u in units:
            add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
                unit_record=u, unit_set=f'druchii_cult_nop_{key}')

    # new effects
    for key, spec in NEW_EFFECTS.items():
        kind, template = spec[0], spec[1]
        add('effects_tables', **dict(effects[template], effect=key))
        if kind == 'groups':
            for g in spec[3]:
                add('effect_bonus_value_special_ability_group_junctions_tables', bonus_value_id=spec[2], effect=key, special_ability_group=g)
            text = spec[4]
        elif kind == 'uses':
            add('effect_bonus_value_unit_ability_junctions_tables', effect=key, bonus_value_id='uses_mod', unit_ability=spec[2])
            text = spec[3]
        else:
            uset = f'druchii_cult_nop_{spec[3]}'
            text = spec[4].format(u=UNIT_SETS[spec[3]][1])
            if kind == 'set':
                add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=spec[2], effect=key, unit_set=uset)
            elif kind == 'ability':
                add('unit_set_unit_ability_junctions_tables', key=key, unit_ability=spec[2], unit_set=uset)
                add('effect_bonus_value_unit_set_unit_ability_junctions_tables', bonus_value_id='enable', effect=key, unit_set_ability=key)
            elif kind == 'attribute':
                add('unit_set_unit_attribute_junctions_tables', key=key, unit_attribute=spec[2], unit_set=uset)
                add('effect_bonus_value_unit_set_unit_attribute_junctions_tables', bonus_value_id='enable', effect=key, unit_set_attribute=key)
            elif kind == 'phase':
                add('unit_set_special_ability_phase_junctions_tables', key=key, special_ability_phase=spec[2], unit_set=uset)
                add('effect_bonus_value_unit_set_special_ability_phase_junctions_tables', bonus_value_id='active', effect=key,
                    unit_set_special_ability_phase_junction=key)
        loc[f'effects_description_{key}'] = text

    # every effect a name uses must exist
    known = set(effects) | set(NEW_EFFECTS)
    name_ids = {r['id'] for r in T('names_tables')}
    title_template = effects['wh2_main_title_name_of_power_blackstone']
    traits_by_skill = {}
    displayed = set()

    for skill, cat, names in ((ARC, 'arc', ARCANE), (REV, 'rev', REVERED), (ARI, 'ari', ARISTOCRATIC)):
        assert len(names) == 12, (cat, len(names))
        traits = []
        for i, entry in enumerate(names, 1):
            slug, name, spec = entry[0], entry[1], entry[2]
            title = entry[3] if len(entry) > 3 else None
            trait = f'druchii_cult_trait_name_of_power_{cat}_{i:02d}_{slug}'
            traits.append(trait)
            if isinstance(spec, str):            # 'vanilla:<trait>' keeps CA's title too; 'effects:<trait>' new title
                how, src = spec.split(':')
                rows = [r for r in tle if r['trait_level'] == src]
                assert rows, src
                src_title = [r['effect'] for r in rows if r['effect'].startswith('wh2_main_title_name_of_power_')]
                assert len(src_title) == 1, src
                eff = [(r['effect'], r['effect_scope'], r['value']) for r in rows if r['effect'] != src_title[0]]
                if how == 'vanilla':
                    title = src_title[0]
            else:
                eff = spec
            for e, _, _ in eff:
                assert e in known, (trait, e)
            if title is None:                    # a new title and its name records
                title = f'druchii_cult_title_name_of_power_{slug}'
                add('effects_tables', **dict(title_template, effect=title))
                loc[f'effects_description_{title}'] = f'Name of Power: "{name}"'
                for gender in ('m', 'f'):
                    nid = new_key(f'{title}_{gender}', name_ids)
                    add('names_tables', id=nid, names_group='names_def_dark_elves', type='family_name', gender=gender, frequency=0)
                    add('effect_bonus_value_name_record_junctions_tables', bonus_value_id='active', effect=title, name_record=str(nid))
                    loc[f'names_name_{nid}'] = name
            add('character_traits_tables', key=trait, no_going_back_level=1, hidden=False, precedence=1, icon='dark_elves',
                ui_priority=1, pre_battle_speech_parameter='', remove_on_skill_reset=True)
            add('character_trait_levels_tables', key=trait, level=1, trait=trait, threshold_points=1)
            add('trait_info_tables', trait=trait)
            add('trait_level_effects_tables', trait_level=trait, effect=title, effect_scope=CH, value=1.0)
            for e, scope, v in eff:
                add('trait_level_effects_tables', trait_level=trait, effect=e, effect_scope=scope, value=float(v))
                # "..._unseen" scopes are hidden in tooltips: a display-only twin (no bonus value) shows the line
                if not isinstance(spec, str) and scope.endswith('_unseen'):
                    shown = f'druchii_cult_nop_display_{e}'[:120]
                    if shown not in displayed:
                        displayed.add(shown)
                        add('effects_tables', **dict(effects[e], effect=shown))
                        loc[f'effects_description_{shown}'] = loc_vanilla.get(f'effects_description_{e}', '')
                    add('trait_level_effects_tables', trait_level=trait, effect=shown, effect_scope=CH, value=float(v))
            loc[f'character_trait_levels_onscreen_name_{trait}'] = f'Name of Power: "{name}"'
            for part in ('colour_text', 'explanation_text', 'removal_text'):
                loc[f'character_trait_levels_{part}_{trait}'] = ''
        traits_by_skill[SKILL_KEYS[skill]] = traits

        # dilemmas: names i and i+1 (list order) in each
        dl = DILEMMAS[skill]
        assert len(dl) == 6
        for d, (dslug, dtitle, ddesc, first, second) in enumerate(dl):
            dkey = f'druchii_cult_names_of_power_{cat}_{d + 1}_{dslug}'
            add('dilemmas_tables', generate=False, key=dkey, localised_description=ddesc, localised_title=f'Name of Power - {dtitle}',
                ui_image='epithets', prioritized=False, event_category='Family', sound_popup_override='', sound_click_override='',
                override_icon='', is_large_dilemma=False)
            loc[f'dilemmas_localised_title_{dkey}'] = f'Name of Power - {dtitle}'
            loc[f'dilemmas_localised_description_{dkey}'] = ddesc
            add('cdir_events_dilemma_option_junctions_tables', dilemma_key=dkey, id=new_key(dkey + 'GEN', name_ids),
                option_key='GEN_TARGET_MODEL', value='', target='default')
            add('cdir_events_dilemma_option_junctions_tables', dilemma_key=dkey, id=new_key(dkey + 'VAR', name_ids),
                option_key='VAR_CHANCE', value='100', target='default')
            for choice, (label, text), trait in (('FIRST', first, traits[2 * d]), ('SECOND', second, traits[2 * d + 1])):
                add('cdir_events_dilemma_choice_details_tables', choice_key=choice, dilemma_key=dkey, audio_event_hover='', audio_choice_vo='')
                add('cdir_events_dilemma_payloads_tables', choice_key=choice, dilemma_key=dkey, id=new_key(dkey + choice, name_ids),
                    payload_key='GIVE_TRAIT', value=f'TRAIT_LEVEL_KEY[{trait}]', target_key='default')
                loc[f'cdir_events_dilemma_choice_details_localised_choice_label_{dkey}{choice}'] = label
                loc[f'cdir_events_dilemma_choice_details_localised_choice_title_{dkey}{choice}'] = text
            add('character_skill_level_to_dilemmas_junctions_tables', character_skill_key=SKILL_KEYS[skill], dilemma_key=dkey,
                level=1, random_selection=True)

        # the skill
        new = SKILL_KEYS[skill]
        name, desc, effect_text = SKILL_TEXT[skill]
        for r in T('character_skills_tables'):
            if r['key'] == skill:
                add('character_skills_tables', **dict(r, key=new, localised_name=name or r['localised_name'],
                                                      localised_description=desc or r['localised_description']))
        for r in T('character_skill_level_details_tables'):
            if r['skill_key'] == skill:
                add('character_skill_level_details_tables', **dict(r, skill_key=new))
        for r in T('character_skill_utilization_hints_junctions_tables'):
            if r['key'] == skill:
                add('character_skill_utilization_hints_junctions_tables', **dict(r, key=new))
        for r in T('character_skill_level_to_effects_junctions_tables'):
            if r['character_skill_key'] == skill:
                e = r['effect_key']
                if effect_text:                  # the skill's display-only line
                    e = 'druchii_cult_skill_name_of_power_arcane'
                    add('effects_tables', **dict(effects[r['effect_key']], effect=e))
                    loc[f'effects_description_{e}'] = effect_text
                add('character_skill_level_to_effects_junctions_tables', **dict(r, character_skill_key=new, effect_key=e))
        loc[f'character_skills_localised_name_{new}'] = name or loc_vanilla.get(f'character_skills_localised_name_{skill}', '')
        loc[f'character_skills_localised_description_{new}'] = desc or loc_vanilla.get(f'character_skills_localised_description_{skill}', '')

    lua_names = '{\n' + ''.join(
        f'    {k} = {{\n' + ''.join(f'        "{t}",\n' for t in v) + '    },\n' for k, v in traits_by_skill.items()) + '}'
    return dict(SKILL_KEYS), NOP_LUA % lua_names
