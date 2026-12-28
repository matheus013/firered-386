"""Hoenn Cycling Road, Mauville, Lilycove and roadside amenities."""
import argparse
from pathlib import Path
from hoenn_public import connect_shared_house, install_buildings, person

BUILDINGS = {
    'MauvilleCity': [('bike_shop','cycles',('BikeShop',))],
    'Route110': [('shop','cycling',('SeasideCyclingRoadNorthEntrance','SeasideCyclingRoadSouthEntrance'))],
    'Route109': [('seashore_house','seashore',('SeashoreHouse',))],
    'LilycoveCity': [('contest','contest',('ContestLobby','ContestHall'))],
}
HOUSES = [('Route111','OldLadysRestStop'),('Route111','WinstrateFamilysHouse'),('Route113','GlassWorkshop')]
PEOPLE = {
    'BikeShop': ('MAN',2,5),
    'SeasideCyclingRoadNorthEntrance': ('WOMAN_1',7,2),
    'SeasideCyclingRoadSouthEntrance': ('WOMAN_2',7,2),
    'SeashoreHouse': ('SAILOR',6,2),
    'OldLadysRestStop': ('OLD_WOMAN',6,3),
    'WinstrateFamilysHouse': ('LASS',7,5),
    'GlassWorkshop': ('MAN',2,3),
    'ContestLobby': ('WOMAN_1',14,2),
    'ContestHall': ('WOMAN_2',25,29),
}
SHOPS = {
    'SeashoreHouse': ('FRESH_WATER','SODA_POP','LEMONADE'),
    'GlassWorkshop': ('BLUE_FLUTE','YELLOW_FLUTE','RED_FLUTE','BLACK_FLUTE','WHITE_FLUTE'),
}
GUIDES = {
    'SeasideCyclingRoadNorthEntrance': 'MAUVILLE is north. For a bike,\ntry the shop northeast of the MART.',
    'SeasideCyclingRoadSouthEntrance': 'Head south to SLATEPORT.\nThe harbor is in the northeast.',
    'OldLadysRestStop': 'Need a place to heal? Go west\nto the Center in LAVARIDGE.',
    'WinstrateFamilysHouse': 'We train together. After a win,\ncheck your team at the Center.',
    'ContestLobby': 'No contests today. Both doors\nlead to the rehearsal hall.',
    'BikeShop': 'Bring a BIKE VOUCHER from the\nfan club in VERMILION CITY.',
}


def activities(key,area):
    name = area['name']
    lines = [name+'_MapScripts::','\t.byte 0','']
    area['object_events'] = [person(*PEOPLE[key],name+'_Talk')]
    if key == 'ContestHall':
        area['object_events'][0]['script'] = 'Hoenn_RustboroCity_DevonCorp_2F_Friendship'
        return '\n'.join(lines)
    lines += [name+'_Talk::','\tgoto_if_questlog EventScript_ReleaseEnd']
    if key == 'BikeShop':
        lines += ['\tgoto_if_set FLAG_GOT_BICYCLE, CeruleanCity_BikeShop_EventScript_Clerk',
                  '\tcheckitem ITEM_BICYCLE',
                  f'\tgoto_if_eq VAR_RESULT, TRUE, {name}_Owned',
                  '\tcheckitem ITEM_BIKE_VOUCHER',
                  f'\tgoto_if_eq VAR_RESULT, FALSE, {name}_Guide',
                  f'\tgoto_if_unset FLAG_GOT_BIKE_VOUCHER, {name}_Guide',
                  '\tcheckitemspace ITEM_BICYCLE',
                  '\tgoto_if_eq VAR_RESULT, TRUE, CeruleanCity_BikeShop_EventScript_Clerk',
                  '\tlock','\tfaceplayer','\tgoto CeruleanCity_BikeShop_EventScript_NoRoomForBicycle','',
                  name+'_Owned::','\tlock','\tfaceplayer','\tgoto CeruleanCity_BikeShop_EventScript_AlreadyGotBicycle','',
                  name+'_Guide::']
    if key in SHOPS:
        lines += ['\tlock','\tfaceplayer','\tmessage Text_MayIHelpYou','\twaitmessage',
                  f'\tpokemart {name}_Items','\tmsgbox Text_PleaseComeAgain','\trelease','\tend',
                  '','\t.align 2',name+'_Items::']
        lines += ['\t.2byte ITEM_'+i for i in SHOPS[key]]+['\t.2byte ITEM_NONE']
    else:
        caption = GUIDES[key].replace('\n','\\n')
        lines += [f'\tmsgbox {name}_Text_Guide, MSGBOX_NPC','\tend','',name+'_Text_Guide::',
                  f'\t.string "{caption}$"']
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    args = parser.parse_args()
    for city,rooms in BUILDINGS.items():
        install_buildings(args.game,args.source,city,rooms,activities)
    for city,key in HOUSES:
        connect_shared_house(args.game,args.source,city,key,activities)


if __name__ == '__main__':
    main()
