"""Synthetic Cyberpunk 2077 saves for the tests: no real save is ever committed.

The shapes are the ones measured on real 2.5 saves (saveVersion 277) on 28 Nov 2026; only the structure is copied, never
a player's data."""

import json
import struct

import lz4.block as lz4

from cp2077_save_fixer import save_reader as sr

TONE = "01_ca_pale_00_warm_ivory"

# hashes and flag bytes as real saves hold them
H_BODY = 0xC09462753272511B
H_BODY_CENS_PWA = 0x54FF86AE95EC2795
H_FPP = 0xCF10E7EA3B92F2B8
H_FPP_CENS = 0xFA87785195E2E894
H_TATTOO = 0x079F563CC5A33B34
H_SCARS_PWA = 0x90466CE512C1AF03
H_SCARS_PMA = 0x11A0597BF12FE3B6
H_UNDER = 0xFC2EF5F21975982A


def entry(h, app, opt, pad):
    return struct.pack("<Q", h) + sr.write_name(app) + sr.write_name(opt) + bytes.fromhex(pad)


def section(name, entries, pairs=b"\x00\x00\x00\x00"):
    return sr.write_name(name) + struct.pack("<i", len(entries)) + b"".join(entries) + pairs


def female(tone=TONE):
    """The female entries by option name, in `tone`."""
    return {
        "body_color": entry(H_BODY, "t0_000_pwa_base__" + tone, "body_color", "0100000001000000"),
        "body_color_censored": entry(H_BODY_CENS_PWA, "t0_000_pwa_base__" + tone, "body_color_censored", "0100000000000000"),
        "fpp_body_color": entry(H_FPP, "t0_000_pwa_fpp__" + tone, "fpp_body_color", "0100000001000000"),
        "fpp_body_color_censored": entry(H_FPP_CENS, "t0_000_pwa_fpp__" + tone, "fpp_body_color_censored", "0100000000000000"),
        "body_tattoo_06": entry(H_TATTOO, "w__" + tone, "body_tattoo_06", "0000000000000000"),
        "body_scars_02": entry(H_SCARS_PWA, "scars_pwa_001__" + tone, "body_scars_02", "0000000000000000"),
        "underpants": entry(H_UNDER, "female_001", "underpants", "0100000000000000"),
    }


def male(tone="01_ca_pale"):
    """A healthy male V: FPP_Body and TPP_Body hold the same entries, the censored torso being the fpp mesh."""
    return {
        "body_color": entry(H_BODY, "t0_000_pma_base__" + tone, "body_color", "0100000001000000"),
        "body_color_censored": entry(H_FPP_CENS, "t0_000_pma_fpp__" + tone, "body_color_censored", "0100000000000000"),
        "body_scars_01": entry(H_SCARS_PMA, "scars_pma_001__" + tone, "body_scars_01", "0000000000000000"),
        "underpants": entry(H_UNDER, "male_001", "underpants", "0100000000000000"),
    }


def cc_node(fpp, tpp, extra_sections=("character_creation",)):
    """A CharacetrCustomization_Appearances blob: header, a first list, an empty second list, the body list, a tail."""
    head = struct.pack("<ii", 379, 1) + b"\x00" + struct.pack("<i", 13) + b"\x00\x00" + struct.pack("<i", 1)
    first = section("TPP", [entry(1, "h0_x", "skin_type_01", "0000000000000000")])
    body = [section("FPP_Body", fpp), section("TPP_Body", tpp)] + [section(n, []) for n in extra_sections]
    return head + first + struct.pack("<i", 0) + struct.pack("<i", len(body)) + b"".join(body) + b"TAIL"


def female_cc(fpp_options, tpp_options=("body_color", "body_color_censored", "underpants"), fpp_tone=TONE, tone=TONE):
    f, t = female(fpp_tone), female(tone)
    return cc_node([f[o] for o in fpp_options], [t[o] for o in tpp_options])


def male_cc():
    m = male()
    opts = ("body_color", "body_color_censored", "body_scars_01", "underpants")
    return cc_node([m[o] for o in opts], [m[o] for o in opts])


