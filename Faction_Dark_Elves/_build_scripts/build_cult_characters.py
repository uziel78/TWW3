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
            r.update(recruitment_category='', cost=next(s['cost'] for s in T('agent_subtypes_tables') if s['key'] == 'wh2_dlc14_def_master'))
        elif t == 'main_units_tables':
            r.update(caste='hero', recruitment_cost=_master_mu['recruitment_cost'], upkeep_cost=_master_mu['upkeep_cost'])
for k in list(loc):
    if k.endswith(tuple(M_SLAVER.values())):
        loc[k] = loc[k].replace('High Beastmasters', 'Slavers').replace('High Beastmaster', 'Slaver')
loc[f'agent_subtypes_onscreen_name_override_{SLAVER}'] = 'Slaver'
loc[f'agent_subtypes_description_text_override_{SLAVER}'] = (
    'Slavers keep the pens of the Cult full, of beasts and of mortals alike, and drive both to war with whip and spear.')
CHARACTER_MAPS = (M_SORC, M_SUPREME, M_CULTIST, M_SLAVER)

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
# High Beastmaster: Cult tree only for the red line (user 2026-11-26).
LORD_SETS.append(cult_tree_copy('wh2_dlc14_def_high_beastmaster'))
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
    extra=[(1, e, 'character_to_character_own', 1.0) for e in (
        'wh2_main_effect_agent_action_enable_engineer_assist_army_training', 'wh2_main_effect_agent_action_enable_engineer_hinder_agent_wound',
        'wh3_main_effect_agent_action_enable_engineer_hinder_army_assault_units',
        'wh2_main_effect_agent_action_enable_engineer_hinder_settlement_damage_walls',
        'wh2_main_effect_agent_action_enable_engineer_hinder_settlement_scout_settlement',
        'wh2_main_effect_agent_action_enable_engineer_passive_boost_income')] + [
        (1, 'wh2_main_effect_agent_action_passive_boost_income_effect_negative', 'character_to_region_enemy_provincewide', -5.0),
        (1, 'wh2_main_effect_agent_action_passive_boost_income_effect_positive', 'character_to_region_own_provincewide', 5.0)])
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
assert n_hero == 6, n_hero        # Beast Tamer + the five beast-line skills
print('Slaver tree nodes:', len(slaver_nodes))

# Every Cult tree (user 2026-11-29): Ward of Khaine -> Favour of the Dark Prince (physical resistance instead of
# missile resistance), and CA's Gates -> the Cult's Gates (the Cultist's own nodes still name CA's). The
# Cultist's land units carry CA's Gate ability directly: those rows point at the Cult's copy.
WARD, FAVOUR = add_favour_skill(add, loc, db, table, loc_vanilla)
_swap = dict(GATE_SKILLS, **{WARD: FAVOUR})
_swapped = {}
for node in out_tables['character_skill_nodes_tables']:
    if node['character_skill_key'] in _swap:
        _swapped[node['character_skill_key']] = _swapped.get(node['character_skill_key'], 0) + 1
        node['character_skill_key'] = _swap[node['character_skill_key']]
print('skill swaps:', _swapped)
assert _swapped.get(WARD, 0) >= 15 and _swapped.get('wh3_main_skill_sla_cultist_unique_greater_gate_of_slaanesh') == 1, _swapped
_cultist_lus = {v for k, v in M_CULTIST.items() if k in {r['key'] for r in T('land_units_tables')}}
_n = 0
for r in out_tables['land_units_to_unit_abilites_junctions_tables']:
    if r['land_unit'] in _cultist_lus and r['ability'] in GATE_ABILITIES:
        r['ability'] = GATE_ABILITIES[r['ability']]
        _n += 1
assert _n >= 1, 'Cultist Gate ability row not found'
assert not [r for r in out_tables['character_skill_nodes_tables'] if r['character_skill_key'] in _swap]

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
}

# Slaver tab (test, user 2026-11-29): the Dark Elf culture had no "engineer" row, so this new row adds the
# tab. It's per culture, but only the Cult permits an engineer subtype (the Slaver); the Druchii Anointed's
# runesmith row is the same case (a Dark Elf row, only the Cult can recruit one). New key -> plain loc file.
SLAVER_TAB = new_key('druchii_cult_slaver_tab', {r['key'] for r in T('agent_culture_details_tables')})
add('agent_culture_details_tables', agent='engineer', culture='wh2_main_def_dark_elves',
    associated_unit=M_SLAVER['wh2_dlc14_def_cha_high_beastmaster_0'], key=SLAVER_TAB, season='', level=0,
    agent_recruited_movie='', gender='m', icon='', small_icon='ui/campaign ui/agents/wh_dlc03_lore_beasts.png',
    recruitable_in_ui=True)
loc[f'agent_culture_details_onscreen_name_{SLAVER_TAB}'] = 'Slaver'
loc[f'agent_culture_details_description_text_{SLAVER_TAB}'] = 'Beast-tamers and flesh-traders of the Cult'
# Recruitment: the Cult Beastmasters chain (Cult pack), like the Master in the Cult barracks (see below).
# The cap effect is per agent type (the Slaver is the only engineer).
SLAVER_UNLOCK = 'druchii_cult_effect_agent_enable_recruitment_slaver'
SLAVER_CAP = 'druchii_cult_effect_agent_cap_increase_slaver'
for eff, prio, text in ((SLAVER_UNLOCK, 3, 'Unlocks [[img:icon_hero]][[/img]]Hero recruitment: Slaver'),
                        (SLAVER_CAP, 102, 'Hero capacity: %+n for Slavers')):
    add('effects_tables', effect=eff, icon='noble.png', priority=prio, icon_negative='noble.png', category='campaign',
        is_positive_value_good=True)
    loc[f'effects_description_{eff}'] = text
add('effect_bonus_value_agent_junction_tables', effect=SLAVER_UNLOCK, bonus_value_id='availability', agent='engineer')
add('effect_bonus_value_agent_subtype_junctions_tables', bonus_value_id='availability', effect=SLAVER_UNLOCK, subtype=SLAVER)
add('effect_bonus_value_agent_junction_tables', effect=SLAVER_CAP, bonus_value_id='cap', agent='engineer')
_cult_levels = {r['level_name'] for r in table(Pack(os.path.join(DATA, 'Druchii_Cult-of-Pleasure_MOD.pack')), 'building_levels_tables')}
# v24 (author): the chain's first level, Furies' Roost, needs a tier 3 settlement (Stables tier 4, Preyton's
# Pen tier 5), so the unlock starts there. An upgraded building keeps only its own level's effects, so the
# capacity is the total for that level: 1, 1, 2.
for building, cap in (('druchii_cult_beasts_1', 1.0), ('druchii_cult_beasts_2', 1.0), ('druchii_cult_beasts_3', 2.0)):
    assert building in _cult_levels, building
    for eff, scope, value in ((SLAVER_UNLOCK, 'province_to_province_own_unseen', 1.0),
                              (SLAVER_CAP, 'faction_to_faction_own_unseen', cap)):
        add('building_effects_junction_tables', building=building, effect=eff, effect_scope=scope, value=value,
            value_damaged=0.0, value_ruined=0.0, context_requirement='')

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
    assert len(new) == len(art_map), (kind, len(new), len(art_map))
    path = os.path.join(root, 'ui', 'portraits', kind, 'portrait_settings__druchii_cult_characters.bin')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(struct.pack('<II', 4, len(new)) + b''.join(new))

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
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
