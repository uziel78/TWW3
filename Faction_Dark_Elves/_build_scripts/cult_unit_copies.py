"""Cult-only copies of the Cult's capped units, so the game's own unit cap works on them (author 2026-11-29).

Why: these vanilla units have main_units campaign_cap -1 ("never capped"), and the game ignores unit_cap
effects on such units, so every Cult limit on them had to be scripted (locks drawn as the greyed
infinity card, cancel-and-refund, card hiding that never found the panel). A copy with campaign_cap 0 is
capped by the Cult's existing unit_cap effects (Temples of Excess and levy bundles, values set by the
campaign script), exactly as CA caps e.g. the Mistwalkers: the card shows "x/y" and the game's own lock.

What a copy gets (from the vanilla unit; land unit and bullet lines from Druchii_Units_MOD where that pack
changes them, with the weapon row it needs, so the Cult pack doesn't depend on that pack):
  - definition rows: main unit (campaign_cap 0, not in the encyclopedia), land unit, variant (same model
    and card), abilities, bullet lines, attrition immunities, banner offset, unit lists, battle
    personality, battle-currency cost and the army generator's quality row (missing ones closed the game
    after Play for the character copies, see build_cult_characters.py); no ownership rows (crash);
  - membership: every unit set the original is in (vanilla and the Cult pack's own: Mark of Slaanesh,
    rite upkeep, Guardian...), every non-cap unit-record effect, the Cult roster (Morathi's military group);
  - recruitment: the Cult pack's own building rows offering an original offer the copy instead (v44; v43
    added the copy next to them), and the vanilla Pleasure Cult rows (Daemonettes, Exalted) get Cult-only
    rows for the copies. Settlement buildings are left out (they offered Dreadspears
    at every tier); the Dreadspears copy comes only from the Cult's Halls of Ravaging.
The Cult pack's unit_cap effects are moved from the originals to the copies. The originals go into the
Cult's faction-wide recruitment exclusion set (the campaign script also locks them on load, as for the
Executioners, in case the exclusion doesn't cover units). Units the Cult already has stay as they are.
The characters and Morathi packs add the daemon copies to their own daemon sets themselves (COPIES below).
"""
import os

SOURCES = ['wh3_main_sla_inf_daemonette_0', 'wh3_main_sla_inf_daemonette_1', 'wh3_main_sla_cav_seekers_of_slaanesh_0',
           'wh2_main_def_inf_bleakswords_0', 'wh2_main_def_inf_darkshards_0', 'wh2_main_def_inf_dreadspears_0']
# 2026-12-08 (author): a fixed faction cap of 6 each (FIXED_CAPS; build_cult.py section 41, applied by the script).
FIXED_CAP_SOURCES = ['wh3_dlc20_chs_inf_chaos_warriors_msla', 'wh3_dlc20_chs_cav_chaos_knights_msla',
                     'wh2_main_def_cav_cold_one_knights_0', 'wh3_dlc27_sla_mon_preyton', 'wh3_dlc27_sla_cav_pleasureseekers']
FIXED_CAP = 6
SOURCES += FIXED_CAP_SOURCES
COPIES = {src: 'druchii_cult_' + src.split('_', 2)[2] for src in SOURCES}
CULT_GROUP = 'wh3_main_def_morathi'
VANILLA_BUILDING_PREFIXES = ('wh2_main_def_pleasure_cult_',)

# Definition tables: column holding the unit key (or land unit key).
DEFINITION = {
    'main_units_tables': 'unit', 'land_units_tables': 'key', 'unit_variants_tables': 'unit',
    'land_units_to_unit_abilites_junctions_tables': 'land_unit', 'ui_unit_bullet_point_unit_overrides_tables': 'unit_key',
    'campaign_map_attrition_unit_immunities_tables': 'unit', 'unit_banner_unit_height_offsets_tables': 'unit_record',
    'unit_to_unit_list_junctions_tables': 'unit', 'land_units_to_battle_personalities_junctions_tables': 'land_unit',
    'battle_currency_units_cost_values_tables': 'item_type', 'cdir_military_generator_unit_qualities_tables': 'unit_key',
}


def key_columns(t):
    """The table's key columns (is_key in the RPFM schema, for the version the game's db uses)."""
    import re
    from twpack import SCHEMA, Pack, DATA, table_version
    global _schema_txt, _db_for_versions
    if '_schema_txt' not in globals():
        _schema_txt = open(SCHEMA, encoding='utf-8').read()
        _db_for_versions = Pack(DATA + r'\db.pack')
    ver = table_version(_db_for_versions, t)
    m = re.search(r'^        "%s": \[\n(.*?)^        \],' % t, _schema_txt, re.S | re.M)
    vm = next(x for x in re.finditer(r'version: (\d+),\s*fields: \[(.*?)\n                \],', m.group(1), re.S)
              if int(x.group(1)) == ver)
    return [fm.group(1) for fm in re.finditer(r'\(\s*name: "(\w+)",(.*?)\n                    \)', vm.group(2), re.S)
            if 'is_key: true' in fm.group(2)]


