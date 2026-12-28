"""Exercise an actual SDL playback callback without changing device settings."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("exe", type=Path)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--driver", default="wasapi" if os.name == "nt" else "dummy")
    parser.add_argument("--frames", type=int, default=300)
    args = parser.parse_args()
    if args.frames <= 0:
        parser.error("frames must be positive")

    with tempfile.TemporaryDirectory(prefix="vba-audio-") as temp:
        shutil.copyfile(args.rom, Path(temp) / "input.gba")
        env = dict(os.environ, HOME=temp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER=args.driver,
                   VBA_AUDIO_STATS="1", VBA_FRAMES=str(args.frames), VBA_RESOLUTION="720")
        env.pop("VBA_CAPTURE", None)
        result = subprocess.run([args.exe.resolve(), "-f", "0", "input.gba"], cwd=temp,
                                env=env, capture_output=True, timeout=60)
        output = result.stderr.decode(errors="replace")
        if result.returncode or "VBA_AUDIO " not in output:
            raise RuntimeError(f"Missing audio diagnostics (exit {result.returncode})\n{output}")
        stats = next(line for line in output.splitlines() if line.startswith("VBA_AUDIO "))
        print(stats)
        values = dict(re.findall(r"(\w+)=(\S+)", stats))
        if values["driver"] != args.driver:
            raise RuntimeError("Unexpected SDL audio driver")
        requested, consumed = int(values["requested"]), int(values["consumed"])
        if int(values["callbacks"]) < 2 or not 0 < consumed <= requested or consumed % 4:
            raise RuntimeError("No valid stereo PCM consumption")
        if int(values["nonzero"]) <= 0 or not 0 < int(values["peak"]) <= 32768:
            raise RuntimeError("No non-silent PCM. Select a frame range with audio.")


if __name__ == "__main__":
    main()
