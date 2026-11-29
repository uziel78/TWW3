"""The Slavemaster for every Dark Elf faction except the Cult (Druchii_Units_MOD; author 2026-11-29).

Derived from the Cult's Slavemaster, which Druchii_Cult-Characters_MOD builds (build_cult_characters.py, section 3c):
every row of that pack that belongs to him (any key starting druchii_cult_ with "slaver" / "overseer" in it) is
copied under druchii_units_* keys ("slaver" / "overseer" -> "slavemaster"), and the Cult parts are made vanilla:
  - Favour of the Dark Prince (a Cult skill) -> CA's Ward of Khaine; no Mark of Slaanesh sets;
  - crossbow set without the Cult's own Darkshards copy and the Devotees of Slaanesh (Crossbows);
  - recruitment: the Slave Market with CA's IsFactionNotMorathi condition (the Cult has its own version there);
  - permitted for every Dark Elf faction that may recruit CA's High Beastmaster, except the Cult and its rebels;
    roster: the High Beastmaster units' vanilla military groups (not Morathi's);
  - custom-battle portrait rows: the vanilla High Beastmaster's faction;
  - texts: no Cult or Slaanesh words (checked).
The hero tab (the Dark Elf "engineer" row of agent_culture_details) is the same row as the characters pack's, so
the tab works with either pack or both. Build Druchii_Cult-Characters_MOD first (this reads its master pack).
"""
import os, re, struct, zlib

SRC_PACK_NAME = 'Druchii_Cult-Characters_MOD.pack'
OWN = re.compile(r'^druchii_cult_.*(slaver|overseer)')
FAVOUR = 'druchii_cult_skill_def_favour_of_the_dark_prince'
WARD = 'wh2_main_skill_def_generic_ward_of_khaine'
CULT_FACTIONS = {'wh2_main_def_cult_of_pleasure', 'wh2_main_def_cult_of_pleasure_separatists'}
NOT_IN_VANILLA_SET = {'druchii_cult_def_inf_darkshards_0', 'wh3_dlc27_sla_inf_devotees_of_slaanesh_crossbows'}
VANILLA_HB = 'wh2_dlc14_def_high_beastmaster'
TAB_KEY_NAME = 'agent_culture_details'
TEXT_SWAPS = [("the Cult's", "the Druchii's"), ('the Cult', 'the Druchii'), ("Cult's", "Druchii's"), ('Cult', 'Druchii')]


def rename(k):
    return ('druchii_units_' + k[len('druchii_cult_'):]).replace('slaver', 'slavemaster').replace('overseer', 'slavemaster')


def _pack_tables(pack, parse_db):
    out = {}
    for f in pack.files:
        parts = f.replace('\\', '/').split('/')
        if parts[0] == 'db' and len(parts) > 2:
            out.setdefault(parts[1], []).extend(parse_db(parts[1], pack.read(f))[1])
    return out


def _ps_entries(b):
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


