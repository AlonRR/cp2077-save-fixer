"""Restore V's first-person torso in a Cyberpunk 2077 save, refusing every shape it does not know.

The fault (measured on game 2.5 saves of a female V, 28 Nov 2026), for a body in known.BODIES:
- a healthy FPP_Body starts with the body's first-person torso pair, in TPP_Body's skin tone;
- a broken one lacks that pair, and holds instead nothing, or other options, or a copy of TPP_Body's third-person torso;
- the fix puts the pair first, in TPP_Body's skin tone, drops any third-person torso entries and keeps the rest.
  Adding the pair beside a third-person torso gave a save the game crashed on.
A body marked `refuse` (male: its healthy FPP_Body holds the names a broken female one does) is refused outright.

Anything else is refused, with the reason. Nothing is written in place: a fix goes to a new save folder. The game
versions and bodies this module knows are declared in known.py, and read from there when it runs.
"""

import json
import os
import re
import shutil
import struct
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from cp2077_save_fixer import known
from cp2077_save_fixer import save_reader as sr

FZLC_AT = 25  # VASC, save version, game version, 13 bytes
GAME_EXE = "Cyberpunk2077.exe"


def _games():
    return {g.save_version: g for g in known.GAMES}


def _game_names():
    return ", ".join(g.name for g in known.GAMES)


class Refused(Exception):
    """The save is not one this tool knows how to fix; the message says why."""


# --- the customization node ---


@dataclass
class Diagnosis:
    state: str  # "healthy" or "broken"
    tone: str
    fpp: list = field(default_factory=list)  # FPP_Body's option names
    summary: str = ""
    body: known.Body | None = None


def _body_list(blob):
    try:
        _, _, b3, end = sr.cc_blocks(blob)
    except (struct.error, IndexError, ValueError, UnicodeDecodeError) as e:
        raise Refused(f"the character customization data does not parse as expected ({e})") from None
    if end > len(blob):
        raise Refused("the character customization data runs past its node")
    return b3


def _one(b3, name):
    hits = [s for s in b3 if s["name"] == name]
    if len(hits) != 1:
        raise Refused(f"expected one {name} group in the character customization, found {len(hits)}")
    return hits[0]


def _body_of(entries):
    """The body in known.BODIES whose entries these are; Refused for a refused body, or for none or several."""
    matched = [b for b in known.BODIES if any(re.search(b.marks, e[1]) for e in entries)]
    for b in matched:
        if b.refuse:
            raise Refused(b.refuse)
    if len(matched) != 1:
        names = ", ".join(b.name for b in known.BODIES if not b.refuse)
        found = ", ".join(b.name for b in matched) or "none"
        raise Refused(f"the torso groups do not hold the entries of one body this tool knows ({names}); found: {found}")
    return matched[0]


