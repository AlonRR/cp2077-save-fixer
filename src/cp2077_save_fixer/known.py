"""What this tool knows: the game versions whose saves it reads, and the bodies whose torso entries it recognises.

Everything else in the package reads these two lists when it runs; nothing elsewhere names a game version, a body or
a torso hash. How to add an entry, and what evidence it needs first, is in docs/extending.md.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Game:
    save_version: int  # the uint32 after VASC in sav.dat, and saveVersion in the metadata
    name: str  # as players know it
    refuse: dict = field(default_factory=dict)  # fault name -> why that fault refuses this game's saves; the others run


# Each entry measured on real saves, its container read and its fix loaded in game, except where `refuse` says a fault is
# not known for it. 2.31: the container and the modded tag's and weather's nodes measured on 36 real saves (2 Dec 2026),
# and a modded-tag fix of one loaded in game 2.5 with no modded icon (ManualSave-31, 2 Dec 2026). The torso fault was only ever seen on 2.5 saves of a female V.
GAMES = [
    Game(277, "2.5"),  # 28 Nov 2026
    Game(
        269,
        "2.31",
        refuse={
            "torso": (
                "game 2.31 saves are not known for this fault: it was only seen on game 2.5 saves of a female V, and "
                "none of the 2.31 saves read so far has it"
            )
        },
    ),  # 2 Dec 2026
]

# The game version a build number in the metadata's initialBuildID ("3.0.<build> ...") belongs to: the version V was
# created on. Read 30 Nov 2026 from saves whose buildPatch names the version.
BUILDS = {
    5294808: "2.31",
    5813403: "2.5",
}


@dataclass(frozen=True)
class Part:
    """One entry of a body group: its option name, hash, appearance name before the skin tone, and flag bytes."""

    option: str
    hash: int
    app: str
    flags: str


@dataclass(frozen=True)
class Body:
    name: str  # "female": used in messages
    gender: str  # the metadata's bodyGender for this body
    marks: str  # a regex an appearance name of this body matches (and no other body's)
    refuse: str = ""  # set: the body is recognised but never fixed, and this is why
    tpp_torso: tuple = ()  # (body_color, body_color_censored) as TPP_Body holds them
    fpp_torso: tuple = ()  # the first-person pair a healthy FPP_Body starts with
    underpants: tuple = ()  # (appearance, option) of the entry FPP_Body ends with
    extras: str = ""  # a regex of other FPP_Body options, kept as they are
    healthy_extras: str = ""  # a regex of options known only beside a whole first-person pair: healthy there, else refused


FEMALE = Body(
    name="female",
    gender="Female",
    marks=r"_pwa_",
    tpp_torso=(
        Part("body_color", 0xC09462753272511B, "t0_000_pwa_base__", "0100000001000000"),
        Part("body_color_censored", 0x54FF86AE95EC2795, "t0_000_pwa_base__", "0100000000000000"),
    ),
    fpp_torso=(
        Part("fpp_body_color", 0xCF10E7EA3B92F2B8, "t0_000_pwa_fpp__", "0100000001000000"),
        Part("fpp_body_color_censored", 0xFA87785195E2E894, "t0_000_pwa_fpp__", "0100000000000000"),
    ),
    underpants=("female_001", "underpants"),
    # tattoo 06 and scars 02 seen, any number kept (D2 (a), 29 Nov 2026); fpp_nipples_02 seen in two broken saves of one
    # player (GitHub issue 3, 29 Dec 2026)
    extras=r"body_(tattoo|scars)_\d+|fpp_nipples_02",
    healthy_extras=r"fpp_nipples_03",  # one healthy save (GitHub issue 1, 20 Dec 2026); never seen in a broken one
)

MALE = Body(
    name="male",
    gender="Male",
    marks=r"_pma_|^male_",
    refuse=(
        "this is a male V: the fault this tool fixes was only seen on female saves, and a healthy male save "
        "already stores the third-person torso in its first-person group"
    ),
)

# Refusing bodies are matched first: an entry of a refused body anywhere in the torso groups refuses the save.
BODIES = [
    MALE,
    FEMALE,
]
