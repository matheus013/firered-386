"""Audit the Kanto milestone and fixed encounter catalogue. Does not simulate play."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "data/maps"
MILESTONES = {
    "PalletTown_ProfessorOaksLab": ["FLAG_SYS_POKEMON_GET", "FLAG_SYS_POKEDEX_GET", "FLAG_EXP_SHARE_UNLOCKED"],
    "RocketHideout_B4F": ["giveitem ITEM_SILPH_SCOPE"],
    "PokemonTower_7F": ["FLAG_RESCUED_MR_FUJI"],
    "LavenderTown_VolunteerPokemonHouse": ["ITEM_POKE_FLUTE"],
    "SilphCo_11F": ["FLAG_GOT_MASTER_BALL_FROM_SILPH"],
    "MtEmber_RubyPath_B3F": ["FLAG_GOT_RUBY"],
    "FiveIsland_RocketWarehouse": ["giveitem ITEM_SAPPHIRE"],
    "OneIsland_PokemonCenter_1F": ["FLAG_CELIO_RUBY_INSTALLED", "FLAG_SYS_CAN_LINK_WITH_RS", "FLAG_HIDE_CERULEAN_CAVE_GUARD"],
}
GYMS = "Pewter Cerulean Vermilion Celadon Fuchsia Saffron CinnabarIsland Viridian".split()
LEGENDS = set("""ARTICUNO ZAPDOS MOLTRES MEWTWO MEW RAIKOU ENTEI SUICUNE LUGIA HO_OH CELEBI
REGIROCK REGICE REGISTEEL LATIAS LATIOS KYOGRE GROUDON RAYQUAZA JIRACHI DEOXYS""".split())


def main():
    scripts = {p.parent.name: p.read_text(encoding="utf8") for p in MAPS.glob("*/scripts.inc")}
    for number, city in enumerate(GYMS, 1):
        gym = (city if city.endswith("Island") else city+"City") + "_Gym"
        assert f"setflag FLAG_BADGE{number:02}_GET" in scripts[gym], gym
    for location, tokens in MILESTONES.items():
        for token in tokens:
            command = "setflag "+token if token.startswith("FLAG_") else token
            assert command in scripts[location], (location, command)
    assert "FlagSet(FLAG_SYS_GAME_CLEAR)" in (ROOT/"src/post_battle_event_funcs.c").read_text(encoding="utf8")
    sites = {name: set() for name in LEGENDS}
    for location, script in scripts.items():
        for name in re.findall(r"(?m)^\s*set(?:wildbattle|eventmon) SPECIES_(\w+),", script):
            if name in sites:
                sites[name].add(location)
    for name, locations in sorted(sites.items()):
        assert len(locations) == (2 if name in {"LUGIA", "HO_OH"} else 1), (name, locations)
        print(name, *sorted(locations))
    print("PASS 8 gyms, 8 story maps, League flag, 21 species and 23 fixed encounters")


if __name__ == "__main__":
    main()
