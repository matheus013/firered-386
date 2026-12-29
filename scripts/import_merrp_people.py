"""Prepare optional people sheets from the user's Merrp graphics for a disposable FRLG build.

Run before make. Source files under graphics and the checkout are never overwritten.
The comparison is a sheet preview, not an emulator capture.
"""
import argparse
import base64
import hashlib
from io import BytesIO
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "games/super-fire-red"
PEOPLE = Path("object_events/pics/people")

# Each group covers a three-tone source ramp at indices 5, 8 or 11.
# Preserve skin, white and outlines. Match clothing/hair by role, not nearest RGB.
# Fingerprints bind the remaps to the palette and indexed pixels that were reviewed.
ROLES = {
    "fat_man": ("white", (8, 11, 5), "c508fa5233ec732d"),
    "little_boy": ("white", (5, 8, 11), "acdc151361c6e57d"),
    "nurse": ("pink", (5, 11, 8), "01e912c2c31b0b72"),
    "old_woman": ("pink", (11, 5, 8), "25118a607523872a"),
    "woman_3": ("white", (11, 8, 5), "33bb8a899c733d98"),
}


def read_sheet(path):
    with Image.open(path) as source:
        if source.mode != "P" or source.getextrema()[1] > 15:
            raise ValueError(f"Expected indexed 4bpp pixels in {path}")
        return source.copy()


def adapt(graphics, name):
    palette, ramps, expected = ROLES[name]
    filename = name + ".png"
    base = read_sheet(GAME / "graphics" / PEOPLE / filename)
    src = read_sheet(graphics / PEOPLE / filename)
    digest = hashlib.sha256(src.tobytes() + bytes(src.getpalette()[:48])).hexdigest()
    if digest[:16] != expected or src.size != base.size:
        raise ValueError(f"{name} needs another palette/layout review")
    pal_file = GAME / f"graphics/object_events/palettes/npc_{palette}.pal"
    rgb = bytes(map(int, pal_file.read_text().split()[3:]))
    if rgb != bytes(base.getpalette()[:48]):
        raise ValueError(f"Unexpected FireRed palette for {name}")
    table = list(range(256))
    for src_start, dst_start in zip((5, 8, 11), ramps):
        table[src_start:src_start+3] = range(dst_start, dst_start+3)
    result = Image.frombytes("P", src.size, src.tobytes().translate(bytes(table)))
    result.putpalette(rgb)
    # Two FRLG walk cycles end one pixel higher. Preserve both foot anchors.
    if name in ("fat_man", "woman_3"):
        for x in (112, 128):
            frame = result.crop((x, 0, x+16, 32))
            result.paste(0, (x, 0, x+16, 32))
            result.paste(frame, (x, -1))
    for x in range(0, base.width, 16):
        box = (x, 0, x+16, base.height)
        if result.crop(box).getbbox()[3] != base.crop(box).getbbox()[3]:
            raise ValueError(f"Foot placement changed at {name} x={x}")
    return base, result


def preview(sheet):
    buffer = BytesIO()
    sheet.save(buffer, "PNG", transparency=0)
    data = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f'<img width="{sheet.width*4}" alt="quadros" src="data:image/png;base64,{data}">'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graphics", type=Path, help="Merrp graphics directory")
    parser.add_argument("build", type=Path, help="Disposable game build or new staging folder")
    args = parser.parse_args()
    source = args.graphics.resolve()
    dest = (args.build / "graphics" / PEOPLE).resolve()
    if any(dest.is_relative_to(d) for d in (GAME, source)) or dest.is_relative_to(ROOT) and not dest.is_relative_to(ROOT / "output"):
        parser.error("Use an isolated destination outside the source directories")
    sheets = {name: adapt(source, name) for name in ROLES}
    for name, (before, after) in sheets.items():
        target = dest / (name + ".png")
        if target.is_symlink() or (target.exists() and target.stat().st_nlink > 1):
            parser.error(f"Linked output: {target}")
        if target.exists() and read_sheet(target).tobytes() not in (before.tobytes(), after.tobytes()):
            parser.error(f"Refusing to replace custom art in {target}")
    dest.mkdir(parents=True, exist_ok=True)
    page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<title>NPCs · Comparação de folhas</title><style>
body{max-width:1250px;margin:2rem auto;padding:1rem;background:#132334;color:white;font:17px system-ui}
section{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem}
img{image-rendering:pixelated;max-width:100%;background:#b8ccbe}
</style><h1>NPCs · Comparação de folhas</h1>
<p>Prévia dos arquivos locais, sem execução no emulador. À esquerda, FireRed. À direita, Merrp com a paleta do FireRed.</p>''']
    for name, (before, after) in sheets.items():
        target = dest / (name + ".png")
        after.save(target, bits=4)
        if read_sheet(target).tobytes() != after.tobytes():
            raise ValueError(f"Index mismatch in {target}")
        page.append(f"<h2>{name}</h2><section>{preview(before)}{preview(after)}</section>")
    page.append("<p>Cameraman e Rich Boy não estão em uso. Rich Boy já tem os mesmos índices de pixels.</p></html>")
    report = ROOT / "output" / "people87.html"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("".join(page), encoding="utf-8")
    print(f"{len(sheets)} people sheets staged in {dest}. Preview: {report}")


if __name__ == "__main__":
    main()
