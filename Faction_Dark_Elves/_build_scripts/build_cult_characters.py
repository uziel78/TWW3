"""Write Druchii_Cult-Characters_MOD's DB tables, loc file and portrait settings into a pack source folder.

New characters for the Cult of Pleasure (wh2_main_def_cult_of_pleasure) only. Each character is a
new agent subtype copied from a vanilla one, so its skills, spells, mounts and looks can be edited
without touching the vanilla character other factions use.

1. Sorceress (Slaanesh)          hero  (wizard)   copy of the Sorceress (Dark Magic)
2. Supreme Sorceress (Slaanesh)  lord  (general)  copy of the Supreme Sorceress (Dark Magic)
   Both are extra lore options next to the vanilla lores (which the Cult keeps). The Lore of Dark
   Magic row of the copied skill tree is swapped for the Lore of Slaanesh, spell for spell, in
   CA's own order (heroes: the Alluress (Slaanesh) row; lords: the Sorcerer Lord of Slaanesh row:
   lords start with Lash of Slaanesh + Acquiescence like Dark lords start with Chillwind + Power
   of Darkness).
3. Cultist of Slaanesh          hero  (dignitary) copy of the Slaanesh Cultist, Cult only
   Female art sets (Dark Elf "dignitary" heroes are generated female: agent_culture_details 610 is
   the Death Hag), same Cultist models/portraits. The vanilla Cultist the Cult pack permits is
   disabled for the Cult here (this pack loads before Druchii_Cult-of-Pleasure_MOD, so its row wins;
   without this pack the Cult falls back to the vanilla Cultist). The Den of Indulgence effects
   (Cult pack section 17) need no change: cap and rank are per agent type (dignitary), and the
   recruitment effect gets a subtype link to the new Cultist by the copy.

How a copy is made (see docs/ENGINE_LESSONS.md, "Characters, skills ..."):
- every row of the tables in COPY_TABLES that names one of the character's keys (subtype, units,
  mount ancillaries, mount skills, subtype-specific skill nodes, skill tree, art sets) is copied
  with the keys renamed; shared skill nodes (immortality, mentor, ...) are reused as they are;
- permissions only for the Cult and its rebels; the military group is the Cult's own;
- art sets get new ids, so the mod ships portrait entries for them in
  ui/portraits/{portholes,units}/portrait_settings__druchii_cult_characters.bin (DOUBLE
  underscore, like vanilla's portrait_settings__.bin; v21 of the Cult mod used one underscore);
- loc: every vanilla loc entry of a copied key is copied, "(Dark)" -> "(Slaanesh)".

Usage: build_cult_characters.py <pack source folder>
"""
import os, pickle, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re
import twpack
twpack.round = lambda x, n=None: x      # exact F32 values in copies (twpack rounds to 4 decimals for diffs)
from twpack import Pack, DATA, SCHEMA, table, encode_db, table_version

root = sys.argv[1]
FRAG = 'Druchii_Cult-Characters_MOD'
FACTION = 'wh2_main_def_cult_of_pleasure'
CULT_FACTIONS = [FACTION, 'wh2_main_def_cult_of_pleasure_separatists']
CULT_MILITARY_GROUP = 'wh3_main_def_morathi'

db = Pack(DATA + r'\db.pack')
ui_pack = Pack(DATA + r'\ui.pack')
loc_vanilla = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loc_en.pkl'), 'rb'))
out_tables, loc = {}, {}
_cache = {}


def T(name):
    if name not in _cache:
        _cache[name] = table(db, name)
    return _cache[name]


def add(table_name, **row):
    out_tables.setdefault(table_name, []).append(row)


def new_key(text, taken):
    k = zlib.crc32(text.encode()) & 0x7fffffff
    while k in taken:
        k = (k + 1) & 0x7fffffff
    taken.add(k)
    return k


# Tables copied for a character, and how a row is picked: 'any' = any string value is a mapped key.
# NOT copied: main_unit_ownership_content_pack_junctions / agent_subtype_ownership_content_pack_junctions
# (DLC ownership). New rows there crash the game a few seconds after Play (ladder test 2e,
# 2026-11-25); modded units/subtypes without ownership rows are simply always available.
# Integer key columns that need fresh ids: {table: column}.
COPY_TABLES = [
    'agent_subtypes_tables', 'agent_subtype_set_items_tables', 'campaign_agent_subtype_factorial_effect_junctions_tables',
    'effect_bonus_value_agent_subtype_junctions_tables', 'ancillaries_included_agent_subtypes_tables',
    'campaign_character_art_sets_tables', 'campaign_character_arts_tables', 'character_skill_node_sets_tables',
    'faction_agent_permitted_subtypes_tables',
    'main_units_tables', 'land_units_tables', 'land_units_to_unit_abilites_junctions_tables',
    'campaign_mount_animation_set_overrides_tables', 'unit_variants_tables', 'ui_unit_bullet_point_unit_overrides_tables',
    'special_ability_groups_to_units_junctions_tables', 'unit_banner_unit_height_offsets_tables',
    'campaign_map_attrition_unit_immunities_tables', 'unit_set_to_unit_junctions_tables', 'unit_to_unit_list_junctions_tables',
    'units_to_groupings_military_permissions_tables', 'land_units_to_battle_personalities_junctions_tables',
    # Groups named after the unit / subtype (v2 renamed the references but not these rows -> the game
    # closed at the start-up logos): attribute groups, UI unit groups.
    'unit_attributes_groups_tables', 'unit_attributes_to_groups_junctions_tables', 'ui_unit_groupings_tables',
    # Rows every vanilla character unit has (v3 left them out; game closed a few seconds after Play):
    # battle-currency cost and the army generator's quality tier. Custom-battle permissions are left
    # out on purpose (they're per vanilla faction and these are campaign characters).
    'battle_currency_units_cost_values_tables', 'cdir_military_generator_unit_qualities_tables',
    'ancillaries_tables', 'ancillary_to_included_agents_tables', 'ancillary_to_effects_tables', 'ancillary_info_tables',
    'character_skills_tables', 'character_skill_level_details_tables', 'character_skill_level_to_ancillaries_junctions_tables',
    'character_skill_level_to_effects_junctions_tables', 'character_skill_utilization_hints_junctions_tables',
    'character_skills_to_level_reached_criterias_tables',
    'character_skill_nodes_tables', 'character_skill_node_set_items_tables', 'character_skill_node_links_tables',
    'character_skill_nodes_skill_locks_tables', 'character_skill_node_ancillary_locks_tables',
]
# Tables that define something: a row is copied only if its own key is one of the character's keys (a
# reference alone isn't enough: v5 copied, i.e. overrode, the vanilla Warshrine Cultist unit because its
# UI group was the vanilla Cultist's subtype key).
OWN_KEY = {'agent_subtypes_tables': 'key', 'main_units_tables': 'unit', 'land_units_tables': 'key',
           'ancillaries_tables': 'key', 'character_skills_tables': 'key', 'character_skill_nodes_tables': 'key',
           'character_skill_node_sets_tables': 'key', 'campaign_character_art_sets_tables': 'art_set_id',
           'unit_attributes_groups_tables': 'group_name', 'ui_unit_groupings_tables': 'key'}
INT_IDS = {'campaign_agent_subtype_factorial_effect_junctions_tables': 'key', 'campaign_character_arts_tables': 'id'}
taken_ids = {t: {r[c] for r in T(t)} for t, c in INT_IDS.items()}


_schema_txt = open(SCHEMA, encoding='utf-8').read()
_linked = {}


def linked_columns(t):
    """Columns that are keys or references in the schema (the only ones renamed in a copy; plain
    columns like icon or label names keep vanilla values: v3 renamed the Cultist's UI group icon)."""
    if t not in _linked:
        ver = table_version(db, t)
        m = re.search(r'^        "%s": \[\n(.*?)^        \],' % t, _schema_txt, re.S | re.M)
        vm = next(x for x in re.finditer(r'version: (\d+),\s*fields: \[(.*?)\n                \],', m.group(1), re.S)
                  if int(x.group(1)) == ver)
        _linked[t] = {fm.group(1) for fm in re.finditer(r'\(\s*name: "(\w+)",(.*?)\n                    \)', vm.group(2), re.S)
                      if 'is_key: true' in fm.group(2) or 'is_reference: Some' in fm.group(2)}
    return _linked[t]


def strip_prefix(key):
    """wh2_main_def_cha_sorceress_dark_0 -> def_cha_sorceress_dark_0 (drop the wh*_<pack>_ prefix)."""
    parts = key.split('_', 2)
    return parts[2] if len(parts) == 3 and parts[0].startswith('wh') else key


def copy_character(src_subtype, new_subtype, src_token, new_token, lore_map, names, small_icon=None, female=None,
                   ui_group=None, ability_groups=None, magic_lore=None):
    """Copy a vanilla subtype and everything that belongs to it; returns the key map."""
    rename = lambda k: 'druchii_cult_' + strip_prefix(k).replace(src_token, new_token)
    M = {src_subtype: new_subtype}
    sub = next(r for r in T('agent_subtypes_tables') if r['key'] == src_subtype)
    base_unit = sub['associated_unit_override']
    unit_prefix = base_unit.rsplit('_', 1)[0] + '_'              # ..._sorceress_dark_
    for r in T('main_units_tables'):
        if r['unit'].startswith(unit_prefix) and r['unit'][len(unit_prefix):].isdigit():
            M[r['unit']] = rename(r['unit'])
            M[r['land_unit']] = rename(r['land_unit'])
    mounts = [r['ancillary'] for r in T('ancillaries_included_agent_subtypes_tables') if r['agent_subtype'] == src_subtype]
    # Mount items that aren't "included" for the subtype but provide one of its units (the Master's Cold One Chariot and
    # Dark Pegasus, 2026-11-30): without a copy the skill gives CA's item, which turns the copy into the vanilla unit.
    src_units = {k for k in M if k != src_subtype}
    mounts += [r['key'] for r in T('ancillaries_tables') if r['category'] == 'mount'
               and r['provided_bodyguard_unit'] in src_units and r['key'] not in mounts]
    for a in mounts:
        M[a] = rename(a)
    for r in T('character_skill_level_to_ancillaries_junctions_tables'):
        if r['granted_ancillary'] in mounts:
            M[r['skill']] = rename(r['skill'])
    node_set = next(r['key'] for r in T('character_skill_node_sets_tables') if r['agent_subtype_key'] == src_subtype)
    M[node_set] = rename(node_set)
    for r in T('character_skill_node_set_items_tables'):
        if r['set'] == node_set and src_token in r['item']:      # subtype-specific nodes; shared ones are reused
            M[r['item']] = rename(r['item'])
    for r in T('campaign_character_art_sets_tables'):
        if r['agent_subtype'] == src_subtype:
            M[r['art_set_id']] = rename(r['art_set_id'])
    assert len(set(M.values())) == len(M), 'duplicate new keys'

    for t in COPY_TABLES:
        for r in T(t):
            if t == 'character_skill_node_set_items_tables':
                hit = r['set'] == node_set
            else:
                hit = any(isinstance(v, str) and v in M for v in r.values())
            if not hit or (t in OWN_KEY and r[OWN_KEY[t]] not in M):
                continue
            linked = linked_columns(t)
            row = {k: (M.get(v, v) if isinstance(v, str) and k in linked else v) for k, v in r.items()}
            if t == 'faction_agent_permitted_subtypes_tables':
                if r['faction'] != FACTION:
                    continue
                for f in CULT_FACTIONS:
                    add(t, **dict(row, faction=f, mod_disabled=False))
                continue
            if t == 'units_to_groupings_military_permissions_tables':
                continue                                          # added below, Cult group only
            if t == 'unit_set_to_unit_junctions_tables' and r['unit_set'] in M:
                # A set named after a unit (wh2_main_def_cha_sorceress_dark_0) gives garrison
                # Sorceresses their Dark spells; not for recruited characters, and a renamed set
                # would have no unit_sets row.
                continue
            if t in INT_IDS:
                col = INT_IDS[t]
                row[col] = new_key(f'{new_subtype}_{r[col]}', taken_ids[t])
            if t == 'land_units_tables':
                # Weapons are never copied. CA's assassin melee weapon key IS the subtype key
                # (wh2_main_def_khainite_assassin), so the map renamed it to a weapon that doesn't exist:
                # the new campaign crashed while loading (2026-12-06, CRASH 12, Warhammer3.exe+0x4d0727).
                for col in ('primary_melee_weapon', 'primary_missile_weapon'):
                    row[col] = r[col]
            if t == 'character_skill_nodes_tables' and row['character_skill_key'] in lore_map:
                row['character_skill_key'] = lore_map[row['character_skill_key']]
            if t == 'main_units_tables' and ui_group:
                row['ui_unit_group_land'] = ui_group        # unit group (not the lore tab, see below)
            if t == 'special_ability_groups_to_units_junctions_tables' and ability_groups:
                # The spell group is the lore tab in the lord recruitment list ("Lore of Dark Magic" =
                # special_ability_groups_name_wh2_main_lore_dark_magic) and the spell bar group in battle.
                row['ability_group'] = ability_groups.get(row['ability_group'], row['ability_group'])
            if t == 'agent_subtypes_tables' and magic_lore:
                # The lord recruitment list groups lords into lore tabs by this column (v8 still had
                # wh2_main_lore_dark_magic and sat in the Dark Magic tab). Heroes leave it empty.
                row['magic_lore'] = magic_lore
            if t == 'agent_subtypes_tables' and small_icon:
                row['small_icon'] = small_icon
            if t == 'campaign_character_art_sets_tables' and female is not None:
                row['is_male'] = not female
            add(t, **row)
    # Permitted for the Cult and its rebels even if vanilla never permitted the source subtype for the
    # Cult (the Slaanesh Cultist: the Cult pack added that one).
    agent = next(r['agent'] for r in T('faction_agent_permitted_subtypes_tables') if r['subtype'] == src_subtype)
    permitted = {(r['faction'], r['subtype']) for r in out_tables.get('faction_agent_permitted_subtypes_tables', [])}
    for f in CULT_FACTIONS:
        if (f, new_subtype) not in permitted:
            add('faction_agent_permitted_subtypes_tables', agent=agent, faction=f, subtype=new_subtype, mod_disabled=False)
    for old, new in M.items():
        if old in {r['unit'] for r in T('main_units_tables')}:
            add('units_to_groupings_military_permissions_tables', unit=new, military_group=CULT_MILITARY_GROUP)

    # Loc: every vanilla entry of a copied key (<table>_<column>_<key>), names fixed up.
    suffixes = sorted(M, key=len, reverse=True)
    for k, v in loc_vanilla.items():
        for old in suffixes:
            if k.endswith('_' + old):
                loc[k[:-len(old)] + M[old]] = v.replace('(Dark)', '(Slaanesh)').replace('Lore of Dark Magic', 'Lore of Slaanesh')
                break
    for key, text in names.items():
        loc[key] = text
    return M


# --------------------------------------------------------------------------
# 1. Sorceress (Slaanesh), hero
# --------------------------------------------------------------------------
LORE_ICON = 'ui/campaign ui/agents/wh3_main_lore_slaanesh.png'
HERO_LORE = {
    'wh2_main_skill_magic_dark_chillwind': 'wh3_main_skill_sla_magic_slaanesh_01_lash_of_slaanesh',
    'wh2_main_skill_magic_dark_lore_attribute': 'wh3_main_skill_sla_magic_slaanesh_05_blissful_rapture',
    'wh2_main_skill_magic_dark_power_of_darkness': 'wh3_main_skill_sla_magic_slaanesh_02_acquiescence',
    'wh2_main_skill_magic_dark_word_of_pain': 'wh3_main_skill_sla_magic_slaanesh_03_pavane_of_slaanesh',
    'wh2_main_skill_magic_dark_bladewind': 'wh3_main_skill_sla_magic_slaanesh_04_hysterical_frenzy',
    'wh2_main_skill_magic_dark_doombolt': 'wh3_main_skill_sla_magic_slaanesh_06_slicing_shards',
    'wh2_main_skill_magic_dark_soul_stealer': 'wh3_main_skill_sla_magic_slaanesh_07_phantasmagoria',
    'wh2_main_skill_magic_dark_chillwind_dummy': 'wh3_main_skill_sla_magic_slaanesh_dummy_lash_of_slaanesh',
}
SORC = 'druchii_cult_sorceress_slaanesh'
M_SORC = copy_character('wh2_main_def_sorceress_dark', SORC, 'sorceress_dark', 'sorceress_slaanesh', HERO_LORE,
                        {f'agent_subtypes_onscreen_name_override_{SORC}': 'Sorceress (Slaanesh)'}, LORE_ICON,
                        ui_group='wh3_main_wizard_slaanesh',   # vanilla Slaanesh hero group (Alluress)
                        ability_groups={'wh2_main_lore_dark_magic': 'wh3_main_lore_slaanesh'})

