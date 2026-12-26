"""Build the Workshop pack "N'Kari - The Corruptor" (item 3858242256): build_slaanesh_workshop.py <out.pack>.

Always use this for an upload, never Slaanesh_NKari_MOD.pack on its own: the Workshop item is both Slaanesh mods in
one pack (author 2026-12-26). The first release (2026-12-18) missed Slaanesh_Seducers_MOD, the starting-army Spawn.

Reads the mods' source folders next to _build_scripts (works in the masters and in the repo) and never changes them.
DEBUG_LOG is switched off in the packed scripts only, so the sources can keep it on for local tests.
"""
import os, re, struct, sys, time

MODS = ['Slaanesh_NKari_MOD', 'Slaanesh_Seducers_MOD']
# The release must hold these; stops a build from an incomplete masters folder.
REQUIRED = [
    'script\\campaign\\mod\\slaanesh_nkari_mod.lua',
    'script\\campaign\\mod\\slaanesh_seducers_mod.lua',
    'script\\frontend\\mod\\slaanesh_seducers_mod_frontend.lua',
]
DEBUG_ON = re.compile(rb'^(local DEBUG_LOG = )true\b', re.M)


def main(out):
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files, owner = {}, {}
    for mod in MODS:
        src = os.path.join(base, mod)
        if not os.path.isdir(src):
            sys.exit(f'missing source folder: {src}')
        for root, _, names in os.walk(src):
            for n in names:
                full = os.path.join(root, n)
                rel = os.path.relpath(full, src).replace(os.sep, '\\')
                if rel.lower() in owner:
                    sys.exit(f'path collision: {rel} in {owner[rel.lower()]} and {mod}')
                with open(full, 'rb') as f:
                    data = f.read()
                if rel.endswith('.lua'):
                    data, hits = DEBUG_ON.subn(rb'\1false', data)
                    if hits:
                        print(f'DEBUG_LOG off in the pack: {rel}')
                files[rel], owner[rel.lower()] = data, mod

    missing = [p for p in REQUIRED if p not in files]
    if missing:
        sys.exit(f'missing from the release: {missing}')

    # Same PFH5 Mod-type layout as build_pack.py.
    files = dict(sorted(files.items(), key=lambda kv: kv[0].lower()))
    index = b''.join(struct.pack('<I', len(d)) + b'\x00' + n.encode() + b'\x00' for n, d in files.items())
    header = b'PFH5' + struct.pack('<IIIIII', 3, 0, 0, len(files), len(index), int(time.time()))
    with open(out, 'wb') as f:
        f.write(header + index + b''.join(files.values()))
    print(f'wrote {out}: {len(files)} files from {" + ".join(MODS)}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