def diagnose(blob):
    """Classify a CharacetrCustomization_Appearances blob as healthy or broken; raise Refused for any other shape."""
    b3 = _body_list(blob)
    fpp, tpp = _one(b3, "FPP_Body"), _one(b3, "TPP_Body")
    every = fpp["entries"] + tpp["entries"]
    b = _body_of(every)
    tpp_parts, fpp_parts = {p.option: p for p in b.tpp_torso}, {p.option: p for p in b.fpp_torso}
    tpp_torso, fpp_torso = list(tpp_parts), list(fpp_parts)
    if any(not re.search(b.marks, e[1]) for e in every if e[2] in tpp_torso + fpp_torso):
        raise Refused(f"the torso entries are not the game's {b.name} body ({b.marks})")
    main, censored_part = b.tpp_torso
    torso = [e for e in tpp["entries"] if e[2] == main.option]
    if len(torso) != 1 or not torso[0][1].startswith(main.app) or torso[0][0] != main.hash:
        raise Refused(f"TPP_Body does not hold exactly one known third-person torso ({main.app}<tone> | {main.option})")
    tone = torso[0][1][len(main.app) :]
    if not tone:
        raise Refused("TPP_Body's torso has no skin tone in its name")
    censored = [e for e in tpp["entries"] if e[2] == censored_part.option]
    if len(censored) != 1 or censored[0][1] != censored_part.app + tone:
        raise Refused(f"TPP_Body's two torso entries are not one pair in one skin tone ({tone})")
    opts = [e[2] for e in fpp["entries"]]
    twice = sorted({o for o in opts if opts.count(o) > 1})
    if twice:
        raise Refused(f"FPP_Body holds an option twice: {', '.join(twice)}")
    under_app, under_opt = b.underpants
    unknown = [o for o in opts if o not in tpp_torso + fpp_torso and not re.fullmatch(b.extras, o) and o != under_opt]
    if unknown:
        raise Refused(f"FPP_Body holds options this tool has not seen: {', '.join(unknown)}")
    under = [e for e in fpp["entries"] if e[2] == under_opt]
    if len(under) != 1 or (under[0][1], under[0][2]) != b.underpants or opts[-1] != under_opt:
        raise Refused(f"FPP_Body does not end with the one {under_app} | {under_opt} entry every known save has")
    has_fpp = [o for o in opts if o in fpp_torso]
    has_tpp = [o for o in opts if o in tpp_torso]
    if has_fpp and has_tpp:
        raise Refused("FPP_Body holds both the first- and the third-person torso; a save of that shape crashed the game")
    if has_fpp:
        if opts[:2] != fpp_torso:
            raise Refused("FPP_Body holds only part of the first-person torso pair, or not at its start")
        for e in fpp["entries"][:2]:
            p = fpp_parts[e[2]]
            if (e[0], e[1], e[3]) != (p.hash, p.app + tone, p.flags):
                raise Refused(
                    f"FPP_Body's {e[2]} entry is not the game's first-person torso in TPP_Body's skin tone "
                    f"({e[1]}, hash {e[0]:016x}); this tool does not know that shape"
                )
        return Diagnosis("healthy", tone, opts, "has its first-person torso; nothing to fix", b)
    if has_tpp:
        if opts[:2] != tpp_torso:
            raise Refused("FPP_Body holds only part of the third-person torso pair, or not at its start")
        for e in fpp["entries"][:2]:
            p = tpp_parts[e[2]]
            if e[1] != p.app + tone:
                raise Refused(f"FPP_Body's third-person torso is in another skin tone ({e[1]}) than TPP_Body's ({tone})")
            if e[0] != p.hash:
                raise Refused(f"FPP_Body's {e[2]} entry has an unknown hash {e[0]:016x}")
        what = "holds the third-person torso where the first-person one belongs"
    else:
        what = "lacks the first-person torso"
    return Diagnosis("broken", tone, opts, what, b)


def fix_blob(blob):
    """The blob with FPP_Body's first-person torso restored. Raises Refused when it is not a known broken shape."""
    d = diagnose(blob)
    if d.state != "broken":
        raise Refused("nothing to fix: " + d.summary)
    b = d.body
    tpp_torso, fpp_torso = [p.option for p in b.tpp_torso], [p.option for p in b.fpp_torso]
    pair = [sr.Entry(p.hash, p.app + d.tone, p.option, p.flags) for p in b.fpp_torso]
    fixed = sr.put_first(blob, "FPP_Body", pair, drop=tpp_torso)
    after = diagnose(fixed)
    kept = [o for o in d.fpp if o not in tpp_torso]
    if after.state != "healthy" or after.body != b or after.fpp != [*fpp_torso, *kept]:
        raise Refused(f"the fixed FPP_Body came out as {after.fpp}, not as expected")
    fpp = _one(_body_list(fixed), "FPP_Body")
    for e, p in zip(fpp["entries"][:2], b.fpp_torso, strict=True):
        if e[0] != p.hash or e[1] != p.app + d.tone:
            raise Refused("the fixed first-person entries are not the known ones")
    b_old, b_new = sr.cc_blocks(blob), sr.cc_blocks(fixed)
    same = all(_content(b_old[k]) == _content(b_new[k]) for k in (0, 1))
    if not same or _content(b_old[2], skip="FPP_Body") != _content(b_new[2], skip="FPP_Body"):
        raise Refused("the fix changed customization groups other than FPP_Body")
    if blob[b_old[3] :] != fixed[b_new[3] :]:
        raise Refused("the fix changed the customization data after its groups")
    return fixed


