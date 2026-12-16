"""Merge the separate Druchii packs into one Workshop bundle pack.

Usage: build_bundle.py <warhammer_3 masters folder> <out.pack>

Sources are the built .pack files in the masters folder (the same files that get installed and
tested), not the source folders. The TEST pack and the Mixu-based faction-screen UI pack are not
part of the bundle.

Rules, all checked here so a later change can't slip through unnoticed:
- No two packs may ship a file at the same path.
- A db row whose key (the schema's is_key columns) appears in more than one pack must either be
  identical everywhere or be listed in WINNERS, which names the pack whose row is kept. The other
  packs' copies of that row are removed from the bundle.
- A loc key in more than one pack must have the same text everywhere.
"""
import collections, os, re, struct, sys, time
import twpack

PACKS = [
    'Druchii_Units_MOD', 'Druchii_Naggarond_MOD', 'Druchii_Malekith_MOD', 'Druchii_Morathi_MOD',
    'Druchii_Cult-of-Pleasure_MOD', 'Druchii_Cult-Characters_MOD', 'Druchii_Buildings_MOD',
    'Druchii_Dilemmas_MOD', 'Druchii_Hag-Graef_MOD', 'Druchii_Hanil-Khar_MOD', 'Druchii_Har-Ganeth_MOD',
    'Druchii_Kouran_MOD', 'Druchii_Magic-Items_MOD', 'Druchii_Tech-Tree_MOD',
]

# (table, key tuple) -> pack whose row the bundle keeps.
WINNERS = {
    # Cult-Characters swaps the vanilla Cultist for the Cult's own copy by disabling the vanilla
    # subtype for the Cult; as separate packs this relied on Cult-Characters loading first.
    ('faction_agent_permitted_subtypes_tables',
     ('dignitary', 'wh2_main_def_cult_of_pleasure', 'wh3_main_sla_cultist')): 'Druchii_Cult-Characters_MOD',
}


def key_columns():
    txt = open(twpack.SCHEMA, encoding='utf-8').read()
    keys = {}
    for m in re.finditer(r'^        "(\w+)": \[\n(.*?)^        \],', txt, re.S | re.M):
        for vm in re.finditer(r'version: (\d+),\s*fields: \[(.*?)\n                \],', m.group(2), re.S):
            keys[(m.group(1), int(vm.group(1)))] = re.findall(
                r'name: "(\w+)",\s*field_type: \w+,\s*is_key: true', vm.group(2))
    return keys


def main(masters, out):
    keys = key_columns()
    files = {}          # path -> bytes
    owner = {}          # path -> pack
    db = {}             # path -> (table, version, rows)
    rows_by_key = collections.defaultdict(dict)   # (table, key) -> {pack: row values}
    loc = collections.defaultdict(dict)           # loc key -> {pack: text}

    for name in PACKS:
        pk = twpack.Pack(os.path.join(masters, name + '.pack'))
        for path in pk.files:
            if path in files:
                sys.exit(f'path collision: {path} in {owner[path]} and {name}')
            data = pk.read(path)
            files[path], owner[path] = data, name
            if path.startswith('db/'):
                table = path.split('/')[1]
                ver, rows = twpack.parse_db(table, data)
                db[path] = (table, ver, rows)
                cols = keys.get((table, ver)) or list(rows[0])[:1] if rows else []
                for r in rows:
                    rows_by_key[(table, tuple(r[c] for c in cols))][name] = tuple(r.values())
            elif path.endswith('.loc'):
                for k, txt in twpack.parse_loc(data).items():
                    loc[k][name] = txt

    drop = collections.defaultdict(set)   # pack -> {(table, key)}
    for tk, per_pack in rows_by_key.items():
        if len(per_pack) < 2 or len(set(per_pack.values())) == 1:
            continue
        if tk not in WINNERS:
            sys.exit(f'unresolved db conflict {tk} between {sorted(per_pack)}: add it to WINNERS')
        for name in per_pack:
            if name != WINNERS[tk]:
                drop[name].add(tk)
    stale = [tk for tk in WINNERS if len(set(rows_by_key.get(tk, {}).values())) < 2]
    if stale:
        print('note: WINNERS entries no longer in conflict:', stale)

    for k, per_pack in loc.items():
        if len(set(per_pack.values())) > 1:
            sys.exit(f'loc conflict {k} between {sorted(per_pack)}')

    for path, (table, ver, rows) in db.items():
        gone = drop.get(owner[path])
        if not gone:
            continue
        cols = keys.get((table, ver)) or list(rows[0])[:1]
        kept = [r for r in rows if (table, tuple(r[c] for c in cols)) not in gone]
        if len(kept) != len(rows):
            files[path] = twpack.encode_db(table, ver, kept)
            print(f'{owner[path]}: {path}: dropped {len(rows) - len(kept)} row(s) in favour of WINNERS')

    ordered = sorted(files.items(), key=lambda kv: kv[0].lower())
    index = b''.join(struct.pack('<I', len(d)) + b'\x00' + p.replace('/', '\\').encode() + b'\x00'
                     for p, d in ordered)
    header = b'PFH5' + struct.pack('<IIIIII', 3, 0, 0, len(ordered), len(index), int(time.time()))
    with open(out, 'wb') as f:
        f.write(header + index + b''.join(d for _, d in ordered))
    print(f'wrote {out}: {len(ordered)} files from {len(PACKS)} packs')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