# --------------------------------------------------------------------------
# 2. Supreme Sorceress (Slaanesh), lord
# --------------------------------------------------------------------------
LORD_LORE = {
    'wh2_main_skill_magic_dark_chillwind': 'wh3_main_skill_sla_magic_slaanesh_01_lash_of_slaanesh_lord',
    'wh2_main_skill_magic_dark_lore_attribute': 'wh3_main_skill_sla_magic_slaanesh_05_blissful_rapture',
    'wh2_main_skill_magic_dark_power_of_darkness_lord': 'wh3_main_skill_sla_magic_slaanesh_02_acquiescence_lord',
    'wh2_main_skill_magic_dark_word_of_pain_lord': 'wh3_main_skill_sla_magic_slaanesh_03_pavane_of_slaanesh_lord',
    'wh2_main_skill_magic_dark_bladewind_lord': 'wh3_main_skill_sla_magic_slaanesh_04_hysterical_frenzy_lord',
    'wh2_main_skill_magic_dark_doombolt_lord': 'wh3_main_skill_sla_magic_slaanesh_06_slicing_shards_lord',
    'wh2_main_skill_magic_dark_soul_stealer_lord': 'wh3_main_skill_sla_magic_slaanesh_07_phantasmagoria_lord',
    'wh2_main_skill_magic_dark_chillwind_power_of_darkness_dummy': 'wh3_main_skill_sla_magic_slaanesh_dummy_lash_of_slaanesh_acquiescence',
}
SUPREME = 'druchii_cult_supreme_sorceress_slaanesh'
M_SUPREME = copy_character('wh2_dlc10_def_supreme_sorceress_dark', SUPREME, 'supreme_sorceress_dark', 'supreme_sorceress_slaanesh',
                           LORD_LORE, {f'agent_subtypes_onscreen_name_override_{SUPREME}': 'Supreme Sorceress (Slaanesh)'}, LORE_ICON,
                           ui_group='wh3_lord_wizard_slaanesh',   # vanilla Slaanesh lord group
                           ability_groups={'wh2_main_lore_dark_magic': 'wh3_main_lore_slaanesh'},
                           magic_lore='wh3_main_lore_slaanesh')   # lore tab in the lord list

# --------------------------------------------------------------------------
# 3. Cultist of Slaanesh (Cult only, female art sets)
# --------------------------------------------------------------------------
CULTIST = 'druchii_cult_cultist_slaanesh'
VANILLA_CULTIST = 'wh3_main_sla_cultist'
M_CULTIST = copy_character(VANILLA_CULTIST, CULTIST, 'cultist', 'cultist', {}, {}, female=True)
for f in CULT_FACTIONS:
    # Overrides the Cult pack's permitted row for the vanilla Cultist (same key: agent+faction+subtype).
    add('faction_agent_permitted_subtypes_tables', agent='dignitary', faction=f, subtype=VANILLA_CULTIST, mod_disabled=True)
assert any(r['effect'] == 'wh3_main_effect_agent_enable_recruitment_sla_cultist' and r['subtype'] == CULTIST
           for r in out_tables['effect_bonus_value_agent_subtype_junctions_tables']), 'recruitment link not copied'

# --------------------------------------------------------------------------
# 3b. Slaver (Cult only, TEST, user 2026-11-29): a hero copy of the High Beastmaster lord
# --------------------------------------------------------------------------
# Same model, portraits, mounts and stats as the High Beastmaster, but a hero of the "engineer" agent type,
# which the Dark Elves never use, so he gets his own recruitment tab (agent_culture_details row in
# section 4, named "Slaver") and his own capacity. CA's precedent: the Druchii Anointed, a Dark Elf hero
# tab on the also-unused runesmith type (dlc27). The vanilla High Beastmaster lord stays as he is.
# Lord -> hero: permitted agent type, art-set agent type and node-set agent key 'engineer'; main unit
# caste 'hero' in the Master's hero UI group; no lord recruitment category; the Master's cost and upkeep.
SLAVER = 'druchii_cult_slaver'
VANILLA_HB = 'wh2_dlc14_def_high_beastmaster'
_before = {t: len(rows) for t, rows in out_tables.items()}
M_SLAVER = copy_character(VANILLA_HB, SLAVER, 'high_beastmaster', 'slaver', {}, {},
                          small_icon='ui/campaign ui/agents/wh_dlc03_lore_beasts.png', ui_group='wh2_dlc14_def_hero_champion')
_master_mu = next(r for r in T('main_units_tables') if r['unit'] == 'wh2_dlc14_def_cha_master_0')
for t, rows in out_tables.items():
    for r in rows[_before.get(t, 0):]:            # only the rows the Slaver copy just added
        if t == 'faction_agent_permitted_subtypes_tables':
            r['agent'] = 'engineer'
        elif t == 'campaign_character_art_sets_tables':
            r['agent_type'] = 'engineer'
        elif t == 'character_skill_node_sets_tables':
            r['agent_key'] = 'engineer'
        elif t == 'agent_subtypes_tables':
            # 2026-12-17 (author): the High Beastmaster's voice called him "High Beastmaster"; CA's generic male
            # Dreadlord voice instead (slavemaster_vanilla.py copies this row for the Dark Elf Slavemaster).
            r.update(recruitment_category='', cost=next(s['cost'] for s in T('agent_subtypes_tables') if s['key'] == 'wh2_dlc14_def_master'),
                     audio_voiceover_actor_group='wh2_main_vo_actor_Dark_Elves_Dreadlord')
        elif t == 'main_units_tables':
            r.update(caste='hero', recruitment_cost=_master_mu['recruitment_cost'], upkeep_cost=_master_mu['upkeep_cost'])
# v28 (user 2026-11-29): the Slaver is now the Slavemaster (a cross between an overseer and a slaver; keys keep
# "slaver" so saves and references stay valid). His rework is section 3c below.
for k in list(loc):
    if k.endswith(tuple(M_SLAVER.values())):
        loc[k] = loc[k].replace('High Beastmasters', 'Slavemasters').replace('High Beastmaster', 'Slavemaster')
loc[f'agent_subtypes_onscreen_name_override_{SLAVER}'] = 'Slavemaster'
loc[f'agent_subtypes_description_text_override_{SLAVER}'] = (
    "Slavemasters drive the Cult's slaves in the pens, the markets and the works, and see that its crossbows never "
    'run dry. Whip and net keep the rabble in line, on the field as in the quarries.')

# --------------------------------------------------------------------------
# 3d. Depraved Noble (user 2026-11-30): the Cult's own Master, a copy of wh2_dlc14_def_master (same models, mounts,
#     stats, cost and agent type "champion", so the same recruitment tab, buildings and capacity). The vanilla Master
#     is disabled for the Cult and its rebels (Masters already recruited stay; his Cult tree, section 5, stays for
#     them). His tree and abilities are reworked in section 3e.
# --------------------------------------------------------------------------
NOBLE = 'druchii_cult_depraved_noble'
VANILLA_MASTER = 'wh2_dlc14_def_master'
M_NOBLE = copy_character(VANILLA_MASTER, NOBLE, 'master', 'depraved_noble', {}, {})
for k in list(loc):
    if k.endswith(tuple(M_NOBLE.values())):
        loc[k] = re.sub(r'\bMasters\b', 'Depraved Nobles', re.sub(r'\bMaster\b', 'Depraved Noble', loc[k]))
loc[f'agent_subtypes_onscreen_name_override_{NOBLE}'] = 'Depraved Noble'
# (2026-12-15: moved below the Depraved Noble's copy, whose units are in a set now.)
# The Cult tech tree's set of the Cultist's battle units (cult_tech_tree.py, The Sorceress's Pupils' ward save, 2026-12-12):
# empty in the Tech-Tree pack, filled here where the units live, with the set row identical to that pack's.
from cult_tech_tree import CULT_CHARACTER_SET_MEMBERS
for _set, _members in CULT_CHARACTER_SET_MEMBERS.items():
    add('unit_sets_tables', key=_set, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
        max_unit_exp_level_inclusive=-1, special_category='')
    for _u in _members:
        # 2026-12-14: + the Slaanesh (Supreme) Sorceresses (Revels of the Dark Prince)
        assert _u in {**M_CULTIST, **M_SORC, **M_SUPREME, **M_NOBLE}.values(), (_u, 'not a Cultist, Sorceress or Noble unit')
        add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
            unit_record=_u, unit_set=_set)
loc[f'agent_subtypes_description_text_override_{NOBLE}'] = (
    'Jaded scions of the old Druchii houses, the Depraved Nobles of the Cult have tasted every pleasure Naggaroth '
    'offers and hunger for more. They duel for sport, host revels that last for weeks and poison rivals at the banquet table.')
_master_agent = next(r['agent'] for r in T('faction_agent_permitted_subtypes_tables') if r['subtype'] == VANILLA_MASTER)
for f in CULT_FACTIONS:
    # Same key as CA's permitted row (agent + faction + subtype): this pack's row wins and switches the Master off.
    add('faction_agent_permitted_subtypes_tables', agent=_master_agent, faction=f, subtype=VANILLA_MASTER, mod_disabled=True)
print('Depraved Noble keys:', len(M_NOBLE), 'recruitment links:',
      sum(1 for r in out_tables.get('effect_bonus_value_agent_subtype_junctions_tables', []) if r['subtype'] == NOBLE))

# --------------------------------------------------------------------------
# 3f. Coven Assassin (author 2026-12-06): the Cult's own assassin, a copy of the Khainite Assassin
#     (wh2_main_def_khainite_assassin: same models, stats, actions, cost, agent type "spy"). Assassins trained by
#     Morathi's coven rather than the temples of Khaine. The vanilla Khainite Assassin stays permitted (start position,
#     see below) but nothing the Cult builds unlocks him any more (his Cult tree, section 5, stays for existing ones). Recruited from the Cult's
#     assassin building (build_cult.py section 9: Veiled Sanctum, tier 3), which uses the Cult's own effect
#     druchii_cult_effect_agent_enable_recruitment_coven_assassin (defined in the Cult pack; its subtype link is here).
#     Cap, rank and action effects are per agent type ("spy"), so CA's Khainite ones and the tech tree's apply to her
#     as well. A starting one spawns near Ghrond (Cult script). Her tree is the vanilla assassin tree for now (Ward of
#     Khaine -> Favour of the Dark Prince, as every Cult tree), ready to be reworked.
# --------------------------------------------------------------------------
COVEN = 'druchii_cult_coven_assassin'
VANILLA_ASSASSIN = 'wh2_main_def_khainite_assassin'
M_COVEN = copy_character(VANILLA_ASSASSIN, COVEN, 'khainite_assassin', 'coven_assassin', {}, {})
for k in list(loc):
    if k.endswith(tuple(M_COVEN.values())):
        loc[k] = re.sub(r'\bKhainite Assassins?\b', lambda m: m.group(0).replace('Khainite', 'Coven'), loc[k])
loc[f'agent_subtypes_onscreen_name_override_{COVEN}'] = 'Coven Assassin'
loc[f'agent_subtypes_description_text_override_{COVEN}'] = (
    "Not every killer of Naggaroth is raised in the temples of Khaine. Morathi's coven trains its own daughters in "
    'poison, seduction and the silent blade, and they kill for the Hag Queen alone.')
# Own long text (author 2026-12-11: no Khaine; the copy had CA's Khainite Assassin text, "chosen warriors of Khaine").
COVEN_LONG = 'druchii_cult_unit_long_text_def_cha_coven_assassin'
add('unit_description_historical_texts_tables', key=COVEN_LONG)
_n = 0
for r in out_tables['land_units_tables']:
    if r['key'] in set(M_COVEN.values()):
        r['historical_description_text'] = COVEN_LONG
        _n += 1
assert _n, 'no Coven Assassin land units'
loc[f'unit_description_historical_texts_text_{COVEN_LONG}'] = (
    "The Coven's assassins are chosen as girls for their grace and their coldness, and raised in Morathi's temples "
    "behind silk curtains and perfumed smoke. They learn every poison of Naggaroth, every lie a courtier tells, and "
    "every place a blade slips between ribs. They kill with a kiss as easily as with a knife, and their targets often "
    "die smiling. They answer to the Hag Queen alone, and no secret in Naggaroth is safe from them for long.")
# The Khainite Assassin stays PERMITTED for the Cult: its start position holds one (swapped out by the Cult script on
# the first tick). (CRASH 12 was first blamed on disabling him; the real cause was the copy's renamed melee weapon,
# see copy_character. Keeping him permitted is the safe choice anyway.) He just can't be recruited: his subtype unlock
# (wh2_main_effect_agent_enable_recruitment_spy_def) only comes from the House of Assassins (the Cult's copy uses the
# Coven effect now) and the Temples of Khaine (disabled for the Cult by CA).
# The Cult's recruitment effect (Cult pack) unlocks her by subtype, as CA's spy effect does the Khainite one.
add('effect_bonus_value_agent_subtype_junctions_tables', bonus_value_id='availability',
    effect='druchii_cult_effect_agent_enable_recruitment_coven_assassin', subtype=COVEN)
# Attributes (author 2026-12-06): no Snipe (Druchii_Units_MOD gives it to the Khainite Assassin only), but the Mark of
# Slaanesh in her own attribute group, so it shows everywhere (the Cult's Mark set only reaches units in an army).
_coven_unit = M_COVEN['wh2_main_def_cha_khainite_assassin_0']
_coven_groups = {r['attribute_group'] for r in out_tables['land_units_tables'] if r['key'] == _coven_unit}
assert len(_coven_groups) == 1 and _coven_groups <= {r['group_name'] for r in out_tables['unit_attributes_groups_tables']}, _coven_groups
_coven_group = _coven_groups.pop()
add('unit_attributes_to_groups_junctions_tables', attribute='mark_slaanesh', attribute_group=_coven_group)
assert not [r for r in out_tables['unit_attributes_to_groups_junctions_tables']
            if r['attribute_group'] == _coven_group and r['attribute'] == 'snipe']
# Melee attack and defence -6 each (author 2026-12-06): 70/42 -> 64/36.
# Missile strength -15% (author 2026-12-06, "not really a battlefield unit"): her own handbow and bolt, copies of CA's
# with damage and AP damage x0.85 (140/40 -> 119/34); the Khainite Assassin keeps CA's.
COVEN_HANDBOW = 'druchii_cult_def_handbow_bolt_coven_assassin'
_v_mw = next(r for r in T('missile_weapons_tables') if r['key'] == 'wh2_main_def_handbow_bolt_khainite_assassin')
_v_pj = next(r for r in T('projectiles_tables') if r['key'] == _v_mw['default_projectile'])
assert (_v_pj['damage'], _v_pj['ap_damage']) == (140, 40), (_v_pj['damage'], _v_pj['ap_damage'])
add('projectiles_tables', **dict(_v_pj, key=COVEN_HANDBOW, damage=round(_v_pj['damage'] * 0.85),
                                 ap_damage=round(_v_pj['ap_damage'] * 0.85)))
