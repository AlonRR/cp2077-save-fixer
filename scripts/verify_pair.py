"""Check a fixed save folder against its source: python scripts/verify_pair.py <source folder> <fixed folder>

Re-reads both from disk with the tool's own reader (fixer.verify_folders) and prints the nodes and metadata keys that differ.
Exit 0 when the pair is consistent, 1 with the reason when it is not. Reads only; never writes either folder.
This proves the tool's writer agrees with its reader, not that the game accepts the save."""

import sys

from cp2077_save_fixer import fixer
from cp2077_save_fixer.faults.base import Refused


def main(argv):
    if len(argv) != 2:
        print(__doc__.splitlines()[0], file=sys.stderr)
        return 2
    try:
        v = fixer.verify_folders(argv[0], argv[1])
    except Refused as e:
        print(f"MISMATCH: {e}")
        return 1
    print(f"consistent. nodes that differ: {', '.join(v.changed_nodes) or 'none'}; metadata keys that differ: {', '.join(v.changed_meta) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
