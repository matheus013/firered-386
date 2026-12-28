"""Headless integration check using a local GBA image with a nonblank frame."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageChops

parser = argparse.ArgumentParser()
parser.add_argument("exe", type=Path)
parser.add_argument("rom", type=Path)
parser.add_argument("--frames", type=int, default=120)
args = parser.parse_args()
if args.frames < 1:
    parser.error("frames must be positive")

with tempfile.TemporaryDirectory(prefix="vba-modern-") as temp:
    work = Path(temp)
    shutil.copyfile(args.rom, work / "input.gba")
    images = []
    for mode in ("nearest", "smooth"):
        shot = work / (mode + ".bmp")
        env = dict(os.environ, HOME=temp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                   VBA_FILTER=mode, VBA_RESOLUTION="1080", VBA_FRAMES=str(args.frames),
                   VBA_CAPTURE=str(shot))
        subprocess.run([args.exe.resolve(), "-f", "0", "input.gba"], cwd=temp, env=env,
                       check=True, timeout=60)
        with Image.open(shot) as frame:
            image = frame.convert("RGB")
        assert image.size == (1920, 1080)
        bounds = image.getbbox()
        assert bounds and bounds[0] >= 150 and bounds[2] <= 1770, bounds
        images.append(image)
    assert ImageChops.difference(*images).getbbox(), "Expected distinct filters"
    print("GBA, 1080p, letterboxing and two SDL2 filters OK (software)")
