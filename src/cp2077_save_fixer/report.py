"""A save report: a short, plain block a player pastes into a GitHub issue or the Nexus Bugs tab. Read only.

It holds what the tool decided for each fault, the game version, the version V was created on, the body, the save's modded
tag, the namespaces of mod classes in ScriptableSystemsContainer, the option names of the two torso groups, and any node
names the tool has not seen. It leaves out play time, location, the playthrough id, quests and items. It is made even for
a save the tool refuses or cannot read, and says where reading stopped.
"""

import json
import re
from pathlib import Path
from urllib.parse import quote

from . import __version__, fixer, known, node_diff
from . import save_reader as sr
from .known_nodes import NODE_NAMES

ISSUE_URL = "https://github.com/AlonRR/cp2077-save-fixer/issues/new?template=broken-save.yml"
NEXUS_BUGS = "https://www.nexusmods.com/cyberpunk2077/mods/40127?tab=bugs"
WIDTH = 20  # the label column


def _line(label, value):
    return f"{label + ':':<{WIDTH}} {value}"


def _metadata(folder):
    files = sorted(Path(folder).glob("metadata.*.json"))
    if len(files) != 1:
        return None, "no metadata file" if not files else f"{len(files)} metadata files"
    try:
        meta = json.loads(files[0].read_text(encoding="utf-8"))["Data"]["metadata"]
    except (OSError, ValueError, KeyError, TypeError):
        return None, "the metadata file does not read"
    return (meta, "") if isinstance(meta, dict) else (None, "the metadata file does not read")


def _game(meta):
    v = meta.get("saveVersion")
    names = {g.save_version: g.name for g in known.GAMES}
    patch = meta.get("buildPatch")
    name = names.get(v) or (f"{patch}?" if isinstance(patch, str) else "a version this tool does not know")
    return f"{name} (save version {v})"


def _created(meta):
    m = re.match(r"\s*\d+\.\d+\.(\d+)", str(meta.get("initialBuildID") or ""))
    if not m:
        return "not in the metadata"
    build = int(m.group(1))
    if build in known.BUILDS:
        return f"game {known.BUILDS[build]} (build {build})"
    return f"build {build} (a game version this tool does not know)"


def _modded(meta):
    v = meta.get("isModded")
    return {True: "yes", False: "no"}.get(v, "not in the metadata")


SYSTEMS_NODE = "ScriptableSystemsContainer"
DOTTED_CLASS = re.compile(rb"(?<![ -~])([A-Za-z_][A-Za-z0-9_]{2,})\.[A-Za-z_][A-Za-z0-9_.]*(?![ -~])")


def mod_namespaces(nodes):
    """The first parts of the dotted class names (`Namespace.Class`) in ScriptableSystemsContainer, sorted, or None when the
    save has no such node. A name is a whole run of printable characters between two other bytes, its first part at least
    three characters: the node holds 240 kB of binary, in which a chance "t.T" is no class. On 83 saves read here, game 2.31 and 2.5, this list was empty exactly on the unmodded ones
    (docs/research/save-format-2026-11-30/local-saves.md, Q2); it is a hint at which mods ran, not a proof."""
    blobs = [d for p, d in nodes.items() if p.split("/")[-1].split("#")[0] == SYSTEMS_NODE]
    if not blobs:
        return None
    return sorted({m.group(1).decode("ascii") for d in blobs for m in DOTTED_CLASS.finditer(d)})


def _save_lines(folder):
    """The node and torso lines, as far as sav.dat reads."""
    try:
        raw = (Path(folder) / "sav.dat").read_bytes()
        nodes = node_diff.node_bytes(raw)
    except Exception as e:  # noqa: BLE001 - a report is made for any file, whatever is wrong with it
        return [_line("Read stopped", f"sav.dat does not read as a save ({type(e).__name__})")]
    out = []
    cc = [d for p, d in nodes.items() if p.split("/")[-1].split("#")[0] == sr.CC_NODE]
    if len(cc) != 1:
        out.append(_line("Read stopped", f"{len(cc)} {sr.CC_NODE} nodes"))
    else:
        try:
            _, _, b3, _ = sr.cc_blocks(cc[0])
            for group in ("FPP_Body", "TPP_Body"):
                hits = [s for s in b3 if s["name"] == group]
                opts = ", ".join(e[2] for s in hits for e in s["entries"]) if hits else "missing"
                out.append(_line(group, opts or "empty"))
        except Exception as e:  # noqa: BLE001
            out.append(_line("Read stopped", f"the customization node does not parse ({type(e).__name__})"))
    unknown = sorted({re.sub(r"#\d+", "", p) for p in nodes} - NODE_NAMES)
    out.append(_line("Nodes", f"{len(nodes)} read"))
    spaces = mod_namespaces(nodes)
    out.append(_line("Mod classes", f"no {SYSTEMS_NODE} node" if spaces is None else ", ".join(spaces) or "none"))
    if unknown:
        out.append(_line("Unknown nodes", ", ".join(unknown)))
        out.append("  (Node names the tool has not seen; they may show which mods you ran.)")
    else:
        out.append(_line("Unknown nodes", "none"))
    return out


def make(folder):
    folder = Path(folder)
    r = fixer.check_folder(folder)
    verdict = {"broken": "broken (fixable)", "healthy": r.verdict_text(), "not checked": "not checked"}
    says = verdict.get(r.state, f"refused: {r.reason}" if not r.rows else "refused")
    out = [f"Cyberpunk 2077 Save Fixer {__version__}: save report", _line("Save", folder.name)]
    out.append(_line("Tool says", says))
    if r.note:
        out.append(_line("Note", r.note))
    out += [_line(title[:1].upper() + title[1:], what) for title, what in r.rows]
    meta, why = _metadata(folder)
    if meta is None:
        out.append(_line("Game", why))
    else:
        out += [
            _line("Game", _game(meta)),
            _line("V created on", _created(meta)),
            _line("Body", str(meta.get("bodyGender"))),
            _line("isModded", _modded(meta)),
        ]
    out += _save_lines(folder)
    out.append("Not included: play time, location, quests, items.")
    return "\n".join(out)


def github_link(text, save_name):
    return f"{ISSUE_URL}&title={quote('Broken save: ' + save_name)}&output={quote(text)}"