add('missile_weapons_tables', **dict(_v_mw, key=COVEN_HANDBOW, default_projectile=COVEN_HANDBOW))
for _r in out_tables['land_units_tables']:
    if _r['key'] == _coven_unit:
        assert (_r['melee_attack'], _r['melee_defence']) == (70, 42), (_r['melee_attack'], _r['melee_defence'])
        _r['melee_attack'] -= 6
        _r['melee_defence'] -= 6
        assert _r['primary_missile_weapon'] == _v_mw['key'], _r['primary_missile_weapon']
        _r['primary_missile_weapon'] = COVEN_HANDBOW
for _t in ('agent_subtypes_tables', 'main_units_tables', 'land_units_tables', 'character_skill_node_sets_tables'):
    assert any(COVEN in str(r.values()) or 'coven_assassin' in str(r.values()) for r in out_tables[_t]), _t
_weapons = {r['key'] for r in T('melee_weapons_tables')} | {r['key'] for r in out_tables.get('melee_weapons_tables', [])}
assert all(r['primary_melee_weapon'] in _weapons for r in out_tables['land_units_tables'] if r['key'] == _coven_unit)
print('Coven Assassin keys:', len(M_COVEN), {k: v for k, v in M_COVEN.items() if 'skill_node' not in k})
CHARACTER_MAPS = (M_SORC, M_SUPREME, M_CULTIST, M_SLAVER, M_NOBLE, M_COVEN)

# --------------------------------------------------------------------------
# 5. Cult skill trees (user 2026-11-26)
# --------------------------------------------------------------------------
# Sorceresses (every lore): no Cold One mount; a one-level Gate of Slaanesh (one use per battle) at
# the end of the top line. Supreme Sorceresses (every lore): no Cold One or Manticore mount; Student
# of the Dark Tower moved from their third line to the top line, then Gate of Slaanesh (all levels).
# The vanilla lores are shared with every Dark Elf faction, so the Cult gets its own trees: a node set
# per subtype with faction_key = the Cult (CA's method, e.g. Avelorn's own Handmaiden tree; a faction
# set replaces the general one). The Slaanesh copies (sections 1-2) are Cult-only already and are
# changed in place.
# Cultist of Slaanesh: Mistress of Disciples -> Mistress of Debauchery (Disciple Army budget, a
# Slaanesh-faction feature, replaced by +10 growth in her province); Establish Cult (skill and the
# agent action, a Slaanesh-faction feature) -> Maintain Slave Stock (+6 / +12 / +18 slaves per turn);
# Dechala's faction-only node dropped. Her Chaos Warshrine mount is the vanilla Champions of Chaos
# unit (generic auras, nothing Chaos-faction-specific), so it's left as is.
# Gates (2026-11-29): the Cult's own Gate / Greater Gate (cult_gates.py, shared with the Morathi pack) that
# recharge without melee; GATE_SINGLE (one level) is made there too.
from cult_gates import add_cult_gates, add_favour_skill, GATE_SINGLE
GATE_SKILLS, GATE_ABILITIES = add_cult_gates(add, loc, db, table, loc_vanilla)
GATE = GATE_SKILLS['wh3_main_skill_sla_cultist_unique_gate_of_slaanesh']
STUDENT = 'wh2_twa03_skill_supreme_sorceress_unique_1'
SKILL_TABLES = {   # table: column holding the skill key
    'character_skills_tables': 'key', 'character_skill_level_details_tables': 'skill_key',
    'character_skill_level_to_effects_junctions_tables': 'character_skill_key',
    'character_skill_utilization_hints_junctions_tables': 'key',
}


def new_skill(src, new, name=None, description=None, levels=None, drop=(), extra=(), image=None):
    """A copy of a vanilla skill: only `levels` (all if None), minus effects in `drop`, plus `extra`
    (level, effect, scope, value) rows."""
    for t, col in SKILL_TABLES.items():
        for r in T(t):
            if r[col] != src:
                continue
            if levels is not None and 'level' in r and r['level'] not in levels:
                continue
            if t == 'character_skill_level_to_effects_junctions_tables' and r['effect_key'] in drop:
                continue
            row = dict(r, **{col: new})
            if t == 'character_skills_tables' and image:
                row['image_path'] = image
            add(t, **row)
    for level, effect, scope, value in extra:
        add('character_skill_level_to_effects_junctions_tables', character_skill_key=new, effect_key=effect,
            effect_scope=scope, level=level, value=value)
    loc[f'character_skills_localised_name_{new}'] = name or loc_vanilla.get(f'character_skills_localised_name_{src}', '')
    loc[f'character_skills_localised_description_{new}'] = description or loc_vanilla.get(
        f'character_skills_localised_description_{src}', '')


# (GATE_SINGLE: cult_gates.py.)


def drop_rows(table_name, pred):
    out_tables[table_name] = [r for r in out_tables.get(table_name, []) if not pred(r)]


def set_nodes(set_key):
    """The node rows (in out_tables, so edits stick) of one of our node sets."""
    keys = {r['item'] for r in out_tables['character_skill_node_set_items_tables'] if r['set'] == set_key}
    return [r for r in out_tables['character_skill_nodes_tables'] if r['key'] in keys]


def remove_nodes(set_key, keys):
    drop_rows('character_skill_nodes_tables', lambda r: r['key'] in keys)
    drop_rows('character_skill_node_set_items_tables', lambda r: r['set'] == set_key and r['item'] in keys)
    drop_rows('character_skill_node_links_tables', lambda r: r['parent_key'] in keys or r['child_key'] in keys)
    drop_rows('character_skill_nodes_skill_locks_tables', lambda r: r['character_skill_node'] in keys)
    drop_rows('character_skill_node_ancillary_locks_tables', lambda r: r['character_skill_node'] in keys)


def add_node(set_key, key, skill, indent, tier):
    add('character_skill_nodes_tables', campaign_key='', character_skill_key=skill, faction_key='', indent=indent,
        key=key, tier=tier, subculture='', points_on_creation=0, required_num_parents=0, visible_in_ui=True)
    add('character_skill_node_set_items_tables', set=set_key, item=key, mod_disabled=False)


def rework_sorceress_tree(set_key, lord):
    nodes = set_nodes(set_key)
    mounts = ('_mount_cold_one', '_mount_manticore') if lord else ('_mount_cold_one',)
    gone = {n['key'] for n in nodes if n['character_skill_key'].endswith(mounts)}
    assert len(gone) == len(mounts), (set_key, gone)
    remove_nodes(set_key, gone)
    nodes = [n for n in nodes if n['key'] not in gone]
    top = sorted([n for n in nodes if n['indent'] == 0 and n['tier'] < 28], key=lambda n: n['tier'])
    if lord:
        student = [n for n in nodes if n['character_skill_key'] == STUDENT]
        assert len(student) == 1, set_key
        student[0]['indent'] = 0
        top.append(student[0])
    for tier, n in enumerate(top):
        n['tier'] = tier
    add_node(set_key, f'{set_key}__gate_of_slaanesh', GATE if lord else GATE_SINGLE, 0, len(top))


# Cult-only trees for vanilla subtypes.
VANILLA_SETS = {r['agent_subtype_key']: r for r in T('character_skill_node_sets_tables') if not r['faction_key']}


def cult_tree_copy(subtype):
    """A full copy of a vanilla subtype's tree as a Cult-only node set (faction_key = the Cult)."""
    src_set = VANILLA_SETS[subtype]
    new_set = 'druchii_cult_' + strip_prefix(src_set['key'])
    add('character_skill_node_sets_tables', **dict(src_set, key=new_set, faction_key=FACTION))
    items = [r['item'] for r in T('character_skill_node_set_items_tables') if r['set'] == src_set['key'] and not r['mod_disabled']]
    nmap = {k: f'{new_set}__{strip_prefix(k)}' for k in items}
    for r in T('character_skill_nodes_tables'):
        if r['key'] in nmap:
            add('character_skill_nodes_tables', **dict(r, key=nmap[r['key']]))
    for k in items:
        add('character_skill_node_set_items_tables', set=new_set, item=nmap[k], mod_disabled=False)
    for r in T('character_skill_node_links_tables'):
        if r['parent_key'] in nmap and r['child_key'] in nmap:
            add('character_skill_node_links_tables', **dict(r, parent_key=nmap[r['parent_key']], child_key=nmap[r['child_key']]))
    for r in T('character_skill_nodes_skill_locks_tables'):
        if r['character_skill_node'] in nmap:
            add('character_skill_nodes_skill_locks_tables', **dict(r, character_skill_node=nmap[r['character_skill_node']]))
    for r in T('character_skill_node_ancillary_locks_tables'):
        if r['character_skill_node'] in nmap:
            add('character_skill_node_ancillary_locks_tables', **dict(r, character_skill_node=nmap[r['character_skill_node']]))
    return new_set


LORD_SETS = []   # the Cult's lord trees (red line swapped below)
for subtype, lord in [('wh2_main_def_sorceress_dark', False), ('wh2_main_def_sorceress_fire', False),
                      ('wh2_main_def_sorceress_shadow', False), ('wh2_dlc10_def_sorceress_death', False),
                      ('wh2_dlc10_def_sorceress_beasts', False), ('wh2_dlc10_def_supreme_sorceress_dark', True),
                      ('wh2_dlc10_def_supreme_sorceress_fire', True), ('wh2_dlc10_def_supreme_sorceress_shadow', True),
                      ('wh2_dlc10_def_supreme_sorceress_death', True), ('wh2_dlc10_def_supreme_sorceress_beasts', True)]:
    new_set = cult_tree_copy(subtype)
    rework_sorceress_tree(new_set, lord)
    if lord:
        LORD_SETS.append(new_set)
# High Beastmaster: no longer a Cult lord (user 2026-11-29; his Cult-only tree of 2026-11-26 is gone). The
# Cult pack disables him for the Cult and its rebels (build_cult.py section 16).
# Master and Khainite Assassin: Cult trees only for Favour of the Dark Prince (user 2026-11-29; swapped below).
for subtype in ('wh2_dlc14_def_master', 'wh2_main_def_khainite_assassin'):
    cult_tree_copy(subtype)

# The Slaanesh copies (already Cult-only).
def our_set(subtype):
    sets = [r['key'] for r in out_tables['character_skill_node_sets_tables'] if r['agent_subtype_key'] == subtype]
    assert len(sets) == 1, (subtype, sets)
    return sets[0]


rework_sorceress_tree(our_set(SORC), False)
rework_sorceress_tree(our_set(SUPREME), True)
LORD_SETS.append(our_set(SUPREME))

# Red line (user 2026-11-26): the Cult's own Line Breaker, Sheafmaster and Lash Master
# (cult_army_skills.py, shared with the Morathi pack) in every Cult lord tree.
from cult_army_skills import add_cult_army_skills
ARMY_SKILLS = add_cult_army_skills(add, loc, db, table, loc_vanilla)
for set_key in LORD_SETS:
    n = 0
    for node in set_nodes(set_key):
        if node['character_skill_key'] in ARMY_SKILLS:
            node['character_skill_key'] = ARMY_SKILLS[node['character_skill_key']]
            n += 1
    assert n == 10, (set_key, n)
# Supreme Sorceresses only: Strength Through Spite -> Soporific Musk (user 2026-11-26; the High Beastmaster keeps it).
from cult_army_skills import add_soporific_musk_skill
MUSK = add_soporific_musk_skill(add, loc, db, table)
for set_key in LORD_SETS:
    if 'high_beastmaster' in set_key:
        continue
    hits = [node for node in set_nodes(set_key) if node['character_skill_key'] in MUSK]
    assert len(hits) == 1, (set_key, len(hits))
    hits[0]['character_skill_key'] = MUSK[hits[0]['character_skill_key']]
# Supreme Sorceresses only: Kindle the Fury -> Veil of Excess (barrier +600; user 2026-11-26).
from cult_army_skills import add_veil_skill
VEIL = add_veil_skill(add, loc, db, table)
for set_key in LORD_SETS:
    if 'high_beastmaster' in set_key:
        continue
    hits = [node for node in set_nodes(set_key) if node['character_skill_key'] in VEIL]
    assert len(hits) == 1, (set_key, len(hits))
    hits[0]['character_skill_key'] = VEIL[hits[0]['character_skill_key']]
# Supreme Sorceresses only: the Cult's Names of Power (Arcane / Revered / Aristocratic; user 2026-11-29;
# cult_names_of_power.py). The High Beastmaster keeps the vanilla names.
from cult_names_of_power import add_names_of_power
NOP, NOP_SCRIPT = add_names_of_power(add, loc, T, loc_vanilla, new_key)
for set_key in LORD_SETS:
    if 'high_beastmaster' in set_key:
        continue
    hits = [node for node in set_nodes(set_key) if node['character_skill_key'] in NOP]
    assert len(hits) == 3, (set_key, len(hits))
    for node in hits:
        node['character_skill_key'] = NOP[node['character_skill_key']]
_lua = os.path.join(root, 'script', 'campaign', 'mod', 'druchii_cult_names_of_power.lua')
os.makedirs(os.path.dirname(_lua), exist_ok=True)
open(_lua, 'w', encoding='utf-8', newline='\n').write(NOP_SCRIPT)

# Cultist of Slaanesh.
CULTIST_SET = our_set(CULTIST)
cultist_nodes = set_nodes(CULTIST_SET)


def cultist_node(skill):
    hits = [n for n in cultist_nodes if n['character_skill_key'] == skill]
    assert len(hits) == 1, skill
    return hits[0]


MISTRESS = 'druchii_cult_skill_sla_cultist_mistress_of_debauchery'
new_skill('wh3_dlc27_skill_sla_cultist_personal_1', MISTRESS, name='Mistress of Debauchery',
          description='Where the Cultist goes, revelry follows, and the people flock to the province to share in it.',
          drop={'wh3_main_effect_force_all_summon_disciple_army_budget'},
          extra=[(1, 'wh_main_effect_province_growth_characters', 'character_to_province_own', 10.0)])
cultist_node('wh3_dlc27_skill_sla_cultist_personal_1')['character_skill_key'] = MISTRESS

SLAVE_STOCK = 'druchii_cult_skill_sla_cultist_maintain_slave_stock'
new_skill('wh3_main_skill_sla_hero_hinder_settlement_establish_cult', SLAVE_STOCK, name='Maintain Slave Stock',
          description='The Cultist keeps the pens of the Cult full, so there are always bodies for its rites and revels.',
          drop={'wh3_main_effect_agent_action_hinder_settlement_establish_cult_cost_mod'}, image='campaign_slaves.png',
          extra=[(lvl, 'wh3_main_effect_agent_action_passive_def_slaves_effect', 'character_to_faction_when_on_map_unseen', v)
                 for lvl, v in ((1, 6.0), (2, 12.0), (3, 18.0))])
cultist_node('wh3_main_skill_sla_hero_hinder_settlement_establish_cult')['character_skill_key'] = SLAVE_STOCK
# The slaves effect's scope (..._unseen) is hidden in tooltips, so the skill showed no effects (author,
# 2026-11-26). CA's slave-income skill pairs it with a visible text effect; this is the same idea: a
# display-only effect (no bonus value) with the same numbers, on the character.
SLAVE_STOCK_LINE = 'druchii_cult_effect_cultist_slave_stock_display'
add('effects_tables', effect=SLAVE_STOCK_LINE, icon='slaves.png', priority=1, icon_negative='slaves.png',
    category='campaign', is_positive_value_good=True)
loc[f'effects_description_{SLAVE_STOCK_LINE}'] = 'Slaves: %+n per turn for the faction'
for lvl, v in ((1, 6.0), (2, 12.0), (3, 18.0)):
    add('character_skill_level_to_effects_junctions_tables', character_skill_key=SLAVE_STOCK, effect_key=SLAVE_STOCK_LINE,
        effect_scope='character_to_character_own', level=lvl, value=v)

CULTIST_ACTIONS = 'druchii_cult_skill_all_dummy_agent_actions_sla_cultist'
new_skill('wh3_main_skill_all_dummy_agent_actions_sla_cultist', CULTIST_ACTIONS,
          drop={'wh3_main_effect_agent_action_enable_dignitary_hinder_settlement_establish_cult'})
