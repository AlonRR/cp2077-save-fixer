"""Find and fix the faults removed mods leave in a Cyberpunk 2077 save, refusing every shape this tool does not know.

This module is the generic part: it reads the container and the save folder, asks each fault in faults.FAULTS for its
verdict, and writes one new save with every fixable fault fixed, checking the result against the original. It names no
fault. Each fault (faults/torso.py, ...) says what it looks for and what it changes.

Nothing is written in place: a fix goes to a new save folder. The game versions this module knows are declared in
known.py, and read from there when it runs.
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
from cp2077_save_fixer.faults import FAULTS
from cp2077_save_fixer.faults.base import (
    BROKEN,
    HEALTHY,
    NOT_APPLICABLE,
    NOT_CHECKED,
    REFUSED,
    Refused,
    Save,
    Verdict,
)
from cp2077_save_fixer.faults.torso import Diagnosis, diagnose, fix_blob, locate  # noqa: F401 - kept public here

FZLC_AT = 25  # VASC, save version, game version, 13 bytes
GAME_EXE = "Cyberpunk2077.exe"


def _games():
    return {g.save_version: g for g in known.GAMES}


def _game_names():
    return ", ".join(g.name for g in known.GAMES)


# --- the container ---


def _check_header(raw):
    """The save version of a sav.dat whose first bytes are the ones this tool knows; Refused otherwise."""
    if raw[:4] != b"VASC":
        raise Refused("not a Cyberpunk 2077 save: sav.dat does not start with VASC")
    if len(raw) < FZLC_AT + 8:
        raise Refused("sav.dat is too short")
    version = struct.unpack_from("<I", raw, 4)[0]
    if version not in _games():
        raise Refused(f"save version {version} is not one this tool knows (it knows {sorted(_games())}, game {_game_names()})")
    if raw[FZLC_AT : FZLC_AT + 4] != b"FZLC":
        raise Refused(f"the chunk table (FZLC) is not where game {_games()[version].name} puts it")
    return version


def _check_chunks(raw, table):
    """Check the chunk table and each chunk's header; the file offset where the chunks end."""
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
    return end


def _read_data(raw, version):
    """(chunk table, data base, data, nodes) of a sav.dat; any parse failure on a stranger's file is a refusal."""
    try:
        table = sr.chunk_table(raw)
        end = _check_chunks(raw, table)
        base, data = sr.decompress(raw)
        nodes = sr.nodes(raw)
        if sr.node_table_bytes(nodes) != raw[end : len(raw) - 8]:
            raise Refused("the node table does not re-create byte for byte")
    except Refused:
        raise
    except Exception as e:  # noqa: BLE001 - not a crash
        raise Refused(f"sav.dat does not parse as a game {_games()[version].name} save ({type(e).__name__}: {e})") from None
    return table, base, data, nodes


def parse_container(raw):
    """Parse a sav.dat, checking every part of the layout this tool knows; raise Refused on anything else."""
    table, base, data, nodes = _read_data(raw, _check_header(raw))
    if len(data) != sum(t[2] for t in table):
        raise Refused("the decompressed data has the wrong length")
    for n in nodes:
        if n["offset"] < base or n["offset"] - base + n["size"] > len(data) or n["size"] < 0:
            raise Refused(f"node {n['name']} lies outside the data")
    return Save(raw, base, data, nodes)


def read_save(raw):
    """parse_container, and the customization node found too (cc_index, cc_blob); Refused when it is not there once."""
    save = parse_container(raw)
    save.cc_index, save.cc_blob = locate(save)
    return save


def _as_edits(old, fixed):
    """`fixed` is a dict of new node bytes by node index, or the new bytes of the customization node alone."""
    if isinstance(fixed, dict):
        return fixed
    index = old.cc_index if old.cc_index is not None else locate(old)[0]
    return {index: fixed}


