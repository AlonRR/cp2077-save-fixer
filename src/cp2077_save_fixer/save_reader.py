#!/usr/bin/env python3
"""Read a Cyberpunk 2077 save (sav.dat): list its nodes and dump one node's bytes. Read only.

The layout, as read from 2.x saves (Nov 2026):
- header "VASC" ..., then "FZLC", a chunk count and per chunk (file offset, compressed size, decompressed size);
- each chunk is "4ZLX" + uint32 decompressed size + an LZ4 block; the chunks laid end to end form the data, whose first byte has
  the first chunk's file offset as its address;
- at the end, "EDON", a packed count, then per node: a packed-length name, next id, child id, offset, size (int32 each);
  offsets are addresses in that data;
- the file ends with the node table's offset and "ENOD".

  save-reader.py nodes SAV                 list the nodes (id, parent chain depth, offset, size, name)
  save-reader.py dump SAV NAME [--out F]   write the named node's bytes (the first node with that name)
"""

import argparse
import os
import struct
import sys


def packed_int(b, i):
    """CDPR's packed int: first byte holds a sign bit (0x80), a continue bit (0x40) and 6 bits; later bytes 7 bits + continue."""
    c = b[i]
    i += 1
    neg = c & 0x80
    val = c & 0x3F
    shift = 6
    more = c & 0x40
    while more:
        c = b[i]
        i += 1
        val |= (c & 0x7F) << shift
        shift += 7
        more = c & 0x80
    return (-val if neg else val), i


def read_name(b, i):
    """A node name: packed length (negative means ASCII of that length), then the bytes."""
    n, i = packed_int(b, i)
    if n < 0:
        n = -n
        s = b[i : i + n].decode("ascii", "replace")
        i += n
    else:
        s = b[i : i + 2 * n].decode("utf-16-le", "replace")
        i += 2 * n
    return s, i


def chunk_table(raw):
    i = raw.find(b"FZLC")
    if i < 0:
        raise ValueError("no FZLC chunk table")
    count = struct.unpack_from("<I", raw, i + 4)[0]
    table = [struct.unpack_from("<III", raw, i + 8 + 12 * k) for k in range(count)]
    return table


def decompress(raw):
    import lz4.block

    table = chunk_table(raw)
    base = table[0][0]
    out = bytearray()
    for off, csize, dsize in table:
        if raw[off : off + 4] != b"4ZLX":
            raise ValueError(f"chunk at {off} lacks 4ZLX")
        out += lz4.block.decompress(raw[off + 8 : off + csize], uncompressed_size=dsize)
    return base, bytes(out)


def nodes(raw):
    if raw[-4:] != b"ENOD":
        raise ValueError("file does not end with ENOD")
    tpos = struct.unpack_from("<I", raw, len(raw) - 8)[0]
    if raw[tpos : tpos + 4] != b"EDON":
        raise ValueError(f"no EDON at {tpos}")
    count, i = packed_int(raw, tpos + 4)
    out = []
    for k in range(count):
        name, i = read_name(raw, i)
        nxt, child, off, size = struct.unpack_from("<iiii", raw, i)
        i += 16
        out.append({"id": k, "name": name, "next": nxt, "child": child, "offset": off, "size": size})
    return out


def walk_sections(b, start):
    """Parse CharacetrCustomization_Appearances' sections from `start` as far as they parse; yields dicts and the stop offset.

    A section: packed-ASCII name, int32 n, n x (uint64 hash, name, option, 8 bytes), int32 m, m x (name, value, 8 bytes)."""
    i, out = start, []
    try:
        while i < len(b):
            name, j = read_name(b, i)
            if not name or not name.isprintable():
                break
            n = struct.unpack_from("<i", b, j)[0]
            j += 4
            if not 0 <= n <= 200:
                break
            entries = []
            for _ in range(n):
                h = struct.unpack_from("<Q", b, j)[0]
                j += 8
                app, j = read_name(b, j)
                opt, j = read_name(b, j)
                pad = b[j : j + 8]
                j += 8
                entries.append((h, app, opt, pad.hex()))
            m = struct.unpack_from("<i", b, j)[0]
            j += 4
            if not 0 <= m <= 200:
                break
            pairs = []
            for _ in range(m):
                k, j = read_name(b, j)
                v, j = read_name(b, j)
                j += 8
                pairs.append((k, v))
            out.append({"at": i, "name": name, "entries": entries, "pairs": pairs})
            i = j
    except (struct.error, IndexError):
        pass
    return out, i


