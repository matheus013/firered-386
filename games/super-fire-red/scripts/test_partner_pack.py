"""Check all supplied field forms and both palettes without distributing the pack."""
import argparse
from pathlib import Path
from struct import unpack

RECORD = 3140
RESERVED = {0, 412, *range(252, 277)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?",
                        default=Path(__file__).resolve().parents[1]/"output/partners.4bpp")
    parser.add_argument("--legacy", type=Path)
    args = parser.parse_args()
    data = args.path.read_bytes()
    assert len(data) == 443 * RECORD
    if args.legacy:
        assert args.legacy.read_bytes() == data[:440 * RECORD]
    matching, repeated = [], []
    sheets = {}
    for slot in range(443):
        row = data[slot*RECORD:(slot+1)*RECORD]
        if slot in RESERVED:
            assert not any(row), slot
            continue
        frames = [row[i:i+512] for i in range(0, 3072, 512)]
        assert all(any(frame) for frame in frames), slot
        assert len(set(frames[::2])) == 3, slot
        sheets[slot] = row[:3072]
        repeated += [(slot,i) for i in (0,2,4) if frames[i] == frames[i+1]]
        palettes = unpack("<32H",row[3072:3136])
        used = ({b >> 4 for b in row[:3072]} | {b & 15 for b in row[:3072]}) - {0}
        assert all(palettes[i+j] != 0x7c1f for i in used for j in (0,16)), slot
        if all(palettes[i] == palettes[i+16] for i in used):
            matching.append(slot)
    for group in ([201, *range(413,440)], [385,440,441,442]):
        assert len({sheets[k] for k in group}) == len(group)
    print("Identical visible shiny palettes", matching)
    print("Identical stride pairs", repeated)
    print("PASS", len(sheets), "sheets,", len(sheets)*6, "frames, two palettes per sheet")


if __name__ == "__main__":
    main()
