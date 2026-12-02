"""What a fault is: the shared pieces every module in this package builds on.

A fault is one way a save can be broken (the invisible first-person torso, the modded tag). Each fault module declares
one `Fault`, and `faults.FAULTS` lists them; the check, fix, guided mode and report loop over that list and never name
a fault. How to add one is in docs/extending.md, "A new fault".
"""

from collections.abc import Callable
from dataclasses import dataclass, field

HEALTHY, BROKEN, REFUSED, NOT_APPLICABLE = "healthy", "broken", "refused", "not applicable"
# The fault does not cover this save (its game version or body is not one the fault is known for): nothing was looked at,
# so nothing is wrong. Not REFUSED, which is a fault that covers the save and meets a shape it does not know.
NOT_CHECKED = "not checked"


class Refused(Exception):
    """The save, or one fault's part of it, is not something this tool knows how to fix; the message says why."""


@dataclass
class Save:
    """A parsed sav.dat: the raw file, the data its nodes address, the node table, and (when read_save found it)
    the customization node."""

    raw: bytes
    base: int
    data: bytes
    nodes: list
    cc_index: int | None = None
    cc_blob: bytes | None = None

    def node_blob(self, index):
        n = self.nodes[index]
        return self.data[n["offset"] - self.base : n["offset"] - self.base + n["size"]]


@dataclass
class Verdict:
    """One fault's finding on one save. `state` is healthy, broken (fixable), refused (with `reason`), not checked (the fault does not cover
    this save, with `reason`) or not applicable.
    `detail` is whatever the fault wants back when it fixes."""

    fault: str
    state: str
    reason: str
    detail: object = None


@dataclass(frozen=True)
class Edit:
    """What one fault's fix changes: new bytes for some nodes (by node index), new values for some metadata keys, and the
    line the tool prints about it."""

    nodes: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)
    line: str = ""


@dataclass(frozen=True)
class Fault:
    name: str  # short and unique: "torso"
    title: str  # as a player reads it in the output: "first-person torso"
    blurb: str  # for the tool's introduction: "V's invisible first-person torso"
    after_fix: str  # what to look for in game after a fix: "the torso back"
    diagnose: Callable  # (Save, metadata dict) -> Verdict; never raises Refused, a refusal is a Verdict
    fix: Callable  # (Save, metadata dict, Verdict) -> Edit; raises Refused when it cannot
    meta_keys: tuple = ()  # the metadata keys the fix may change; anything else changing is a failed verification