def walk_list(b, i, with_pairs):
    """A counted list of sections at i: int32 count, then count sections as in walk_sections (pairs optional)."""
    count = struct.unpack_from("<i", b, i)[0]
    i += 4
    out = []
    for _ in range(count):
        at = i
        name, i = read_name(b, i)
        n = struct.unpack_from("<i", b, i)[0]
        i += 4
        entries, spans = [], []
        for _ in range(n):
            e0 = i
            h = struct.unpack_from("<Q", b, i)[0]
            i += 8
            app, i = read_name(b, i)
            opt, i = read_name(b, i)
            pad = b[i : i + 8]
            i += 8
            entries.append((h, app, opt, pad.hex()))
            spans.append((e0, i))
        pairs = []
        if with_pairs:
            m = struct.unpack_from("<i", b, i)[0]
            i += 4
            for _ in range(m):
                k, i = read_name(b, i)
                v, i = read_name(b, i)
                i += 8
                pairs.append((k, v))
        out.append({"at": at, "name": name, "entries": entries, "spans": spans, "pairs": pairs})
    return out, i


def write_packed_int(v):
    neg, v = v < 0, abs(v)
    first = (0x80 if neg else 0) | (v & 0x3F)
    v >>= 6
    out = bytearray()
    if v:
        first |= 0x40
    out.append(first)
    while v:
        c = v & 0x7F
        v >>= 7
        out.append(c | (0x80 if v else 0))
    return bytes(out)


def write_name(s):
    """An ASCII name as the save writes it: negative packed length, then the bytes."""
    return write_packed_int(-len(s)) + s.encode("ascii")


CC_HEADER = 15  # node index, 1, a byte, a count, two bytes; then three counted lists of sections


def cc_blocks(blob):
    """CharacetrCustomization_Appearances as three lists of sections (the last two end where the next starts)."""
    b1, i = walk_list(blob, CC_HEADER, True)
    b2, i = walk_list(blob, i, True)
    b3, i = walk_list(blob, i, True)
    return b1, b2, b3, i


FPP_TORSO = [
    (0xCF10E7EA3B92F2B8, "fpp_body_color", "0100000001000000"),
    (0xFA87785195E2E894, "fpp_body_color_censored", "0100000000000000"),
]


def restore_fpp_torso(blob):
    """Give FPP_Body back its two first-person torso entries, in the skin tone TPP_Body uses. Returns (blob, entries added).

    The hashes and flags are the ones a working female save (ManualSave-37, 28 Nov 2026) holds; they depend on the option, not
    the tone."""
    _, _, b3, _ = cc_blocks(blob)
    fpp = next(s for s in b3 if s["name"] == "FPP_Body")
    if any(e[2] == "fpp_body_color" for e in fpp["entries"]):
        return blob, 0
    tpp = next(s for s in b3 if s["name"] == "TPP_Body")
    tone = next(e[1] for e in tpp["entries"] if e[2] == "body_color")
    if not tone.startswith("t0_000_pwa_base__"):
        raise ValueError(f"unexpected third-person torso {tone!r}")
    app = "t0_000_pwa_fpp__" + tone[len("t0_000_pwa_base__") :]
    new = b"".join(struct.pack("<Q", h) + write_name(app) + write_name(opt) + bytes.fromhex(pad) for h, opt, pad in FPP_TORSO)
    # third-person torso entries found in the first-person group are dropped: the first-person ones take their place
    keep = b"".join(
        blob[s:e] for (s, e), ent in zip(fpp["spans"], fpp["entries"]) if ent[2] not in ("body_color", "body_color_censored")
    )
    kept = sum(1 for ent in fpp["entries"] if ent[2] not in ("body_color", "body_color_censored"))
    count_at = fpp["at"] + len(write_name("FPP_Body"))
    start = count_at + 4
    end = fpp["spans"][-1][1] if fpp["spans"] else start
    out = blob[:count_at] + struct.pack("<i", kept + len(FPP_TORSO)) + new + keep + blob[end:]
    return out, len(FPP_TORSO)


