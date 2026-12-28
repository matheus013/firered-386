"""Connect seven roadside stops, without adding transport, healing, or cave shortcuts."""
import argparse
from pathlib import Path
from hoenn_public import connect_shared_house, install_buildings, person

BUILDINGS = {
    'Route104': [('generic_building','briney',('MrBrineysHouse',)),
                 ('pretty_petal_flower_shop','petal',('PrettyPetalFlowerShop',))],
    'Route114': [('generic_building','fossil',('FossilManiacsHouse',)),
                 ('lab','lanette',('LanettesHouse',))],
    'Route116': [('generic_building','tunnelers',('TunnelersRestHouse',))],
    'Route124': [('generic_building','diver',('DivingTreasureHuntersHouse',))],
}
PEOPLE = {
    'MrBrineysHouse': ('OLD_MAN_1',5,3),
    'PrettyPetalFlowerShop': ('WOMAN_1',7,3),
    'FossilManiacsHouse': ('HIKER',4,2),
    'LanettesHouse': ('WOMAN_2',5,4),
    'TunnelersRestHouse': ('HIKER',6,5),
    'BerryMastersHouse': ('OLD_MAN_2',4,4),
    'DivingTreasureHuntersHouse': ('MAN',5,4),
}
SHOPS = {
    'PrettyPetalFlowerShop': ('CHERI','CHESTO','PECHA','RAWST','ASPEAR'),
    'BerryMastersHouse': ('ORAN','SITRUS','PERSIM','LEPPA','LUM'),
}
GUIDES = {
    'MrBrineysHouse': 'BRINEY: Surf south on ROUTE 105,\nthen east on 106 for DEWFORD.',
    'FossilManiacsHouse': 'The dig is closed. To revive a\nfossil, try the lab on CINNABAR.',
    'TunnelersRestHouse': 'Head east to RUSTURF TUNNEL.\nIt leads to VERDANTURF.',
}
TRADES = [('RED','FIRE'),('BLUE','WATER'),('YELLOW','THUNDER'),('GREEN','LEAF')]


def activities(key,area):
    name = area['name']
    area['object_events'] = [person(*PEOPLE[key],name+'_Talk')]
    if key == 'FossilManiacsHouse':
        # The researcher guards the sealed excavation. No dangling cave warp.
        area['warp_events'] = [w for w in area['warp_events'] if w['dest_map']=='MAP_HOENN_ROUTE114']
    lines = [name+'_MapScripts::','\t.byte 0','',name+'_Talk::','\tgoto_if_questlog EventScript_ReleaseEnd',
             '\tlock','\tfaceplayer']
    texts = {}
    if key in GUIDES:
        texts['Guide'] = GUIDES[key]
        lines += [f'\tmsgbox {name}_Text_Guide, MSGBOX_DEFAULT','\trelease','\tend']
    elif key in SHOPS:
        lines += ['\tmessage Text_MayIHelpYou','\twaitmessage',f'\tpokemart {name}_Items',
                  '\tmsgbox Text_PleaseComeAgain','\trelease','\tend','','\t.align 2',name+'_Items::']
        lines += ['\t.2byte ITEM_'+b+'_BERRY' for b in SHOPS[key]]+['\t.2byte ITEM_NONE']
    elif key == 'LanettesHouse':
        texts['PC'] = 'LANETTE: Would you like to use\nmy storage system?'
        lines += ['\tgoto_if_set FLAG_SYS_PC_STORAGE_DISABLED, EventScript_PCDisabled',
                  f'\tmsgbox {name}_Text_PC, MSGBOX_YESNO',f'\tgoto_if_ne VAR_RESULT, YES, {name}_End',
                  '\tspecial ShowPokemonStorageSystemPC','\twaitstate',name+'_End::','\trelease','\tend']
    else:
        assert key == 'DivingTreasureHuntersHouse'
        texts['Bring'] = 'Bring a colored SHARD and I can\ntrade you an Evolution stone.'
        texts['Full'] = 'Make space in your BAG first.'
        texts['Done'] = 'Thanks! Your stone is in the BAG.'
        # A declined color should not block trades for other shards in the bag.
        lines += ['\tsetvar VAR_0x8008, 0']
        for shard,stone in TRADES:
            texts[shard] = f'Trade a {shard} SHARD\nfor a {stone} STONE?'
            lines += [f'\tcheckitem ITEM_{shard}_SHARD',f'\tgoto_if_eq VAR_RESULT, FALSE, {name}_Skip{shard}',
                      '\tsetvar VAR_0x8008, 1',f'\tmsgbox {name}_Text_{shard}, MSGBOX_YESNO',
                      f'\tgoto_if_ne VAR_RESULT, YES, {name}_Skip{shard}',f'\tadditem ITEM_{stone}_STONE',
                      f'\tgoto_if_eq VAR_RESULT, FALSE, {name}_Full',f'\tremoveitem ITEM_{shard}_SHARD',
                      f'\tgoto {name}_Done',name+'_Skip'+shard+'::']
        lines += [f'\tgoto_if_eq VAR_0x8008, 1, {name}_End',
                  f'\tmsgbox {name}_Text_Bring, MSGBOX_DEFAULT',name+'_End::','\trelease','\tend','',
                  name+'_Full::',f'\tmsgbox {name}_Text_Full, MSGBOX_DEFAULT',f'\tgoto {name}_End','',
                  name+'_Done::',f'\tmsgbox {name}_Text_Done, MSGBOX_DEFAULT',f'\tgoto {name}_End']
    for suffix,text in texts.items():
        caption = text.replace('\n','\\n')
        lines += ['',name+'_Text_'+suffix+'::',f'\t.string "{caption}$"']
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--game',type=Path,default=Path('games/super-fire-red'))
    args = parser.parse_args()
    for city,rooms in BUILDINGS.items():
        install_buildings(args.game,args.source,city,rooms,activities)
    connect_shared_house(args.game,args.source,'Route123','BerryMastersHouse',activities)


if __name__ == '__main__':
    main()
