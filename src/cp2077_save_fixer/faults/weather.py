"""A weather state left in a save by a removed weather mod.

The `WorldStateSystem/WeatherWorldState` node holds, at byte 53, a u32: the current weather state's index into the base
game's weather list (`weather_states.WEATHER_STATES`, 15 states, 0 = `24h_weather_sunny`;
`docs/research/save-format-2026-11-30/weather-node.md`, `weather-states.md`). A weather mod adds states of its own: a save
made in one holds an index past the list (44 in a save made in Nova City 2's own weather), and once the mod is removed the
game crashes loading it. The same save with only that u32 set to 0 loaded, sunny, and saved again normally in game
(`docs/research/controlled-tests.md`, Test 3). A save made with the mod but in a base state loaded fine without it.

Healthy: the index is below the list's length. Broken: 15 or more, with the node parsing. The fix sets that one u32 to 0
and changes nothing else, in the metadata or the save.

The list was read from game 2.5's files, and it judges saves of every game version this tool reads, 2.31 included: the game
that loads a 2.31 save today is 2.5, so 2.5's list is what an index is judged against (a 2.31 save left in a removed mod's
weather crashes on load and cannot be re-saved as 2.5, so only a fix to the 2.31 file saves it). Over 100 saves read here,
36 of them 2.31, the index never exceeded 13 except in the one modded save. The list's version history is in
`weather-states.md`.

Refused (this fault only): no WeatherWorldState node under WorldStateSystem, more than one, one with child nodes, or one
whose bytes do not parse. A save without it is refused, not "not applicable": every save read here (100) has the node.
"""

import struct

from cp2077_save_fixer import weather_node as wn
from cp2077_save_fixer.faults.base import BROKEN, HEALTHY, REFUSED, Edit, Fault, Refused, Verdict
from cp2077_save_fixer.weather_states import WEATHER_STATES

PARENT = "WorldStateSystem"
NODE = "WeatherWorldState"
SUNNY = 0


def _weather_node(save):
    """(node index, parsed WeatherNode) of the one WorldStateSystem/WeatherWorldState node; Refused when it is odd."""
    ns = save.nodes
    found = []
    for p in ns:
        if p["name"] != PARENT:
            continue
        c, seen = p["child"], set()
        while 0 <= c < len(ns) and c not in seen:
            seen.add(c)
            if ns[c]["name"] == NODE:
                found.append(c)
            c = ns[c]["next"]
    if not found:
        raise Refused("this save has no weather state node to read, so the weather cannot be checked")
    if len(found) > 1:
        raise Refused(f"this save has {len(found)} weather state nodes, not one")
    index = found[0]
    if ns[index]["child"] != -1:
        raise Refused("the save's weather state node has child nodes, a shape this tool does not know")
    try:
        return index, wn.parse(save.node_blob(index))
    except (wn.WeatherLayoutError, struct.error, ValueError) as e:
        raise Refused(f"the save's weather state node is in a shape this tool does not know ({e})") from None


def diagnose(save, meta):
    try:
        index, node = _weather_node(save)
    except Refused as e:
        return Verdict("weather", REFUSED, str(e))
    state = node.state_index
    if state < len(WEATHER_STATES):
        return Verdict("weather", HEALTHY, f"the weather is {WEATHER_STATES[state]} (state {state}), one of the base game's")
    return Verdict(
        "weather",
        BROKEN,
        f"the save was made in a weather the base game does not have (state {state}; the game's own are 0 to "
        f"{len(WEATHER_STATES) - 1}), most likely from a weather mod (Nova City 2 is the one seen). Without that mod "
        "this save crashes on load. With the mod still installed it loads, and does not need this fix",
        (index, state),
    )


def fix(save, meta, verdict):
    index, state = verdict.detail
    blob = save.node_blob(index)
    if len(blob) < wn.HEADER_SIZE or struct.unpack_from("<I", blob, wn.STATE_INDEX_OFFSET)[0] != state:
        raise Refused("the weather state changed since it was read")
    new = blob[: wn.STATE_INDEX_OFFSET] + struct.pack("<I", SUNNY) + blob[wn.STATE_INDEX_OFFSET + 4 :]
    line = (
        f"the weather state is set from {state}, which the base game does not have, to 0: the game will start the save in "
        "sunny weather. If you still have the weather mod installed you do not need this fix, since the save loads with it"
    )
    return Edit(nodes={index: new}, line=line)


WEATHER = Fault(
    name="weather",
    title="weather from a removed mod",
    blurb="a weather left behind by a removed weather mod",
    after_fix="the save loading, in sunny weather",
    diagnose=diagnose,
    fix=fix,
)