cultist_node('wh3_main_skill_all_dummy_agent_actions_sla_cultist')['character_skill_key'] = CULTIST_ACTIONS

dechala = [n['key'] for n in cultist_nodes if n['faction_key']]
assert len(dechala) == 1, dechala
remove_nodes(CULTIST_SET, set(dechala))

# Slaver tree (test): the High Beastmaster's own lines (mounts, uniques, Names of Power, beast line, combat
# line) are kept; the lord-only lines (army red line, lord campaign line, lord immortality / mentor / army of
# renown, lord background skills) are replaced by the Master's hero lines (hero immortality / mentor, hero
# campaign line, hero background skills) and a hidden actions skill with engineer actions (a hero can only
# use actions of his own agent type; the Master's are champion actions). The beast skills work on the army
# through the general (general_to_force_own), which does nothing for a hero, so they get copies with
# character_to_force_own.
SLAVER_SET = our_set(SLAVER)
NODES_V = {r['key']: r for r in T('character_skill_nodes_tables')}
# Most High Beastmaster node keys don't contain "high_beastmaster", so the copy reused them as shared
# vanilla nodes; editing those would change the vanilla lord. The Slaver set gets its own copy of each.
_own = {n['key'] for n in out_tables['character_skill_nodes_tables']}
_shared = {r['item']: f'{SLAVER_SET}__{strip_prefix(r["item"])}' for r in out_tables['character_skill_node_set_items_tables']
           if r['set'] == SLAVER_SET and r['item'] not in _own}
for r in out_tables['character_skill_node_set_items_tables']:
    if r['set'] == SLAVER_SET and r['item'] in _shared:
        add('character_skill_nodes_tables', **dict(NODES_V[r['item']], key=_shared[r['item']]))
        r['item'] = _shared[r['item']]
_inv = {v: k for k, v in M_SLAVER.items()}
_set_items_v = {_inv.get(r['item'], r['item']) for r in out_tables['character_skill_node_set_items_tables'] if r['set'] == SLAVER_SET}
_set_items_v |= set(_shared)
_to_new = lambda k: _shared.get(k) or M_SLAVER.get(k, k)
_slaver_keys = set(M_SLAVER.values())
for r in out_tables.get('character_skill_node_links_tables', []):
    if r['parent_key'] in _slaver_keys or r['child_key'] in _slaver_keys:   # copied link, one end was shared
        r['parent_key'], r['child_key'] = _to_new(r['parent_key']), _to_new(r['child_key'])
_links_done = {(r['parent_key'], r['child_key']) for r in out_tables.get('character_skill_node_links_tables', [])}
for r in T('character_skill_node_links_tables'):
    if r['parent_key'] in _set_items_v and r['child_key'] in _set_items_v:
        p, c = _to_new(r['parent_key']), _to_new(r['child_key'])
        if (p, c) not in _links_done:
            add('character_skill_node_links_tables', **dict(r, parent_key=p, child_key=c))
for t in ('character_skill_nodes_skill_locks_tables', 'character_skill_node_ancillary_locks_tables'):
    for r in T(t):
        if r['character_skill_node'] in _shared:
            add(t, **dict(r, character_skill_node=_shared[r['character_skill_node']]))
_items = [r for r in out_tables['character_skill_node_set_items_tables'] if r['set'] == SLAVER_SET]
_node = lambda k: next(n for n in out_tables['character_skill_nodes_tables'] if n['key'] == k)
_lord_only = {'wh3_main_skill_all_army_of_renown_lord', 'wh2_main_skill_all_immortality_lord', 'wh3_main_skill_all_mentor_lord'}
_gone = {i['item'] for i in _items if _node(i['item'])['indent'] in (4, 5, 6) or _node(i['item'])['character_skill_key'] in _lord_only}
remove_nodes(SLAVER_SET, _gone)
assert len(_gone) == 13 + 11 + 17 + 3, len(_gone)

MASTER_SET = 'wh2_dlc14_skill_node_set_def_master'
_master_items = [r['item'] for r in T('character_skill_node_set_items_tables') if r['set'] == MASTER_SET and not r['mod_disabled']]
_borrow = {k: f'{SLAVER_SET}__{strip_prefix(k)}' for k in _master_items
           if NODES_V[k]['indent'] in (5, 6, 8) or NODES_V[k]['character_skill_key'] in
           {'wh2_main_skill_all_immortality_hero', 'wh3_main_skill_all_mentor_hero'}}
for k, new in _borrow.items():
    add('character_skill_nodes_tables', **dict(NODES_V[k], key=new))
    add('character_skill_node_set_items_tables', set=SLAVER_SET, item=new, mod_disabled=False)
for r in T('character_skill_node_links_tables'):
    if r['parent_key'] in _borrow and r['child_key'] in _borrow:
        add('character_skill_node_links_tables', **dict(r, parent_key=_borrow[r['parent_key']], child_key=_borrow[r['child_key']]))
for t, col in (('character_skill_nodes_skill_locks_tables', 'character_skill_node'),
               ('character_skill_node_ancillary_locks_tables', 'character_skill_node')):
    for r in T(t):
        if r[col] in _borrow:
            add(t, **dict(r, **{col: _borrow[r[col]]}))
assert len(_borrow) == 6 + 16 + 1 + 2, len(_borrow)
slaver_nodes = set_nodes(SLAVER_SET)

# --------------------------------------------------------------------------
# 3c. The Slavemaster (user 2026-11-29): slaves, income and building works on the campaign map; anti-infantry,
#     a net and crossbow supply in battle. Out: the Manticore mount, the Names of Power (a lord feature), the
#     beast line, Beast Tamer and Beastslaver. No skill cuts diktat slave costs (none did before either).
# --------------------------------------------------------------------------
OV = 'druchii_cult_skill_def_overseer_'
_fx = {r['effect']: r for r in T('effects_tables')}
_all_effects = lambda sk: {r['effect_key'] for r in T('character_skill_level_to_effects_junctions_tables')
                           if r['character_skill_key'] == sk}
_out = {n['key'] for n in slaver_nodes if n['indent'] in (1, 2) or n['character_skill_key'].endswith('_mount_manticore')
        or 'beast_tamer' in n['character_skill_key'] or 'beastslaver' in n['character_skill_key']}
assert len(_out) == 3 + 5 + 3, len(_out)       # Names of Power x3, beast line x5, Manticore, Beast Tamer, Beastslaver
remove_nodes(SLAVER_SET, _out)

# Battle: Hunter's Trap (2026-12-02, author; was Slaver's Net, a copy of Aranessa's Spearfisher's Net). A copy of
# Markus Wulfhart's Hunter's Trap: ground-targeted, every enemy within 35 m is held in place for 22 s (CA's values),
# 90 s recharge, 100 m range. Uses as before: 1, the skill's levels 2 and 3 add one each. Keys keep "slavers_net"
# so saves and the vanilla Slavemaster copy (slavemaster_vanilla.py) stay valid.
NET_SRC = 'wh2_dlc13_lord_abilities_hunters_trap'
NET = 'druchii_cult_character_abilities_slavers_net'
NET_PHASE = 'druchii_cult_slavers_net'
NET_ENABLE = 'druchii_cult_effect_ability_enable_slavers_net'
_uids = {r['unique_id'] for r in T('unit_special_abilities_tables')}
_uid = zlib.crc32(NET.encode()) & 0x7fffffff
while _uid in _uids:
    _uid = (_uid + 1) & 0x7fffffff
for r in T('unit_abilities_tables'):
    if r['key'] == NET_SRC:
        add('unit_abilities_tables', **dict(r, key=NET))
for r in T('unit_special_abilities_tables'):
    if r['key'] == NET_SRC:
        # v32 (user): 1 use; the skill's levels 2 and 3 add one each (CA's uses_mod, as on Sand Storm).
        add('unit_special_abilities_tables', **dict(r, key=NET, unique_id=_uid, num_uses=1))
for r in T('special_ability_phases_tables'):
    if r['id'] == NET_SRC:
        add('special_ability_phases_tables', **dict(r, id=NET_PHASE))
for r in T('special_ability_phase_stat_effects_tables'):
    if r['phase'] == NET_SRC:
        add('special_ability_phase_stat_effects_tables', **dict(r, phase=NET_PHASE))
for r in T('special_ability_to_special_ability_phase_junctions_tables'):
    if r['special_ability'] == NET_SRC:
        add('special_ability_to_special_ability_phase_junctions_tables', **dict(r, special_ability=NET, phase=NET_PHASE))
for t in ('special_ability_to_invalid_target_flags_tables', 'special_ability_to_invalid_usage_flags_tables'):
    for r in T(t):
        if r['special_ability'] == NET_SRC:
            add(t, **dict(r, special_ability=NET))
add('effects_tables', **dict(_fx['wh_main_effect_ability_enable_foe-seeker'], effect=NET_ENABLE))
add('effect_bonus_value_unit_ability_junctions_tables', effect=NET_ENABLE, bonus_value_id='enable', unit_ability=NET)
loc[f'unit_abilities_onscreen_name_{NET}'] = "Hunter's Trap"
loc[f'unit_abilities_tooltip_text_{NET}'] = ('Snares, nets and barbed chains spring up around the quarry. Whatever is caught stays '
                                             'where it is, ready for the whip or the Sorceress.')
loc[f'effects_description_{NET_ENABLE}'] = 'Ability: "Hunter\'s Trap"'
NET_USES = 'druchii_cult_effect_ability_uses_slavers_net'
add('effects_tables', **dict(_fx['wh2_dlc09_effect_ability_uses_sand_storm'], effect=NET_USES))
add('effect_bonus_value_unit_ability_junctions_tables', effect=NET_USES, bonus_value_id='uses_mod', unit_ability=NET)
loc[f'effects_description_{NET_USES}'] = "Uses: %+n for \"Hunter's Trap\""
new_skill('wh_main_skill_all_all_self_foe-seeker', OV + 'slavers_net', name="Hunter's Trap",
          description="No quarry escapes a Slavemaster's traps for long.", drop={'wh_main_effect_ability_enable_foe-seeker'},
          extra=[(lv, NET_ENABLE, 'character_to_character_own', 1.0) for lv in (1, 2, 3)]
          + [(2, NET_USES, 'character_to_character_own', 1.0), (3, NET_USES, 'character_to_character_own', 2.0)],
          image='wh2_dlc13_skill_hunters_trap.png')
# From rank 4 (v32, user).
for _r in out_tables['character_skills_tables']:
    if _r['key'] == OV + 'slavers_net':
        _r['unlocked_at_rank'] = 4
# 2026-12-16 (author): level 2 three ranks later, level 3 six ranks later (ranks 7 and 10)
for _lv, _rank in ((1, 4), (2, 7), (3, 10)):
    add('character_skill_level_details_tables', campaign_key='', faction_key='', image_path='', level=_lv,
        skill_key=OV + 'slavers_net', subculture_key='', unlocked_at_rank=_rank)
# Anti-infantry, on himself.
new_skill('wh2_dlc11_skill_all_lord_self_blade_master', OV + 'flaying_lash', name='Flaying Lash',
          description='The lash finds the gaps in every shield wall.', drop=_all_effects('wh2_dlc11_skill_all_lord_self_blade_master'),
          extra=[(1, 'wh_main_effect_character_stat_bonus_vs_infantry', 'character_to_character_own', 12.0),
                 (2, 'wh_main_effect_character_stat_bonus_vs_infantry', 'character_to_character_own', 20.0)])
# Crossbow supply for his army: Darkshards (both, and the Cult's own copy), Black Ark Corsairs (Handbows), Dark
# Riders (Repeater Crossbows), Shades, Raven Heralds, the Bolt-fiends, Devotees of Slaanesh (Crossbows), Reaper Bolt
# Throwers. Hero effects on the army: character_to_force_own (as the Slaver's beast skills were).
XB_SET = 'druchii_cult_set_overseer_crossbows'
XB_UNITS = ['wh2_main_def_inf_darkshards_0', 'wh2_main_def_inf_darkshards_1', 'druchii_cult_def_inf_darkshards_0',
            'wh2_main_def_inf_black_ark_corsairs_1', 'wh2_main_def_cav_dark_riders_2', 'wh2_main_def_inf_shades_0',
            'wh2_main_def_inf_shades_1', 'wh2_main_def_inf_shades_2', 'wh2_dlc10_def_cav_raven_heralds_ror_0',
            'wh2_dlc10_def_inf_the_bolt_fiends_ror_0', 'wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows',
            'wh2_main_def_art_reaper_bolt_thrower']
add('unit_sets_tables', key=XB_SET, use_unit_exp_level_range=False, min_unit_exp_level_inclusive=-1,
    max_unit_exp_level_inclusive=-1, special_category='')
for u in XB_UNITS:
    add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='', unit_record=u,
        unit_set=XB_SET)
AMMO = 'druchii_cult_effect_force_stat_ammunition_overseer_crossbows'
RELOAD = 'druchii_cult_effect_force_stat_reload_time_reduction_overseer_crossbows'
for eff, template, bonus, text in (
        (AMMO, 'wh2_main_effect_force_stat_ammunition_def_crossbow_boltthrower_corsair', 'ammo_mod', 'Ammunition: %+n% for crossbow units'),
        (RELOAD, 'wh2_main_effect_force_stat_reload_time_reduction_crossbow_boltthrower_corsair', 'reload',
         'Reload time reduction: %+n% for crossbow units')):
    add('effects_tables', **dict(_fx[template], effect=eff))
    add('effect_bonus_value_ids_unit_sets_tables', bonus_value_id=bonus, effect=eff, unit_set=XB_SET)
    loc[f'effects_description_{eff}'] = text
new_skill('wh2_main_skill_def_army_buff_missile', OV + 'ammunition_train', name='Ammunition Train',
          description='Slaves bearing bundles of bolts follow every crossbow company the Slavemaster drives.',
          drop=_all_effects('wh2_main_skill_def_army_buff_missile'),
          extra=[(1, AMMO, 'character_to_force_own', 12.0), (2, AMMO, 'character_to_force_own', 24.0)])
new_skill('wh2_main_skill_def_combat_deadeye', OV + 'drilled_loaders', name='Drilled Loaders',
          description='Loaders who fumble a bolt feel the whip before the bolt leaves the stock.',
          drop=_all_effects('wh2_main_skill_def_combat_deadeye'),
          extra=[(1, RELOAD, 'character_to_force_own', 8.0), (2, RELOAD, 'character_to_force_own', 12.0)])
# v32 (user): the Net on line 1 (empty since the Names of Power went), the other three on line 2.
add_node(SLAVER_SET, f'{SLAVER_SET}__overseer_slavers_net', OV + 'slavers_net', 1, 0)
for tier, skill in enumerate(('flaying_lash', 'ammunition_train', 'drilled_loaders')):
    add_node(SLAVER_SET, f'{SLAVER_SET}__overseer_{skill}', OV + skill, 2, tier)
# Feasting on Fear (2026-12-02, author): CA's Keeper of Secrets passive (heals while enemies nearby waver), as the last
# skill of the combat line (line 3, tier 10: Beastslaver's empty slot). One level, from rank 5, as CA's.
new_skill('wh3_main_skill_sla_exalted_keeper_of_secrets_unique_feasting_on_fear', OV + 'feasting_on_fear',
          name='Feasting on Fear', description="The terror of the pens is meat and drink to the Slavemaster.")
add_node(SLAVER_SET, f'{SLAVER_SET}__overseer_feasting_on_fear', OV + 'feasting_on_fear', 3, 10)
# 2026-12-03 (author): the arrow from the tier-9 skill (a REQUIRED link, a copy of the line's own tier 8 -> 9 link;
# Beastslaver's link went with its node).
_l3 = sorted((n['tier'], n['key']) for n in set_nodes(SLAVER_SET) if n['indent'] == 3)
_t9 = next(k for t, k in _l3 if t == 9)
_link = next(r for r in out_tables['character_skill_node_links_tables'] if r['child_key'] == _t9)
add('character_skill_node_links_tables', **dict(_link, parent_key=_t9, child_key=f'{SLAVER_SET}__overseer_feasting_on_fear'))

