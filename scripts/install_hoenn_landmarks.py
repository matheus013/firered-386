"""Install public buildings from a local Emerald tree, preserving existing map indices."""
import argparse
if __package__:
    from .region_groups import register_map
else:
    from region_groups import register_map
from pathlib import Path
import re
import struct
from install_hoenn_houses import GROUP, BEHAVIORS, install_tiles, read, write, words

BUILDINGS = (
    ('RustboroCity_DevonCorp', 3, 'facility', 'devon'),
    ('SlateportCity_OceanicMuseum', 2, 'oceanic_museum', 'oceanic_museum'),
    ('LilycoveCity_LilycoveMuseum', 2, 'lilycove_museum', 'lilycove_museum'),
    ('LilycoveCity_DepartmentStore', 5, 'shop', 'department_store'),
)
RULES = dict(BEHAVIORS, MB_NON_ANIMATED_DOOR=0x60, MB_BLUEPRINT=0x93,
             MB_TRASH_CAN=0x9A, MB_SHOP_SHELF=0x82, MB_ANIMATED_DOOR=0)


EXHIBITS = {
    "WhirlpoolExperiment": "A swirl of foam traces the\ncurrent around a reef.",
    "WaterfallExperiment": "A tiny waterfall. A label marks\nthe climb to EVER GRANDE.",
    "OceanSoilDisplay": "This strip of volcanic rock\ncame from ROUTE 126.",
    "BeachSandDisplay": "Under a lens, the white grains\nlook like broken shells.",
    "OceanicMinifact1": "At sea, look for dark water.\nSome patches lead below.",
    "OceanicMinifact2": "While surfing on a dive spot,\npress A to go underwater.",
    "OceanicMinifact3": "Underwater, press B to rise\nat a surface opening.",
    "FossilDisplay": "A fossil rests in gray stone.\nIts spiral winds to the left.",
    "DepthMeasuringMachine": "The gauge drops sharply near\nthe ring on ROUTE 126.",
    "WaterQualitySample1": "A sample from DEWFORD.\nTiny flecks of sand settle.",
    "WaterQualitySample2": "A sample from SLATEPORT.\nSeaweed clings to the glass.",
    "SubmersibleReplica": "A tiny lamp lights the path\nto a submerged cave.",
    "SubmarineReplica": "The model dives at ROUTE 128\nnear SEAFLOOR CAVERN.",
    "SSTidalReplica": "Red thread links DEWFORD\nand SLATEPORT by sea.",
    "SSAnneReplica": "A model ship from KANTO.\nIts home port is VERMILION.",
    "SurfaceSeawaterDisplay": "The top tank glows blue.\nLight ripples across the lid.",
    "DeepSeawaterDisplay": "A diagram shows how to rise.\nPress B at an opening.",
    "HoennModel": "Find SOOTOPOLIS inside\nthe ring on ROUTE 126.",
    "PressureExperiment": "A glass bell sinks. The air\nbubble inside shrinks.",
    "FantasyPainting": "A tower rises from the sea.\nA green ribbon circles it.",
    "BerryPainting": "A bowl of berries. One has\na tiny bite missing.",
    "OldPainting": "The harbor at dawn. Two\nboats wait for the tide.",
    "WomanPainting": "A painter studies the waves.\nHer canvas is still blank.",
    "BirdSculpture": "The wings are polished brass.\nThey mirror the gallery.",
    "GrassPokemonPainting": "A pair of eyes peeks out\nfrom the painted grass.",
    "StoneTablet": "The stone bears a map.\nROUTE 131 leads to SKY PILLAR.",
    "LegendaryPokemonPainting": "Two shadows meet where\nthe land touches the sea.",
    "PokeBallSculpture": "Two halves of carved stone\nmeet in a perfect circle.",
    "CutePainting": "A pastel sketch of tiny\nfootprints in wet sand.",
    "ToughPainting": "A single fist has cracked\na slab of granite.",
    "CoolPainting": "A streak of red cuts across\nthe night sky.",
    "BeautyPainting": "A silver tail glitters\nunder a veil of rain.",
    "SmartPainting": "A maze of ink. The way out\nis hidden in the border."
}