def verify_data(old, new_nodes, new_data, fixed):
    """Check a rebuilt save's data and nodes against the original: only the edited nodes (and the nodes around them, by
    their change in length) may differ. `fixed`: the edits, as _as_edits reads them."""
    edits = _as_edits(old, fixed)
    spans = {i: (old.nodes[i]["offset"] - old.base, old.nodes[i]["offset"] - old.base + old.nodes[i]["size"]) for i in edits}
    delta = {i: len(blob) - old.nodes[i]["size"] for i, blob in edits.items()}
    if len(new_nodes) != len(old.nodes):
        raise Refused("the written save has a different number of nodes")
    for a, b in zip(old.nodes, new_nodes, strict=True):
        if (a["name"], a["next"], a["child"]) != (b["name"], b["next"], b["child"]):
            raise Refused(f"node {a['name']} changed its place in the node tree")
        want = _node_want(old, a, b, edits, spans, delta)
        b_lo, b_hi = b["offset"] - old.base, b["offset"] - old.base + b["size"]
        if want is not None and new_data[b_lo:b_hi] != want:
            raise Refused(f"node {a['name']} changed; only the nodes a fix edits may")
    if new_data != _splice(old.data, edits, spans, edits, 0, len(old.data)):
        raise Refused("the written save's data is not the original with only the edited nodes replaced")


def _splice(data, edits, spans, ids, lo, hi):
    """data[lo:hi] with each edited node in `ids` (all inside that range) replaced by its new bytes."""
    out, at = b"", lo
    for i in sorted(ids, key=lambda i: spans[i][0]):
        out += data[at : spans[i][0]] + edits[i]
        at = spans[i][1]
    return out + data[at:hi]


def _node_want(old, a, b, edits, spans, delta):
    """Check where rebuilt node `b` (the original `a`) sits and how long it is; return the bytes it must hold, or None
    for an edited node, whose bytes are the edit itself."""
    a_lo, a_hi = a["offset"] - old.base, a["offset"] - old.base + a["size"]
    b_lo, b_hi = b["offset"] - old.base, b["offset"] - old.base + b["size"]

    def moved(skip):  # how far the node moved: the length changes of the edits before it
        return sum(delta[i] for i in edits if i != skip and spans[i][1] <= a_lo)

    if a["id"] in edits:
        if b_lo != a_lo + moved(a["id"]) or b_hi - b_lo != len(edits[a["id"]]):
            raise Refused(f"node {a['name']} moved or changed size unexpectedly")
        return None
    inside = [i for i in edits if a_lo <= spans[i][0] and a_hi >= spans[i][1]]  # edited nodes this one encloses
    if inside:
        outside = sum(delta[i] for i in edits if i not in inside and spans[i][1] <= a_lo)
        if b_lo != a_lo + outside or b_hi - b_lo != a["size"] + sum(delta[i] for i in inside):
            raise Refused(f"node {a['name']}, around an edited node, was not resized as expected")
        return _splice(old.data, edits, spans, inside, a_lo, a_hi)
    if b_lo != a_lo + moved(None) or b_hi - b_lo != a["size"]:
        raise Refused(f"node {a['name']} moved or changed size unexpectedly")
    return old.data[a_lo:a_hi]


def verify_rebuilt(raw, new, fixed):
    """Re-read a rebuilt sav.dat from scratch and check it against the original. `fixed`: the edits, as _as_edits reads."""
    old = parse_container(raw)
    s = parse_container(new)
    edits = _as_edits(old, fixed)
    rows = max(len(sr.chunk_table(raw)), len(sr.chunk_table(new)))
    first = sr.chunk_table(raw)[0][0]
    after = FZLC_AT + 8 + 12 * rows
    if s.raw[: FZLC_AT + 4] != raw[: FZLC_AT + 4] or s.raw[after:first] != raw[after:first]:
        raise Refused("the written save's header changed")
    verify_data(old, s.nodes, s.data, edits)
    for i, blob in edits.items():
        if s.node_blob(i) != blob:
            raise Refused(f"the written node {old.nodes[i]['name']} is not the fixed one")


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
    state: str  # healthy, broken, refused, not checked, fixed
    reason: str = ""
    destination: Path | None = None
    verdicts: list = field(default_factory=list)  # one Verdict per fault, empty when the save was refused whole
    rows: list = field(default_factory=list)  # (fault title, what it found or did), one per fault, in list order
    after_fix: list = field(default_factory=list)  # for a fixed save, what to look for in game
    note: str = ""  # extra information about the save as a whole, not a verdict (a stale metadata fileSize)

    def verdict_text(self):
        """The state as a player reads it: healthy says which faults did not cover the save."""
        skipped = [title for (title, _), v in zip(self.rows, self.verdicts, strict=False) if v.state == NOT_CHECKED]
        if self.state == HEALTHY and skipped:
            return f"healthy ({', '.join(skipped)} not checked)"
        return self.state

    def text(self):
        """The save's line, then one indented line per fault; a save refused whole is one line with its reason."""
        name = self.folder.name
        if not self.rows:
            return f"{name}: refused: {self.reason}"
        head = {
            "fixed": f"{name}: fixed into {self.destination.name if self.destination else '?'}. {name} is unchanged.",
            "broken": f"{name}: broken; fixable",
        }.get(self.state, f"{name}: {self.verdict_text()}")
        note = [f"  {self.note}"] if self.note else []
        return "\n".join([head, *note] + [f"  {title}: {what}" for title, what in self.rows])


