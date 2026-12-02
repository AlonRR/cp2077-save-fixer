"""The modded tag: the "modded" icon and warning game 2.5 puts on a save made with mods, left behind after they are removed.

A save marks itself modded in two places, as NMST Modded Save Cleaner (Nexus 36665, MIT, source read 1 Dec 2026:
`Saves/ModdedFlag.cs`, `Saves/TagCleaner.cs`) reads them:
- `isModded` in the metadata file, which the menus read;
- the `ModdingSystem` node of sav.dat, 5 bytes: a u32 (the node's own index) and a u8 flag, 1 = modded. NMST reports that
  the game ORs this flag back into `isModded` on every save, so clearing only the metadata does not last.
NMST clears exactly those two and nothing else; this module does the same, written from that description, not copied.
The metadata also has `enabledModioInfo`; NMST does not touch it, it is an empty list in every 2.5 save read here (tagged
or not), and so it is left alone.

Game 2.31 saves hold the same node (5 bytes, one per save) and the same metadata key (36 real saves read, 2 Dec 2026), and
are handled the same. 7 of them hold the flag at 1 with isModded false: they count as tagged, since the tag is "flag or
isModded" and the fix clears whichever is set.

Tagged: isModded is true, or the flag is 1. The fix sets the flag to 0 and isModded to false, whichever of the two was set.
It cannot keep the tag away: NMST reports that a save the game writes with mods installed is tagged again (its companion
plugin exists to stop that), and the 2.31 saves read here show the tag following the mod classes in ScriptableSystemsContainer.

Refused (this fault only): isModded missing or not a bool; no ModdingSystem node on a save tagged in the metadata; two such
nodes, one with children, or one that is not 5 bytes with a flag of 0 or 1. A save with no node and isModded false is not
tagged by anything this tool knows, and is "not applicable".
"""

from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, NOT_APPLICABLE, REFUSED, Edit, Fault, Refused, Verdict

NODE = "ModdingSystem"
NODE_SIZE = 5
FLAG_AT = 4  # after the u32 holding the node's own index


def _flag(save):
    """(node index, flag byte) of the one ModdingSystem node; (None, None) when there is none. Refused when it is odd."""
    nodes = [n for n in save.nodes if n["name"] == NODE]
    if not nodes:
        return None, None
    if len(nodes) > 1:
        raise Refused(f"the save has {len(nodes)} {NODE} nodes, not one")
    n = nodes[0]
    if n["child"] != -1:
        raise Refused(f"the {NODE} node has child nodes")
    if n["size"] != NODE_SIZE:
        raise Refused(f"the {NODE} node is {n['size']} bytes, not {NODE_SIZE}")
    flag = save.node_blob(n["id"])[FLAG_AT]
    if flag not in (0, 1):
        raise Refused(f"the {NODE} flag is {flag}, not 0 or 1")
    return n["id"], flag


def _state(save, meta):
    """(tagged, node index, flag, isModded); Refused when the save's tag is in a shape this tool does not know."""
    tag = meta.get("isModded")
    if not isinstance(tag, bool):
        raise Refused(f"the metadata's isModded is {tag!r}, not true or false")
    index, flag = _flag(save)
    if index is None and tag:
        raise Refused(f"the metadata says modded, but the save has no {NODE} node to clear with it")
    return bool(tag or flag), index, flag, tag


def diagnose(save, meta):
    try:
        tagged, index, flag, tag = _state(save, meta)
    except Refused as e:
        return Verdict("modded_tag", REFUSED, str(e))
    if index is None:
        return Verdict("modded_tag", NOT_APPLICABLE, f"no {NODE} node, and isModded is false")
    if not tagged:
        return Verdict("modded_tag", HEALTHY, "not tagged as modded")
    where = ", ".join(w for w, on in (("metadata isModded true", tag), (f"{NODE} flag 1", flag == 1)) if on)
    return Verdict("modded_tag", BROKEN, f"tagged as modded ({where})", (index, flag, tag))


def fix(save, meta, verdict):
    index, flag, tag = verdict.detail
    edit_nodes, edit_meta, did = {}, {}, []
    if flag == 1:
        blob = save.node_blob(index)
        edit_nodes[index] = blob[:FLAG_AT] + b"\x00" + blob[FLAG_AT + 1 :]
        did.append(f"{NODE} flag 1 -> 0")
    if tag:
        edit_meta["isModded"] = False
        did.append("isModded true -> false")
    line = (
        f"the tag is cleared ({', '.join(did)}). The tag comes back if the game saves again with mods still installed "
        "(NMST reports this for 2.5), so remove the mods first if you want it to stay clear"
    )
    return Edit(nodes=edit_nodes, meta=edit_meta, line=line)


MODDED_TAG = Fault(
    name="modded_tag",
    title="modded tag",
    blurb="the modded tag",
    after_fix="the modded icon gone",
    diagnose=diagnose,
    fix=fix,
    meta_keys=("isModded",),
)
