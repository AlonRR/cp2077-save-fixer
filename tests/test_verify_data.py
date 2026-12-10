"""verify_data and _splice on a small node tree built by hand: each check refuses its own fault, by its own message.

The tree: Parent (bytes 0-10) holds Edited (0-4) and Sibling (4-8) and two bytes of its own; After (10-14) follows it.
Edited, which starts at the same byte as Parent, grows from 4 bytes to 6, so everything after it moves by 2."""

import copy
from types import SimpleNamespace

import pytest

from cp2077_save_fixer import fixer

OLD_DATA = b"AAAABBBBppCCCC"
NEW_DATA = b"XXXXXXBBBBppCCCC"
EDITS = {1: b"XXXXXX"}


def node(i, name, offset, size, nxt=-1, child=-1):
    return {"id": i, "name": name, "offset": offset, "size": size, "next": nxt, "child": child}


def old_save():
    nodes = [
        node(0, "Parent", 0, 10, nxt=3, child=1),
        node(1, "Edited", 0, 4, nxt=2),
        node(2, "Sibling", 4, 4),
        node(3, "After", 10, 4),
    ]
    return SimpleNamespace(nodes=nodes, base=0, data=OLD_DATA, cc_index=None)


def new_nodes():
    return [
        node(0, "Parent", 0, 12, nxt=3, child=1),
        node(1, "Edited", 0, 6, nxt=2),
        node(2, "Sibling", 6, 4),
        node(3, "After", 12, 4),
    ]


def test_a_correct_rebuild_of_an_edit_inside_a_node_that_starts_with_it_verifies():
    fixer.verify_data(old_save(), new_nodes(), NEW_DATA, copy.deepcopy(EDITS))


def test_an_extra_node_is_refused_by_the_node_count():
    nodes = [*new_nodes(), node(4, "Extra", 16, 0)]
    with pytest.raises(fixer.Refused, match="different number of nodes"):
        fixer.verify_data(old_save(), nodes, NEW_DATA, EDITS)


def test_a_node_given_another_child_is_refused_as_moved_in_the_tree():
    nodes = new_nodes()
    nodes[0]["child"] = 2
    with pytest.raises(fixer.Refused, match="Parent changed its place in the node tree"):
        fixer.verify_data(old_save(), nodes, NEW_DATA, EDITS)


def test_an_edited_node_whose_size_is_not_its_edit_is_refused():
    nodes = new_nodes()
    nodes[1]["size"] = 7  # the bytes are right; only the node table's size is wrong
    with pytest.raises(fixer.Refused, match="Edited moved or changed size"):
        fixer.verify_data(old_save(), nodes, NEW_DATA, EDITS)


def test_a_changed_byte_of_a_node_around_the_edit_is_refused_by_that_node():
    data = NEW_DATA[:10] + b"pq" + NEW_DATA[12:]
    with pytest.raises(fixer.Refused, match="node Parent changed"):
        fixer.verify_data(old_save(), new_nodes(), data, EDITS)


def test_a_last_node_whose_size_reaches_past_the_data_is_refused():
    nodes = new_nodes()
    nodes[3]["size"] = 5  # one byte past the end: a slice would quietly stop at the end of the data
    with pytest.raises(fixer.Refused, match="After moved or changed size"):
        fixer.verify_data(old_save(), nodes, NEW_DATA, EDITS)


def test_splice_replaces_nodes_in_data_order_whatever_order_they_are_named_in():
    edits, spans = {1: b"X", 2: b"Y"}, {1: (2, 3), 2: (5, 6)}
    assert fixer._splice(b"0123456789", edits, spans, [2, 1], 0, 10) == b"01X34Y6789"


def test_splice_stops_at_the_end_of_its_range():
    edits, spans = {1: b"X", 2: b"Y"}, {1: (2, 3), 2: (5, 6)}
    assert fixer._splice(b"0123456789", edits, spans, [1, 2], 0, 8) == b"01X34Y67"