def _rows(verdicts, faults, done=None):
    """(title, what) per fault: the verdict and its reason, or for a fault just fixed, what the fix did."""
    done = done or {}
    return [
        (_title(faults, v.fault), f"fixed, {done[v.fault]}" if v.fault in done else f"{v.state} ({v.reason})") for v in verdicts
    ]


def _load(folder):
    """The folder's sav.dat, metadata and parsed container; Refused for anything wrong with the save as a whole."""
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
    size = meta.get("fileSize")
    if not isinstance(size, int) or isinstance(size, bool):
        raise Refused(f"the metadata's fileSize ({size!r}) is not a whole number")
    return raw, mf, doc, parse_container(raw)


def _stale_size_note(meta, raw):
    """A note when the metadata's fileSize differs from sav.dat: such a save was edited outside the game (its metadata
    copied from the source save, only sav.dat rewritten; docs/findings.md). Not a verdict: the save is read as usual."""
    if meta["fileSize"] == len(raw):
        return ""
    return f"edited outside the game: its metadata's fileSize ({meta['fileSize']}) does not match sav.dat ({len(raw)} bytes)"


def diagnose_all(save, meta, faults=None):
    """Each fault's Verdict on a parsed save, in list order. A fault the save's game version lists in `refuse`
    (known.py) is not checked for it, with that reason, and does not run."""
    out = []
    game = _games().get(struct.unpack_from("<I", save.raw, 4)[0])
    for f in FAULTS if faults is None else faults:
        if game is not None and f.name in game.refuse:
            out.append(Verdict(f.name, NOT_CHECKED, game.refuse[f.name]))
            continue
        try:
            out.append(f.diagnose(save, meta))
        except Refused as e:  # a fault reports a refusal as a verdict; this keeps a careless one from refusing the save
            out.append(Verdict(f.name, REFUSED, str(e)))
    return out


def _title(faults, name):
    return next((f.title for f in faults if f.name == name), name)


def _summary(verdicts, state, faults):
    """The reasons of the verdicts in `state`: bare for a single fault, with the fault's title for several."""
    extra = {HEALTHY: (NOT_APPLICABLE, NOT_CHECKED), NOT_CHECKED: (NOT_APPLICABLE,)}.get(state, ())
    said = [v for v in verdicts if v.state == state or v.state in extra]
    if len(verdicts) == 1:
        return said[0].reason
    return "; ".join(f"{_title(faults, v.fault)}: {v.reason}" for v in said)


def _overall(verdicts):
    """broken when any fault is fixable, else refused when any refused, else healthy when one fault found it healthy
    (faults not checked or not applicable do not count against it), else not checked when a fault did not cover it."""
    states = {v.state for v in verdicts}
    if BROKEN in states:
        return BROKEN
    if REFUSED in states:
        return REFUSED
    return NOT_CHECKED if NOT_CHECKED in states and HEALTHY not in states else HEALTHY


def check_folder(folder, faults=None):
    """Read one save folder and report healthy, broken (fixable), refused or not checked. Writes nothing."""
    folder = Path(folder)
    faults = FAULTS if faults is None else faults
    try:
        _, _, doc, save = _load(folder)
    except Refused as e:
        return Report(folder, REFUSED, str(e))
    meta = doc["Data"]["metadata"]
    verdicts = diagnose_all(save, meta, faults)
    state = _overall(verdicts)
    return Report(
        folder,
        state,
        _summary(verdicts, state, faults),
        verdicts=verdicts,
        rows=_rows(verdicts, faults),
        note=_stale_size_note(meta, save.raw),
    )


