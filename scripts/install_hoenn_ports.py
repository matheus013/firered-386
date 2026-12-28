"""Open the two coastal terminals and Cove Lily Motel. Ferry travel uses FireRed's native cutscene."""
import argparse
from pathlib import Path

from hoenn_public import install_buildings, person


HARBOR = ('facility','harbor', ('Harbor',))
MOTEL = ('generic_building','motel', ('CoveLilyMotel_1F','CoveLilyMotel_2F'))


def activities(key, area):
    name = area['name']
    lines = [name+'_MapScripts::','\t.byte 0','']
    if key == 'Harbor':
        area['music'] = 'MUS_VERMILLION'
        origin, dest = ('SLATEPORT', 'LILYCOVE') if 'Slateport' in name else ('LILYCOVE','SLATEPORT')
        area['object_events'] = [person('SAILOR',8,10,name+'_Ferry')]
        lines.extend([name+'_Ferry::','\tlock','\tfaceplayer',
                      f'\tgoto_if_unset FLAG_SYS_GAME_CLEAR, {name}_Closed',
                      f'\tmsgbox {name}_Text_Board, MSGBOX_YESNO',
                      f'\tgoto_if_ne VAR_RESULT, YES, {name}_Stay',
                      f'\tsetvar VAR_0x8004, SEAGALLOP_{origin}',
                      f'\tsetvar VAR_0x8006, SEAGALLOP_{dest}',
                      '\tgoto EventScript_SailToDest','\tend','',
                      name+'_Closed::',f'\tmsgbox {name}_Text_Closed, MSGBOX_DEFAULT',
                      name+'_Stay::','\trelease','\tend',''])
        texts = {'Board':f'Sail to {dest} CITY?\nThe crossing is free.',
                 'Closed':'This line opens after your\nfirst Pokémon League victory.'}
    else:
        first = key.endswith('1F')
        area['object_events'] = [person('GENTLEMAN',10,3,name+'_Guest') if first else
                                 person('WOMAN_1',4,4,name+'_Guest')]
        lines.extend([name+'_Guest::', f'\tmsgbox {name}_Text_Guide, MSGBOX_NPC','\tend',''])
        # No rest or healing action, including on Hardcore saves.
        texts = {'Guide': ('All rooms are booked. The\nPokémon Center is northwest.' if first else
                           'The harbor lies southwest.\nCatch a boat to SLATEPORT!')}
    for suffix,text in texts.items():
        caption = text.replace('\n','\\n')
        lines.extend([f'{name}_Text_{suffix}::',f'\t.string "{caption}$"',''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    args = parser.parse_args()
    install_buildings(args.game,args.source,'SlateportCity',[HARBOR],activities)
    install_buildings(args.game,args.source,'LilycoveCity',[HARBOR,MOTEL],activities)


if __name__ == '__main__':
    main()