def node_table_bytes(ns):
    out = bytearray(b"EDON") + write_packed_int(len(ns))
    for n in ns:
        out += write_name(n["name"]) + struct.pack("<iiii", n["next"], n["child"], n["offset"], n["size"])
    return bytes(out)


def rebuild(raw, index, new_blob):
    """The save with node `index`'s bytes replaced: data recompressed, later nodes moved, enclosing nodes resized."""
    import lz4.block

    table = chunk_table(raw)
    first = table[0][0]
    chunk = table[0][2]
    base, data = decompress(raw)
    ns = [dict(n) for n in nodes(raw)]
    t = ns[index]
    if t["child"] != -1:
        raise ValueError("replacing a node that has children is not supported")
    lo, hi = t["offset"] - base, t["offset"] - base + t["size"]
    delta = len(new_blob) - t["size"]
    data = data[:lo] + new_blob + data[hi:]
    for n in ns:
        if n is t:
            n["size"] += delta
        elif n["offset"] > t["offset"]:
            n["offset"] += delta
        elif n["offset"] + n["size"] >= t["offset"] + (hi - lo):
            n["size"] += delta  # an enclosing node
    body, new_table, off = bytearray(), [], first
    for i in range(0, len(data), chunk):
        piece = data[i : i + chunk]
        c = b"4ZLX" + struct.pack("<I", len(piece)) + lz4.block.compress(piece, store_size=False)
        new_table.append((off, len(c), len(piece)))
        body += c
        off += len(c)
    fz = raw.find(b"FZLC")
    head = bytearray(raw[:first])
    if fz + 8 + 12 * len(new_table) > first:
        raise ValueError("chunk table does not fit before the first chunk")
    head[fz + 4 : fz + 8] = struct.pack("<I", len(new_table))
    head[fz + 8 : first] = b"\x00" * (first - fz - 8)
    for k, row in enumerate(new_table):
        head[fz + 8 + 12 * k : fz + 20 + 12 * k] = struct.pack("<III", *row)
    tpos = first + len(body)
    return bytes(head) + bytes(body) + node_table_bytes(ns) + struct.pack("<I", tpos) + b"ENOD"


CC_NODE = "CharacetrCustomization_Appearances"  # the game's spelling


def fix_torso_dir(src, dst):
    """Copy save folder src to a new folder dst with V's first-person torso restored; src is never written.

    Updates the metadata's name and fileSize. Returns the number of entries added (0: nothing was missing, nothing written)."""
    import glob
    import json
    import shutil

    if os.path.exists(dst):
        raise FileExistsError(dst)
    with open(os.path.join(src, "sav.dat"), "rb") as fh:
        raw = fh.read()
    ns = nodes(raw)
    idx = next(n["id"] for n in ns if n["name"] == CC_NODE)
    base, data = decompress(raw)
    n = ns[idx]
    blob = data[n["offset"] - base : n["offset"] - base + n["size"]]
    fixed, added = restore_fpp_torso(blob)
    if not added:
        return 0
    new = rebuild(raw, idx, fixed)
    os.makedirs(dst)
    for f in os.listdir(src):
        if f != "sav.dat" and not f.startswith("metadata."):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
    with open(os.path.join(dst, "sav.dat"), "wb") as fh:
        fh.write(new)
    for mf in glob.glob(os.path.join(src, "metadata.*.json")):
        with open(mf, encoding="utf-8") as fh:
            m = json.load(fh)
        m["Data"]["metadata"]["name"] = os.path.basename(os.path.normpath(dst))
        m["Data"]["metadata"]["fileSize"] = len(new)
        with open(os.path.join(dst, os.path.basename(mf)), "w", encoding="utf-8") as fh:
            json.dump(m, fh, indent=2)
    return added