def next_manual_save(saves):
    nums = [int(m.group(1)) for p in Path(saves).iterdir() if (m := re.fullmatch(r"ManualSave-(\d+)", p.name))]
    return Path(saves) / f"ManualSave-{max(nums, default=-1) + 1}"


def verify_metadata(old, new, changes, name, size):
    """Check a written save's metadata against the original's: only the keys a fix changed (`changes`), the new name and
    the new fileSize differ, and each has the value expected."""
    want = {**old, **changes, "name": name, "fileSize": size}
    for key in sorted(want.keys() | new.keys()):
        if key not in new or key not in want or new[key] != want[key]:
            raise Refused(f"the written metadata differs from what the fixes allow, in {key!r}")


def _beside_metadata(doc):
    """Everything in a metadata file but its Data.metadata object."""
    return {k: v for k, v in doc.items() if k != "Data"}, {k: v for k, v in doc["Data"].items() if k != "metadata"}


def _merge(edits):
    """One dict of node edits and one of metadata changes from every fault's Edit; two faults may not change the same."""
    nodes, meta = {}, {}
    for e in edits:
        if set(e.nodes) & set(nodes) or set(e.meta) & set(meta):
            raise Refused("two fixes change the same part of the save")
        nodes.update(e.nodes)
        meta.update(e.meta)
    return nodes, meta


def _rebuild(raw, nodes):
    """The save with each edited node's bytes replaced. Node indexes do not change, so the edits apply one after another."""
    new = raw
    for index, blob in sorted(nodes.items()):
        new = sr.rebuild(new, index, blob)
    return new


@dataclass
class Verified:
    """What verify_folders found: the nodes whose decompressed bytes differ from the source's, and the metadata keys besides
    name and fileSize that differ."""

    changed_nodes: list
    changed_meta: list


def verify_folders(src, fixed, node_edits=None, meta_edits=None, name=None):
    """Re-read a fixed save folder from disk and check it against its source folder; Refused on any mismatch. Reads only.

    Always: the fixed sav.dat parses with the same reader; it has the source's node count, names and tree; its metadata's
    fileSize is the size of the sav.dat on disk and its name is `name` (default: the folder's name); nothing beside the
    metadata object changed in the metadata file. With `node_edits` (the fix's edits, as _as_edits reads them) every node
    but the edited ones must be byte-identical after decompression; with `meta_edits` only those metadata keys may differ.
    Without them the changes are reported in the result for the caller to judge.

    This proves the tool's writer agrees with its reader, not that the game accepts the save."""
    src, fixed = Path(src), Path(fixed)
    name = name or fixed.name
    raw, _, doc, old = _load(src)
    sav = fixed / "sav.dat"
    if not sav.is_file():
        raise Refused(f"{fixed.name} has no sav.dat")
    new = sav.read_bytes()
    s = parse_container(new)
    _, back, nmeta = _metadata(fixed)
    meta = doc["Data"]["metadata"]
    if [(n["name"], n["next"], n["child"]) for n in s.nodes] != [(n["name"], n["next"], n["child"]) for n in old.nodes]:
        raise Refused("the written save's node count, names or node tree differ from the source's")
    size = sav.stat().st_size
    if nmeta.get("fileSize") != size:
        raise Refused(f"the written metadata's fileSize ({nmeta.get('fileSize')!r}) is not the size of sav.dat ({size})")
    if nmeta.get("name") != name:
        raise Refused(f"the written metadata's name ({nmeta.get('name')!r}) is not {name!r}")
    if _beside_metadata(back) != _beside_metadata(doc):
        raise Refused("the written metadata file changed outside its metadata")
    if node_edits is not None:
        verify_rebuilt(raw, new, node_edits)
    if meta_edits is not None:
        verify_metadata(meta, nmeta, meta_edits, name, size)
    changed = [a["name"] for a, b in zip(old.nodes, s.nodes, strict=True) if old.node_blob(a["id"]) != s.node_blob(b["id"])]
    keys = sorted(k for k in meta.keys() | nmeta.keys() if k not in ("name", "fileSize") and meta.get(k) != nmeta.get(k))
    return Verified(changed, keys)