DEVON_TEXT = {
    "Lobby": "Friendship checks on 2F.\nEffort Ribbons on 3F.",
    "Training": "Train EVs with the scientist\nat any HOENN Pokémon Center.",
    "BondLow": "Your lead is still wary.\nTake walks together.",
    "BondGrowing": "Your lead is warming to you.\nKeep traveling together.",
    "BondHigh": "Your lead is very fond of you.\nYou are almost inseparable!",
    "BondMax": "Your lead trusts you completely.\nFriendship is at its peak!",
    "EVsLow": "Your lead can still train.\nThe ribbon needs 510 EVs.",
    "EVsMax": "Your lead has 510 EVs!\nVisit the ribbon desk on 3F.",
    "RibbonLow": "Bring a partner with 510 EVs\nat the front of your party.",
    "RibbonGiven": "Your lead earned an Effort\nRibbon for all that training!",
    "RibbonOwned": "I recognize that Effort Ribbon!\nYour lead already has one.",
}


def devon_staff(header, floor):
    name = header['name']
    scripts = []

    def staff(role, sprite, x, y, lines, checks=()):
        label = f'{name}_{role}'
        header['object_events'].append(dict(
            type='object', graphics_id='OBJ_EVENT_GFX_'+sprite, x=x, y=y, elevation=3,
            movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
            trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0',
            script=label, flag='0'))
        scripts.extend(['', label+'::', '\tlock', '\tfaceplayer'])
        scripts.extend('\t'+check.replace('@', label+'_') for check in checks)
        for key in lines:
            scripts.extend([label+'_'+key+'::', f'\tmsgbox {name}_Text_{key}, MSGBOX_DEFAULT',
                            '\trelease', '\tend', ''])
        for key in lines:
            caption = DEVON_TEXT[key].replace('\n', '\\n')
            scripts.extend([f'{name}_Text_{key}::', f'\t.string "{caption}$"', ''])

    if floor == 1:
        staff('Reception', 'WOMAN_1', 2, 6, ['Lobby'], [
            'goto_if_eq VAR_HOENN_STORY, 4, Hoenn_Beacon_Open',
            'goto_if_eq VAR_HOENN_STORY, 5, Hoenn_Beacon_Dispatch'])
        staff('CoachGuide', 'MAN', 15, 5, ['Training'])
        scripts.append(r"""Hoenn_Beacon_Open::
	setvar VAR_HOENN_STORY, 5
Hoenn_Beacon_Dispatch::
	msgbox Hoenn_Beacon_Text_Dispatch, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Text_Dispatch::
	.string "Our beacon flashes twice. Tell\nthe engineer on the right at\pSTERN's shipyard in SLATEPORT.\nThe harbor needs that signal!$"
""")
    elif floor == 2:
        staff('Friendship', 'SCIENTIST', 6, 5, ['BondLow','BondGrowing','BondHigh','BondMax'], [
            'specialvar VAR_RESULT, GetLeadMonFriendship',
            'goto_if_ge VAR_RESULT, 6, @BondMax',
            'goto_if_ge VAR_RESULT, 5, @BondHigh',
            'goto_if_ge VAR_RESULT, 2, @BondGrowing'])
        staff('Effort', 'SCIENTIST', 10, 5, ['EVsLow','EVsMax'], [
            'specialvar VAR_RESULT, AreLeadMonEVsMaxedOut',
            'goto_if_eq VAR_RESULT, TRUE, @EVsMax'])
    else:
        staff('Award', 'GENTLEMAN', 3, 5, ['RibbonGiven','RibbonLow','RibbonOwned'], [
            'specialvar VAR_RESULT, LeadMonHasEffortRibbon',
            'goto_if_eq VAR_RESULT, TRUE, @RibbonOwned',
            'specialvar VAR_RESULT, AreLeadMonEVsMaxedOut',
            'goto_if_eq VAR_RESULT, FALSE, @RibbonLow',
            'special GiveLeadMonEffortRibbon'])
    return '\n'.join(scripts).rstrip()+'\n'


# FireRed has no secret-base store. Use its twelve stationery designs as gifts.
STATIONERY = {
    'FarLeft': ('ORANGE','WOOD','TROPIC'),
    'MidLeft': ('GLITTER','BEAD','FAB'),
    'MidRight': ('HARBOR','WAVE','DREAM'),
    'FarRight': ('RETRO','MECH','SHADOW'),
}


