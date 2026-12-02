"""The WorldStateSystem/WeatherWorldState node, parsed from synthetic bytes (no save's bytes are kept here)."""

import struct

import pytest

from cp2077_save_fixer import weather_node as wn


def name_bytes(s):
    assert len(s) < 64
    return bytes([0x80 | len(s)]) + s.encode("ascii")


def entry(src, weight, f1, f2, tail, first=0):
    return name_bytes(src) + struct.pack("<IfffI", first, weight, f1, f2, tail)


def node(state=0, sources=None, trailer=1, flag=1, blend=(0.0, 0.0), progress=12):
    sources = (
        sources
        if sources is not None
        else [entry("RuntimeSystemWeather", 1.0, 2.5, 0.16, 2), entry("RuntimeSystemWeather", 0.0, 1.5, 0.16, 1)]
    )
    head = struct.pack("<IfiB2f8fI", 331, 0.5, progress, flag, *blend, *range(8), state)
    return head + b"".join(sources) + struct.pack("<I", trailer)


def test_parses_the_header_the_state_index_and_both_sources():
    n = wn.parse(node(state=44))
    assert (n.node_index, n.progress, n.flag, n.state_index, n.trailer) == (331, 12, 1, 44, 1)
    assert n.float_block == tuple(float(k) for k in range(8))
    assert [s.name for s in n.sources] == ["RuntimeSystemWeather"] * 2
    assert (n.sources[0].weight, n.sources[0].tail, n.sources[1].weight) == (1.0, 2, 0.0)


def test_the_state_index_follows_the_fixed_header_whatever_the_source_name_length():
    short = [entry("ue_metro", 1.0, 1.0, 5.0, 0), entry("q004_yorinobu_bd", 0.0, 2.0, 1.0, 0)]
    long = [entry("x" * 40, 1.0, 1.0, 5.0, 0), entry("y" * 3, 0.0, 2.0, 1.0, 0)]
    for sources in (short, long):
        raw = node(state=13, sources=sources)
        assert wn.parse(raw).state_index == 13
        assert struct.unpack_from("<I", raw, wn.STATE_INDEX_OFFSET)[0] == 13
    assert [s.name for s in wn.parse(node(sources=short)).sources] == ["ue_metro", "q004_yorinobu_bd"]


def test_a_name_of_64_or_more_characters_uses_the_continued_length():
    name = "z" * 70
    prefix = bytes([0x80 | 0x40 | (70 & 0x3F), 70 >> 6])
    src = prefix + name.encode() + struct.pack("<IfffI", 0, 1.0, 1.0, 5.0, 0)
    n = wn.parse(node(sources=[src, entry("a", 0.0, 1.0, 1.0, 0)]))
    assert n.sources[0].name == name


@pytest.mark.parametrize(
    "mutate",
    [
        lambda b: b[:40],  # shorter than the header
        lambda b: b[:-1],  # trailer cut
        lambda b: b + b"\0",  # a stray byte after the trailer
        lambda b: b[:57] + b"\x14" + b[58:],  # a positive (UTF-16) name length
        lambda b: b[:12] + b"\x02" + b[13:],  # flag other than 0 or 1
        lambda b: b[:57] + b"\x80" + b[58:],  # an empty name
    ],
)
def test_a_layout_it_does_not_know_is_refused(mutate):
    with pytest.raises(wn.WeatherLayoutError):
        wn.parse(mutate(node()))


def test_a_node_without_a_source_is_refused():
    with pytest.raises(wn.WeatherLayoutError):
        wn.parse(node(sources=[]))
