"""Install the Goldenrod ticket hall without opening a shortcut to Saffron."""
import argparse
import json
from pathlib import Path

from region_groups import JOHTO_ROOMS, register_map

NAME = "Johto_GoldenrodCity_TrainStation"
PT = {
    NAME+"_Text_Platform": "Trem para SAFFRON suspenso.\nA plataforma está fechada.",
    NAME+"_Text_Ferry": "Vai para KANTO? Pegue o barco\nem NEW BARK até VERMILION.",
}
SCRIPT = rf"""{NAME}_MapScripts::
	.byte 0

{NAME}_Platform::
	msgbox {NAME}_Text_Platform, MSGBOX_NPC
	end

{NAME}_Ferry::
	msgbox {NAME}_Text_Ferry, MSGBOX_NPC
	end

{NAME}_Text_Platform::
	.string "No trains to SAFFRON today.\nThe platform is closed.$"

{NAME}_Text_Ferry::
	.string "Going to KANTO? The ferry from\nNEW BARK sails to VERMILION.$"
"""


def save(path, obj):
    path.write_bytes((json.dumps(obj, indent=2)+"\n").encode())


def install(game):
    maps = game/"data/maps"
    exterior = maps/"Johto_GoldenrodCity/map.json"
    city = json.loads(exterior.read_bytes())
    station = json.loads((maps/"Johto_Gate_GoldenrodCity_Route35/map.json").read_bytes())
    groups = json.loads((maps/"map_groups.json").read_bytes())
    register_map(groups, JOHTO_ROOMS, NAME)
    station.update(id=city["id"]+"_TRAIN_STATION", name=NAME, music=city["music"],
                   region_map_section=city["region_map_section"], allow_cycling=False)
    door = dict(x=24, y=21, elevation=0, dest_map=station["id"], dest_warp_id="0")
    doors = city["warp_events"]
    if door not in doors:
        if any(w["dest_map"] == station["id"] or (w["x"], w["y"]) == (24,21) for w in doors):
            raise ValueError("Goldenrod station door conflict")
        doors.append(door)
    station["warp_events"] = [dict(x=7,y=9,elevation=0,dest_map=city["id"],
                                   dest_warp_id=str(doors.index(door)))]
    guard, clerk = station["object_events"]
    guard.update(graphics_id="OBJ_EVENT_GFX_POLICEMAN", x=7, y=2,
                 movement_type="MOVEMENT_TYPE_FACE_DOWN", script=NAME+"_Platform")
    clerk.update(graphics_id="OBJ_EVENT_GFX_GENTLEMAN", x=9, y=4,
                 movement_type="MOVEMENT_TYPE_FACE_LEFT", script=NAME+"_Ferry")
    events = maps.parent/"event_scripts.s"
    body = events.read_text(encoding="utf8")
    include = f'\t.include "data/maps/{NAME}/scripts.inc"\n'
    if include not in body:
        anchor = [line for line in body.splitlines(True) if "data/maps/Johto_" in line][-1]
        events.write_bytes(body.replace(anchor, anchor+include, 1).encode())
    (maps/NAME).mkdir(exist_ok=True)
    (maps/NAME/"scripts.inc").write_bytes(SCRIPT.encode())
    save(maps/NAME/"map.json", station)
    save(maps/"map_groups.json", groups)
    save(exterior, city)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, default=Path("games/super-fire-red"))
    install(parser.parse_args().game)