def reception(header, template):
    content = ''
    for x,role,lines in (
        (8,'Directory', r'2F: Supplies   3F: Training\n4F: TMs   5F: MAIL'),
        (10,'Rooftop', r'The lift stops at 5F. Take the\nstairs up to the drink machines.'),
    ):
        label = header['name']+'_'+role
        header['object_events'].append(dict(template,x=x,y=2,graphics_id='OBJ_EVENT_GFX_BEAUTY',
            movement_type='MOVEMENT_TYPE_FACE_DOWN',script=label))
        content += (f'\n{label}::\n\tmsgbox {label}_Text_Tip, MSGBOX_NPC\n\tend\n'
                    f'\n{label}_Text_Tip::\n\t.string "{lines}$"\n')
    return content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--game', type=Path, default=Path('games/super-fire-red'))
    args = parser.parse_args()
    game, src = args.game, args.source
    data = game / 'data'
    groups = read(data/'maps/map_groups.json')
    layouts = read(data/'layouts/layouts.json')
    refs = {l['id']:l for l in read(src/'data/layouts/layouts.json')['layouts'] if 'id' in l}
    for base, count, secondary, target in BUILDINGS:
        names = [f'{base}_{i}F' for i in range(1, count+1)]
        if secondary == 'shop':
            names.append(base+'Rooftop')
        maps = [read(src/f'data/maps/{name}/map.json') for name in names]
        used = {v & 1023 for h in maps for k in ('blockdata_filepath','border_filepath')
                for v in words((src/refs[h['layout']][k]).read_bytes())}
        print(base)
        remap = install_tiles(game, src, used, secondary=secondary, target_name=target, behaviors=RULES)
        symbol = 'HoennPilot'+''.join(x.title() for x in target.split('_'))
        for fn in ('graphics.h','metatiles.h','headers.h'):
            p = game/'src/data/tilesets'/fn
            s = p.read_text(encoding='utf8')
            start = s.rindex('const ',0,s.index('HoennPilotLab'))
            block = s[start:s.index('\n\n',start)]
            if symbol not in s:
                block = block.replace('HoennPilotLab',symbol).replace('hoenn_pilot_lab','hoenn_pilot_'+target)
                p.write_bytes((s.rstrip()+'\n\n'+block+'\n').encode())
        town = base.split('_')[0]
        exterior = read(src/f'data/maps/{town}/map.json')
        cp = data/f'maps/Hoenn_{town}/map.json'
        city = read(cp)
        indices = {}
        for i,w in enumerate(exterior['warp_events']):
            if w['dest_map'] != maps[0]['id']:
                continue
            door = dict(w,dest_map=w['dest_map'].replace('MAP_','MAP_HOENN_',1))
            if door not in city['warp_events']:
                assert not any((a['x'],a['y'])==(w['x'],w['y']) for a in city['warp_events'])
                city['warp_events'].append(door)
            indices[str(i)] = str(city['warp_events'].index(door))
        write(cp,city)
        scripts = (data/'event_scripts.s').read_text(encoding='utf8')
        for floor,h in enumerate(maps,1):
            l = refs[h['layout']]
            name = 'Hoenn_'+h['name']
            lid = l['id'].replace('LAYOUT_','LAYOUT_HOENN_',1)
            layout = dict(id=lid,name=name+'_Layout',width=l['width'],height=l['height'],
                          border_width=2,border_height=2,primary_tileset='gTileset_HoennPilotBuilding',
                          secondary_tileset='gTileset_'+symbol)
            for field in ('border_filepath','blockdata_filepath'):
                layout[field] = 'data/layouts/'+name+'/'+Path(l[field]).name
                dest = game/layout[field]
                dest.parent.mkdir(exist_ok=True,parents=True)
                dest.write_bytes(b''.join(struct.pack('<H',(v&0xfc00)|remap.get(v&1023,v&1023))
                                          for v in words((src/l[field]).read_bytes())))
            if not any(e.get('id')==lid for e in layouts['layouts']):
                layouts['layouts'].append(layout)
            music = {'shop':'MUS_CELADON','facility':'MUS_SILPH'}.get(secondary,'MUS_PEWTER')
            header = dict(h,id=h['id'].replace('MAP_','MAP_HOENN_',1),name=name,layout=lid,
                          music=music,weather='WEATHER_NONE',battle_scene='MAP_BATTLE_SCENE_NORMAL',
                          floor_number=floor,object_events=[],coord_events=[],bg_events=[],warp_events=[])
            for w in h['warp_events']:
                target_id = w['dest_map']
                if target_id.endswith('_ELEVATOR'):
                    continue
                slot = w['dest_warp_id']
                if target_id == exterior['id']:
                    slot = indices[slot]
                elif secondary=='shop' and floor==6:
                    slot = '1'
                header['warp_events'].append(dict(w,dest_map=target_id.replace('MAP_','MAP_HOENN_',1),dest_warp_id=slot))
            dest = data/f'maps/{name}/map.json'
            dest.parent.mkdir(exist_ok=True)
            content = f'{name}_MapScripts::\n\t.byte 0\n'
            if target == 'devon':
                content += devon_staff(header, floor)
            if secondary.endswith('_museum'):
                printed = set()
                for spot in h['bg_events']:
                    key = spot['script'].rsplit('_', 1)[1]
                    label = name+'_'+key
                    header['bg_events'].append(dict(type='sign', x=spot['x'], y=spot['y'], elevation=0,
                        player_facing_dir='BG_EVENT_PLAYER_FACING_ANY', script=label))
                    if key not in printed:
                        printed.add(key)
                        caption = EXHIBITS[key].replace('\n', '\\n')
                        content += (f'\n{label}::\n\tmsgbox {label}_Text, MSGBOX_SIGN\n\tend\n'
                                    f'\n{label}_Text::\n\t.string "{caption}$"\n')
            if secondary == 'shop' and floor == 6:
                header['bg_events'] = [
                    dict(event, script='CeladonCity_DepartmentStore_Roof_EventScript_VendingMachine')
                    for event in h['bg_events'] if event['script'].endswith('_VendingMachine')
                ]
                assert len(header['bg_events']) == 2
            if secondary == 'shop' and floor <= 5:
                header['bg_events'].append(dict(type='sign', x=2, y=1, elevation=0,
                    player_facing_dir='BG_EVENT_PLAYER_FACING_ANY', script='LilycoveLift_Select'))
                if floor == 1:
                    content += ('\nLilycoveLift_Select::\n\tlockall\n'
                                '\tmultichoice 0, 0, MULTICHOICE_DEPT_STORE_ELEVATOR, FALSE\n'
                                '\tswitch VAR_RESULT\n')
                    for dest_floor in range(5, 0, -1):
                        content += f'\tcase {5-dest_floor}, LilycoveLift_To{dest_floor}F\n'
                    content += '\treleaseall\n\tend\n'
                    for dest_floor in range(1, 6):
                        content += (f'\nLilycoveLift_To{dest_floor}F::\n'
                                    f'\twarp MAP_HOENN_LILYCOVE_CITY_DEPARTMENT_STORE_{dest_floor}F, 2, 2\n'
                                    '\twaitstate\n\treleaseall\n\tend\n')
            if secondary == 'shop' and floor == 1:
                content += reception(header, read(data/'maps/Hoenn_MossdeepCity_Mart/map.json')['object_events'][0])
            if secondary == 'shop' and 2 <= floor <= 5:
                template = read(data/'maps/Hoenn_MossdeepCity_Mart/map.json')['object_events'][0]
                source = (src/f"data/maps/{h['name']}/scripts.inc").read_text(encoding='utf8')
                items = (game/'include/constants/items.h').read_text()
                for side in (STATIONERY if floor == 5 else ('Left','Right')):
                    obj = next(o for o in h['object_events'] if o['script'].endswith('Clerk'+side))
                    label = name+'_Clerk'+side
                    header['object_events'].append(dict(template,x=obj['x'],y=obj['y'],script=label,
                        movement_type='MOVEMENT_TYPE_FACE_DOWN' if obj['y']==2 else 'MOVEMENT_TYPE_FACE_UP'))
                    if floor == 5:
                        stock = ['ITEM_'+design+'_MAIL' for design in STATIONERY[side]]
                    else:
                        block = source.split(obj['script']+'::')[1].split('pokemartlistend')[0]
                        stock = re.findall(r'\.2byte (ITEM_\w+)',block)
                    assert stock, label
                    content += (f'\n{label}::\n\tgoto_if_questlog EventScript_ReleaseEnd\n\tlock\n\tfaceplayer\n'
                                f'\tmessage Text_MayIHelpYou\n\twaitmessage\n\tpokemart {label}_Items\n'
                                f'\tmsgbox Text_PleaseComeAgain\n\trelease\n\tend\n\n\t.align 2\n{label}_Items::\n')
                    for item in stock:
                        if item.startswith('ITEM_TM_'):
                            item = re.search(r'\bITEM_TM\d+_'+item[8:]+r'\b',items)[0]
                        content += f'\t.2byte {item}\n'
                    content += '\t.2byte ITEM_NONE\n\trelease\n\tend\n'
            write(dest,header)
            script = dest.with_name('scripts.inc')
            script.write_bytes(content.encode())
            register_map(groups, GROUP, name)
            include = f'\t.include "data/maps/{name}/scripts.inc"\n'
            if include not in scripts:
                anchor = [line for line in scripts.splitlines(True) if 'data/maps/Hoenn_' in line][-1]
                scripts = scripts.replace(anchor,anchor+include,1)
        (data/'event_scripts.s').write_bytes(scripts.encode())
    write(data/'maps/map_groups.json',groups)
    write(data/'layouts/layouts.json',layouts)


if __name__ == '__main__':
    main()