# Campaign line (the Master's hero line): Train Army -> Taskmaster, Assault Units -> Slave Pens; Master of Works and
# (Labour Gangs, added 2026-11-29, removed 2026-12-03 by the author); Boost Income, Damage Walls, Wound and Specialist stay.
SLAVES_PER_TURN = 'wh3_main_effect_agent_action_passive_def_slaves_effect'     # "Slaves: n per turn" (as the Assassin's)
SLAVE_INCOME = 'wh3_main_effect_economy_gdp_mod_slaves'
PROVINCE = 'character_to_region_own_provincewide'
new_skill('wh2_dlc14_skill_def_master_unique_sycophantic_schemer', OV + 'taskmaster', name='Taskmaster',
          description='Under the Slavemaster, every slave earns his keep and then some.',
          drop=_all_effects('wh2_dlc14_skill_def_master_unique_sycophantic_schemer'),
          extra=[(1, SLAVE_INCOME, PROVINCE, 10.0), (2, SLAVE_INCOME, PROVINCE, 20.0)])
# v33 (user): CA's agent slaves effect only exists with an unseen scope, and an unseen line never shows in a skill
# (CA's own slave skill shows its action-buff line instead; a text-only twin didn't show either). So this uses the
# Slaver follower's slaves effect (pooled resource factor "characters") with the visible character_to_faction scope.
SLAVES_VISIBLE = ('wh3_main_pooled_resource_def_slaves_characters_gained', 'character_to_faction')
new_skill('wh2_main_skill_all_hero_passive_increase_slave_income', OV + 'slave_pens', name='Slave Pens', levels={1, 2},
          description='The pens are never empty for long.', drop=_all_effects('wh2_main_skill_all_hero_passive_increase_slave_income'),
          extra=[(1, SLAVES_VISIBLE[0], SLAVES_VISIBLE[1], 5.0), (2, SLAVES_VISIBLE[0], SLAVES_VISIBLE[1], 10.0)])
new_skill('wh2_dlc09_skill_tmb_necrotect_master_constructor', OV + 'master_of_works', name='Master of Works',
          description='Slave labour costs the Cult nothing but the slaves.',
          drop=_all_effects('wh2_dlc09_skill_tmb_necrotect_master_constructor'),
          extra=[(1, 'wh_main_effect_building_construction_cost_mod', PROVINCE, -10.0),
                 (2, 'wh_main_effect_building_construction_cost_mod', PROVINCE, -20.0)])
# Labour Gangs removed (2026-12-03, author).
_line5 = {n['character_skill_key']: n for n in set_nodes(SLAVER_SET) if n['indent'] == 5}
_line5['wh2_main_skill_all_hero_assist_army_training']['character_skill_key'] = OV + 'taskmaster'
_line5['wh2_main_skill_all_hero_hinder_army_assault_units']['character_skill_key'] = OV + 'slave_pens'
add_node(SLAVER_SET, f'{SLAVER_SET}__overseer_master_of_works', OV + 'master_of_works', 5, 6)

# Followers (user 2026-11-29; slavemaster_followers.py, shared with Druchii_Units_MOD): five Dark Elf followers may go to
# engineers, and three captives of his own come with his skills (the vanilla version copies these grants too).
from slavemaster_followers import add_slavemaster_followers, DAWI, HUNG, SKINK
print('Slavemaster followers:', add_slavemaster_followers(add, loc, db, table))
for skill, level, follower in ((OV + 'master_of_works', 2, DAWI), (OV + 'slave_pens', 2, HUNG), (OV + 'slavers_net', 1, SKINK)):
    add('character_skill_level_to_ancillaries_junctions_tables', granted_ancillary=follower, skill=skill, level=level)

# Anti-infantry, not anti-large: his spear and whip on foot get Bonus vs Infantry 25 instead of Bonus vs Large 25 (the
# Scourgerunner's weapon is anti-infantry already, 28). Card lines: Anti-Large -> Anti-Infantry; the chariot gets it too.
_hbw = next(r for r in T('melee_weapons_tables') if r['key'] == 'wh2_dlc14_def_high_beastmaster_spear_and_whip')
OV_WEAPON = 'druchii_cult_def_overseer_spear_and_whip'
# v32 stats (user: too strong for a support hero): damage 200 + 110 AP (was the lord's 310 + 130).
add('melee_weapons_tables', **dict(_hbw, key=OV_WEAPON, bonus_v_large=0, bonus_v_infantry=_hbw['bonus_v_large'],
                                   damage=200, ap_damage=110))
_foot = M_SLAVER['wh2_dlc14_def_cha_high_beastmaster_0']
_chariot = M_SLAVER['wh2_dlc14_def_cha_high_beastmaster_1']
_n = 0
for r in out_tables['land_units_tables']:
    if r['key'] == _foot:
        assert r['primary_melee_weapon'] == _hbw['key'], r['primary_melee_weapon']
        r['primary_melee_weapon'] = OV_WEAPON
        _n += 1
assert _n == 1
for r in out_tables['ui_unit_bullet_point_unit_overrides_tables']:
    if r['unit_key'] == _foot and r['bullet_point'] == 'anti_large':
        r['bullet_point'] = 'anti_infantry'
add('ui_unit_bullet_point_unit_overrides_tables', bullet_point='anti_infantry', unit_key=_chariot)

# v32 stats (user 2026-11-29: too strong for an engineer-slot support hero). Judged against the Chaos Dwarf Overseer
# (55/55, 4958 HP, armour 120) and the Dwarf Master Engineer (38/30, 3908 HP), with the elf/dwarf gaps at equal tier
# (Dreadlord vs Dwarf Lord, Dreadspears vs Dwarf Warriors: melee attack about +18%, defence -10%, hit points -18%,
# armour -25 to -50%, speed +12 to 18%), landing near the Dark Elf Master (36/50, 3700 HP): melee attack 46 (was 50),
# defence 40 (55), leadership 75 (80), hit points 3500 on foot (3928; the chariot loses the same), charge bonus 24 (40),
# the Dark Elf hero speed 3.6 / charge 4.4 (the High Beastmaster's body runs 4.6 / 5.4; own copy, CA's is shared with
# the lord), chariot weapon 170 + 85 (240 + 120). Armour stays 50 (+5 from the Khaitan).
_ent = next(r for r in T('battle_entities_tables') if r['key'] == 'wh2_dlc14_def_infantry_hero_beastmaster_blood')
_hero_ent = next(r for r in T('battle_entities_tables') if r['key'] == 'wh2_main_def_infantry_hero_blood')
OV_ENTITY = 'druchii_cult_def_infantry_hero_slaver_blood'
add('battle_entities_tables', **dict(_ent, key=OV_ENTITY, run_speed=_hero_ent['run_speed'], charge_speed=_hero_ent['charge_speed'],
                                     acceleration=_hero_ent['acceleration']))
_hbc = next(r for r in T('melee_weapons_tables') if r['key'] == 'wh2_dlc14_def_high_beastmaster_chariot')
OV_CHARIOT_WEAPON = 'druchii_cult_def_slaver_chariot'
add('melee_weapons_tables', **dict(_hbc, key=OV_CHARIOT_WEAPON, damage=170, ap_damage=85))
_hp_cut = 3500 - (next(r for r in out_tables['land_units_tables'] if r['key'] == _foot)['bonus_hit_points'] + _ent['hit_points'])
for r in out_tables['land_units_tables']:
    if r['key'] in set(M_SLAVER.values()):
        r.update(melee_attack=46, melee_defence=40, morale=75, man_entity=OV_ENTITY,
                 bonus_hit_points=r['bonus_hit_points'] + _hp_cut, charge_bonus=max(0, r['charge_bonus'] - 16))
        if r['key'] == _chariot:
            assert r['primary_melee_weapon'] == _hbc['key'], r['primary_melee_weapon']
            r['primary_melee_weapon'] = OV_CHARIOT_WEAPON

# Sturdy Dawi-hide Khaitan (v32, user) replaces the Sea Dragon Cloak: armour +5 and enemy leadership -3 within 35 m
# (a copy of CA's Merciless Slaver aura, -6 there).
KH_SRC = 'wh2_dlc11_lord_passive_merciless_slaver'
KHAITAN = 'druchii_cult_character_passive_slaver_dawi_hide_khaitan'
KHAITAN_ENABLE = 'druchii_cult_effect_ability_enable_slaver_dawi_hide_khaitan'
_uid2 = zlib.crc32(KHAITAN.encode()) & 0x7fffffff
while _uid2 in _uids or _uid2 == _uid:
    _uid2 = (_uid2 + 1) & 0x7fffffff
for r in T('unit_abilities_tables'):
    if r['key'] == KH_SRC:
        add('unit_abilities_tables', **dict(r, key=KHAITAN))
for r in T('unit_special_abilities_tables'):
    if r['key'] == KH_SRC:
        add('unit_special_abilities_tables', **dict(r, key=KHAITAN, unique_id=_uid2))
for r in T('special_ability_phases_tables'):
    if r['id'] == KH_SRC:
        add('special_ability_phases_tables', **dict(r, id=KHAITAN))
_kh_stats = [r for r in T('special_ability_phase_stat_effects_tables') if r['phase'] == KH_SRC]
assert len(_kh_stats) == 1 and _kh_stats[0]['stat'] == 'stat_morale', _kh_stats
add('special_ability_phase_stat_effects_tables', **dict(_kh_stats[0], phase=KHAITAN, value=-3.0))
for r in T('special_ability_to_special_ability_phase_junctions_tables'):
    if r['special_ability'] == KH_SRC:
        add('special_ability_to_special_ability_phase_junctions_tables', **dict(r, special_ability=KHAITAN, phase=KHAITAN))
for t, col in (('special_ability_to_invalid_target_flags_tables', 'special_ability'),
               ('special_ability_to_invalid_usage_flags_tables', 'special_ability'),
               ('unit_abilities_to_additional_ui_effects_juncs_tables', 'ability')):
    for r in T(t):
        if r[col] == KH_SRC:
            add(t, **dict(r, **{col: KHAITAN}))
add('effects_tables', **dict(_fx['wh_main_effect_ability_enable_foe-seeker'], effect=KHAITAN_ENABLE))
add('effect_bonus_value_unit_ability_junctions_tables', effect=KHAITAN_ENABLE, bonus_value_id='enable', unit_ability=KHAITAN)
loc[f'unit_abilities_onscreen_name_{KHAITAN}'] = 'Sturdy Dawi-hide Khaitan'
loc[f'unit_abilities_tooltip_text_{KHAITAN}'] = ('Cured from the hides of Dawi slaves, the khaitan reminds every foe nearby '
                                                 'what the Druchii do with the defeated.')
loc[f'effects_description_{KHAITAN_ENABLE}'] = 'Passive ability: "Sturdy Dawi-hide Khaitan"'
new_skill('wh2_main_skill_def_combat_sea_dragon_cloak', OV + 'dawi_hide_khaitan', name='Sturdy Dawi-hide Khaitan',
          description='Tough as the folk it was flayed from.', drop=_all_effects('wh2_main_skill_def_combat_sea_dragon_cloak'),
          extra=[(1, 'wh_main_effect_character_stat_armour', 'character_to_character_own', 5.0),
                 (1, KHAITAN_ENABLE, 'character_to_character_own', 1.0)])
_cloak = [n for n in set_nodes(SLAVER_SET) if n['character_skill_key'] == 'wh2_main_skill_def_combat_sea_dragon_cloak']
assert len(_cloak) == 1, _cloak
_cloak[0]['character_skill_key'] = OV + 'dawi_hide_khaitan'
# Whiplash! at half strength (author 2026-12-16): the Slavemaster's copy of CA's Whiplash! (the High Beastmaster's and
# Rakarth's, left as they are), every bonus halved (x1.5 -> x1.25, x1.25 -> x1.125, x1.2 -> x1.1); same duration,
# recharge, icon and texts. Key with "slaver" in it, so slavemaster_vanilla.py copies it for the Dark Elf Slavemaster.
WHIP_SRC = 'wh2_dlc14_lord_abilities_whiplash'
WHIP = 'druchii_cult_character_abilities_slaver_whiplash'
_uid3 = zlib.crc32(WHIP.encode()) & 0x7fffffff
while _uid3 in _uids:
    _uid3 = (_uid3 + 1) & 0x7fffffff
_uids.add(_uid3)
for r in T('unit_abilities_tables'):
    if r['key'] == WHIP_SRC:
        add('unit_abilities_tables', **dict(r, key=WHIP))
for r in T('unit_special_abilities_tables'):
    if r['key'] == WHIP_SRC:
        add('unit_special_abilities_tables', **dict(r, key=WHIP, unique_id=_uid3))
for r in T('special_ability_phases_tables'):
    if r['id'] == WHIP_SRC:
        add('special_ability_phases_tables', **dict(r, id=WHIP))
_whip_stats = [r for r in T('special_ability_phase_stat_effects_tables') if r['phase'] == WHIP_SRC]
assert len(_whip_stats) == 4 and all(r['how'] == 'mult' and r['value'] > 1 for r in _whip_stats), _whip_stats
for r in _whip_stats:
    add('special_ability_phase_stat_effects_tables', **dict(r, phase=WHIP, value=round(1 + (r['value'] - 1) / 2, 4)))
for r in T('special_ability_to_special_ability_phase_junctions_tables'):
    if r['special_ability'] == WHIP_SRC:
        add('special_ability_to_special_ability_phase_junctions_tables', **dict(r, special_ability=WHIP, phase=WHIP))
for r in T('special_ability_to_invalid_target_flags_tables'):
    if r['special_ability'] == WHIP_SRC:
        add('special_ability_to_invalid_target_flags_tables', **dict(r, special_ability=WHIP))
for _k in ('onscreen_name', 'tooltip_text'):
    loc[f'unit_abilities_{_k}_{WHIP}'] = loc_vanilla.get(f'unit_abilities_{_k}_{WHIP_SRC}', '')
_whip_rows = [r for r in out_tables['land_units_to_unit_abilites_junctions_tables']
              if r['ability'] == WHIP_SRC and r['land_unit'] in set(M_SLAVER.values())]
assert len(_whip_rows) == 3, _whip_rows   # on foot and the two mounts
for r in _whip_rows:
    r['ability'] = WHIP
# A hero now: out of CA's lord-only set the High Beastmaster lord copy brought along.
drop_rows('unit_set_to_unit_junctions_tables', lambda r: r['unit_set'] == 'wh3_dlc27_all_non_legendary_lords'
          and r['unit_record'] in set(M_SLAVER.values()))
slaver_nodes = set_nodes(SLAVER_SET)


def slaver_swap(old_skill, new_skill_key):
    hits = [n for n in slaver_nodes if n['character_skill_key'] == old_skill]
    assert len(hits) == 1, old_skill
    hits[0]['character_skill_key'] = new_skill_key