def fix_folder(src, dst=None, game_running=None, faults=None):
    """Write a fixed copy of save folder `src` to a new folder `dst` (default: the next free ManualSave-N beside it).

    Every fault that is broken and fixable is fixed in the one new save. `src` is only read. The new save is built in a
    staging folder, re-read and checked, then renamed into place."""
    src = Path(src)
    faults = FAULTS if faults is None else faults
    if (game_running or is_game_running)():
        raise Refused("Cyberpunk 2077 is running: close the game first, so it does not write saves while this runs")
    raw, mf, doc, save = _load(src)
    meta = doc["Data"]["metadata"]
    verdicts = diagnose_all(save, meta, faults)
    by_name, todo, edits = _plan_fixes(verdicts, faults, save, meta)
    node_edits, meta_edits = _merge(edits)
    dst = Path(dst) if dst else next_manual_save(src.parent)
    stage = _check_destination(src, dst)
    new = _build(raw, node_edits)
    try:
        _write_stage(src, stage, mf, doc, new, meta_edits, dst.name)
        verify_folders(src, stage, node_edits=node_edits, meta_edits=meta_edits, name=dst.name)
        if (src / "sav.dat").read_bytes() != raw:
            raise Refused("the source save changed while the fix ran; nothing was kept")
        stage.rename(dst)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    return Report(
        src,
        "fixed",
        _summary(verdicts, BROKEN, faults),
        destination=dst,
        verdicts=verdicts,
        rows=_rows(verdicts, faults, {v.fault: e.line for v, e in zip(todo, edits, strict=True)}),
        after_fix=[by_name[v.fault].after_fix for v in todo],
    )


def _plan_fixes(verdicts, faults, save, meta):
    """Refuse unless some fault is broken and none refused; return the faults by name, the broken verdicts and their
    edits, each edit checked to change only the metadata its fault declares."""
    state = _overall(verdicts)
    if state == REFUSED:
        raise Refused(_summary(verdicts, REFUSED, faults))
    if state != BROKEN:
        raise Refused("nothing to fix: " + _summary(verdicts, state, faults))
    by_name = {f.name: f for f in faults}
    todo = [v for v in verdicts if v.state == BROKEN]
    edits = [by_name[v.fault].fix(save, meta, v) for v in todo]
    for v, e in zip(todo, edits, strict=True):
        undeclared = sorted(set(e.meta) - set(by_name[v.fault].meta_keys))
        if undeclared:
            raise Refused(f"the fix for {_title(faults, v.fault)} changes metadata it does not declare: {', '.join(undeclared)}")
    return by_name, todo, edits


def _check_destination(src, dst):
    """Refuse a destination that exists, has no parent folder or lies inside `src`; return its staging folder."""
    if dst.exists():
        raise Refused(f"{dst} exists; choose a new folder")
    if not dst.parent.is_dir():
        raise Refused(f"the folder {dst.parent} does not exist")
    if src.resolve() in dst.resolve().parents:
        raise Refused(f"{dst} is inside the save being fixed; choose a folder outside it")
    stage = dst.with_name(f".{dst.name}.partial")
    if stage.exists() or stage.is_symlink():
        raise Refused(f"{stage} is left from an earlier run that stopped; delete it, then run this again")
    return stage


def _build(raw, node_edits):
    """Rebuild sav.dat with the node edits and check it; any failure but a refusal is reported as one."""
    try:
        new = _rebuild(raw, node_edits)
        verify_rebuilt(raw, new, node_edits)
    except Refused:
        raise
    except Exception as e:  # noqa: BLE001
        raise Refused(f"rebuilding the save failed ({type(e).__name__}: {e})") from None
    return new


def _write_stage(src, stage, mf, doc, new, meta_edits, name):
    """Write the fixed save into the new folder `stage`: the source's other files, the new sav.dat and the metadata."""
    stage.mkdir()
    for f in src.iterdir():
        if f.is_file() and f.name != "sav.dat" and f != mf:
            shutil.copyfile(f, stage / f.name)  # contents only: a read-only bit copied along would block the cleanup
    (stage / "sav.dat").write_bytes(new)
    doc["Data"]["metadata"].update(meta_edits)
    doc["Data"]["metadata"]["name"] = name
    doc["Data"]["metadata"]["fileSize"] = len(new)
    with open(stage / mf.name, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2)
    if (stage / "sav.dat").read_bytes() != new:
        raise Refused("the written sav.dat does not read back as written")