def _pack_rows(pack, parse_db, t):
    rows = []
    for f in pack.files:
        parts = f.replace('\\', '/').split('/')
        if parts[0] == 'db' and len(parts) > 1 and parts[1] == t:
            rows += parse_db(t, pack.read(f))[1]
    return rows


def add_cult_unit_copies(add, out_tables, loc, loc_vanilla, db, table, new_key, faction, exclusion_set, units_pack):
    """units_pack: the Druchii_Units_MOD pack (twpack.Pack) or None. Returns COPIES."""
    from twpack import parse_db
    src = set(SOURCES)
    land_keys = {}
    mu = {r['unit']: r for r in table(db, 'main_units_tables')}
    for s in SOURCES:
        assert mu[s]['land_unit'] == s, (s, mu[s]['land_unit'])     # land unit key = unit key for all six
    # Druchii_Units_MOD changes (land units, bullet lines) apply to the copies too.
    up_land = {r['key']: r for r in _pack_rows(units_pack, parse_db, 'land_units_tables')} if units_pack else {}
    up_bullets = [r for r in _pack_rows(units_pack, parse_db, 'ui_unit_bullet_point_unit_overrides_tables')] if units_pack else []
    up_weapons = {r['key']: r for r in _pack_rows(units_pack, parse_db, 'melee_weapons_tables')} if units_pack else {}
    vanilla_weapons = {r['key'] for r in table(db, 'melee_weapons_tables')}

    # 1. definition rows
    for t, col in DEFINITION.items():
        rows = [r for r in table(db, t) if r[col] in src]
        if t == 'land_units_tables':
            rows = [up_land.get(r['key'], r) for r in rows]
        if t == 'ui_unit_bullet_point_unit_overrides_tables':
            have = {(r['bullet_point'], r['unit_key']) for r in rows}
            rows += [r for r in up_bullets if r['unit_key'] in src and (r['bullet_point'], r['unit_key']) not in have]
        for r in rows:
            row = dict(r, **{col: COPIES[r[col]]})
            if t == 'main_units_tables':
                row.update(land_unit=COPIES[r['land_unit']], campaign_cap=0, in_encyclopedia=False)
            elif t == 'unit_variants_tables':
                # The variant's name is its key and isn't always the unit key (wh2_main_def_inf_bleakswords): a
                # copy keeping it would replace the vanilla unit's variant for every faction.
                row['name'] = COPIES.get(r['name']) or 'druchii_cult_' + r['name'].split('_', 2)[2]
            elif t == 'land_units_tables':
                w = row['primary_melee_weapon']
                if w and w not in vanilla_weapons:
                    assert w in up_weapons, ('weapon not in the game or Druchii_Units_MOD', w)
                    if not any(x['key'] == w for x in out_tables.get('melee_weapons_tables', [])):
                        add('melee_weapons_tables', **up_weapons[w])
            keys = key_columns(t)
            assert keys and any(row[k] != r[k] for k in keys), ('copy would override a vanilla row', t, keys, r)
            add(t, **row)
    for s, c in COPIES.items():
        for kind in ('onscreen_name', 'concealed_name'):
            v = loc_vanilla.get(f'land_units_{kind}_{s}')
            if v is not None:
                loc[f'land_units_{kind}_{c}'] = v
    assert all(any(r['unit'] == c for r in out_tables['main_units_tables']) for c in COPIES.values())

    # 2. membership: unit sets and unit-record effects (vanilla + this pack), the Cult roster
    sets_seen = set()
    for r in list(table(db, 'unit_set_to_unit_junctions_tables')) + list(out_tables.get('unit_set_to_unit_junctions_tables', [])):
        if r['unit_record'] in src:
            k = (r['unit_set'], COPIES[r['unit_record']], r['exclude'])
            if k not in sets_seen:
                sets_seen.add(k)
                add('unit_set_to_unit_junctions_tables', **dict(r, unit_record=COPIES[r['unit_record']]))
    moved = 0
    for r in out_tables.get('effect_bonus_value_unit_record_junctions_tables', []):
        if r['unit_record_key'] in src and r['bonus_value_id'] == 'unit_cap':
            r['unit_record_key'] = COPIES[r['unit_record_key']]       # the Cult's caps now cap the copies
            moved += 1
    for r in list(table(db, 'effect_bonus_value_unit_record_junctions_tables')) + [
            r for r in out_tables.get('effect_bonus_value_unit_record_junctions_tables', []) if r['bonus_value_id'] != 'unit_cap']:
        if r['unit_record_key'] in src:
            add('effect_bonus_value_unit_record_junctions_tables', **dict(r, unit_record_key=COPIES[r['unit_record_key']]))
    for c in COPIES.values():
        add('units_to_groupings_military_permissions_tables', unit=c, military_group=CULT_GROUP)

    # 3. recruitment: Cult-only building rows for the copies
    taken = {r['key'] for r in table(db, 'building_units_allowed_tables')} | {
        r['key'] for r in out_tables.get('building_units_allowed_tables', [])}
    # The Cult pack's own rows offering an original now offer the copy instead (v43 added the copy next to
    # them, so the Cult saw both: author 2026-11-29).
    offered = {}
    done = set()
    for r in out_tables.get('building_units_allowed_tables', []):
        if r['unit'] in src:
            r['unit'] = COPIES[r['unit']]
            done.add((r['building'], r['unit']))
            offered.setdefault(r['unit'], []).append(r['building'])
    rows = [r for r in table(db, 'building_units_allowed_tables')
            if r['unit'] in src and r['building'].startswith(VANILLA_BUILDING_PREFIXES) and r['faction'] in ('', faction)]
    for r in rows:
        k = (r['building'], COPIES[r['unit']])
        if k in done:
            continue
        done.add(k)
        add('building_units_allowed_tables', **dict(r, unit=COPIES[r['unit']], faction=faction, enabled=True,
                                                    key=new_key(r['building'] + COPIES[r['unit']], taken)))
        offered.setdefault(COPIES[r['unit']], []).append(r['building'])
    for s in SOURCES:
        add('factionwide_recruitment_unit_exclusions_units_sets_junctions_tables', set=exclusion_set, unit=s)
    loc['campaign_localised_strings_string_druchii_cult_own_regiment'] = (
        '[[col:red]]The Cult of Pleasure raises its own regiments of this kind.[[/col]]')
    return COPIES, moved, offered