def _content(sections, skip=None):
    return [(s["name"], s["entries"], s["pairs"]) for s in sections if s["name"] != skip]


# --- the container ---


@dataclass
class Save:
    raw: bytes
    base: int
    data: bytes
    nodes: list
    cc_index: int
    cc_blob: bytes


def read_save(raw):
    """Parse a sav.dat, checking every part of the layout this tool knows; raise Refused on anything else."""
    if raw[:4] != b"VASC":
        raise Refused("not a Cyberpunk 2077 save: sav.dat does not start with VASC")
    if len(raw) < FZLC_AT + 8:
        raise Refused("sav.dat is too short")
    version = struct.unpack_from("<I", raw, 4)[0]
    if version not in _games():
        raise Refused(f"save version {version} is not one this tool knows (it knows {sorted(_games())}, game {_game_names()})")
    if raw[FZLC_AT : FZLC_AT + 4] != b"FZLC":
        raise Refused(f"the chunk table (FZLC) is not where game {_games()[version].name} puts it")
    try:
        table = sr.chunk_table(raw)
        if not table:
            raise Refused("the chunk table is empty")
        if FZLC_AT + 8 + 12 * len(table) > table[0][0]:
            raise Refused("the chunk table overlaps the first chunk")
        size = table[0][2]
        for k, (off, csize, dsize) in enumerate(table):
            if k + 1 < len(table) and (table[k + 1][0] != off + csize or dsize != size):
                raise Refused(f"chunk {k} is not followed directly by the next, or is not full size")
            if k + 1 == len(table) and not 0 < dsize <= size:
                raise Refused("the last chunk has an unexpected size")
            if raw[off : off + 4] != b"4ZLX" or struct.unpack_from("<I", raw, off + 4)[0] != dsize:
                raise Refused(f"chunk {k} lacks its 4ZLX header")
        end = table[-1][0] + table[-1][1]
        if raw[-4:] != b"ENOD" or struct.unpack_from("<I", raw, len(raw) - 8)[0] != end:
            raise Refused("the node table does not follow the last chunk")
        base, data = sr.decompress(raw)
        nodes = sr.nodes(raw)
        if sr.node_table_bytes(nodes) != raw[end : len(raw) - 8]:
            raise Refused("the node table does not re-create byte for byte")
    except Refused:
        raise
    except Exception as e:  # noqa: BLE001 - any parse failure on a stranger's file is a refusal, not a crash
        raise Refused(f"sav.dat does not parse as a game {_games()[version].name} save ({type(e).__name__}: {e})") from None
    if len(data) != sum(t[2] for t in table):
        raise Refused("the decompressed data has the wrong length")
    for n in nodes:
        if n["offset"] < base or n["offset"] - base + n["size"] > len(data) or n["size"] < 0:
            raise Refused(f"node {n['name']} lies outside the data")
    cc = [n for n in nodes if n["name"] == sr.CC_NODE]
    if len(cc) != 1:
        raise Refused(f"expected one {sr.CC_NODE} node, found {len(cc)}")
    n = cc[0]
    if n["child"] != -1:
        raise Refused(f"{sr.CC_NODE} has child nodes")
    blob = data[n["offset"] - base : n["offset"] - base + n["size"]]
    return Save(raw, base, data, nodes, n["id"], blob)