# Campaign line: the champion-only Stimulate Growth -> Boost Income (an engineer action, the slave trade).
slaver_swap('wh2_main_skill_all_hero_passive_stimulate_growth', 'wh2_main_skill_all_hero_passive_boost_income')
SLAVER_ACTIONS = 'druchii_cult_skill_all_dummy_agent_actions_def_slaver'
new_skill('wh2_dlc14_skill_all_dummy_agent_actions_def_master', SLAVER_ACTIONS, drop={
    'wh2_main_effect_agent_action_enable_champion_assist_army_training', 'wh2_main_effect_agent_action_enable_champion_hinder_agent_wound',
    'wh2_main_effect_agent_action_enable_champion_hinder_army_assault_units',
    'wh2_main_effect_agent_action_enable_champion_hinder_settlement_damage_walls',
    'wh2_main_effect_agent_action_enable_champion_hinder_settlement_scout_settlement',
    'wh2_main_effect_agent_action_enable_champion_passive_stimulate_growth',
    'wh2_main_effect_agent_action_passive_stimulate_growth_effect_negative',
    'wh2_main_effect_agent_action_passive_stimulate_growth_effect_positive'},
    # Slavemaster (2026-11-29): Boost Income, Damage Walls and Wound only (Train Army, Assault Units and Scout
    # Settlement dropped), plus innate slaves +10 per turn on the map and income from slaves +10% in his province.
    # v33 (user): he couldn't join an army: a hero embeds through an assist_army action, and Train Army was his only
    # one. CA's engineers use Increase Mobility (the slave-drivers keep the column moving).
    extra=[(1, e, 'character_to_character_own', 1.0) for e in (
        'wh2_main_effect_agent_action_enable_engineer_assist_army_enhance_mobility',
        'wh2_main_effect_agent_action_enable_engineer_hinder_agent_wound',
        'wh2_main_effect_agent_action_enable_engineer_hinder_settlement_damage_walls',
        'wh2_main_effect_agent_action_enable_engineer_passive_boost_income')] + [
        (1, 'wh2_main_effect_agent_action_passive_boost_income_effect_negative', 'character_to_region_enemy_provincewide', -5.0),
        (1, 'wh2_main_effect_agent_action_passive_boost_income_effect_positive', 'character_to_region_own_provincewide', 5.0),
        (1, SLAVES_PER_TURN, 'character_to_faction_when_on_map_unseen', 10.0),
        (1, SLAVE_INCOME, PROVINCE, 10.0)])
assert not [r for r in out_tables['character_skill_level_to_effects_junctions_tables']
            if r['character_skill_key'] == SLAVER_ACTIONS and 'champion' in r['effect_key']]
slaver_swap('wh2_dlc14_skill_all_dummy_agent_actions_def_master', SLAVER_ACTIONS)

SCOPES = {r['key'] for r in T('campaign_effect_scopes_tables')}
_eff_v = {}
for r in T('character_skill_level_to_effects_junctions_tables'):
    _eff_v.setdefault(r['character_skill_key'], []).append(r)
n_hero = 0
for node in slaver_nodes:
    sk = node['character_skill_key']
    if not any(r['effect_scope'].startswith('general_to_force') for r in _eff_v.get(sk, [])):
        continue
    new = 'druchii_cult_' + strip_prefix(sk) + '_slaver'
    new_skill(sk, new)
    for r in out_tables['character_skill_level_to_effects_junctions_tables']:
        if r['character_skill_key'] == new and r['effect_scope'].startswith('general_to_force'):
            r['effect_scope'] = 'character_to_force' + r['effect_scope'][len('general_to_force'):]
            assert r['effect_scope'] in SCOPES, r['effect_scope']
    node['character_skill_key'] = new
    n_hero += 1
assert n_hero == 0, n_hero        # was 6 (Beast Tamer + the beast line), all gone for the Slavemaster (3c)
print('Slaver tree nodes:', len(slaver_nodes))

# --------------------------------------------------------------------------
# 3e. Depraved Noble tree and abilities (user 2026-11-30, decided line by line)
# --------------------------------------------------------------------------
NOBLE_SET = our_set(NOBLE)
# Nodes without "master" in their key were reused as shared vanilla nodes by the copy; editing those would change
# the vanilla Master. The Noble's set gets its own copy of each (as the Slavemaster's, section 3c).
_own = {n['key'] for n in out_tables['character_skill_nodes_tables']}
_nshared = {r['item']: f'{NOBLE_SET}__{strip_prefix(r["item"])}' for r in out_tables['character_skill_node_set_items_tables']
            if r['set'] == NOBLE_SET and r['item'] not in _own}
for r in out_tables['character_skill_node_set_items_tables']:
    if r['set'] == NOBLE_SET and r['item'] in _nshared:
        add('character_skill_nodes_tables', **dict(NODES_V[r['item']], key=_nshared[r['item']]))
        r['item'] = _nshared[r['item']]
_ninv = {v: k for k, v in M_NOBLE.items()}
_nset_v = {_ninv.get(r['item'], r['item']) for r in out_tables['character_skill_node_set_items_tables'] if r['set'] == NOBLE_SET}
_nset_v |= set(_nshared)
_nto_new = lambda k: _nshared.get(k) or M_NOBLE.get(k, k)
_noble_keys = set(M_NOBLE.values())
for r in out_tables.get('character_skill_node_links_tables', []):
    if r['parent_key'] in _noble_keys or r['child_key'] in _noble_keys:
        r['parent_key'], r['child_key'] = _nto_new(r['parent_key']), _nto_new(r['child_key'])
_nlinks = {(r['parent_key'], r['child_key']) for r in out_tables.get('character_skill_node_links_tables', [])}
for r in T('character_skill_node_links_tables'):
    if r['parent_key'] in _nset_v and r['child_key'] in _nset_v:
        p, c = _nto_new(r['parent_key']), _nto_new(r['child_key'])
        if (p, c) not in _nlinks:
            add('character_skill_node_links_tables', **dict(r, parent_key=p, child_key=c))
            _nlinks.add((p, c))
for t in ('character_skill_nodes_skill_locks_tables', 'character_skill_node_ancillary_locks_tables'):
    for r in T(t):
        if r['character_skill_node'] in _nshared:
            add(t, **dict(r, character_skill_node=_nshared[r['character_skill_node']]))
noble_nodes = set_nodes(NOBLE_SET)
_vanilla_master_nodes = [r['item'] for r in T('character_skill_node_set_items_tables')
                         if r['set'] == 'wh2_dlc14_skill_node_set_def_master' and not r['mod_disabled']]
assert len(noble_nodes) == len(_vanilla_master_nodes), (len(noble_nodes), len(_vanilla_master_nodes))
assert not set(n['key'] for n in noble_nodes) & {r['key'] for r in T('character_skill_nodes_tables')}, 'Noble node still shared'


def noble_swap(old_skill, new_skill_key):
    hits = [n for n in noble_nodes if n['character_skill_key'] == old_skill]
    assert len(hits) == 1, (old_skill, len(hits))
    hits[0]['character_skill_key'] = new_skill_key


def new_uid(key):
    uid = zlib.crc32(key.encode()) & 0x7fffffff
    while uid in _uids:
        uid = (uid + 1) & 0x7fffffff
    _uids.add(uid)
    return uid


_uids.update({_uid, _uid2})


def copy_ability(src, new, name, tooltip, stats=None, phase_display=None):
    """A Cult copy of a CA ability (one phase) with its own name; `stats` = [(stat, value, how)] replaces the phase's
    stat rows. Returns the new 'enable' effect (shown as 'Ability: "<name>"' / 'Passive ability: "<name>"')."""
    phases = [r for r in T('special_ability_to_special_ability_phase_junctions_tables') if r['special_ability'] == src]
    assert len(phases) == 1, (src, phases)
    src_phase = phases[0]['phase']
    rows = [r for r in T('unit_abilities_tables') if r['key'] == src]
    assert len(rows) == 1, src
    add('unit_abilities_tables', **dict(rows[0], key=new))
    sa = [r for r in T('unit_special_abilities_tables') if r['key'] == src]
    assert len(sa) == 1, src
    add('unit_special_abilities_tables', **dict(sa[0], key=new, unique_id=new_uid(new)))
    for r in T('special_ability_phases_tables'):
        if r['id'] == src_phase:
            add('special_ability_phases_tables', **dict(r, id=new, **({} if phase_display is None else {'phase_display': phase_display})))
    if stats is None:
        for r in T('special_ability_phase_stat_effects_tables'):
            if r['phase'] == src_phase:
                add('special_ability_phase_stat_effects_tables', **dict(r, phase=new))
    else:
        for stat, value, how in stats:
            add('special_ability_phase_stat_effects_tables', phase=new, stat=stat, value=float(value), how=how)
    for r in T('special_ability_phase_attribute_effects_tables'):
        if r['phase'] == src_phase:
            add('special_ability_phase_attribute_effects_tables', **dict(r, phase=new))
    add('special_ability_to_special_ability_phase_junctions_tables', **dict(phases[0], special_ability=new, phase=new))
    for t, col in (('special_ability_to_invalid_target_flags_tables', 'special_ability'),
                   ('special_ability_to_invalid_usage_flags_tables', 'special_ability'),
                   ('special_ability_to_auto_deactivate_flags_tables', 'special_ability'),
                   ('unit_abilities_to_additional_ui_effects_juncs_tables', 'ability')):
        for r in T(t):
            if r[col] == src:
                add(t, **dict(r, **{col: new}))
    enable = new.replace('druchii_cult_', 'druchii_cult_effect_ability_enable_', 1)
    add('effects_tables', **dict(_fx['wh_main_effect_ability_enable_foe-seeker'], effect=enable))
    add('effect_bonus_value_unit_ability_junctions_tables', effect=enable, bonus_value_id='enable', unit_ability=new)
    passive = sa[0]['passive']
    loc[f'unit_abilities_onscreen_name_{new}'] = name
    loc[f'unit_abilities_tooltip_text_{new}'] = tooltip
    loc[f'special_ability_phases_onscreen_name_{new}'] = name
    loc[f'effects_description_{enable}'] = ('Passive ability: "%s"' if passive else 'Ability: "%s"') % name
    return enable


NB = 'druchii_cult_skill_def_depraved_noble_'
NA = 'druchii_cult_depraved_noble_'          # ability keys
for _e in ('wh3_main_effect_corruption_slaanesh_characters', 'wh_main_effect_province_growth_characters',
           'wh_main_effect_economy_gdp_mod_all', 'wh_main_effect_attribute_enable_unbreakable',
           'wh_main_effect_character_stat_physical_resistance', 'wh_main_effect_attribute_enable_immune_to_psychology',
           'wh3_main_effect_ability_enable_allure_of_slaanesh', 'wh_main_effect_character_stat_melee_defence',
           'wh_main_effect_character_stat_leadership', 'wh_main_effect_character_stat_charge_bonus_add'):
    assert _e in _fx, _e
for _s in ('character_to_province_own', 'character_to_region_own_factionwide', 'character_to_region_own_provincewide'):
    assert _s in SCOPES, _s
CH = 'character_to_character_own'

# Abilities. Delight in Cruelty replaces Guardian on his units (allies within 35 m: weapon strength +10%, i.e. base and
# armour-piercing melee damage x1.1; Guardian's ward-save visual dropped). Exquisite Cruelty = Colossal Strike, same
# numbers. Patron of Excess = CA's Merciless Slaver aura at -4 (enemy leadership, 35 m). Sated Appetites = CA's Vampire
# passive The Hunger (heals 0.1% of his hit points per second while in melee; off out of melee or when broken): the
# engine has no heal-on-kill trigger, this is the nearest.
DELIGHT = NA + 'delight_in_cruelty'
DELIGHT_ENABLE = copy_ability('wh2_dlc09_unit_passive_guardian', DELIGHT, 'Delight in Cruelty',
             'The Noble savours every cut, and those around him strike to please him.',
             stats=[('stat_melee_damage_base', 1.1, 'mult'), ('stat_melee_damage_ap', 1.1, 'mult')], phase_display='')
CRUELTY = NA + 'exquisite_cruelty'
CRUELTY_ENABLE = copy_ability('wh3_dlc24_character_abilities_colossal_strike', CRUELTY, 'Exquisite Cruelty',
                              'He lingers over each blow, and each one lands harder than the last.')
PATRON = NA + 'patron_of_excess'
PATRON_ENABLE = copy_ability('wh2_dlc11_lord_passive_merciless_slaver', PATRON, 'Patron of Excess',
                             'His appetites unsettle all who see them; the foe near him wavers.',
                             stats=[('stat_morale', -4.0, 'add')])
SATED = NA + 'sated_appetites'
SATED_ENABLE = copy_ability('wh_main_lord_passive_the_hunger', SATED, 'Sated Appetites',
                            'He feeds on the suffering he causes; while he fights, his wounds close.')
_noble_units = {v for k, v in M_NOBLE.items() if k in {r['land_unit'] for r in T('main_units_tables')}}
_swaps = {'wh2_dlc09_unit_passive_guardian': DELIGHT, 'wh3_dlc24_character_abilities_colossal_strike': CRUELTY}
_nsw = 0
for r in out_tables['land_units_to_unit_abilites_junctions_tables']:
    if r['land_unit'] in _noble_units and r['ability'] in _swaps:
        r['ability'] = _swaps[r['ability']]
        _nsw += 1
assert _nsw == 2 * len(_noble_units), (_nsw, len(_noble_units))
drop_rows('land_units_to_unit_abilites_junctions_tables',            # Foe-Seeker's skill is gone (Allure instead)
          lambda r: r['land_unit'] in _noble_units and r['ability'] == 'wh_main_character_abilities_foe_seeker')

# Line 1 (his unique line).
new_skill('wh2_dlc14_skill_def_master_unique_noble_born', NB + 'patron_of_excess', name='Patron of Excess',
          description='Where the Noble leads, his followers find courage in his decadence, and his foes find only unease.',
          extra=[(1, PATRON_ENABLE, CH, 1.0)])
noble_swap('wh2_dlc14_skill_def_master_unique_noble_born', NB + 'patron_of_excess')
# v2 (user 2026-11-30, after the first test): slave income +10% kept, public order -> trade tariffs +3% (faction, as
# the Factor follower's tariffs line). v1's Slaanesh corruption +1 and growth +10 dropped.
new_skill('wh2_dlc14_skill_def_master_unique_sycophantic_schemer', NB + 'purveyor_of_pleasures', name='Purveyor of Pleasures',
          description='His pleasure houses never close, and merchants come from far and wide to taste what they offer.',
          drop={'wh_main_effect_public_order_characters'},
          extra=[(1, 'wh_main_effect_economy_trade_tariff_mod', 'character_to_faction', 3.0)])
noble_swap('wh2_dlc14_skill_def_master_unique_sycophantic_schemer', NB + 'purveyor_of_pleasures')
new_skill('wh2_dlc14_skill_def_master_unique_weakness_abhorred', NB + 'sated_appetites', name='Sated Appetites',
          description='Pain given is pleasure taken, and pleasure taken mends the flesh.',
          drop={'wh_main_effect_character_stat_unit_health'}, extra=[(1, SATED_ENABLE, CH, 1.0)])
noble_swap('wh2_dlc14_skill_def_master_unique_weakness_abhorred', NB + 'sated_appetites')
# Names of Power: CA's Martial ones (user v2, 2026-11-30; v1 had the Cult's Aristocratic set, built for lords).

# Delight in Cruelty on line 0 (user v2): copy_ability gave it an "enable" switch, and an ability with one is off until
# something enables it (CA's Guardian has none, so it's always on), so v1's innate copy never showed. Now a one-level
# skill after Favour of the Dark Prince enables it (the unit keeps it in its ability list, as with Foe-Seeker).
_guard_img = next((r['image_path'] for r in T('character_skills_tables') if 'guardian' in r['image_path']), None)
new_skill('wh_main_skill_all_all_self_foe-seeker', NB + 'delight_in_cruelty', name='Delight in Cruelty',
          description='The Noble savours every cut, and those around him strike harder to please him.',
          drop={'wh_main_effect_ability_enable_foe-seeker'}, extra=[(1, DELIGHT_ENABLE, CH, 1.0)], image=_guard_img)
add_node(NOBLE_SET, f'{NOBLE_SET}__depraved_noble_delight_in_cruelty', NB + 'delight_in_cruelty', 0, 5)
assert not [n for n in set_nodes(NOBLE_SET) if n['indent'] == 0 and n['tier'] == 5 and n['character_skill_key'] != NB + 'delight_in_cruelty']

# Line 2 (combat).
new_skill('wh2_dlc09_skill_tmb_personal_base', NB + 'decadent_poise', name='Decadent Poise',
          description='He fights as he dines: unhurried, elegant and quite untouchable.',
          drop={'wh_main_effect_character_stat_charge_bonus_add'},
          extra=[(1, 'wh_main_effect_character_stat_melee_defence', CH, 5.0)])
