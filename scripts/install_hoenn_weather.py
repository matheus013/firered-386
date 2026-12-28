"""Install Route 119's Weather Institute and connect the existing shared house layout."""
import argparse
from pathlib import Path
from hoenn_public import install_buildings, person
from install_hoenn_houses import GROUP, read, write

LAB = ('lab','weather', ('WeatherInstitute_1F','WeatherInstitute_2F'))
TMS = ('TM18_RAIN_DANCE','TM11_SUNNY_DAY','TM07_HAIL','TM37_SANDSTORM')


def activities(key, area):
    name = area['name']
    lines = [name+'_MapScripts::','\t.byte 0','']
    if key.endswith('2F'):
        area['object_events'] = [person('SCIENTIST',16,6,name+'_Shop')]
        lines += [name+'_Shop::','\tgoto_if_questlog EventScript_ReleaseEnd','\tlock','\tfaceplayer',
                  f'\tmessage {name}_Text_Welcome','\twaitmessage',f'\tpokemart {name}_Items',
                  '\tmsgbox Text_PleaseComeAgain','\trelease','\tend','','\t.align 2',name+'_Items::']
        lines += ['\t.2byte ITEM_'+tm for tm in TMS]+['\t.2byte ITEM_NONE','']
        texts = {'Welcome':'Our TMs let you change the\nweather in battle. Take a look!'}
    elif key.endswith('1F'):
        area['object_events'] = [person('SCIENTIST_F',5,4,name+'_Advice')]
        lines += [name+'_Advice::','\tcheckpartymove MOVE_SURF',
                  f'\tgoto_if_eq VAR_RESULT, PARTY_SIZE, {name}_Guide',
                  f'\tmsgbox {name}_Text_Rain, MSGBOX_NPC','\tend','',name+'_Guide::',
                  f'\tmsgbox {name}_Text_Guide, MSGBOX_NPC','\tend','']
        texts = {'Guide':'Looking for weather TMs?\nTry the lab upstairs.',
                 'Rain':'Rain makes SURF stronger.\nGet RAIN DANCE upstairs!'}
    else:
        area['object_events'] = [person('WOMAN_1',7,2,name+'_Advice')]
        lines += [name+'_Advice::',f'\tmsgbox {name}_Text_Trail, MSGBOX_NPC','\tend','']
        texts = {'Trail':'Head north past the Weather\nInstitute, then east to FORTREE.'}
    for label,text in texts.items():
        caption = text.replace('\n','\\n')
        lines += [name+'_Text_'+label+'::', f'\t.string "{caption}$"','']
    return '\n'.join(lines)


def connect_house(game,source):
    data = game/'data'
    house = read(source/'data/maps/Route119_House/map.json')
    town = read(data/'maps/Hoenn_Route119/map.json')
    ref = read(source/'data/maps/Route119/map.json')
    layout = house['layout'].replace('LAYOUT_', 'LAYOUT_HOENN_',1)
    assert any(l.get('id')==layout for l in read(data/'layouts/layouts.json')['layouts'])
    door, = [w for w in ref['warp_events'] if w['dest_map']==house['id']]
    name = 'Hoenn_'+house['name']
    mid = house['id'].replace('MAP_','MAP_HOENN_',1)
    entry = dict(door,dest_map=mid)
    if entry not in town['warp_events']:
        if any((w['x'],w['y'])==(entry['x'],entry['y']) for w in town['warp_events']):
            raise ValueError('Route 119 house entrance occupied')
        town['warp_events'].append(entry)
    slot = str(town['warp_events'].index(entry))
    area = dict(house,name=name,id=mid,layout=layout,music='MUS_PALLET',weather='WEATHER_NONE',
                battle_scene='MAP_BATTLE_SCENE_NORMAL',floor_number=0,coord_events=[],bg_events=[],
                warp_events=[dict(w,dest_map=town['id'],dest_warp_id=slot) for w in house['warp_events']])
    folder = data/'maps'/name
    content = activities('House',area)
    write(folder/'map.json',area)
    (folder/'scripts.inc').write_bytes(content.encode())
    write(data/'maps/Hoenn_Route119/map.json',town)
    groups = read(data/'maps/map_groups.json')
    if name not in groups[GROUP]:
        groups[GROUP].append(name)
        write(data/'maps/map_groups.json',groups)
    p = data/'event_scripts.s'
    scripts = p.read_text(encoding='utf8')
    include = f'\t.include "data/maps/{name}/scripts.inc"\n'
    if include not in scripts:
        anchor = [line for line in scripts.splitlines(True) if 'data/maps/Hoenn_' in line][-1]
        p.write_bytes(scripts.replace(anchor,anchor+include,1).encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    args = parser.parse_args()
    install_buildings(args.game,args.source,'Route119',[LAB],activities)
    connect_house(args.game,args.source)


if __name__ == '__main__':
    main()
