"""The invisible first-person torso: restore V's first-person torso in a Cyberpunk 2077 save, refusing every shape it does not know.

The fault (measured on game 2.5 saves of a female V, 28 Nov 2026), for a body in known.BODIES:
- a healthy FPP_Body starts with the body's first-person torso pair, in TPP_Body's skin tone;
- a broken one lacks that pair, and holds instead nothing, or other options, or a copy of TPP_Body's third-person torso;
- the fix puts the pair first, in TPP_Body's skin tone, drops any third-person torso entries and keeps the rest.
  Adding the pair beside a third-person torso gave a save the game crashed on.
A save whose metadata names a body marked `refuse` (male: its healthy FPP_Body holds the names a broken female one does) is
not checked: the fault does not cover it. Any other refusal, including such a body's entries under another body's
metadata, is a refusal.

Anything else is refused, with the reason. The bodies this module knows are declared in known.py, and read from there.
"""

import re
import struct
from dataclasses import dataclass, field

from cp2077_save_fixer import known
from cp2077_save_fixer import save_reader as sr
from cp2077_save_fixer.faults.base import NOT_CHECKED, REFUSED, Edit, Fault, Refused, Verdict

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


def _tone_of(tpp, b):
    """The skin tone TPP_Body's torso pair is in; Refused when TPP_Body does not hold one known pair in one tone."""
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
    return tone


def _fpp_options(fpp, b):
    """FPP_Body's option names, after checking each is known, none twice, and the group ends with the underpants."""
    torso = [p.option for p in (*b.tpp_torso, *b.fpp_torso)]
    opts = [e[2] for e in fpp["entries"]]
    twice = sorted({o for o in opts if opts.count(o) > 1})
    if twice:
        raise Refused(f"FPP_Body holds an option twice: {', '.join(twice)}")
    under_app, under_opt = b.underpants
    whole = all(p.option in opts for p in b.fpp_torso)
    extras = f"{b.extras}|{b.healthy_extras}" if whole and b.healthy_extras else b.extras
    unknown = [o for o in opts if o not in torso and not re.fullmatch(extras, o) and o != under_opt]
    if unknown:
        raise Refused(f"FPP_Body holds options this tool has not seen: {', '.join(unknown)}")
    under = [e for e in fpp["entries"] if e[2] == under_opt]
    if len(under) != 1 or (under[0][1], under[0][2]) != b.underpants or opts[-1] != under_opt:
        raise Refused(f"FPP_Body does not end with the one {under_app} | {under_opt} entry every known save has")
    return opts


def _check_first_person_pair(fpp, b, tone):
    parts = {p.option: p for p in b.fpp_torso}
    if [e[2] for e in fpp["entries"][:2]] != list(parts):
        raise Refused("FPP_Body holds only part of the first-person torso pair, or not at its start")
    for e in fpp["entries"][:2]:
        p = parts[e[2]]
        if (e[0], e[1], e[3]) != (p.hash, p.app + tone, p.flags):
            raise Refused(
                f"FPP_Body's {e[2]} entry is not the game's first-person torso in TPP_Body's skin tone "
                f"({e[1]}, hash {e[0]:016x}); this tool does not know that shape"
            )


def _check_third_person_pair(fpp, b, tone):
    parts = {p.option: p for p in b.tpp_torso}
    if [e[2] for e in fpp["entries"][:2]] != list(parts):
        raise Refused("FPP_Body holds only part of the third-person torso pair, or not at its start")
    for e in fpp["entries"][:2]:
        p = parts[e[2]]
        if e[1] != p.app + tone:
            raise Refused(f"FPP_Body's third-person torso is in another skin tone ({e[1]}) than TPP_Body's ({tone})")
        if e[0] != p.hash:
            raise Refused(f"FPP_Body's {e[2]} entry has an unknown hash {e[0]:016x}")


def diagnose(blob):
    """Classify a CharacetrCustomization_Appearances blob as healthy or broken; raise Refused for any other shape."""
    b3 = _body_list(blob)
    fpp, tpp = _one(b3, "FPP_Body"), _one(b3, "TPP_Body")
    every = fpp["entries"] + tpp["entries"]
    b = _body_of(every)
    tpp_torso, fpp_torso = [p.option for p in b.tpp_torso], [p.option for p in b.fpp_torso]
    if any(not re.search(b.marks, e[1]) for e in every if e[2] in tpp_torso + fpp_torso):
        raise Refused(f"the torso entries are not the game's {b.name} body ({b.marks})")
    tone = _tone_of(tpp, b)
    opts = _fpp_options(fpp, b)
    has_fpp = any(o in fpp_torso for o in opts)
    has_tpp = any(o in tpp_torso for o in opts)
    if has_fpp and has_tpp:
        raise Refused("FPP_Body holds both the first- and the third-person torso; a save of that shape crashed the game")
    if has_fpp:
        _check_first_person_pair(fpp, b, tone)
        return Diagnosis("healthy", tone, opts, "has its first-person torso; nothing to fix", b)
    if has_tpp:
        _check_third_person_pair(fpp, b, tone)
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


# --- the fault ---


def locate(save):
    """The customization node of a parsed save as (node index, its bytes); Refused when there is not exactly one."""
    cc = [n for n in save.nodes if n["name"] == sr.CC_NODE]
    if len(cc) != 1:
        raise Refused(f"expected one {sr.CC_NODE} node, found {len(cc)}")
    n = cc[0]
    if n["child"] != -1:
        raise Refused(f"{sr.CC_NODE} has child nodes")
    return n["id"], save.node_blob(n["id"])


def _diagnose(save, meta):
    """The Diagnosis of a save, checking the metadata names a body this tool fixes and the node is that body's."""
    fixable = [b for b in known.BODIES if not b.refuse]
    if meta.get("bodyGender") not in [b.gender for b in fixable]:
        known_names = ", ".join(b.name for b in fixable)
        refused_names = ", ".join(b.name for b in known.BODIES if b.refuse)
        raise Refused(
            f"the metadata says V's body is {meta.get('bodyGender')!r}: only {known_names} saves are known (not {refused_names})"
        )
    index, blob = locate(save)
    d = diagnose(blob)
    gender = meta.get("bodyGender")
    if d.body.gender != gender:
        raise Refused(f"the metadata says V's body is {gender!r}, but the torso entries are the {d.body.name} body's")
    return index, d


def diagnose_save(save, meta):
    for b in known.BODIES:  # the metadata names a body marked `refuse`: this fault does not cover the save
        if b.refuse and meta.get("bodyGender") == b.gender:
            return Verdict("torso", NOT_CHECKED, b.refuse)
    try:
        _, d = _diagnose(save, meta)
    except Refused as e:
        return Verdict("torso", REFUSED, str(e))
    return Verdict("torso", d.state, d.summary, d)


def fix_save(save, meta, verdict):
    d = verdict.detail
    index, blob = locate(save)
    fixed = fix_blob(blob)
    removed = sum(1 for o in d.fpp if o in [p.option for p in d.body.tpp_torso])
    line = f"2 first-person torso entries added (skin tone {d.tone})"
    if removed:
        line += f", {removed} third-person torso entries removed from the first-person group"
    return Edit(nodes={index: fixed}, line=line)


TORSO = Fault(
    name="torso",
    title="first-person torso",
    blurb="V's invisible first-person torso",
    after_fix="the torso back",
    diagnose=diagnose_save,
    fix=fix_save,
)
