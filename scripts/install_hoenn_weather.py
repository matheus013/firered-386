"""Install Route 119's Weather Institute and connect the existing shared house layout."""
import argparse
from pathlib import Path
from hoenn_public import install_buildings, person, connect_shared_house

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    args = parser.parse_args()
    install_buildings(args.game,args.source,'Route119',[LAB],activities)
    connect_shared_house(args.game,args.source,'Route119','House',activities)


if __name__ == '__main__':
    main()