def verify_data(old, new_nodes, new_data, fixed):
    """Check a rebuilt save's data and nodes against the original: only the customization node (and the nodes around it,
    by its change in length) may differ."""
    t = old.nodes[old.cc_index]
    lo, hi = t["offset"] - old.base, t["offset"] - old.base + t["size"]
    delta = len(fixed) - t["size"]
    if len(new_nodes) != len(old.nodes):
        raise Refused("the written save has a different number of nodes")
    for a, b in zip(old.nodes, new_nodes, strict=True):
        if (a["name"], a["next"], a["child"]) != (b["name"], b["next"], b["child"]):
            raise Refused(f"node {a['name']} changed its place in the node tree")
        if a is t:
            continue
        a_lo, a_hi = a["offset"] - old.base, a["offset"] - old.base + a["size"]
        b_lo, b_hi = b["offset"] - old.base, b["offset"] - old.base + b["size"]
        encloses = a_lo <= lo and a_hi >= hi
        if encloses:
            if b_lo != a_lo or b_hi - b_lo != a["size"] + delta:
                raise Refused(f"node {a['name']}, around the customization node, was not resized as expected")
            want = old.data[a_lo:lo] + fixed + old.data[hi:a_hi]
        else:
            if a_lo >= hi:
                ok = b_lo == a_lo + delta
            else:
                ok = b_lo == a_lo
            if not ok or b_hi - b_lo != a["size"]:
                raise Refused(f"node {a['name']} moved or changed size unexpectedly")
            want = old.data[a_lo:a_hi]
        if new_data[b_lo:b_hi] != want:
            raise Refused(f"node {a['name']} changed; only the customization node may")
    if new_data != old.data[:lo] + fixed + old.data[hi:]:
        raise Refused("the written save's data is not the original with only the customization node replaced")


def verify_rebuilt(raw, new, fixed):
    """Re-read a rebuilt sav.dat from scratch and check it against the original."""
    old = read_save(raw)
    s = read_save(new)
    rows = max(len(sr.chunk_table(raw)), len(sr.chunk_table(new)))
    first = sr.chunk_table(raw)[0][0]
    after = FZLC_AT + 8 + 12 * rows
    if s.raw[: FZLC_AT + 4] != raw[: FZLC_AT + 4] or s.raw[after:first] != raw[after:first]:
        raise Refused("the written save's header changed")
    verify_data(old, s.nodes, s.data, fixed)
    if s.cc_blob != fixed:
        raise Refused("the written customization node is not the fixed one")


# --- folders ---


def default_saves_folder():
    return Path(os.path.expanduser("~")) / "Saved Games" / "CD Projekt Red" / "Cyberpunk 2077"


def is_game_running():
    """True when Cyberpunk2077.exe is running (Windows); False elsewhere, where the game does not run natively."""
    if sys.platform != "win32":
        return False
    out = subprocess.run(
        ["tasklist", "/FI", f"IMAGENAME eq {GAME_EXE}", "/NH", "/FO", "CSV"], capture_output=True, text=True, check=False
    ).stdout
    return GAME_EXE.lower() in out.lower()