ROSTER = 'druchii_cult_roster'


def add_cult_roster(add, out_tables, db, table, faction):
    """v44 (author 2026-11-29): the Cult's own roster group. A faction's recruitable units are its one military
    group (factions.military_group); the Cult and its rebels share CA's wh3_main_def_morathi, which also lists
    the six originals, so the Cult saw them next to its copies (the vanilla Pleasure Cult temples offer the
    vanilla Daemonettes and Exalted to anyone whose roster has them, and a mod can't remove those rows). The
    Cult's group: every unit of wh3_main_def_morathi (CA's rows and this pack's) minus the originals; the
    Cult's faction row points at it (no other installed mod changes that row). The rebels keep CA's group.
    The characters pack adds its Cult characters to ROSTER itself (with the same group row). Returns the
    number of units in the group."""
    add('groupings_military_tables', military_group=ROSTER)
    src = set(SOURCES)
    members = {r['unit'] for r in table(db, 'units_to_groupings_military_permissions_tables') if r['military_group'] == CULT_GROUP}
    members |= {r['unit'] for r in out_tables.get('units_to_groupings_military_permissions_tables', [])
                if r['military_group'] == CULT_GROUP}
    members -= src
    assert set(COPIES.values()) <= members, 'copies missing from the Cult group'
    for u in sorted(members):
        add('units_to_groupings_military_permissions_tables', unit=u, military_group=ROSTER)
    row = next(r for r in table(db, 'factions_tables') if r['key'] == faction)
    assert row['military_group'] == CULT_GROUP, row['military_group']
    add('factions_tables', **dict(row, military_group=ROSTER))
    return len(members)


def add_copies_to_own_sets(add, out_tables):
    """2026-12-08: for packs that list the originals in their own unit sets or unit-record effects (the characters
    pack: army skills, Names of Power), add each Cult copy next to its original, so those bonuses reach the copies.
    Only for packs that already need the Cult pack. Returns the number of rows added."""
    n = 0
    have = {(r['unit_set'], r['unit_record'], r['exclude']) for r in out_tables.get('unit_set_to_unit_junctions_tables', [])}
    for r in list(out_tables.get('unit_set_to_unit_junctions_tables', [])):
        c = COPIES.get(r['unit_record'])
        if c and (r['unit_set'], c, r['exclude']) not in have:
            have.add((r['unit_set'], c, r['exclude']))
            add('unit_set_to_unit_junctions_tables', **dict(r, unit_record=c))
            n += 1
    have = {(r['effect'], r['bonus_value_id'], r['unit_record_key'])
            for r in out_tables.get('effect_bonus_value_unit_record_junctions_tables', [])}
    for r in list(out_tables.get('effect_bonus_value_unit_record_junctions_tables', [])):
        c = COPIES.get(r['unit_record_key'])
        if c and r['bonus_value_id'] != 'unit_cap' and (r['effect'], r['bonus_value_id'], c) not in have:
            have.add((r['effect'], r['bonus_value_id'], c))
            add('effect_bonus_value_unit_record_junctions_tables', **dict(r, unit_record_key=c))
            n += 1
    return n
