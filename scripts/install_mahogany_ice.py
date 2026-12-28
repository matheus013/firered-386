"""Restore the missing stop on Mahogany Gym's first ice sheet."""
import argparse
from pathlib import Path
import struct


def install(game):
    # The original trainer at (17,23) interrupted the slide. Without a
    # blocker the player overshoots the line leading to the center aisle.
    path = game/'data/layouts/Johto_MahoganyTown_Gym/map.bin'
    blocks = bytearray(path.read_bytes())
    if len(blocks) != 25 * 30 * 2:
        raise ValueError('Unexpected Mahogany Gym layout')
    offset = 2 * (23 * 25 + 17)
    stop = struct.unpack_from('<H', blocks, 2 * (24 * 25 + 12))[0]
    if stop != 0x06a8 or struct.unpack_from('<H', blocks, offset)[0] not in (0x3280, stop):
        raise ValueError('Unexpected Mahogany ice or blocker')
    struct.pack_into('<H', blocks, offset, stop)
    path.write_bytes(blocks)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    install(parser.parse_args().game)
