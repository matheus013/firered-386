"""Install the four-floor Trainer Hill challenge behind the Route 40 gate."""
from pathlib import Path
import json
import struct

from install_johto_routes import install_maps, reception_tiles, save, write, RULES
from region_groups import JOHTO_ROOMS

HILL = 'TrainerHill_'
GATE = 'Johto_Gate_Route40_TrainerHill_Courtyard'
SETS = {
    'gTileset_Building_TrainerHill': ('JohtoHall', 'primary/building_Trainerhill', 'primary/johto_hill_hall', 'NULL'),
    'gTileset_TrainerHill': ('JohtoHill', 'secondary/trainer_hill', 'secondary/johto_hill', 'NULL'),
}


def install(game=Path('games/super-fire-red'), source=Path('../map-references/HNS_modern')):
    maps = game/'data/maps'
    for spec in SETS.values():
        reception_tiles(source, game, spec)
    headers = game/'src/data/tilesets/headers.h'
    text = headers.read_text(encoding='utf-8')
    text = text.replace('.palettes = gTilesetPalettes_JohtoHall,', '.palettes = gTilesetPalettes_JohtoHill,')
    i = text.index('const struct Tileset gTileset_JohtoHall =')
    write(headers, text[:i] + text[i:].replace('.isSecondary = TRUE', '.isSecondary = FALSE', 1)
          if '.isSecondary = TRUE' in text[i:text.index('};', i)] else text)
    rooms = tuple(HILL+n for n in ('Entrance', '1F', '2F', '3F', '4F', 'Roof'))
    # Stair arrivals must stay on the arrival tile, without an automatic step.
    attrs = game/'data/tilesets/secondary/johto_hill/metatile_attributes.bin'
    if attrs.exists():
        attrs.write_bytes(bytes(len(attrs.read_bytes())))
    install_maps(source, game, rooms, (), SETS, JOHTO_ROOMS, 'MAPSEC_ROUTE_40',
                 {**RULES, 'MB_NON_ANIMATED_DOOR': (0x61, 'Stairs'), 'MB_TRAINER_HILL_TIMER': (0, 'No timer')})
    gate = maps/GATE/'map.json'
    door = json.loads(gate.read_bytes())
    guide = door['object_events'][0]
    # Keep the original save slot. The gate transition moves the attendant aside.
    door['warp_events'] = door['warp_events'][:1] + [
        dict(x=7, y=1, elevation=0, dest_map='MAP_JOHTO_TRAINER_HILL_ENTRANCE', dest_warp_id='1')]
    save(gate, door)
    for i, room in enumerate(rooms):
        path = maps/('Johto_'+room)/'map.json'
        data = json.loads(path.read_bytes())
        data['music'] = 'MUS_GYM'
        if i == 0:
            data['warp_events'] = data['warp_events'][:1] + [
                dict(x=9, y=16, elevation=0, dest_map=door['id'], dest_warp_id='1')]
            # Narrow the original double exit to match the single gate.
            blocks = game/'data/layouts'/('Johto_'+room)/'map.bin'
            raw = bytearray(blocks.read_bytes())
            struct.pack_into('<H', raw, (16*19+10)*2, 0x789)
            blocks.write_bytes(raw)
        else:
            data['object_events'] = [dict(guide, graphics_id='OBJ_EVENT_GFX_COOLTRAINER_M',
                                          x=12, y=2 if i < 5 else 7,
                                          script='Hill_Floor'+str(i) if i < 5 else 'Hill_Prize',
                                          flag='FLAG_TEMP_1' if i < 5 else '0')]
        save(path, data)


if __name__ == '__main__':
    install()
