"""Stage the supplied Merrp item icons for a disposable G World build.

Run before make. HM artwork and two regional key items use distinct icons.
Shared files are verified, never recopied.
"""
import argparse
import base64
import json
import re
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "games/super-fire-red"
ITEMS = Path("graphics/items")
TABLE = Path("src/data/item_icon_table.h")
SYMBOLS = Path("src/data/graphics/items.h")
DECL = Path("include/graphics.h")
HM = ITEMS / "icons/hm.png"
TM = ITEMS / "icons/tm_hm.png"
REGIONAL = {"MAGMA_EMBLEM": "MagmaEmblem", "OLD_SEA_MAP": "OldSeaMap"}


def sheet(path):
    with Image.open(path) as image:
        if image.size != (24, 24) or image.mode != "P" or image.getextrema()[1] > 15:
            raise ValueError(f"Not an indexed 24x24 item icon: {path}")
        return image.copy()


def preview(icon, palette):
    pixels = icon.copy()
    colors = bytes(map(int, palette.read_text().split()[3:]))
    if len(colors) != 48:
        raise ValueError(f"Expected 16 palette slots: {palette}")
    pixels.putpalette(colors)
    buffer = BytesIO()
    pixels.save(buffer, "PNG", transparency=0)
    data = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f'<img width="96" height="96" alt="Ícone" src="data:image/png;base64,{data}">'


def stage(graphics, build, report):
    src = graphics.resolve() / "items"
    imports = {HM: src / "icons/hm.png"}
    for key in REGIONAL:
        for folder, suffix in (("icons", ".png"), ("icon_palettes", ".pal")):
            relative = Path(folder) / (key.lower() + suffix)
            imports[ITEMS / relative] = src / relative
    paths = (*imports, TABLE, SYMBOLS, DECL)
    for relative in paths:
        path = (build / relative).resolve()
        if path.is_relative_to(GAME) or path.is_relative_to(graphics.resolve()):
            raise ValueError("Use an isolated build or staging directory")
        if path.is_relative_to(ROOT) and not path.is_relative_to(ROOT / "output"):
            raise ValueError("Only output/ can contain staged assets in this checkout")
        if (build / relative).is_symlink() or (path.exists() and path.stat().st_nlink > 1):
            raise ValueError(f"Linked output {path}")

    # Refuse other packs: silently changing a shared palette could alter dozens of icons.
    shared = {}
    for sub, pattern in (("icons", "*.png"), ("icon_palettes", "*.pal")):
        files = [p for p in (GAME / ITEMS / sub).glob(pattern) if p.name != "tm_hm.png"]
        shared[sub] = len(files)
        for p in files:
            if p.read_bytes() != (src / sub / p.name).read_bytes():
                raise ValueError(f"Shared resource differs: {p.name}. Check compatibility first.")
    base = sheet(GAME / TM)
    if sheet(src / "icons/tm.png").tobytes() != base.tobytes():
        raise ValueError("Unexpected TM artwork")
    supplied = src / "icons/hm.png"
    new = sheet(supplied)
    differences = sum(x != y for x, y in zip(base.tobytes(), new.tobytes()))
    if differences != 18:
        raise ValueError("Unexpected HM artwork")

    files = {k: (GAME / k).read_text(encoding="utf-8") for k in (TABLE, SYMBOLS, DECL)}
    result = files.copy()
    old = 'const u32 gItemIcon_TMHM[] = INCBIN_U32("graphics/items/icons/tm_hm.4bpp.lz");'
    decl = "extern const u32 gItemIcon_TMHM[];"
    if files[SYMBOLS].count(old) != 1 or files[DECL].count(decl) != 1:
        raise ValueError("Unexpected TM/HM graphics definitions")
    result[SYMBOLS] = files[SYMBOLS].replace(old, old + "\n" + old.replace("TMHM", "HM").replace("tm_hm.", "hm."))
    result[DECL] = files[DECL].replace(decl, decl + "\n" + decl.replace("TMHM", "HM"))
    rows = re.findall(r"\[(ITEM_HM0[1-8])\]\s*=\s*\{gItemIcon_TMHM,\s*gItemIconPalette_(\w+)TMHM\}", files[TABLE])
    if sorted(name for name, _ in rows) != [f"ITEM_HM{i:02}" for i in range(1, 9)]:
        raise ValueError("Expected HM01 to HM08")
    result[TABLE], count = re.subn(r"(\[ITEM_HM0[1-8]\]\s*=\s*\{)gItemIcon_TMHM,", r"\1gItemIcon_HM,", files[TABLE])
    if count != 8:
        raise ValueError("HM reference count mismatch")
    regional = []
    for key, symbol in REGIONAL.items():
        icon = sheet(src / "icons" / (key.lower() + ".png"))
        palette = src / "icon_palettes" / (key.lower() + ".pal")
        regional.append((key, preview(icon, palette)))
        for prefix, sub, extension in (("gItemIcon_", "icons", "4bpp"), ("gItemIconPalette_", "icon_palettes", "gbapal")):
            name = prefix + symbol
            path = f"graphics/items/{sub}/{key.lower()}.{extension}.lz"
            result[SYMBOLS] += f'\nconst u32 {name}[] = INCBIN_U32("{path}");\n'
            result[DECL] = result[DECL].replace(decl, decl + f"\nextern const u32 {name}[];")
        result[TABLE], n = re.subn(
            rf"(\[ITEM_{key}\]\s*=\s*\{{)gItemIcon_QuestionMark, gItemIconPalette_QuestionMark",
            rf"\1gItemIcon_{symbol}, gItemIconPalette_{symbol}", result[TABLE])
        if n != 1:
            raise ValueError(f"Expected generic fallback for {key}")
    for rel, text in result.items():
        path = build / rel
        if path.exists() and path.read_text(encoding="utf-8") not in (files[rel], text):
            raise ValueError(f"Preserving unrelated edits in {path}")
    for rel, src_path in imports.items():
        if (build / rel).exists() and (build / rel).read_bytes() != src_path.read_bytes():
            raise ValueError(f"Preserving custom artwork in {rel}")
    for rel, text in result.items():
        path = build / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    for rel, src_path in imports.items():
        (build / rel).parent.mkdir(parents=True, exist_ok=True)
        (build / rel).write_bytes(src_path.read_bytes())
    if report:
        page = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<title>G World · Itens</title><style>
