"""Install Lavaridge Herb Shop and the Slateport fan club and shipyard."""
import argparse
from pathlib import Path

from hoenn_public import install_buildings, person

LAVARIDGE = [('shop','herbalist',('HerbShop',))]
SLATEPORT = [('pokemon_fan_club','fanclub',('PokemonFanClub',)),
             ('facility','shipyard',('SternsShipyard_1F','SternsShipyard_2F'))]

HERBS = ('ENERGY_POWDER','ENERGY_ROOT','HEAL_POWDER','REVIVAL_HERB')
TIPS = {
    'HerbShop': [('Warning','OLD_MAN_1',7,5,'Bitter herbs lower friendship.\nTry a POTION instead.')],
    'PokemonFanClub': [
        ('Rater','WOMAN_1',6,2,None),
        ('Chair','GENTLEMAN',6,5,None),
        ('Neighbor','MAN',11,4,'Our NAME RATER lives north\nof the club, west of the Center.'),
    ],
    'SternsShipyard_1F': [
        ('Builder','SAILOR',5,5,'For DEWFORD, surf west along\nROUTE 109 and ROUTE 108.'),
        ('Engineer','SCIENTIST',10,7,'The OCEANIC MUSEUM has a\nmodel of our submarine.'),
    ],
    'SternsShipyard_2F': [
        ('Navigator','SCIENTIST',8,4,'SEAFLOOR CAVERN is below\nROUTE 128. Dive to find it.'),
        ('Pilot','SAILOR',0,9,'Heading for SOOTOPOLIS?\nDive at the ring on ROUTE 126.'),
    ],
}


def activities(key, area):
    name = area['name']
    lines = [name+'_MapScripts::','\t.byte 0','']
    texts = {}
    if key == 'HerbShop':
        area['music'] = 'MUS_CELADON'
        area['object_events'].append(person('CLERK',3,2,name+'_Herbalist'))
        lines.extend([name+'_Herbalist::','\tgoto_if_questlog EventScript_ReleaseEnd','\tlock',
                      '\tfaceplayer','\tmessage Text_MayIHelpYou','\twaitmessage',
                      f'\tpokemart {name}_Items','\tmsgbox Text_PleaseComeAgain',
                      '\trelease','\tend','','\t.align 2',name+'_Items::'])
        lines.extend('\t.2byte ITEM_'+item for item in HERBS)
        lines.extend(['\t.2byte ITEM_NONE',''])
    elif key == 'PokemonFanClub':
        lines.extend([name+'_Chair::','\tlock','\tfaceplayer',
                      '\tspecialvar VAR_RESULT, LeadMonHasEffortRibbon',
                      f'\tgoto_if_eq VAR_RESULT, TRUE, {name}_Celebrate',
                      f'\tmsgbox {name}_Text_Invite, MSGBOX_DEFAULT','\trelease','\tend','',
                      name+'_Celebrate::',f'\tmsgbox {name}_Text_Celebrate, MSGBOX_DEFAULT',
                      '\trelease','\tend',''])
        texts['Invite'] = 'Bring your lead here after it\nearns a ribbon at DEVON!'
        texts['Celebrate'] = 'An Effort Ribbon! Everyone,\ncheer for our guest!'
    else:
        area['music'] = 'MUS_VERMILLION'
    for role,sprite,x,y,tip in TIPS[key]:
        script = 'Hoenn_RustboroCity_DevonCorp_2F_Friendship' if role == 'Rater' else name+'_'+role
        area['object_events'].append(person(sprite,x,y,script))
        if tip:
            texts[role] = tip
            lines.append(script+'::')
            if key == 'SternsShipyard_1F' and role == 'Engineer':
                lines.extend(['\tgoto_if_eq VAR_HOENN_STORY, 5, Hoenn_Beacon_Trace',
                              '\tgoto_if_eq VAR_HOENN_STORY, 6, Hoenn_Beacon_Clue'])
            if key == 'SternsShipyard_2F' and role == 'Navigator':
                lines.append('\tgoto_if_eq VAR_HOENN_STORY, 6, Hoenn_Beacon_Check')
            lines.extend([f'\tmsgbox {name}_Text_{role}, MSGBOX_NPC','\tend',''])
    for suffix,text in texts.items():
        caption = text.replace('\n','\\n')
        lines.extend([f'{name}_Text_{suffix}::',f'\t.string "{caption}$"',''])
    if key == 'SternsShipyard_1F':
        lines.append(r"""Hoenn_Beacon_Trace::
	setvar VAR_HOENN_STORY, 6
Hoenn_Beacon_Clue::
	msgbox Hoenn_Beacon_Text_Trace, MSGBOX_NPC
	end

Hoenn_Beacon_Text_Trace::
	.string "Two flashes? TEAM AQUA set up\na decoy that flashes three!\pWarn our navigator upstairs.\nHe is by the east wall.$"
""")
    if key == 'SternsShipyard_2F':
        lines.append(r"""Hoenn_Beacon_Check::
	lock
	faceplayer
	msgbox Hoenn_Beacon_Text_Check, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Hoenn_Beacon_Retry
	additem ITEM_DIVE_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Beacon_Full
	setvar VAR_HOENN_STORY, 7
	msgbox Hoenn_Beacon_Text_Clear, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Retry::
	msgbox Hoenn_Beacon_Text_Retry, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Full::
	msgbox Hoenn_Beacon_Text_Full, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Text_Check::
	.string "I see three flashes. Should I\nguide the ships that way?$"

Hoenn_Beacon_Text_Clear::
	.string "We followed the double flash!\nAll ships are safe.\pTake these 3 DIVE BALLS for\nsaving our crews!$"

Hoenn_Beacon_Text_Retry::
	.string "But that leads to the rocks!\nCheck with our engineer on 1F.$"

Hoenn_Beacon_Text_Full::
	.string "Make room for 3 DIVE BALLS.\nThen confirm the signal again.$"
""")
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    args = parser.parse_args()
    install_buildings(args.game,args.source,'LavaridgeTown',LAVARIDGE,activities)
    install_buildings(args.game,args.source,'SlateportCity',SLATEPORT,activities)


if __name__ == '__main__':
    main()
