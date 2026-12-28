"""Link Goldenrod station and Saffron's north gate after the first Johto visit."""
import argparse
import json
from pathlib import Path

from region_groups import JOHTO_ROOMS, register_map

NAME = "Johto_GoldenrodCity_TrainStation"
PT = {
    NAME+"_Text_Platform": "Trem grátis para o portão\nnorte de SAFFRON. Embarcar?",
    NAME+"_Text_Return": "Trem grátis para GOLDENROD.\nQuer embarcar?",
    NAME+"_Text_League": "O trem é gratuito para quem\nvenceu a LIGA POKÉMON.",
    NAME+"_Text_Visit": "Visite GOLDENROD primeiro.\nSaia de VERMILION de barco.",
    NAME+"_Text_Ferry": "Vai para KANTO? Pegue o barco\nem NEW BARK até VERMILION.",
}
SCRIPT = rf"""{NAME}_MapScripts::
	.byte 0

{NAME}_Platform::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox {NAME}_Text_Platform, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, {NAME}_Cancel
	call {NAME}_Depart
	warp MAP_ROUTE5_SOUTH_ENTRANCE, 4, 7
	waitstate
	release
	end

{NAME}_Saffron::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, {NAME}_League
	goto_if_unset FLAG_WORLD_MAP_GOLDENROD_CITY, {NAME}_Visit
	msgbox {NAME}_Text_Return, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, {NAME}_Cancel
	call {NAME}_Depart
	warp MAP_JOHTO_GOLDENROD_CITY_TRAIN_STATION, 7, 3
	waitstate
	release
	end

{NAME}_Depart:
	closemessage
	playse SE_DING_DONG
	waitse
	playse SE_SLIDING_DOOR
	waitse
	fadescreen FADE_TO_BLACK
	playse SE_TRUCK_MOVE
	delay 55
	playse SE_TRUCK_STOP
	waitse
	return

{NAME}_League:
	msgbox {NAME}_Text_League, MSGBOX_DEFAULT
	goto {NAME}_Cancel

{NAME}_Visit:
	msgbox {NAME}_Text_Visit, MSGBOX_DEFAULT

{NAME}_Cancel:
	release
	end

{NAME}_Ferry::
	msgbox {NAME}_Text_Ferry, MSGBOX_NPC
	end

{NAME}_Text_Platform::
	.string "Free train to SAFFRON's north\ngate. Would you like to board?$"

{NAME}_Text_Return::
	.string "Free train to GOLDENROD.\nWould you like to board?$"

{NAME}_Text_League::
	.string "Free rail service for POKéMON\nLEAGUE CHAMPIONS only.$"

{NAME}_Text_Visit::
	.string "Visit GOLDENROD first. Sail\nfrom VERMILION to NEW BARK.$"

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
    # The south side of the checkpoint remains accessible from Saffron.
    gate_file = maps/"Route5_SouthEntrance/map.json"
    gate = json.loads(gate_file.read_bytes())
    conductor = dict(guard, graphics_id="OBJ_EVENT_GFX_GENTLEMAN", x=5, y=7,
                     elevation=3, movement_type="MOVEMENT_TYPE_FACE_LEFT", script=NAME+"_Saffron")
    if conductor not in gate["object_events"]:
        if any((o["x"], o["y"]) == (5, 7) or o["script"] == conductor["script"]
               for o in gate["object_events"]):
            raise ValueError("Saffron ticket clerk conflict")
        gate["object_events"].append(conductor)
        save(gate_file, gate)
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