def make_save(nodes_data, names=None, chunk=64, save_version=277, game_version=2500, nested=None):
    """A sav.dat laid out as a real one: VASC, save and game version, 13 bytes, FZLC at 25, contiguous 4ZLX chunks of
    `chunk` bytes (the last shorter), then the EDON node table and its offset and ENOD.

    `nested` = {child index: (parent index, byte offset inside the parent)}: that node's bytes are not appended, they lie
    inside its parent's (which must come earlier and hold them), as a real save's child nodes do; siblings are chained."""
    base = 400
    nested = nested or {}
    names = names or [f"node{k}" for k in range(len(nodes_data))]
    data = b"".join(d for k, d in enumerate(nodes_data) if k not in nested)
    pieces = [data[i : i + chunk] for i in range(0, len(data), chunk)]
    body, table, off = b"", [], base
    for p in pieces:
        c = b"4ZLX" + struct.pack("<I", len(p)) + lz4.compress(p, store_size=False)
        table.append((off, len(c), len(p)))
        body += c
        off += len(c)
    head = b"VASC" + struct.pack("<II", save_version, game_version) + b"\x00" * 13 + b"FZLC" + struct.pack("<I", len(table))
    head += b"".join(struct.pack("<III", *t) for t in table)
    assert len(head) <= base
    head += b"\x00" * (base - len(head))
    ns, o = [], base
    for k, (nm, nd) in enumerate(zip(names, nodes_data, strict=True)):
        if k in nested:
            parent, rel = nested[k]
            at = ns[parent]["offset"] + rel
        else:
            at = o
            o += len(nd)
        ns.append({"name": nm, "next": -1, "child": -1, "offset": at, "size": len(nd)})
    last = {}
    for k, n in enumerate(ns):
        parent = nested[k][0] if k in nested else None
        if parent in last:
            ns[last[parent]]["next"] = k
        elif parent is not None:
            ns[parent]["child"] = k
        last[parent] = k
    tpos = base + len(body)
    return head + body + sr.node_table_bytes(ns) + struct.pack("<I", tpos) + b"ENOD"


def modding_node(flag=0, index=3):
    """The ModdingSystem node as the game writes it: the node's own index as a u32, then one flag byte (1 = modded)."""
    return struct.pack("<I", index) + bytes([flag])


def weather_node(state=0, sources=("RuntimeSystemWeather", "RuntimeSystemWeather"), trailer=1, index=331):
    """The bytes of a WorldStateSystem/WeatherWorldState node as `docs/research/save-format-2026-11-30/weather-node.md`
    lays them out: 53 fixed bytes, the u32 state index at 53, two sources (current weight 1.0, previous 0.0), a trailer."""
    out = struct.pack("<IfiB2f8fI", index, 0.5, 12, 1, 0.0, 0.0, *range(8), state)
    for k, name in enumerate(sources):
        out += bytes([0x80 | len(name)]) + name.encode("ascii") + struct.pack("<IfffI", 0, 1.0 - k, 2.5, 0.16, 2)
    return out + struct.pack("<I", trailer)


def save_with_cc(blob, modding=None, weather=0, **kw):
    """A save with inventory, the customization node `blob`, quests, and, when `modding` is a flag byte (0 or 1) or the
    node's whole bytes, a ModdingSystem node last (node 3). `weather` (default state 0; None for none) adds a WorldStateSystem node (8 bytes of its own)
    holding a WeatherWorldState child: the child's state index when an int, its whole bytes when bytes."""
    nodes, names = [b"a" * 90, blob, b"c" * 130], ["inventory", sr.CC_NODE, "quests"]
    if modding is not None:
        nodes.append(modding_node(modding) if isinstance(modding, int) else modding)
        names.append("ModdingSystem")
    nested = {}
    if weather is not None:
        child = weather_node(weather) if isinstance(weather, int) else weather
        nodes += [b"w" * 8 + child, child]
        names += ["WorldStateSystem", "WeatherWorldState"]
        nested = {len(nodes) - 1: (len(nodes) - 2, 8)}
    return make_save(nodes, names=names, nested=nested, **kw)


def write_folder(path, raw, gender="Female", save_version=277, extra_files=True, is_modded=False):
    """A save folder as the game writes it: sav.dat, metadata.9.json (name, fileSize, ...), screenshot.png.
    `is_modded` is the metadata's isModded: False as an untagged save has it; None leaves the key out."""
    path.mkdir(parents=True)
    (path / "sav.dat").write_bytes(raw)
    meta = {
        "Data": {
            "metadata": {
                "name": path.name,
                "fileSize": len(raw),
                "saveVersion": save_version,
                "gameVersion": 2500,
                "bodyGender": gender,
            }
        }
    }
    if is_modded is not None:
        meta["Data"]["metadata"]["isModded"] = is_modded
    (path / "metadata.9.json").write_text(json.dumps(meta), encoding="utf-8")
    if extra_files:
        (path / "screenshot.png").write_bytes(b"png")
    return path
