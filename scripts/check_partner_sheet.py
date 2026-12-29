"""Validate local PNG sheets for the 32x32, 4bpp partner sprite format.

Frames are numbered from one, left to right and then top to bottom.
This checks pixel data only. The artist still needs to verify pose directions.
"""
import argparse
from pathlib import Path

from PIL import Image


SIZE = 32


def check_sheet(path: Path) -> list[str]:
    errors = []
    with Image.open(path, formats=["PNG"]) as source:
        width, height = source.size
        if width % SIZE or height % SIZE or width * height < 3 * SIZE * SIZE:
            return [f"{width}x{height}: use a grid of at least three 32x32 frames"]
        if source.is_animated:
            return ["use one static PNG grid instead of an animated PNG"]
        sheet = source.convert("RGBA")

    palette = set()
    seen = {}
    for y in range(0, height, SIZE):
        for x in range(0, width, SIZE):
            index = (y // SIZE) * (width // SIZE) + x // SIZE + 1
            tile = sheet.crop((x, y, x + SIZE, y + SIZE))
            alpha = tile.getchannel("A").histogram()
            if alpha[0] == SIZE * SIZE:
                errors.append(f"frame {index} is empty")
                continue
            if not alpha[0]:
                errors.append(f"frame {index} lacks transparent background pixels")
            if sum(alpha[1:255]):
                errors.append(f"frame {index} has partial transparency")

            # Transparent pixels occupy one palette slot regardless of hidden RGB.
            # Compare poses after conversion to the GBA's five bits per channel.
            channels = [band.tobytes() for band in tile.split()]
            pixels = tuple(
                (r >> 3, g >> 3, b >> 3) if a else None
                for r, g, b, a in zip(*channels)
            )
            palette.update(p for p in pixels if p is not None)
            if pixels in seen:
                errors.append(f"frame {index} duplicates frame {seen[pixels]}")
            else:
                seen[pixels] = index
    if len(palette) > 15:
        errors.append(f"{len(palette)} visible colors exceed the shared 15-color limit")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", type=Path, nargs="+")
    failed = False
    for path in parser.parse_args().sheets:
        try:
            errors = check_sheet(path)
        except (OSError, Image.DecompressionBombError) as exc:
            errors = [str(exc)]
        if errors:
            failed = True
            for message in errors:
                print(f"{path}: {message}")
        else:
            print(f"{path}: PASS")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