noble_swap('wh2_dlc09_skill_tmb_personal_base', NB + 'decadent_poise')
for old, slug, name, text in (
        ('wh_main_skill_all_all_self_hard_to_hit', 'languid_grace', 'Languid Grace', 'A lazy turn of the wrist, and the blow meant for him finds only air.'),
        ('wh_main_skill_all_all_self_wound-maker_2', 'exquisite_torments', 'Exquisite Torments', 'Every wound he deals is chosen to last.'),
        ('wh_main_skill_all_lord_self_full_plate_armour_2', 'gilded_armour', 'Gilded Armour', 'Gold and gemstones over the finest Druchii steel.'),
        ('wh_dlc05_skill_wef_general_personal_buff_battle_speed', 'restless_hunger', 'Restless Hunger', 'Boredom is the only thing he fears, so he never stands still.'),
        ('wh2_main_skill_all_hero_assist_army_training', 'cruel_instruction', 'Cruel Instruction',
         'The Noble teaches the rank and file the finer points of pain.'),
        ('wh2_main_skill_all_hero_hinder_agent_wound', 'poisoned_chalice', 'Poisoned Chalice',
         "A rival's cup, a single drop, and a seat at the banquet falls empty.")):
    new_skill(old, NB + slug, name=name, description=text)
    noble_swap(old, NB + slug)
new_skill('wh_main_skill_all_all_self_indomitable', NB + 'insatiable', name='Insatiable',
          description='Nothing frightens one who has already tasted everything.',
          extra=[(3, 'wh_main_effect_attribute_enable_immune_to_psychology', CH, 1.0)])
_n = 0
for r in out_tables['character_skill_level_to_effects_junctions_tables']:
    if r['character_skill_key'] == NB + 'insatiable' and r['effect_key'] == 'wh_main_effect_character_stat_leadership':
        r['value'] -= 2.0                       # user: 4/8/12 -> 2/6/10
        _n += 1
assert _n == 3, _n
noble_swap('wh_main_skill_all_all_self_indomitable', NB + 'insatiable')
_allure_img = next((r['image_path'] for r in T('character_skills_tables') if r['key'] == 'wh3_main_skill_sla_lord_army_allure_of_slaanesh'), None)
new_skill('wh_main_skill_all_all_self_foe-seeker', NB + 'allure_of_slaanesh', name='Allure of Slaanesh',
          description='Enemies find themselves staring when they should be striking.',
          drop={'wh_main_effect_ability_enable_foe-seeker'},
          extra=[(1, 'wh3_main_effect_ability_enable_allure_of_slaanesh', CH, 1.0)], image=_allure_img)
noble_swap('wh_main_skill_all_all_self_foe-seeker', NB + 'allure_of_slaanesh')
new_skill('wh3_dlc24_skill_all_all_self_colossal_strike', NB + 'exquisite_cruelty', name='Exquisite Cruelty',
          description='He lingers over each blow, and each one lands harder than the last.',
          drop={'wh3_dlc24_effect_ability_enable_colossal_strike'}, extra=[(1, CRUELTY_ENABLE, CH, 1.0)])
noble_swap('wh3_dlc24_skill_all_all_self_colossal_strike', NB + 'exquisite_cruelty')

# Line 5 (actions): Train Army -> Cruel Instruction and Wound -> Poisoned Chalice (renamed above, same mechanics; Train
# Army is his embed action and must stay), Stimulate Growth -> Orgy Host (+6/+12/+18 own province, -6/-12/-18 enemy).
new_skill('wh2_main_skill_all_hero_passive_stimulate_growth', NB + 'orgy_host', name='Orgy Host',
          description='His revels draw crowds from every corner of the province, and many of them stay.')
# v2 (user): the action line the skill shows ("Growth is modified by an additional n", the _buff effect) is
# +6/+12/+18 too (v1 left it at CA's 10/20/30, which is what the tooltip showed).
_n = 0
for r in out_tables['character_skill_level_to_effects_junctions_tables']:
    if r['character_skill_key'] == NB + 'orgy_host' and r['effect_key'].endswith(('_effect_positive', '_effect_negative', '_buff')):
        r['value'] = {1: 6.0, 2: 12.0, 3: 18.0}[r['level']] * (1 if r['value'] > 0 else -1)
        _n += 1
assert _n == 9, _n
noble_swap('wh2_main_skill_all_hero_passive_stimulate_growth', NB + 'orgy_host')

# Line 6 (one random background per Noble).
new_skill('wh2_main_skill_innate_def_malicious', NB + 'lothern_renegade', name='Lothern Renegade',
          description='Once a merchant prince of Ulthuan, he fled to the Cult with a fortune in Lothern gold and the habits to spend it.',
          drop=_all_effects('wh2_main_skill_innate_def_malicious'),
          extra=[(1, 'wh_main_effect_economy_gdp_mod_all', 'character_to_region_own_factionwide', 5.0)])
noble_swap('wh2_main_skill_innate_def_malicious', NB + 'lothern_renegade')
new_skill('wh2_main_skill_innate_all_fleet_footed', NB + 'prolific_fiend', name='Prolific Fiend',
          description='He has done and seen too much to be shaken by anything a battlefield can offer.',
          drop=_all_effects('wh2_main_skill_innate_all_fleet_footed'),
          extra=[(1, 'wh_main_effect_attribute_enable_unbreakable', CH, 1.0)])
noble_swap('wh2_main_skill_innate_all_fleet_footed', NB + 'prolific_fiend')
new_skill('wh2_main_skill_innate_all_tough', NB + 'masochist', name='Masochist',
          description='Pain is only another pleasure, and he has learned to savour it.',
          drop={'wh_main_effect_character_stat_armour'},
          extra=[(1, 'wh_main_effect_character_stat_physical_resistance', CH, 10.0)])
noble_swap('wh2_main_skill_innate_all_tough', NB + 'masochist')
noble_nodes = set_nodes(NOBLE_SET)
print('Depraved Noble tree nodes:', len(noble_nodes), 'swapped:',
      sum(1 for n in noble_nodes if n['character_skill_key'].startswith(NB) or 'names_of_power_aristocratic' in n['character_skill_key']))

# Every Cult tree (user 2026-11-29): Ward of Khaine -> Favour of the Dark Prince (physical resistance instead of
# missile resistance). The Cultist of Slaanesh keeps CA's Gates, which only recharge in melee (user
# 2026-11-29: she has to get into the fight to open them); her nodes and land units stay on CA's skills and
# abilities. Morathi and the Sorceresses use the Cult's Gates (cult_gates.py, set above).
WARD, FAVOUR = add_favour_skill(add, loc, db, table, loc_vanilla)
_cultist_node_keys = {n['key'] for n in set_nodes(CULTIST_SET)}
_swapped = {}
for node in out_tables['character_skill_nodes_tables']:
    if node['character_skill_key'] == WARD:
        _swapped[WARD] = _swapped.get(WARD, 0) + 1
        node['character_skill_key'] = FAVOUR
# Coven Assassin (section 3f): her Ward of Khaine and Bound by Contract nodes are vanilla nodes her copied tree shares
# with the Khainite Assassin (their keys have no "khainite_assassin"), so the swap above can't reach them. She gets her
# own copy of each node, re-linked where the shared one was: Ward -> Favour, Bound by Contract -> Cult's Eyes.
# Cult's Eyes (author 2026-12-06): +25% campaign line of sight, +20% campaign movement range, herself only.
CULTS_EYES = 'druchii_cult_skill_def_coven_assassin_cults_eyes'
BOUND_BY_CONTRACT = 'wh2_main_skill_def_spy_unbreakable'
new_skill(BOUND_BY_CONTRACT, CULTS_EYES, name="Cult's Eyes",
          description=("Every pleasure-house and shrine of the Cult whispers to the coven. She sees further than any "
                       "Khainite and is always first to reach her mark."),
          drop=_all_effects(BOUND_BY_CONTRACT),
          extra=[(1, 'wh_main_effect_agent_field_line_of_sight_mod', 'character_to_character_own', 25.0),
                 (1, 'wh_main_effect_agent_movement_range_mod', 'character_to_character_own', 20.0)],
          image='character_movement.png')
_cov_skill = {WARD: FAVOUR, BOUND_BY_CONTRACT: CULTS_EYES}
_cov_set = our_set(COVEN)
_own_nodes = {n['key'] for n in out_tables['character_skill_nodes_tables']}
_cov_items = [r for r in out_tables['character_skill_node_set_items_tables'] if r['set'] == _cov_set]
_cov_ward = {r['item']: f"{_cov_set}__{strip_prefix(r['item'])}" for r in _cov_items
             if r['item'] not in _own_nodes and NODES_V[r['item']]['character_skill_key'] in _cov_skill}
assert len(_cov_ward) == 2, _cov_ward
_cov_inv = {v: k for k, v in M_COVEN.items()}
_cov_vanilla_items = {_cov_inv.get(r['item'], r['item']) for r in _cov_items}
for old, new in _cov_ward.items():
    add('character_skill_nodes_tables',
        **dict(NODES_V[old], key=new, character_skill_key=_cov_skill[NODES_V[old]['character_skill_key']]))
for r in _cov_items:
    r['item'] = _cov_ward.get(r['item'], r['item'])
_cov_links = {(r['parent_key'], r['child_key']) for r in out_tables['character_skill_node_links_tables']}
for r in T('character_skill_node_links_tables'):
    if (r['parent_key'] in _cov_ward or r['child_key'] in _cov_ward) and \
            r['parent_key'] in _cov_vanilla_items and r['child_key'] in _cov_vanilla_items:
        p = _cov_ward.get(r['parent_key']) or M_COVEN.get(r['parent_key'], r['parent_key'])
        c = _cov_ward.get(r['child_key']) or M_COVEN.get(r['child_key'], r['child_key'])
        if (p, c) not in _cov_links:
            add('character_skill_node_links_tables', **dict(r, parent_key=p, child_key=c))
# A copied link (one end renamed by the copy) may still name the shared node: point it at her own.
for r in out_tables['character_skill_node_links_tables']:
    if (r['parent_key'] in _cov_ward or r['child_key'] in _cov_ward) and \
            (r['parent_key'] in set(M_COVEN.values()) or r['child_key'] in set(M_COVEN.values())):
        r['parent_key'] = _cov_ward.get(r['parent_key'], r['parent_key'])
        r['child_key'] = _cov_ward.get(r['child_key'], r['child_key'])
for _t in ('character_skill_nodes_skill_locks_tables', 'character_skill_node_ancillary_locks_tables'):
    for r in T(_t):
        if r['character_skill_node'] in _cov_ward:
            add(_t, **dict(r, character_skill_node=_cov_ward[r['character_skill_node']]))
_swapped['coven own node'] = len(_cov_ward)
print('skill swaps:', _swapped)
assert _swapped.get(WARD, 0) >= 15, _swapped
assert not [r for r in out_tables['character_skill_nodes_tables'] if r['character_skill_key'] == WARD]
_ca_gates = [n for n in out_tables['character_skill_nodes_tables'] if n['character_skill_key'] in GATE_SKILLS]
assert _ca_gates and all(n['key'] in _cultist_node_keys for n in _ca_gates), [n['key'] for n in _ca_gates]

# The Cult of Pleasure pack's own unit sets (Mark of Slaanesh for heroes, rite upkeep, ...): each new
# unit joins the same sets as the vanilla unit it was copied from. Read from the installed Cult pack,
# so build Druchii_Cult-of-Pleasure_MOD first.
cult_pack = Pack(os.path.join(DATA, 'Druchii_Cult-of-Pleasure_MOD.pack'))
cult_sets = table(cult_pack, 'unit_set_to_unit_junctions_tables')
unit_map = {old: new for M in CHARACTER_MAPS for old, new in M.items()
            if old in {r['unit'] for r in T('main_units_tables')}}
joined = 0
for r in cult_sets:
    if r['unit_record'] in unit_map:
        add('unit_set_to_unit_junctions_tables', **dict(r, unit_record=unit_map[r['unit_record']]))
        joined += 1
print('Cult unit sets joined by the new units:', joined)
# Convent Black Staff (Cult pack v57, author 2026-12-01): a whitelist of Sorceress / Supreme Sorceress types so Morathi
# can't carry it. The Slaanesh copies join the whitelist the same way their vanilla originals are on it.
_staff_rows = [r for r in table(cult_pack, 'ancillaries_included_agent_subtypes_tables')
               if r['ancillary'] == 'druchii_cult_anc_arcane_item_convent_black_staff']
assert _staff_rows, 'install the Cult pack v57 first (no Convent Black Staff whitelist in it)'
_on_list = {r['agent_subtype'] for r in _staff_rows}
for _old, _new in ((M_SORC, SORC), (M_SUPREME, SUPREME)):
    _src = next(k for k, v in _old.items() if v == _new)
    assert _src in _on_list, _src
    add('ancillaries_included_agent_subtypes_tables', agent_subtype=_new, ancillary='druchii_cult_anc_arcane_item_convent_black_staff')
print('Convent Black Staff (legacy copy) whitelist: +2 Slaanesh Sorceress types')
# v2026-12-02 (author): the upgraded Black Staff is CA's own item now (Druchii_Magic-Items_MOD), with the same whitelist.
# The Slaanesh copies join it too. This pack therefore needs Druchii_Magic-Items_MOD: without it, these two rows alone
# would make CA's Black Staff usable by the two Slaanesh copies only.
_items_pack = Pack(DATA + r'\Druchii_Magic-Items_MOD.pack')
_vanilla_staff_rows = [r for r in table(_items_pack, 'ancillaries_included_agent_subtypes_tables')
                       if r['ancillary'] == 'wh2_main_anc_arcane_item_black_staff']
assert _vanilla_staff_rows, 'install Druchii_Magic-Items_MOD first (no Black Staff whitelist in it)'
_on_list = {r['agent_subtype'] for r in _vanilla_staff_rows}
for _old, _new in ((M_SORC, SORC), (M_SUPREME, SUPREME)):
    _src = next(k for k, v in _old.items() if v == _new)
    assert _src in _on_list, _src
    add('ancillaries_included_agent_subtypes_tables', agent_subtype=_new, ancillary='wh2_main_anc_arcane_item_black_staff')
print('Black Staff whitelist: +2 Slaanesh Sorceress types')
# Slavemaster (2026-11-29): the Mark of Slaanesh like the Cult's other heroes. He was copied from a lord, and the Cult
# pack gives the Mark to heroes only, so his units join the Master's Mark sets (same attributes and stats).
_mark_sets = sorted({r['unit_set'] for r in cult_sets
                     if r['unit_record'] == 'wh2_dlc14_def_cha_master_0' and r['unit_set'].startswith('druchii_cult_mark')})
assert _mark_sets, 'no Mark sets for the Master in the installed Cult pack'
_have = {(r['unit_record'], r['unit_set']) for r in out_tables['unit_set_to_unit_junctions_tables']}
for _u in (M_SLAVER['wh2_dlc14_def_cha_high_beastmaster_0'], M_SLAVER['wh2_dlc14_def_cha_high_beastmaster_1']):
    for _s in _mark_sets:
        if (_u, _s) not in _have:
            add('unit_set_to_unit_junctions_tables', exclude=False, unit_caste='', unit_category='', unit_class='',
                unit_record=_u, unit_set=_s)
print('Slavemaster Mark of Slaanesh sets:', _mark_sets)

# Pictures where no character exists yet (building browser "recruits" icons): the game uses the unit's
# custom-battle portrait (units_custom_battle_permissions.general_portrait). Without a row it falls back
# to the unit card (Cultist: "placeholder"; Sorceress: a card name with no image -> "?"). One row per
# new unit, copied from vanilla, faction = the Cult (not a custom-battle faction, so the units don't
# show up in custom battles).
cb_rows = T('units_custom_battle_permissions_tables')
for M in CHARACTER_MAPS:
    for old, new in M.items():
        src = [r for r in cb_rows if r['unit'] == old]
        if src:
            src.sort(key=lambda r: not r['faction'].startswith(('wh2_main_def', 'wh3_main_sla')))
            add('units_custom_battle_permissions_tables', **dict(src[0], unit=new, faction=FACTION))