body{font:17px system-ui;background:#122237;color:white;max-width:700px;margin:auto;padding:1rem}
img{image-rendering:pixelated;background:#d3e4dc}td,th{padding:.6rem 1.4rem;text-align:left}
</style><h1>Ícones dos HMs</h1><p>Prévia das folhas com a paleta de cada HM. Os TMs preservam o desenho anterior.</p>
<table><tr><th>Item</th><th>Antes</th><th>Depois</th></tr>''']
        for name, element in rows:
            palette = GAME / ITEMS / "icon_palettes" / f"{element.lower()}_tm_hm.pal"
            page.append(f'<tr><th>{name[5:]} · {element}</th><td>{preview(base,palette)}</td><td>{preview(new,palette)}</td></tr>')
        unknown = preview(sheet(GAME / ITEMS / "icons/question_mark.png"),
                          GAME / ITEMS / "icon_palettes/question_mark.pal")
        for key, rendered in regional:
            page.append(f'<tr><th>{key.replace("_", " ").title()}</th><td>{unknown}</td><td>{rendered}</td></tr>')
        page.append("</table></html>")
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text("".join(page), encoding="utf-8")
    return {**shared, "changed_hms": count, "hm_changed_pixels": differences, "regional": len(regional)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graphics", type=Path)
    parser.add_argument("build", type=Path)
    parser.add_argument("--no-preview", action="store_true")
    args = parser.parse_args()
    print(json.dumps(stage(args.graphics, args.build.resolve(),
                           None if args.no_preview else ROOT / "output/itens87.html")))
