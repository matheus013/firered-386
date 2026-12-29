"""Validate encounter slots and the map routing assumptions in safari_zone.c."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
MAPS = DATA / "maps"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    groups = read(MAPS / "map_groups.json")
    johto = groups["gMapGroup_JohtoInteriors"]
    first = johto.index("Johto_SafariZone_Low_Mid")
    last = johto.index("Johto_SafariZone_Top_Right")
    habitats = {
        "MAPSEC_ROUTE_48": ["Johto_SafariZone_" + row + "_" + col
                            for row in ("Low", "Top") for col in ("Mid", "Left", "Right")],
        "MAPSEC_SAFARI_ZONE": ["Hoenn_SafariZone_" + direction for direction in
                               ("South", "Southwest", "North", "Northwest", "Northeast", "Southeast")],
        "MAPSEC_KANTO_SAFARI_ZONE": ["SafariZone_" + direction for direction in
                                     ("Center", "North", "East", "West")],
    }
    assert sorted(johto[first:last + 1]) == sorted(habitats["MAPSEC_ROUTE_48"])
    wild = read(DATA.parent / "src/data/wild_encounters.json")["wild_encounter_groups"]
    headers, = (group for group in wild if group["label"] == "gWildMonHeaders")
    counts = {field["type"]: len(field["encounter_rates"]) for field in headers["fields"]}
    slots = 0
    for section, areas in habitats.items():
        for name in areas:
            area = read(MAPS / name / "map.json")
            assert area["region_map_section"] == section, name
            active = [entry for entry in headers["encounters"]
                      if entry["map"] == area["id"] and not entry["base_label"].endswith("_LeafGreen")]
            assert len(active) == 1 and "land_mons" in active[0], name
            for field, expected in counts.items():
                if field not in active[0]:
                    continue
                table = active[0][field]
                assert table["encounter_rate"] > 0 and len(table["mons"]) == expected, (name, field)
                for mon in table["mons"]:
                    assert mon["species"] != "SPECIES_NONE" and 1 <= mon["min_level"] <= mon["max_level"] <= 100, (name, mon)
                    slots += 1
    print(f"PASS 16 Safari habitats, {slots} encounter slots")


if __name__ == "__main__":
    main()