print('custom-battle portrait rows:', len(out_tables.get('units_custom_battle_permissions_tables', [])))
# Slavemaster unit card (2026-12-03, author: the building browser's card was the High Beastmaster's): he was copied
# from a LORD, so his custom-battle rows said general_unit (a lord) and his land units used the Beastmaster's texts.
# Hero rows (general_unit False, as the other hero copies) and his own short / long description texts.
SLAVER_SHORT = 'druchii_cult_unit_short_text_def_cha_slaver'
SLAVER_LONG = 'druchii_cult_unit_long_text_def_cha_slaver'
_slaver_units = set(M_SLAVER.values())
for r in out_tables['units_custom_battle_permissions_tables']:
    if r['unit'] in _slaver_units:
        r['general_unit'] = False
for r in out_tables['land_units_tables']:
    if r['key'] in _slaver_units:
        r['short_description_text'], r['historical_description_text'] = SLAVER_SHORT, SLAVER_LONG
add('unit_description_short_texts_tables', key=SLAVER_SHORT)
add('unit_description_historical_texts_tables', key=SLAVER_LONG)
loc[f'unit_description_short_texts_text_{SLAVER_SHORT}'] = (
    'With net, lash and spear the Slavemaster drives the chained masses that feed the cities of Naggaroth.')
loc[f'unit_description_historical_texts_text_{SLAVER_LONG}'] = (
    "Every Druchii city rests on the backs of its slaves, and the Slavemasters see that those backs never straighten. "
    "Part overseer, part slaver, they run the pens, the quarries and the slave markets, and when they take the field "
    "they bring the tools of their trade: snares and nets for the quarry, the lash for anyone who falters, and a "
    "spear for whoever refuses to kneel. Under a Slavemaster, the crossbow companies never run short of bolts, and "
    "the building works of the cities never stop.")

# Every renamed key that is used must also be defined (an orphan reference can crash the game).
DEFINING = {'agent_subtypes_tables': 'key', 'main_units_tables': 'unit', 'land_units_tables': 'key',
            'ancillaries_tables': 'key', 'character_skills_tables': 'key', 'character_skill_nodes_tables': 'key',
            'character_skill_node_sets_tables': 'key', 'campaign_character_art_sets_tables': 'art_set_id',
            'unit_attributes_groups_tables': 'group_name', 'ui_unit_groupings_tables': 'key',
            'unit_sets_tables': 'key'}
defined = {r[c] for t, c in DEFINING.items() for r in out_tables.get(t, [])}
new_keys = {v for M in CHARACTER_MAPS for v in M.values()}
used = {v for rows in out_tables.values() for r in rows for v in r.values() if isinstance(v, str) and v in new_keys}
assert used <= defined, sorted(used - defined)

# Every lore skill must exist (a typo would leave an empty node).
skill_keys = {r['key'] for r in T('character_skills_tables')}
for lore in (HERO_LORE, LORD_LORE):
    missing = [v for v in lore.values() if v not in skill_keys]
    assert not missing, missing
    swapped = [r for r in out_tables['character_skill_nodes_tables'] if r['character_skill_key'] in lore.values()]
    assert swapped, 'no lore node swapped'

# --------------------------------------------------------------------------
# 4. Dark Elf hero tab "Death Hag" -> "Priestess" (user, 2026-11-25)
# --------------------------------------------------------------------------
# The tab name and description are the Dark Elf culture's dignitary row (agent_culture_details 610),
# shared by every Dark Elf faction, so this renames it for all of them (text only; the heroes keep
# their own names: Death Hag, Cultist of Slaanesh). A script rewrite of the panel text caused the
# turn-1 black screen (Cult mod v21), so it's done in the loc.
# Vanilla keys must be in a loc file that sorts BEFORE vanilla's (text/db/agent_culture_details__.loc):
# the first file defining a key wins, so they go in text/db/!!druchii_cult_characters_overrides.loc
# (v7 had them in Druchii_Cult-Characters_MOD.loc, which sorts after, and the tab didn't change).
override_loc = {
    'agent_culture_details_onscreen_name_610': 'Priestess',
    'agent_culture_details_description_text_610': "Priestesses of the Druchii's chthonic cults",
    # Spy tab (author 2026-12-06): "Khainite Assassin" -> "Assassins", since the Cult's tab holds the Coven Assassin.
    # Same shared culture row (619), so every Dark Elf faction gets the new name.
    'agent_culture_details_onscreen_name_619': 'Assassins',
    'agent_culture_details_description_text_619': 'Killers of Naggaroth, trained in poison and the silent blade.',
}

# Slaver tab (test, user 2026-11-29): the Dark Elf culture had no "engineer" row, so this new row adds the
# tab. It's per culture, but only the Cult permits an engineer subtype (the Slaver); the Druchii Anointed's
# runesmith row is the same case (a Dark Elf row, only the Cult can recruit one). New key -> plain loc file.
SLAVER_TAB = new_key('druchii_cult_slaver_tab', {r['key'] for r in T('agent_culture_details_tables')})
add('agent_culture_details_tables', agent='engineer', culture='wh2_main_def_dark_elves',
    # CA's High Beastmaster unit (same art): this row is shared, identical, with Druchii_Units_MOD's vanilla
    # Slavemaster, so it must not point at either pack's own unit.
    associated_unit='wh2_dlc14_def_cha_high_beastmaster_0', key=SLAVER_TAB, season='', level=0,
    agent_recruited_movie='', gender='m', icon='', small_icon='ui/campaign ui/agents/wh_dlc03_lore_beasts.png',
    recruitable_in_ui=True)
loc[f'agent_culture_details_onscreen_name_{SLAVER_TAB}'] = 'Slavemaster'
loc[f'agent_culture_details_description_text_{SLAVER_TAB}'] = 'Slave-drivers and taskmasters of the Druchii'   # same text as Druchii_Units_MOD's (shared tab row)
# Recruitment (v28-v30, user 2026-11-29): the Slave Pens chain (Slave Pens, Slave Market), +1 capacity each. That chain is
# CA's and shared by every Dark Elf faction, so the rows carry CA's IsFactionMorathi condition (Cult only, shown
# only to the Cult). Until v27: the Cult's Beastmasters chain (Furies' Roost 1, Stables 1, Preyton's Pen 2).
# The cap effect is per agent type (the Slavemaster is the only engineer).
SLAVER_UNLOCK = 'druchii_cult_effect_agent_enable_recruitment_slaver'
SLAVER_CAP = 'druchii_cult_effect_agent_cap_increase_slaver'
for eff, prio, text in ((SLAVER_UNLOCK, 3, 'Unlocks [[img:icon_hero]][[/img]]Hero recruitment: Slavemaster'),
                        (SLAVER_CAP, 102, 'Hero capacity: %+n for Slavemasters')):
    add('effects_tables', effect=eff, icon='noble.png', priority=prio, icon_negative='noble.png', category='campaign',
        is_positive_value_good=True)
    loc[f'effects_description_{eff}'] = text
add('effect_bonus_value_agent_junction_tables', effect=SLAVER_UNLOCK, bonus_value_id='availability', agent='engineer')
add('effect_bonus_value_agent_subtype_junctions_tables', bonus_value_id='availability', effect=SLAVER_UNLOCK, subtype=SLAVER)
add('effect_bonus_value_agent_junction_tables', effect=SLAVER_CAP, bonus_value_id='cap', agent='engineer')
# v30 (user 2026-11-29): from the Slave Pens (tier 1) on, not only the Slave Market. An upgraded building keeps only
# its own level's effects, so both levels carry the unlock and +1 capacity (1 per building).
SLAVE_BUILDINGS = ('wh2_main_def_slaves_1', 'wh2_main_def_slaves_2')     # Slave Pens, Slave Market
assert all(any(r['level_name'] == b for r in T('building_levels_tables')) for b in SLAVE_BUILDINGS)
assert any(r['key'] == 'IsFactionMorathi' for r in T('building_effect_context_expressions_tables'))
for building in SLAVE_BUILDINGS:
    for eff, scope, value in ((SLAVER_UNLOCK, 'province_to_province_own_unseen', 1.0),
                              (SLAVER_CAP, 'faction_to_faction_own_unseen', 1.0)):
        add('building_effects_junction_tables', building=building, effect=eff, effect_scope=scope, value=value,
            value_damaged=0.0, value_ruined=0.0, context_requirement='IsFactionMorathi')

# --------------------------------------------------------------------------
# Dreadlords, every faction (2026-12-03, author): Envenomed Blades, poisoned melee attacks (CA's character effect
# wh_main_effect_character_stat_enable_poison_attacks, the one items and skills use; melee only, the crossbow
# keeps its plain bolts). Last skill of the top line of both vanilla Dreadlord trees (tier 8, after Ward of
# Hekarti), one level, from rank 8. Moved here from the tech tree's Ruthless Ambitions (Druchii_Tech-Tree_MOD v49).
# --------------------------------------------------------------------------
ENVENOMED = 'druchii_chars_skill_def_dreadlord_envenomed_blades'
ENVENOMED_RANK = 8
new_skill('wh2_main_skill_def_generic_ward_of_khaine', ENVENOMED, name='Envenomed Blades',
          description='The Dreadlords coat their blades with venom, for honour is a weakness of the Asur.',
          drop=_all_effects('wh2_main_skill_def_generic_ward_of_khaine'),
          extra=[(1, 'wh_main_effect_character_stat_enable_poison_attacks', 'character_to_character_own', 1.0)],
          image='wh2_main_character_abilities_dark_venom.png')
for _t in ('character_skills_tables', 'character_skill_level_details_tables'):
    for _r in out_tables[_t]:
        if _r.get('key', _r.get('skill_key')) == ENVENOMED:
            _r['unlocked_at_rank'] = ENVENOMED_RANK
# 2026-12-03 (author): poison only for the sword Dreadlord (the female Dreadlord: sword, no crossbow); the male
# Dreadlord (sword and repeater crossbow) gets Watchtower Veteran in the same slot instead: CA's Wall Veteran passive
# (Cathay's Gate Master: after standing still a while, missile range x1.4, armour-piercing missile damage x1.25,
# missile resistance +15%; reset by moving). Same template (Ward of Khaine: one level, rank row), the Gate Master's
# icon; CA's own skill also disables one of his abilities, so it isn't copied.
WALL_VETERAN = 'druchii_chars_skill_def_dreadlord_watchtower_veteran'
new_skill('wh2_main_skill_def_generic_ward_of_khaine', WALL_VETERAN, name='Watchtower Veteran',
          description=("Years on the walls of the northern watchtowers, loosing bolt after bolt into the hordes of Chaos, "
                       "have taught him to hold his ground and pick his mark."),
          drop=_all_effects('wh2_main_skill_def_generic_ward_of_khaine'),
          extra=[(1, 'wh3_cp1_effect_ability_enable_defensive_tactician', 'character_to_character_own', 1.0)],
          image='wh3_cp1_skill_cth_gate_master_unique_defensive_tactician.png')
for _t in ('character_skills_tables', 'character_skill_level_details_tables'):
    for _r in out_tables[_t]:
        if _r.get('key', _r.get('skill_key')) == WALL_VETERAN:
            _r['unlocked_at_rank'] = ENVENOMED_RANK
for _set, _skill, _name in (('wh2_main_skill_node_set_def_dreadlord', WALL_VETERAN, 'watchtower_veteran'),
                            ('wh2_main_skill_node_set_def_dreadlord_fem', ENVENOMED, 'envenomed_blades')):
    _top = {NODES_V[i['item']]['tier'] for i in T('character_skill_node_set_items_tables')   # vanilla set
            if i['set'] == _set and not i['mod_disabled'] and NODES_V[i['item']]['indent'] == 0}
    assert 8 not in _top and 7 in _top, (_set, sorted(_top))
    add_node(_set, f'{_set}__{_name}', _skill, 0, 8)

# --------------------------------------------------------------------------
# Portrait settings for the new art sets (v4 format, entries copied from vanilla, ids renamed)
# --------------------------------------------------------------------------
def ps_entries(b):
    o = [8]
    def u8():
        o[0] += 1; return b[o[0] - 1]
    def u32():
        o[0] += 4; return struct.unpack_from('<I', b, o[0] - 4)[0]
    def st():
        n = struct.unpack_from('<H', b, o[0])[0]; o[0] += 2 + n; return b[o[0] - n:o[0]].decode()
    assert struct.unpack_from('<I', b, 0)[0] == 4
    out = []
    for _ in range(struct.unpack_from('<I', b, 4)[0]):
        start = o[0]
        key = st(); o[0] += 20; st()
        if u8():
            o[0] += 20; st()
        for _ in range(u32()):
            for _ in range(5):
                st()
        out.append((key, b[start:o[0]]))
    assert o[0] == len(b)
    return out


art_map = {old: new for M in CHARACTER_MAPS for old, new in M.items() if '_art_set_' in old}
for kind in ('portholes', 'units'):
    new = []
    for key, blob in ps_entries(ui_pack.read(f'ui/portraits/{kind}/portrait_settings__.bin')):
        if key in art_map:
            nid = art_map[key].encode()
            new.append(struct.pack('<H', len(nid)) + nid + blob[2 + len(key):])
    # CA has no portrait entry for quest-battle art sets (the Master's ..._qb_general, copied for the Depraved Noble).
    _found = {key for key, _ in ps_entries(ui_pack.read(f'ui/portraits/{kind}/portrait_settings__.bin')) if key in art_map}
    _missing = set(art_map) - _found
    assert all('_qb_' in k for k in _missing), (kind, sorted(_missing))
    assert len(new) == len(art_map) - len(_missing), (kind, len(new), len(art_map))
    path = os.path.join(root, 'ui', 'portraits', kind, 'portrait_settings__druchii_cult_characters.bin')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(struct.pack('<II', 4, len(new)) + b''.join(new))

# --------------------------------------------------------------------------
# The Cult's own roster group (2026-11-29, Druchii_Cult-of-Pleasure_MOD v44, cult_unit_copies.add_cult_roster):
# the Cult recruits from druchii_cult_roster now, so this pack's Cult characters join it as well (the rebels
# keep CA's wh3_main_def_morathi). The group row is defined here too, identical to the Cult pack's.
# --------------------------------------------------------------------------
from cult_unit_copies import ROSTER
add('groupings_military_tables', military_group=ROSTER)
for _r in list(out_tables['units_to_groupings_military_permissions_tables']):
    if _r['military_group'] == CULT_MILITARY_GROUP:
        add('units_to_groupings_military_permissions_tables', unit=_r['unit'], military_group=ROSTER)

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
# The Cult's unit copies (Druchii_Cult-of-Pleasure_MOD, cult_unit_copies.py) join every set of this pack their
# originals are in (army skills, Names of Power), so these bonuses reach them (2026-12-08).
from cult_unit_copies import add_copies_to_own_sets
print("Cult copies added to this pack's unit sets / unit effects:", add_copies_to_own_sets(add, out_tables))

for table_name, rows in out_tables.items():
    path = os.path.join(root, 'db', table_name, FRAG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(encode_db(table_name, table_version(db, table_name), rows))

def write_loc(entries, name):
    d = b'\xff\xfeLOC\x00' + struct.pack('<II', 1, len(entries))
    for k, v in entries.items():
        d += struct.pack('<H', len(k)) + k.encode('utf-16-le') + struct.pack('<H', len(v)) + v.encode('utf-16-le') + b'\x00'
    os.makedirs(os.path.join(root, 'text', 'db'), exist_ok=True)
    open(os.path.join(root, 'text', 'db', name), 'wb').write(d)


write_loc(loc, f'{FRAG}.loc')
write_loc(override_loc, '!!druchii_cult_characters_overrides.loc')
print('characters:', {'sorceress keys': len(M_SORC), 'supreme keys': len(M_SUPREME), 'cultist keys': len(M_CULTIST), 'art sets': len(art_map)})
print('tables:', {t: len(r) for t, r in out_tables.items()}, len(loc), 'loc entries')
