"""List a faction's starting armies (unit keys) from a campaign's startpos.esf. Read-only.

    python tools/startpos_armies.py <GAME>/data/campaigns/wh3_main_combi/startpos.esf wh2_main_def_har_ganeth

startpos.esf (2026-12) is an ESF file (magic ABCB) whose real content is a second, LZMA-compressed ESF: the outer
COMPRESSED_DATA record holds the bytes (uint8 array), COMPRESSED_DATA_INFO the uncompressed size (u32) and the 5 LZMA
property bytes. The inner file is a record tree (FACTION > ... > MILITARY_FORCE > ... > UNIT > UNIT_RECORD_KEY) with
indexed strings in its footer. Parsing the ~68 MB inner tree takes about a minute in pure Python.
"""
import lzma, struct, sys

sys.setrecursionlimit(20000)


class ESF:
    """Minimal ABCA/ABCB reader: records, record blocks, scalars and indexed strings."""

    FIXED = {0x01: 1, 0x02: 1, 0x03: 2, 0x05: 8, 0x06: 1, 0x07: 2, 0x09: 8, 0x0a: 4, 0x0b: 8, 0x0c: 8, 0x0d: 12,
             0x10: 2, 0x12: 0, 0x13: 0, 0x19: 0, 0x1a: 1, 0x1b: 2, 0x1c: 3, 0x1d: 0, 0x23: 1, 0x24: 2}

    def __init__(self, data):
        self.d = d = data
        self.footer = o = struct.unpack_from('<I', d, 12)[0]
        n = struct.unpack_from('<H', d, o)[0]; o += 2
        self.names = []
        for _ in range(n):
            ln = struct.unpack_from('<H', d, o)[0]; o += 2
            self.names.append(d[o:o + ln].decode('ascii')); o += ln
        self.u16, self.asc = {}, {}
        for table, width, enc in ((self.u16, 2, 'utf-16-le'), (self.asc, 1, 'latin-1')):
            cnt = struct.unpack_from('<I', d, o)[0]; o += 4
            for _ in range(cnt):
                ln = struct.unpack_from('<I', d, o)[0]; o += 4
                s = d[o:o + width * ln].decode(enc, 'replace'); o += width * ln
                table[struct.unpack_from('<I', d, o)[0]] = s; o += 4

    def size(self, o):
        v = 0
        while True:
            b = self.d[o]; o += 1
            v = (v << 7) | (b & 0x7f)
            if not b & 0x80:
                return v, o

    def node(self, o):
        d, t = self.d, self.d[o]
        if t & 0x80:                                    # record
            if t & 0x20:                                # long header: u16 name index, version byte
                name = self.names[struct.unpack_from('<H', d, o + 1)[0]]
                o += 4
            else:                                       # short header: version bits + 9-bit name index
                name = self.names[((t & 1) << 8) | d[o + 1]]
                o += 2
            if t & 0x40:                                # block: total size, count, then sized items
                total, o = self.size(o)
                count, o = self.size(o)
                end, items = o + total, []
                for _ in range(count):
                    sz, o = self.size(o)
                    e, kids = o + sz, []
                    while o < e:
                        v, o = self.node(o)
                        kids.append(v)
                    items.append(kids)
                return ('blk', name, items), end
            total, o = self.size(o)
            end, kids = o + total, []
            while o < end:
                v, o = self.node(o)
                kids.append(v)
            return ('rec', name, kids), end
        o += 1
        if t == 0x0e:
            return ('str', self.u16.get(struct.unpack_from('<I', d, o)[0])), o + 4
        if t in (0x0f, 0x21, 0x25):
            return ('str', self.asc.get(struct.unpack_from('<I', d, o)[0])), o + 4
        if t in (0x04, 0x08):
            return ('int', struct.unpack_from('<I', d, o)[0]), o + 4
        if t in (0x14, 0x15):
            return ('int', t - 0x14), o
        if t in (0x16, 0x17, 0x18):
            n = t - 0x15
            return ('int', int.from_bytes(d[o:o + n], 'big')), o + n
        if t in self.FIXED:
            return ('v', t), o + self.FIXED[t]
        if 0x40 <= t < 0x60:                            # arrays: byte size, then the data
            sz, o = self.size(o)
            return ('arr', d[o:o + sz]), o + sz
        raise ValueError(f'unknown ESF type {t:#x} at {o - 1}')

    def root_children(self):
        o, kids = 16, []
        name, o = self.d[o + 1], o + 2                  # root record header: 2 bytes, 2 unknown bytes, size
        o += 2
        total, o = self.size(o)
        end = o + total
        while o < end:
            v, o = self.node(o)
            kids.append(v)
        return kids


def children(v):
    return v[2] if v[0] == 'rec' else [k for item in v[2] for k in item]


def find(v, name, out):
    if v[0] in ('rec', 'blk'):
        if v[1] == name:
            out.append(v)
        else:
            for k in children(v):
                find(k, name, out)
    return out


def strings_under(v, record, out):
    if v[0] in ('rec', 'blk'):
        for k in children(v):
            if v[1] == record and k[0] == 'str':
                out.append(k[1])
            strings_under(k, record, out)
    return out


def inner_esf(path):
    outer = ESF(open(path, 'rb').read())
    data = info = None
    for v in outer.root_children():
        for rec in find(v, 'COMPRESSED_DATA', []):
            data = next(k[1] for k in children(rec) if k[0] == 'arr')
        for rec in find(v, 'COMPRESSED_DATA_INFO', []):
            info = children(rec)
    if data is None:
        return outer                                    # not compressed
    usize = next(k[1] for k in info if k[0] == 'int')
    props = next(k[1] for k in info if k[0] == 'arr')
    return ESF(lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(props + struct.pack('<Q', usize) + data))


if __name__ == '__main__':
    esf, faction_key = inner_esf(sys.argv[1]), sys.argv[2]
    for top in esf.root_children():
        for faction in find(top, 'FACTION', []):
            direct = [c[1] for c in children(faction) if c[0] == 'str']
            if faction_key not in direct[:6]:
                continue
            for i, force in enumerate(find(faction, 'MILITARY_FORCE', []), 1):
                units = strings_under(force, 'UNIT_RECORD_KEY', [])
                print(f'army {i}: {len(units)} units')
                for u in units:
                    print('   ', u)
