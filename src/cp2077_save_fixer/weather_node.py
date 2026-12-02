"""The `WorldStateSystem/WeatherWorldState` node of a game 2.5 / 2.31 save, parsed field by field. Read only.

Layout (little endian; evidence per field in `docs/research/save-format-2026-11-30/weather-node.md`):

    0   u32  the node's own index
    4   f32  a float that wraps between 0 and about 9 (meaning unknown)
    8   i32  progress counter, -4..18, grows with the story (meaning unknown)
    12  u8   flag, 0 or 1
    13  f32 f32  two floats, 0 0 in most saves (meaning unknown)
    21  8 x f32  eight floats (positions or vectors; meaning unknown)
    53  u32  STATE INDEX, the candidate for the current weather state's index in the weather list
    57  the sources, each: packed-length ASCII name, u32, f32 weight, f32, f32, u32; no count is stored,
        a save has two (the current, weight 1.0, then the previous, weight 0.0, mostly)
    -4  u32  trailer, 0 or 1

The header is a fixed 53 bytes, so the state index sits at 53 whatever the source names' lengths; only the sources
vary (a quest's name, or `RuntimeSystemWeather`). A layout that does not fit raises `WeatherLayoutError`.
"""

import math
import struct
from typing import NamedTuple

from . import save_reader as sr

NODE_PATH = "WorldStateSystem/WeatherWorldState"
HEADER_SIZE = 57  # the fixed fields up to and including the state index
STATE_INDEX_OFFSET = 53
_ENTRY_TAIL = struct.Struct("<IfffI")


class WeatherLayoutError(ValueError):
    """The node's bytes do not fit the layout described above."""


class Source(NamedTuple):
    name: str
    first: int  # u32 after the name: 0 in nearly all saves, 6 or 7 in a few
    weight: float  # 1.0 for the current source, 0.0 for the previous one
    blend: float  # the first f32 after the weight
    priority: float  # the second one: 0.16 for RuntimeSystemWeather, 5.0 and others for a quest's
    tail: int


class WeatherNode(NamedTuple):
    node_index: int
    wrap_float: float
    progress: int
    flag: int
    blend_pair: tuple
    float_block: tuple
    state_index: int
    sources: tuple
    trailer: int


def _finite(*xs):
    return all(math.isfinite(x) for x in xs)


def _read_source(b, i):
    if i >= len(b) or not b[i] & 0x80:
        raise WeatherLayoutError(f"source name at byte {i} is not a negative-length (ASCII) string")
    try:
        n, j = sr.packed_int(b, i)
    except IndexError:
        raise WeatherLayoutError(f"source name at byte {i} runs past the end") from None
    n = -n
    if n <= 0 or j + n + _ENTRY_TAIL.size > len(b):
        raise WeatherLayoutError(f"source name length {n} at byte {i} does not fit")
    raw = b[j : j + n]
    if not all(0x20 <= c < 0x7F for c in raw):
        raise WeatherLayoutError(f"source name at byte {i} is not printable ASCII")
    j += n
    first, weight, blend, priority, tail = _ENTRY_TAIL.unpack_from(b, j)
    if not _finite(weight, blend, priority):
        raise WeatherLayoutError(f"source at byte {i} holds a non-finite float")
    return Source(raw.decode("ascii"), first, weight, blend, priority, tail), j + _ENTRY_TAIL.size


def parse(b):
    """The node's bytes as a `WeatherNode`, or `WeatherLayoutError`."""
    b = bytes(b)
    if len(b) < HEADER_SIZE + 4:
        raise WeatherLayoutError(f"{len(b)} bytes: shorter than the fixed header and trailer")
    node_index, wrap_float, progress, flag = struct.unpack_from("<IfiB", b, 0)
    blend_pair = struct.unpack_from("<2f", b, 13)
    float_block = struct.unpack_from("<8f", b, 21)
    (state_index,) = struct.unpack_from("<I", b, STATE_INDEX_OFFSET)
    if flag not in (0, 1):
        raise WeatherLayoutError(f"flag byte is {flag}, not 0 or 1")
    if not _finite(wrap_float, *blend_pair, *float_block):
        raise WeatherLayoutError("a header float is not finite")
    sources, i = [], HEADER_SIZE
    while len(b) - i > 4:
        src, i = _read_source(b, i)
        sources.append(src)
    if len(b) - i != 4 or not sources:
        raise WeatherLayoutError("the sources do not end 4 bytes before the node's end, or there are none")
    (trailer,) = struct.unpack_from("<I", b, i)
    return WeatherNode(node_index, wrap_float, progress, flag, blend_pair, float_block, state_index, tuple(sources), trailer)
