"""Install urban lobbies and practice rooms using the shared Hoenn interior pipeline."""
import argparse
from pathlib import Path
import struct
from hoenn_public import install_buildings, person
from install_hoenn_houses import read


TENT = [('battle_tent', 'tent', ('BattleTentLobby',))]
BUILDINGS = {
    'FallarborTown': TENT,
    'VerdanturfTown': TENT,
    'SlateportCity': TENT,
    'MauvilleCity': [('mauville_game_corner', 'arcade', ('GameCorner',))],
    'MossdeepCity': [('mossdeep_game_corner', 'minigame', ('GameCorner_1F',))],
    'SootopolisCity': [('mystery_events_house', 'mystery', ('MysteryEventsHouse_1F','MysteryEventsHouse_B1F'))]
}

QUIZ = {
    'FallarborTown_BattleTentLobby': (
        'Can EARTHQUAKE hit your partner\nin a Double Battle?', True,
        'It can hit a grounded ally.\nUse PROTECT or switch safely.'),
    'VerdanturfTown_BattleTentLobby': (
        'Does EARTHQUAKE normally hit\nFlying types?', False,
        'Flying partners normally avoid\nEARTHQUAKE. Plan your pair!'),
    'SlateportCity_BattleTentLobby': (
        'Can a partner use HELPING HAND\nto boost your next attack?', True,
        'HELPING HAND boosts the ally\'s\nattack on that same turn.'),
    'MossdeepCity_GameCorner_1F': (
        'Quick quiz! Can you surface\nfrom any underwater tile?', False,
        'Look for a spot where light\ncomes through the water.'),
    'SootopolisCity_MysteryEventsHouse_B1F': (
        'Is a POKéMON with 509 EVs\nready for the Effort Ribbon?', False,
        'You need 510 EVs. Visit DEVON\nin RUSTBORO for your ribbon.'),
}


def activities(key, area):
    name = area['name']
    lines = [name+'_MapScripts::','\t.byte 0','']
    if key == 'GameCorner':
        area['object_events'] = [person('WOMAN_1',11,2,name+'_Clerk')]
        lines += [name+'_Clerk::','\tgoto_if_questlog EventScript_ReleaseEnd',
                  '\tlock','\tfaceplayer',f'\tgoto_if_unset FLAG_GOT_COIN_CASE, {name}_Case',
                  '\tshowmoneybox 0, 0','\tshowcoinsbox 0, 5',f'\tmessage {name}_Text_Coins',
                  '\twaitmessage','\tmultichoice 13, 0, MULTICHOICE_GAME_CORNER_COIN_PURCHASE_COUNTER, FALSE',
                  '\tcopyvar VAR_0x8009, VAR_RESULT',
                  '\tgoto_if_le VAR_RESULT, 1, CeladonCity_GameCorner_EventScript_BuyCoins',
                  '\tgoto CeladonCity_GameCorner_EventScript_ClerkEnd','',
                  name+'_Case::',f'\tmsgbox {name}_Text_Case, MSGBOX_DEFAULT','\trelease','\tend','',
                  name+'_Text_Case::',r'    .string "Bring a COIN CASE from the\nrestaurant in CELADON CITY.$"','',
                  name+'_Text_Coins::',r'    .string "Welcome to the GAME CORNER!\nWould you like some coins?$"','',
                  name+'_Text_Play::',r'    .string "Play this slot machine?$"','',
                  name+'_Tables::',f'\tmsgbox {name}_Text_Tables, MSGBOX_SIGN','\tend','',
                  name+'_Text_Tables::',r'    .string "Roulette is closed. Try the\nmachines on the left.$"','',
                  name+'_Slots::','\tlockall',
                  f'\tgoto_if_unset FLAG_GOT_COIN_CASE, {name}_NeedCase',
                  f'\tmsgbox {name}_Text_Play, MSGBOX_YESNO',
                  '\tgoto_if_ne VAR_RESULT, YES, CeladonCity_GameCorner_EventScript_DontPlaySlotMachine',
                  '\tspecialvar VAR_RESULT, GetRandomSlotMachineId','\tplayslotmachine VAR_RESULT',
                  '\treleaseall','\tend','',name+'_NeedCase::',
                  f'\tmsgbox {name}_Text_Case, MSGBOX_DEFAULT','\treleaseall','\tend','']
        for event in area['bg_events']:
            action = event['script'].rsplit('_',1)[-1]
            if action.startswith('SlotMachine'):
                event['script'] = name+'_Slots'
            else:
                assert action in ('Table1','Table2')
                event['script'] = name+'_Tables'
    elif key == 'MysteryEventsHouse_1F':
        area['warp_events'][2]['elevation'] = 0
        area['object_events'] = [person('OLD_MAN_1',6,4,'Hoenn_RustboroCity_DevonCorp_2F_Effort')]
    else:
        if key == 'GameCorner_1F':
            # Emerald retains a dummy RS basement exit inside the wall.
            dummy = area['warp_events'].pop()
            assert (dummy['x'],dummy['y'],dummy['dest_map']) == (2,0,'MAP_HOENN_MOSSDEEP_CITY_GAME_CORNER_B1F')
            x,y = 5,4
        else:
            x,y = 6,5
        area['object_events'] = [person('WOMAN_1',x,y,name+'_Quiz')]
        if key == 'BattleTentLobby':
            area['object_events'].append(person('BLACK_BELT',1,5,'Hoenn_RustboroCity_DevonCorp_2F_Effort'))
        question,yes,lesson = QUIZ[name.removeprefix('Hoenn_')]
        answer = 'YES' if yes else 'NO'
        lines += [name+'_Quiz::','\tlock','\tfaceplayer',f'\tmsgbox {name}_Text_Question, MSGBOX_YESNO',
                  f'\tgoto_if_eq VAR_RESULT, {answer}, {name}_Correct','\tplayse SE_FAILURE',
                  f'\tgoto {name}_Lesson','',name+'_Correct::','\tplayse SE_SUCCESS','',
                  name+'_Lesson::',f'\tmsgbox {name}_Text_Lesson, MSGBOX_DEFAULT','\trelease','\tend','']
        for label,text in [('Question',question),('Lesson',lesson)]:
            lines += [name+'_Text_'+label+'::','\t.string "'+text.replace('\n','\\n')+'$"','']
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    args = parser.parse_args()

    def populate(key, area):
        if key == 'GameCorner':
            area['bg_events'] = read(args.source/'data/maps/MauvilleCity_GameCorner/map.json')['bg_events']
        return activities(key,area)

    for city,rooms in BUILDINGS.items():
        install_buildings(args.game,args.source,city,rooms,populate,layout_overrides={
            'MysteryEventsHouse_1F': 'LAYOUT_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_1F_STAIRS_UNBLOCKED'})

    # Emerald normally opens this stair through a temporary event. Use the
    # matching unlocked stair on both floors to keep the return path open.
    layouts = args.game/'data/layouts'
    top = (layouts/'Hoenn_SootopolisCity_MysteryEventsHouse_1F_StairsUnblocked/map.bin').read_bytes()
    bottom = layouts/'Hoenn_SootopolisCity_MysteryEventsHouse_B1F/map.bin'
    blocks = bytearray(bottom.read_bytes())
    stair, = struct.unpack_from('<H',top,2*(11+3))
    struct.pack_into('<H',blocks,2*(12+3),stair)
    bottom.write_bytes(blocks)


if __name__ == '__main__':
    main()
