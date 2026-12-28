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
parser.add_argument("--resolution", type=int, choices=(720,1080,1440,2160), default=1080)
parser.add_argument("--screenshots", type=Path)
parser.add_argument("--gpu", action="store_true", help="Require physical Direct3D 11 on Windows")
args = parser.parse_args()
if args.frames < 1:
    parser.error("frames must be positive")

with tempfile.TemporaryDirectory(prefix="vba-modern-") as temp:
    work = Path(temp)
    shutil.copyfile(args.rom, work / "input.gba")
    images = []
    for mode in ("nearest", "smooth", "sharp", "curves", "contour"):
        shot = work / (mode + ".bmp")
        env = dict(os.environ, HOME=temp, USERPROFILE=temp, SDL_AUDIODRIVER="dummy",
                   SDL_VIDEODRIVER="windows" if args.gpu else "dummy",
                   VBA_VIDEO="d3d11" if args.gpu else "software",
                   VBA_FILTER=mode, VBA_RESOLUTION=str(args.resolution), VBA_FRAMES=str(args.frames),
                   VBA_CAPTURE=str(shot))
        result = subprocess.run([args.exe.resolve(), "-f", "0", "input.gba"], cwd=temp, env=env,
                                check=True, timeout=120, stderr=subprocess.PIPE)
        log = result.stderr.decode(errors="replace")
        print(*[line for line in log.splitlines() if line.startswith("VBA_")], sep="\n")
        if args.gpu and ("VBA_GPU hardware=1" not in log or
                         "VBA_VIDEO backend=direct3d11 accelerated=1" not in log):
            raise RuntimeError(log)
        if mode == "sharp" and ("VBA_SHARP target=" not in log or "Sharp unavailable" in log):
            raise RuntimeError(log)
        if mode == "curves" and ("VBA_CURVES target=" not in log or "Curves unavailable" in log):
            raise RuntimeError(log)
        if mode == "contour" and ("contour=1" not in log or "Curves unavailable" in log):
            raise RuntimeError(log)
        with Image.open(shot) as frame:
            image = frame.convert("RGB")
        h = args.resolution
        w = h * 16 // 9
        margin = (w - h * 3 // 2) // 2
        assert image.size == (w, h), image.size
        bounds = image.getbbox()
        assert bounds and bounds[0] >= margin and bounds[2] <= w - margin, bounds
        for previous in images:
            assert ImageChops.difference(previous, image).getbbox(), "Expected distinct filters"
        images.append(image)
        if args.screenshots:
            args.screenshots.mkdir(parents=True, exist_ok=True)
            image.save(args.screenshots / f"{mode}-{h}.png")
    print(f"GBA, {h}p, letterboxing and five SDL2 filters OK")
