"""Convert local Merrp field effects into a separate FireRed build or staging tree."""
import argparse
from base64 import b64encode
from io import BytesIO
from pathlib import Path

from PIL import Image

GAME = Path(__file__).resolve().parents[1] / "games" / "super-fire-red"
PICS = Path("graphics/field_effects/pics")
# Frame IDs are from sArrowAnim_* in the two field_effect_objects.h files.
# Merrp groups by tint, FireRed by direction (north, south, west, east).
ARROW_ORDER = (0, 4, 3, 7, 1, 5, 2, 6)


def indexed(path, size):
    with Image.open(path, formats=["PNG"]) as image:
        if image.mode != "P" or image.size != size or max(image.tobytes()) > 15:
            raise ValueError(f"Expected indexed 4bpp-compatible {size} image at {path}")
        return image.copy()


def convert(graphics, name, order):
    source = indexed(graphics / "field_effects/pics" / name, (16 * len(order), 16))
    old = indexed(GAME / PICS / name, (16, 16 * len(order)))
    new = old.copy()
    if name == "arrow.png":
        if set(source.tobytes()) != {0, 10, 14, 15}:
            raise ValueError("Unexpected Merrp arrow palette")
        # Red and Green share white (9), gold (13) and the dark outline (15).
        colors = list(map(int, (GAME / "graphics/object_events/palettes/player.pal")
                              .read_text().split()[3:]))
        old.putpalette(colors)
        new.putpalette(colors)
    for i, frame in enumerate(order):
        pixels = source.crop((16 * frame, 0, 16 * frame + 16, 16)).tobytes()
        if name == "arrow.png":
            pixels = pixels.translate(bytes.maketrans(bytes([14, 10]), bytes([9, 13])))
        new.paste(Image.frombytes("P", (16, 16), pixels), (0, 16 * i))
    return old, new


def strip(image):
    frames = []
    for y in range(0, image.height, 16):
        buf = BytesIO()
        image.crop((0, y, 16, y + 16)).save(buf, "PNG", transparency=0, bits=4)
        frames.append('<img alt="Quadro %d" src="data:image/png;base64,%s">' %
                      (y // 16, b64encode(buf.getvalue()).decode("ascii")))
    return "".join(frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local Merrp checkout or its graphics directory")
    parser.add_argument("build", type=Path, help="Separate FireRed build or empty staging folder")
    parser.add_argument("--arrows", action="store_true", help="Use alternating white/gold warp arrows")
    parser.add_argument("--preview", type=Path, help="Standalone HTML comparison of raw frames")
    args = parser.parse_args()
    source = args.source.resolve()
    graphics = source if source.name == "graphics" else source / "graphics"
    effects = {"tall_grass.png": tuple(range(5))}
    if args.arrows:
        effects["arrow.png"] = ARROW_ORDER
    outputs = [(args.build / PICS / name).resolve() for name in effects]
    if args.preview:
        if args.preview.suffix.lower() != ".html":
            parser.error("Use a separate .html preview file")
        outputs.append(args.preview.resolve())
    for target in outputs:
        if any(root in target.parents for root in (graphics.parent, GAME)):
            parser.error("Choose a destination outside both original source trees")
    sheets = {name: convert(graphics, name, order) for name, order in effects.items()}
    html = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<title>Efeitos de campo</title><style>
body{font:17px system-ui;background:#111827;color:#eff6ff;max-width:1040px;margin:3em auto}
img{width:11%;height:auto;image-rendering:pixelated;background:#91b491;margin-right:1%}
</style><h1>Efeitos de campo</h1><p>Quadros na ordem de armazenamento do FireRed.
Comparação de folhas, sem captura do emulador.</p>''']
    for path, (name, (before, after)) in zip(outputs, sheets.items()):
        buf = BytesIO()
        after.save(buf, "PNG", bits=4, transparency=0)
        with Image.open(buf) as check:
            if check.tobytes() != after.tobytes():
                raise ValueError(f"Palette index mismatch for {name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_bytes() != buf.getvalue():
            temp = path.with_suffix(".png.tmp")
            with temp.open("xb") as stream:
                stream.write(buf.getvalue())
            temp.replace(path)
        print(f"{name}: {after.height // 16} frames, {after.width * after.height // 2} bytes in 4bpp")
        if args.preview:
            title = "Grama alta" if name == "tall_grass.png" else "Setas de passagem · norte, sul, oeste, leste"
            html.append(f"<h2>{title}</h2><p>Antes</p>{strip(before)}<p>Depois</p>{strip(after)}")
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        args.preview.write_text("".join(html) + "</html>", encoding="utf-8")


if __name__ == "__main__":
    main()
