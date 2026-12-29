"""Check the three regions' leader events and shared Indigo/Hoenn League records."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "data/maps"


def script(location):
    return (MAPS / location / "scripts.inc").read_text(encoding="utf8")


def checks(source):
    return re.findall(r"goto_if_not_defeated (TRAINER_\w+), (\w+)", source)


def main():
    for number, leader in enumerate("BROCK MISTY LT_SURGE ERIKA KOGA SABRINA BLAINE GIOVANNI".split(), 1):
        sources = [p.read_text(encoding="utf8") for p in MAPS.glob("*_Gym/scripts.inc")
                   if not p.parent.name.startswith(("Hoenn_", "Johto_"))]
        gym, = [s for s in sources if f"TRAINER_LEADER_{leader}," in s]
        assert f"setflag FLAG_BADGE{number:02}_GET" in gym, leader
    for name in ("Lorelei", "Bruno", "Agatha", "Lance"):
        room = script(f"PokemonLeague_{name}sRoom")
        for suffix in ("", "_2"):
            assert f"trainerbattle_no_intro TRAINER_ELITE_FOUR_{name.upper()}{suffix}," in room
    champion = script("PokemonLeague_ChampionsRoom")
    for starter in ("BULBASAUR", "CHARMANDER", "SQUIRTLE"):
        for mode in ("FIRST", "REMATCH"):
            assert f"trainerbattle_no_intro TRAINER_CHAMPION_{mode}_{starter}," in champion
    assert "call JohtoLeague_Record" in script("PokemonLeague_HallOfFame")

    route = script("Johto_ReceptionGate")
    book = script("Hoenn_EverGrandeCity_HallOfFame")
    desk = script("Hoenn_EverGrandeCity_PokemonLeague_1F")
    assert checks(book) == checks(desk) and len(checks(book)) == 13
    assert "setvar VAR_HOENN_STORY, 18" in book and "setvar VAR_HOENN_STORY" not in desk
    assert "setvar VAR_JOHTO_STORY, 4" in route
    invite = script("Hoenn_RustboroCity_Gym").split("HoennGym_CheckEight::")[1]
    assert checks(invite) == [(name, "EventScript_Return") for name, _ in checks(book)[:8]]
    assert invite.index("msgbox HoennGym_Eight") > invite.rindex("goto_if_not_defeated")
    assert "You are the champion" not in script("Hoenn_EverGrandeCity_ChampionsRoom")
    assert "goto_if_ge VAR_0x40F8, 3, Jasmine_Healthy" in script("Johto_OlivineCity_Gym")
    for trainer, label in checks(desk):
        assert f"\n{label}:" in book, trainer
    for room in ("Sidneys", "Phoebes", "Glacias", "Drakes", "Champions"):
        battle = script(f"Hoenn_EverGrandeCity_{room}Room")
        trainer = re.search(r"trainerbattle_double (TRAINER_\w+),", battle)[1]
        assert (trainer, "LeagueBook_Missing") in checks(book)

    locale = json.loads((ROOT / "hack-data/localization/region_pilot_ptbr.json").read_text(encoding="utf8"))
    lines = set()
    for region, gate in (("Johto", route), ("Hoenn", book)):
        trainers = set()
        for path in MAPS.glob(f"{region}_*_Gym*/scripts.inc"):
            source = script(path.parent.name)
            for match in re.finditer(r"trainerbattle_double (TRAINER_\w+), (\w+), (\w+), \w+, (\w+)_Won", source):
                trainer, intro, loss, leader = match.groups()
                trainers.add(trainer)
                assert f"goto_if_defeated {trainer}, {leader}_After" in source
                after = re.search(rf"{leader}_After::?\s+(?:goto_if_ge [^\n]+\s+)?msgbox (\w+),", source)[1]
                won = re.search(rf"{leader}_Won::?\s+msgbox (\w+),", source)[1]
                assert after != won
                if region == "Hoenn":
                    victory = source.split(leader + "_Won:")[1].split("releaseall")[0]
                    assert "call HoennGym_CheckEight" in victory and "Show your eight wins" not in source
                for label in (intro, loss, after):
                    text = re.search(rf'{label}::\s+\.string "([^"]+)\$"', source)[1].replace("\\n", "\n")
                    assert text not in lines and locale.get(text), label
                    lines.add(text)
        assert len(trainers) == 8 and trainers == {name for name, _ in checks(gate)[:8]}
    assert len(lines) == 48 and len({locale[line] for line in lines}) == 48
    print("PASS 24 gyms, 48 unique bilingual lines, Indigo first/rematch, Johto record and 13 Hoenn checks")


if __name__ == "__main__":
    main()