def add_vanilla_slavemaster(add, out_tables, loc, db, table, root, masters_dir):
    from twpack import Pack, parse_db, parse_loc
    from cult_unit_copies import key_columns
    src = Pack(os.path.join(masters_dir, SRC_PACK_NAME))
    tabs = _pack_tables(src, parse_db)
    owned = {v for rows in tabs.values() for r in rows for v in r.values() if isinstance(v, str) and OWN.match(v)}
    assert 'druchii_cult_slaver' in owned, 'the Cult Slavemaster is missing from the characters pack'
    subtype = rename('druchii_cult_slaver')

    # fresh numeric ids for tables keyed by a number (they'd otherwise override the Cult version's rows)
    taken = {}
    def fresh(t, col, text):
        if (t, col) not in taken:
            taken[(t, col)] = {r[col] for r in table(db, t)} | {r[col] for r in tabs.get(t, [])}
        k = zlib.crc32(text.encode()) & 0x7fffffff
        while k in taken[(t, col)]:
            k = (k + 1) & 0x7fffffff
        taken[(t, col)].add(k)
        return k

    hb_units = [r['unit'] for r in table(db, 'main_units_tables') if r['unit'].startswith('wh2_dlc14_def_cha_high_beastmaster_')]
    unit_from = {rename('druchii_cult_def_cha_slaver_' + u.rsplit('_', 1)[1]): u for u in hb_units}
    copied = {}
    # The hero tab: the characters pack's Dark Elf "engineer" row, shared (identical) by both packs.
    for r in tabs.get(TAB_KEY_NAME + '_tables', []):
        if r['agent'] == 'engineer' and r['culture'] == 'wh2_main_def_dark_elves':
            assert not (isinstance(r['associated_unit'], str) and r['associated_unit'].startswith('druchii_cult_')), r
            add(TAB_KEY_NAME + '_tables', **r)
            copied[TAB_KEY_NAME + '_tables'] = 1
    for t, rows in tabs.items():
        for r in rows:
            if not any(isinstance(v, str) and v in owned for v in r.values()):
                continue
            if t == TAB_KEY_NAME + '_tables':
                continue                                      # copied above
            row = {k: (rename(v) if isinstance(v, str) and v in owned else v) for k, v in r.items()}
            if t in ('faction_agent_permitted_subtypes_tables', 'units_to_groupings_military_permissions_tables'):
                continue                                      # rebuilt below for the vanilla factions / groups
            if t == 'unit_set_to_unit_junctions_tables' and (row['unit_set'].startswith('druchii_cult_mark')
                                                            or row['unit_record'] in NOT_IN_VANILLA_SET):
                continue
            if t == 'character_skill_nodes_tables' and row['character_skill_key'] == FAVOUR:
                row['character_skill_key'] = WARD
            if t == 'building_effects_junction_tables':
                assert row['context_requirement'] == 'IsFactionMorathi', row
                row['context_requirement'] = 'IsFactionNotMorathi'
            if t == 'unit_special_abilities_tables':
                row['unique_id'] = fresh(t, 'unique_id', row['key'])
            if t == 'units_custom_battle_permissions_tables':
                v = [x for x in table(db, t) if x['unit'] == unit_from.get(row['unit'])]
                if not v:
                    continue
                row['faction'] = v[0]['faction']
            keys = key_columns(t)
            if keys and all(row[k] == r[k] for k in keys):
                ints = [k for k in keys if isinstance(r[k], int)]
                assert ints, ('copy would override a row', t, r)
                for k in ints:
                    row[k] = fresh(t, k, f'{t}{k}{r[k]}druchii_units')
            for v in row.values():
                assert not (isinstance(v, str) and v.startswith('druchii_cult_')), ('Cult reference left', t, row)
            add(t, **row)
            copied[t] = copied.get(t, 0) + 1

    # permitted for every Dark Elf faction that may recruit CA's High Beastmaster, except the Cult and its rebels
    factions = sorted({r['faction'] for r in table(db, 'faction_agent_permitted_subtypes_tables')
                       if r['subtype'] == VANILLA_HB and not r['mod_disabled']} - CULT_FACTIONS)
    for f in factions:
        add('faction_agent_permitted_subtypes_tables', agent='engineer', faction=f, subtype=subtype, mod_disabled=False)
    # roster: the High Beastmaster units' vanilla military groups
    groups = {}
    for r in table(db, 'units_to_groupings_military_permissions_tables'):
        if r['unit'] in hb_units and r['military_group'] != 'wh3_main_def_morathi':
            groups.setdefault(r['unit'], set()).add(r['military_group'])
    for new, old in unit_from.items():
        if any(x['unit'] == new for x in out_tables['main_units_tables']):
            for g in sorted(groups.get(old, ())):
                add('units_to_groupings_military_permissions_tables', unit=new, military_group=g)

    # texts
    src_loc = {}
    for f in src.files:
        if f.endswith('.loc'):
            src_loc.update(dict(parse_loc(src.read(f))))
    n_loc = 0
    for k, v in src_loc.items():
        hit = next((o for o in sorted(owned, key=len, reverse=True) if k.endswith(o) or ('_' + o + '_') in k), None)
        if hit is None and not k.startswith('agent_culture_details_'):
            continue
        if k.startswith('agent_culture_details_') and not any(str(r['key']) in k for r in out_tables.get('agent_culture_details_tables', [])):
            continue
        nk = k.replace(hit, rename(hit)) if hit else k
        for a, b in TEXT_SWAPS:
            v = v.replace(a, b)
        assert 'Slaanesh' not in v and 'Cult' not in v, (nk, v)
        loc[nk] = v
        n_loc += 1
    loc[f'agent_subtypes_description_text_override_{subtype}'] = (
        'Slavemasters drive the Druchii\'s slaves in the pens, the markets and the works, and see that the crossbows '
        'never run dry. Whip and net keep the rabble in line, on the field as in the quarries.')

    # portraits (entries of the Cult version's art sets, ids renamed)
    arts = [o for o in owned if '_art_set_' in o]
    for kind in ('portholes', 'units'):
        blob = src.read(f'ui/portraits/{kind}/portrait_settings__druchii_cult_characters.bin')
        new = []
        for key, b in _ps_entries(blob):
            if key in arts:
                nid = rename(key).encode()
                new.append(struct.pack('<H', len(nid)) + nid + b[2 + len(key):])
        assert len(new) == len(arts), (kind, len(new), len(arts))
        path = os.path.join(root, 'ui', 'portraits', kind, 'portrait_settings__druchii_units_slavemaster.bin')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(struct.pack('<II', 4, len(new)) + b''.join(new))
    return {'factions': len(factions), 'tables': copied, 'loc': n_loc, 'art sets': len(arts)}
