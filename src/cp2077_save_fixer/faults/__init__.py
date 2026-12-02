"""The faults this tool diagnoses and fixes, one module each. Everything else loops over FAULTS and names none of them.

A new fault is a new module here declaring a `Fault`, and one line in this list: docs/extending.md, "A new fault".
"""

from cp2077_save_fixer.faults.base import Fault
from cp2077_save_fixer.faults.modded_tag import MODDED_TAG
from cp2077_save_fixer.faults.torso import TORSO
from cp2077_save_fixer.faults.weather import WEATHER

FAULTS: list[Fault] = [
    TORSO,
    MODDED_TAG,
    WEATHER,
]
