"""Append Rustboro's apartments and school from the local reference, retaining warp IDs."""
import argparse
from pathlib import Path

from hoenn_public import install_buildings, person

BUILDINGS = (
    ('generic_building', 'apartments', ('Flat1_1F', 'Flat1_2F', 'Flat2_1F', 'Flat2_2F', 'Flat2_3F')),
    ('pokemon_school', 'school', ('PokemonSchool',)),
)
RESIDENTS = {
    'Flat1_1F': ('MAN', 9, 4, 'The lab at DEVON checks how\nclose you are to your partner.'),
    'Flat1_2F': ('WOMAN_1', 4, 6, 'In VERDANTURF, a woman can\ncheck your friendship, too.'),
    'Flat2_1F': ('OLD_MAN_1', 8, 4, 'In FALLARBOR, bring a BIG\nMUSHROOM to relearn a move.'),
    'Flat2_2F': ('YOUNGSTER', 7, 3, 'Need a new nickname? Visit\nthe NAME RATER in SLATEPORT.'),
    'Flat2_3F': ('SCIENTIST', 7, 3, 'With 510 EVs, your lead can get\nan Effort Ribbon at DEVON.'),
}
LESSONS = {
    'Quiz': 'Can EARTHQUAKE hit your own\npartner in a Double Battle?',
    'Yes': 'Right! A partner can use\nPROTECT to avoid the hit.',
    'No': 'It can! A partner with LEVITATE\ncan avoid EARTHQUAKE.',
    'Board': 'A physical move uses Attack.\nA special move uses Sp. Atk.',
    'Notes': 'A Pokémon can train up to 252\nEVs in one stat, 510 in total.',
    'Student': 'In LILYCOVE, the MOVE DELETER\ncan help you forget a move.',
}


def activities(key, area):
    name = area['name']
    lines = [name+'_MapScripts::', '\t.byte 0', '']
    if key in RESIDENTS:
        sprite,x,y,tip = RESIDENTS[key]
        area['object_events'] = [person(sprite, x, y, name+'_Resident')]
        lines.extend([name+'_Resident::', f'\tmsgbox {name}_Text_Tip, MSGBOX_NPC', '\tend', ''])
        texts = {'Tip':tip}
    else:
        area['object_events'] = [person('WOMAN_2', 8, 3, name+'_Teacher'),
                                 person('YOUNGSTER', 8, 6, name+'_Student')]
        lines.extend([name+'_Teacher::', '\tlock', '\tfaceplayer',
                      f'\tmsgbox {name}_Text_Quiz, MSGBOX_YESNO',
                      f'\tgoto_if_eq VAR_RESULT, YES, {name}_Correct',
                      f'\tmsgbox {name}_Text_No, MSGBOX_DEFAULT', '\trelease', '\tend', '',
                      name+'_Correct::', f'\tmsgbox {name}_Text_Yes, MSGBOX_DEFAULT', '\trelease', '\tend', '',
                      name+'_Student::', f'\tmsgbox {name}_Text_Student, MSGBOX_NPC', '\tend', ''])
        for lesson, spots in [('Board',[(x,2) for x in range(4,8)]), ('Notes',[(3,5)])]:
            label = name+'_'+lesson
            for x,y in spots:
                area['bg_events'].append(dict(type='sign',x=x,y=y,elevation=0,
                    player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',script=label))
            lines.extend([label+'::', f'\tmsgbox {name}_Text_{lesson}, MSGBOX_SIGN', '\tend', ''])
        texts = LESSONS
    for suffix,text in texts.items():
        caption = text.replace('\n','\\n')
        lines.extend([f'{name}_Text_{suffix}::',f'\t.string "{caption}$"',''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    args = parser.parse_args()
    install_buildings(args.game,args.source,'RustboroCity',BUILDINGS,activities)


if __name__ == '__main__':
    main()
