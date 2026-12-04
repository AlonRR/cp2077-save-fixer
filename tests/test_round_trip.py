"""Round trips: parse then rebuild with no change gives back the same nodes byte for byte after decompression, and after a
fix every node but the ones the fix means to change is byte-identical.

The rebuild recompresses the whole container (docs/findings.md), so the compressed bytes differ by design; the decompressed
payloads, the node tree and the names must not. These checks prove the tool's writer agrees with its own reader; they cannot
prove the game accepts the save."""

import itertools

import pytest
import synth
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from cp2077_save_fixer import fixer
from cp2077_save_fixer import save_reader as sr

BROKEN_CC = synth.female_cc(("underpants",))
HEALTHY_CC = synth.female_cc(("fpp_body_color", "fpp_body_color_censored", "underpants"))
CHUNKS = [128, 1000, sr.GAME_CHUNK]  # smaller chunks overflow the 400 bytes synth.make_save leaves for the chunk table

payloads = st.lists(st.binary(min_size=1, max_size=300), min_size=1, max_size=8)


def tree(raw):
    return [(n["name"], n["next"], n["child"]) for n in sr.nodes(raw)]


def blobs(raw):
    s = fixer.parse_container(raw)
    return [s.node_blob(n["id"]) for n in s.nodes]


def leaves(raw):
    return [n["id"] for n in sr.nodes(raw) if n["child"] == -1]


def assert_same_save(a, b):
    """Same data, same node table (names, tree, offsets, sizes), same payload of every node."""
    assert sr.decompress(b)[1] == sr.decompress(a)[1]
    assert sr.nodes(b) == sr.nodes(a)
    assert blobs(b) == blobs(a)


@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(data=payloads, chunk=st.sampled_from(CHUNKS))
def test_a_rebuild_with_no_change_keeps_every_node(data, chunk):
    raw = synth.make_save(data, chunk=chunk)
    for i in leaves(raw):
        again = sr.rebuild(raw, i, blobs(raw)[i])
        assert_same_save(raw, again)
        fixer.parse_container(again)


@pytest.mark.parametrize("chunk", CHUNKS)
@pytest.mark.parametrize("weather", [0, None])
def test_a_rebuild_with_no_change_keeps_a_save_with_nested_nodes(chunk, weather):
    raw = synth.save_with_cc(HEALTHY_CC, modding=0, weather=weather, chunk=chunk)
    for i in leaves(raw):
        assert_same_save(raw, sr.rebuild(raw, i, blobs(raw)[i]))


@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(data=payloads, chunk=st.sampled_from(CHUNKS), new=st.binary(min_size=1, max_size=400), pick=st.integers(0, 100))
def test_an_edit_changes_only_that_node(data, chunk, new, pick):
    raw = synth.make_save(data, chunk=chunk)
    i = leaves(raw)[pick % len(data)]
    out = sr.rebuild(raw, i, new)
    old, after = blobs(raw), blobs(out)
    assert tree(out) == tree(raw)
    assert after[i] == new
    assert [b for k, b in enumerate(after) if k != i] == [b for k, b in enumerate(old) if k != i]
    fixer.verify_rebuilt(raw, out, {i: new})


# what each fault's fix may change, by node name; a node enclosing the edited one changes with it (its bytes hold the child's)
FAULT_NODES = {"torso": {sr.CC_NODE}, "modded": {"ModdingSystem"}, "weather": {"WeatherWorldState", "WorldStateSystem"}}
SUBSETS = [s for r in (1, 2, 3) for s in itertools.combinations(FAULT_NODES, r)]


@pytest.mark.parametrize("chunk", [64, sr.GAME_CHUNK])
@pytest.mark.parametrize("broken", SUBSETS, ids="+".join)
def test_a_fix_changes_only_the_nodes_its_fault_edits(tmp_path, broken, chunk):
    raw = synth.save_with_cc(
        BROKEN_CC if "torso" in broken else HEALTHY_CC,
        modding=1 if "modded" in broken else 0,
        weather=44 if "weather" in broken else 0,
        chunk=chunk,
    )
    src = synth.write_folder(tmp_path / "QuickSave-1", raw, is_modded="modded" in broken)
    out = tmp_path / "Out"
    fixer.fix_folder(src, dst=out, game_running=lambda: False)
    new = (out / "sav.dat").read_bytes()

    assert tree(new) == tree(raw)
    names = [n["name"] for n in sr.nodes(raw)]
    allowed = set().union(*(FAULT_NODES[f] for f in broken))
    old_blobs, new_blobs = blobs(raw), blobs(new)
    changed = {n for n, a, b in zip(names, old_blobs, new_blobs, strict=True) if a != b}
    assert changed <= allowed, f"changed outside the fix: {changed - allowed}"
    for f in broken:  # each fixed fault did change its own node
        assert changed & FAULT_NODES[f]
    assert (src / "sav.dat").read_bytes() == raw  # the source is untouched
    # parsing what was written gives the same tree, names and payloads for everything not edited
    for n, a, b in zip(names, old_blobs, new_blobs, strict=True):
        if n not in allowed:
            assert a == b, n
    v = fixer.verify_folders(src, out)
    assert set(v.changed_nodes) == changed
