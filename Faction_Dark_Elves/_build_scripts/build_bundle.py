"""Merge the separate Druchii packs into one Workshop bundle pack.

Usage: build_bundle.py <warhammer_3 masters folder> <out.pack> [--no-refresh] [--packs=A,B,...]

Sources are the built .pack files in the masters folder (the same files that get installed and
tested), not the source folders. The TEST pack and the Mixu-based faction-screen UI pack are not
part of the bundle.

Refresh (default): first every separate pack is rebuilt from its source folder with build_pack.py. When
its files differ from the masters .pack, the masters .pack is replaced, and so is the copy in the game's
data folder if one is there. So the separate packs never fall behind the bundle and can be published
on their own again at any time. --no-refresh merges the .pack files as they are.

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


def pack_contents(path):
    pk = twpack.Pack(path)
    return {p: pk.read(p) for p in pk.files}


def refresh(masters):
    """Rebuild each separate pack from its folder; replace the masters (and data) .pack if its files changed."""
    import shutil, subprocess, tempfile
    build = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_pack.py')
    with tempfile.TemporaryDirectory() as tmp:
        for name in PACKS:
            fresh = os.path.join(tmp, name + '.pack')
            subprocess.run([sys.executable, build, os.path.join(masters, name), fresh],
                           check=True, stdout=subprocess.DEVNULL)
            master = os.path.join(masters, name + '.pack')
            if os.path.exists(master) and pack_contents(fresh) == pack_contents(master):
                continue
            shutil.copyfile(fresh, master)
            msg = f'refreshed {name}.pack from its folder'
            installed = os.path.join(twpack.DATA, name + '.pack')
            if os.path.exists(installed):
                shutil.copyfile(fresh, installed)
                msg += ' (and the copy in data)'
            print(msg)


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
    # --packs=A,B (2026-12-21): bundle these packs instead of the Druchii list (e.g. the Mazdamundi Workshop item:
    # --packs=Lizardmen_Hexoatl_MOD,Lizardmen_Geomancy_MOD).
    for arg in sys.argv[3:]:
        if arg.startswith('--packs='):
            PACKS[:] = [x for x in arg[len('--packs='):].split(',') if x]
    if '--no-refresh' not in sys.argv[3:]:
        refresh(sys.argv[1])
    main(sys.argv[1], sys.argv[2])