def fix_torso_in_place(folder, backup_root):
    """Patch a save folder where it is: copy it to backup_root/<name> first (kept if already there), patch into a staging
    folder of the same name, then swap. Returns entries added (0: nothing missing, nothing written)."""
    import shutil
    import tempfile

    name = os.path.basename(os.path.normpath(folder))
    with open(os.path.join(folder, "sav.dat"), "rb") as fh:
        raw = fh.read()
    ns = nodes(raw)
    base, data = decompress(raw)
    n = next(x for x in ns if x["name"] == CC_NODE)
    if not restore_fpp_torso(data[n["offset"] - base : n["offset"] - base + n["size"]])[1]:
        return 0
    backup = os.path.join(backup_root, name)
    if not os.path.exists(backup):
        shutil.copytree(folder, backup)
    with open(os.path.join(backup, "sav.dat"), "rb") as fh:
        backed_up = fh.read()
    if backed_up != raw:
        raise ValueError(f"{backup} holds a different save; not touching {folder}")
    stage_root = tempfile.mkdtemp(prefix="fixtorso-")
    try:
        staged = os.path.join(stage_root, name)
        added = fix_torso_dir(folder, staged)
        for f in os.listdir(staged):
            shutil.copy2(os.path.join(staged, f), os.path.join(folder, f))
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)
    return added


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("nodes")
    a.add_argument("sav")
    d = sub.add_parser("dump")
    d.add_argument("sav")
    d.add_argument("name")
    d.add_argument("--out")
    f = sub.add_parser("fix-torso", help="copy a save folder to a new folder with V's first-person torso restored")
    f.add_argument("src")
    f.add_argument("dst")
    fi = sub.add_parser("fix-torso-in-place", help="patch save folders where they are, each backed up first")
    fi.add_argument("--backup", required=True)
    fi.add_argument("folders", nargs="+")
    args = ap.parse_args(argv)
    if args.cmd == "fix-torso-in-place":
        for folder in args.folders:
            added = fix_torso_in_place(folder, args.backup)
            print(
                f"{os.path.basename(os.path.normpath(folder))}: {added} entries added"
                if added
                else f"{os.path.basename(os.path.normpath(folder))}: nothing missing"
            )
        return 0
    if args.cmd == "fix-torso":
        added = fix_torso_dir(args.src, args.dst)
        print(f"{args.dst}: {added} first-person torso entries added" if added else "nothing missing; nothing written")
        return 0
    with open(args.sav, "rb") as fh:
        raw = fh.read()
    ns = nodes(raw)
    if args.cmd == "nodes":
        for n in ns:
            print(f"{n['id']:4} next={n['next']:5} child={n['child']:5} off={n['offset']:9} size={n['size']:8} {n['name']}")
        return 0
    base, data = decompress(raw)
    hit = next((n for n in ns if n["name"] == args.name), None)
    if not hit:
        print(f"no node named {args.name}", file=sys.stderr)
        return 1
    blob = data[hit["offset"] - base : hit["offset"] - base + hit["size"]]
    if args.out:
        with open(args.out, "wb") as fh:
            fh.write(blob)
        print(f"{args.name}: {len(blob)} bytes to {args.out}")
    else:
        sys.stdout.buffer.write(blob)
    return 0


if __name__ == "__main__":
    sys.exit(main())
