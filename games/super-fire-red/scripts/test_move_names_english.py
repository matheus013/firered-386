"""Verify the English move table survives PT-BR lookup, even after StringCopy."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def main():
    constants = read("include/constants/moves.h")
    count = int(re.search(r"#define MOVES_COUNT\s+(\d+)", constants)[1])
    limit = int(re.search(r"#define MOVE_NAME_LENGTH\s+(\d+)", read("include/constants/global.h"))[1])
    ids = {key: int(i) for key, i in re.findall(r"^#define (MOVE_\w+)\s+(\d+)$", constants, re.M)}
    names = re.findall(r'\[(MOVE_\w+)\]\s*=\s*_\("([^"]*)"\)', read("src/data/text/move_names.h"))
    if len(names) != count or sorted(ids[key] for key, _ in names) != list(range(count)):
        raise SystemExit("Incomplete or duplicate move IDs")

    # Compare the encoded keys used by L10n_GetText, not just JSON spellings.
    chars = {ch: int(value, 16) for ch, value in
             re.findall(r"^'(.)'\s*=\s*([A-F0-9]{2})\b", read("charmap.txt"), re.M)}
    locale = read("src/data/localization_ptbr.h")
    entries = {(lang, idx): bytes(map(int, data.split(","))) for lang, idx, data in
               re.findall(r"sLocale(En|Pt)(\d+)\[\] = \{([\d,]+)\};", locale)}
    keys = re.findall(r"sLocaleEn(\d+),sLocalePt(\d+)", locale)
    if not keys or len(keys) * 2 != len(entries):
        raise SystemExit("Missing or incomplete locale lookup table")
    changed = {entries["En", en] for en, pt in keys if entries["En", en] != entries["Pt", pt]}
    errors = []
    for key, name in names:
        if key == "MOVE_NONE":
            continue
        if not re.fullmatch(r"[A-Z0-9 .-]+", name) or len(name) > limit:
            errors.append(f"{key} invalid English label {name!r}")
        elif bytes(chars[c] for c in name) + b"\xff" in changed:
            errors.append(f"{key} PT-BR overrides {name!r}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"PASS {count - 1} move labels identical in EN and PT-BR against {len(keys)} locale entries")


if __name__ == "__main__":
    main()