def _metadata(folder):
    files = sorted(folder.glob("metadata.*.json"))
    if len(files) != 1:
        raise Refused(f"expected one metadata.*.json in {folder.name}, found {len(files)}")
    try:
        with open(files[0], encoding="utf-8") as fh:
            doc = json.load(fh)
        meta = doc["Data"]["metadata"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Refused(f"{files[0].name} does not read as save metadata ({e})") from None
    if not isinstance(meta, dict):
        raise Refused(f"{files[0].name} does not read as save metadata (its metadata is not an object)")
    return files[0], doc, meta


@dataclass
class Report:
    folder: Path
    state: str  # healthy, broken, refused, fixed
    reason: str = ""
    destination: Path | None = None
    tone: str = ""
    removed: int = 0

    def text(self):
        if self.state == "fixed":
            out = f"{self.folder.name}: fixed into {self.destination.name}: 2 first-person torso entries added (skin tone {self.tone})"
            if self.removed:
                out += f", {self.removed} third-person torso entries removed from the first-person group"
            return out + f". {self.folder.name} is unchanged."
        if self.state == "broken":
            return f"{self.folder.name}: broken ({self.reason}); fixable"
        if self.state == "healthy":
            return f"{self.folder.name}: healthy ({self.reason})"
        return f"{self.folder.name}: refused: {self.reason}"


def _load(folder):
    folder = Path(folder)
    sav = folder / "sav.dat"
    if not sav.is_file():
        raise Refused(f"{folder.name} has no sav.dat")
    sub = sorted(p.name for p in folder.iterdir() if p.is_dir())
    if sub:
        raise Refused(f"{folder.name} holds a folder ({', '.join(sub)}); the game writes only files there")
    raw = sav.read_bytes()
    mf, doc, meta = _metadata(folder)
    version = meta.get("saveVersion")
    if not isinstance(version, int) or version not in _games():
        raise Refused(f"the metadata's save version {version!r} is not one this tool knows")
    fixable = [b for b in known.BODIES if not b.refuse]
    if meta.get("bodyGender") not in [b.gender for b in fixable]:
        known_names = ", ".join(b.name for b in fixable)
        refused_names = ", ".join(b.name for b in known.BODIES if b.refuse)
        raise Refused(
            f"the metadata says V's body is {meta.get('bodyGender')!r}: only {known_names} saves are known (not {refused_names})"
        )
    if meta.get("fileSize") != len(raw):
        raise Refused(f"the metadata's fileSize ({meta.get('fileSize')!r}) does not match sav.dat ({len(raw)} bytes)")
    return raw, mf, doc, read_save(raw)


def _diagnose_save(save, doc):
    """diagnose, and check the node's body is the one the metadata names."""
    d = diagnose(save.cc_blob)
    gender = doc["Data"]["metadata"].get("bodyGender")
    if d.body.gender != gender:
        raise Refused(f"the metadata says V's body is {gender!r}, but the torso entries are the {d.body.name} body's")
    return d


def check_folder(folder):
    """Read one save folder and report healthy, broken (fixable) or refused. Writes nothing."""
    folder = Path(folder)
    try:
        _, _, doc, save = _load(folder)
        d = _diagnose_save(save, doc)
    except Refused as e:
        return Report(folder, "refused", str(e))
    return Report(folder, d.state, d.summary, tone=d.tone)


def next_manual_save(saves):
    nums = [int(m.group(1)) for p in Path(saves).iterdir() if (m := re.fullmatch(r"ManualSave-(\d+)", p.name))]
    return Path(saves) / f"ManualSave-{max(nums, default=-1) + 1}"


def fix_folder(src, dst=None, game_running=None):
    """Write a fixed copy of save folder `src` to a new folder `dst` (default: the next free ManualSave-N beside it).

    `src` is only read. The new save is built in a staging folder, re-read and checked, then renamed into place."""
    src = Path(src)
    if (game_running or is_game_running)():
        raise Refused("Cyberpunk 2077 is running: close the game first, so it does not write saves while this runs")
    raw, mf, doc, save = _load(src)
    d = _diagnose_save(save, doc)
    if d.state != "broken":
        raise Refused("nothing to fix: " + d.summary)
    fixed = fix_blob(save.cc_blob)
    dst = Path(dst) if dst else next_manual_save(src.parent)
    if dst.exists():
        raise Refused(f"{dst} exists; choose a new folder")
    if not dst.parent.is_dir():
        raise Refused(f"the folder {dst.parent} does not exist")
    if src.resolve() in dst.resolve().parents:
        raise Refused(f"{dst} is inside the save being fixed; choose a folder outside it")
    stage = dst.with_name(f".{dst.name}.partial")
    if stage.exists() or stage.is_symlink():
        raise Refused(f"{stage} is left from an earlier run that stopped; delete it, then run this again")
    try:
        new = sr.rebuild(raw, save.cc_index, fixed)
        verify_rebuilt(raw, new, fixed)
    except Refused:
        raise
    except Exception as e:  # noqa: BLE001
        raise Refused(f"rebuilding the save failed ({type(e).__name__}: {e})") from None
    try:
        stage.mkdir()
        for f in src.iterdir():
            if f.is_file() and f.name != "sav.dat" and f != mf:
                shutil.copyfile(f, stage / f.name)  # contents only: a read-only bit copied along would block the cleanup
        (stage / "sav.dat").write_bytes(new)
        doc["Data"]["metadata"]["name"] = dst.name
        doc["Data"]["metadata"]["fileSize"] = len(new)
        with open(stage / mf.name, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2)
        if (stage / "sav.dat").read_bytes() != new:
            raise Refused("the written sav.dat does not read back as written")
        verify_rebuilt(raw, (stage / "sav.dat").read_bytes(), fixed)
        stage.rename(dst)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    removed = sum(1 for o in d.fpp if o in [p.option for p in d.body.tpp_torso])
    return Report(src, "fixed", d.summary, destination=dst, tone=d.tone, removed=removed)
