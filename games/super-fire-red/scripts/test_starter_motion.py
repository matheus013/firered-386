"""Probe ground companions through a turn, Surf, a map seam and dismount in mGBA."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as journey
from test_sea_routes import run_cases

FAMILIES = {
    'grass': 'bulbasaur ivysaur venusaur chikorita bayleef meganium treecko grovyle sceptile',
    'fire': 'charmander charmeleon charizard cyndaquil quilava typhlosion torchic combusken blaziken',
    'water': 'squirtle wartortle blastoise totodile croconaw feraligatr mudkip marshtomp swampert',
    'control': 'rattata',
}
PAWS = {
    'trot': 'growlithe arcanine houndour houndoom poochyena mightyena zigzagoon linoone electrike manectric absol',
    'stretch': 'eevee vaporeon jolteon flareon espeon umbreon vulpix ninetales skitty delcatty',
    'control': 'rattata',
}
GROUND = {
    'leap': 'spoink azurill marill azumarill poliwag poliwhirl politoed wooper quagsire lotad lombre ludicolo',
    'slither': 'ekans arbok seviper dratini dragonair dunsparce caterpie weedle wurmple',
    'control': 'rattata',
}
SUMMIT = {
    'soar': 'lugia ho_oh aerodactyl articuno zapdos moltres dragonite tropius salamence',
    'heave': 'groudon regirock regice registeel slaking loudred exploud',
    'shuffle': 'bagon grumpig slakoth anorith exeggcute raticate',
    'control': 'rattata',
}
SKY = {
    'breeze': 'hoppip skiploom jumpluff vibrava flygon latias latios rayquaza shedinja',
    'scan': 'porygon porygon2 beldum metang glalie electrode deoxys mewtwo',
    'control': 'rattata',
}
WOODLAND = {
    'perch': 'hoothoot natu pidgeotto farfetchd dodrio delibird togetic pelipper altaria skarmory',
    'feint': 'scizor scyther zangoose mawile kabutops vigoroth electabuzz magmar armaldo',
    'control': 'rattata',
}
GREETINGS = {
    'greet': 'blissey ampharos flaaffy clefable nidorina lickitung exeggutor slowking golduck',
    'skip': 'aipom snubbull sneasel kecleon spinda smeargle',
    'control': 'rattata',
}
CAVES = {'brace': 'larvitar onix graveler sudowoodo nosepass torkoal marowak pinsir granbull', 'peek': 'diglett dugtrio trapinch nincada geodude gligar', 'control': 'rattata'}
REEF = {
    'drift': 'horsea seadra kingdra tentacool tentacruel staryu starmie gyarados mantine milotic huntail gorebyss kyogre surskit',
    'pulse': 'ditto grimer muk gulpin swalot wobbuffet slugma magcargo octillery lileep cradily corsola omastar',
    'control': 'rattata',
}
MEADOW = {
    'prance': 'ponyta rapidash tauros stantler girafarig raikou entei suicune mareep miltank numel persian aron',
    'focus': 'abra kadabra alakazam drowzee hypno xatu kirlia gardevoir mr_mime jynx dusclops sableye banette shuppet gengar',
    'control': 'rattata',
}
FROST = {
    'shiver': 'snorunt smoochum elekid cleffa igglybuff togepi magby venonat shroomish wynaut whismur ralts',
    'rock': 'spheal sealeo walrein dewgong piloswine wailmer pineco forretress pupitar shelgon cascoon silcoon metapod kakuna clamperl shellder cloyster',
    'control': 'rattata',
}
HILLS = {
    'scurry': 'plusle minun pichu raichu sentret furret sandshrew sandslash teddiursa phanpy swinub',
    'stomp': 'aggron lairon donphan rhydon rhyhorn snorlax tyranitar golem steelix camerupt wailord ursaring metagross nidoking nidoqueen',
    'control': 'rattata',
}
GROVE = {
    'sway': 'bellossom oddish gloom vileplume bellsprout weepinbell victreebel sunkern sunflora roselia cacnea cacturne seedot nuzleaf shiftry tangela',
    'jab': 'hitmonchan hitmonlee hitmontop tyrogue mankey primeape machamp makuhita hariyama breloom meditite medicham heracross',
    'control': 'rattata',
}
SHORE = {
    'splash': 'magikarp feebas goldeen seaking remoraid carvanha sharpedo barboach whiscash relicanth luvdisc chinchou lanturn qwilfish',
    'sidestep': 'krabby kingler corphish crawdaunt paras parasect shuckle spinarak ariados',
    'control': 'rattata',
}
TOWN = 'MAP_HOENN_DEWFORD_TOWN'
ROUTE = 'MAP_HOENN_ROUTE107'
PATH = [('RIGHT', 'POS', TOWN, 19, 11, 0), ('UP', 'POS', TOWN, 19, 10, 0),
        ('UP', 'SURF', TOWN, 19, 9, 1), ('RIGHT', 'MAP', ROUTE, 0, 9, 1),
        ('LEFT', 'MAP', TOWN, 19, 9, 1), ('DOWN', 'POS', TOWN, 19, 10, 0),
        ('DOWN', 'POS', TOWN, 19, 11, 0), ('LEFT', 'POS', TOWN, 18, 11, 0)]

PROBE = """
// 80 position and animation samples before Surf, then a fresh first pose on land.
    if (!remaining)
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        struct Sprite *leader = &gSprites[gPlayerAvatar.spriteId];
        if (sprite->sLeaderX == MAP_OFFSET + 19 && sprite->sLeaderY == MAP_OFFSET + 10
            && sprite->sTrailY == MAP_OFFSET + 11 && gPilotResult[23] < 80)
        {
            u8 i = gPilotResult[23]++;
            gPilotResult[24+i] = (((sprite->x - leader->x) & 7) << 5)
                               | (((22 - (sprite->y - leader->y)) & 7) << 2)
                               | (frame << 1) | (sprite->oam.matrixNum != 0);
            if (i == 38 || i == 54 || i == 58 || i == 74)
                gPilotShot = i + 1;
        }
        if (sprite->sLeaderX == MAP_OFFSET + 19 && sprite->sLeaderY == MAP_OFFSET + 11
            && sprite->sTrailY == MAP_OFFSET + 10 && !gPilotResult[11])
        {
            gPilotResult[11] = 1;
            gPilotResult[12] = sprite->x - leader->x;
            gPilotResult[13] = sprite->y - leader->y + 16;
            gPilotResult[14] = frame;
        }
    }
"""

TURN = """
    if (remaining && sprite->sLeaderX == MAP_OFFSET + 6 && sprite->sLeaderY == MAP_OFFSET + 6)
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        struct Sprite *player = &gSprites[gPlayerAvatar.spriteId];
        s16 lift = (remaining >= 9 && remaining <= 14);
        // The first frame of the new stride must discard the unfinished pose.
        if (sprite->x - player->x != remaining - 16 || sprite->y - player->y != 6 + remaining - lift
            || sprite->x2 || sprite->y2)
            gPilotResult[7] = 3;
        gPilotResult[15]++;
        if (remaining == 8) gPilotShot = 81;
    }
"""

CHECK_WATER = """
    if (surf && field && arrived && sCoastIdle == 20)
    {
        extern bool8 StarterIsDrawn(void);
        if (StarterIsDrawn()) gPilotResult[7] = 2;
        gPilotResult[8]++;
    }
"""

FIND = """
bool8 StarterIsDrawn(void)
{
    u8 i;
    for (i = 0; i < MAX_SPRITES; i++)
        if (gSprites[i].inUse && gSprites[i].template == &sFollowerTemplate)
            return TRUE;
    return FALSE;
}
"""


def expected(family, tick, horizontal=False):
    frame = (tick // 16) % 2
    if not 28 <= tick < 68 or family == 'control':
        return 0, 0, frame, 1
    if family in ('drift', 'pulse', 'brace', 'peek', 'greet', 'skip', 'perch', 'feint', 'breeze', 'scan', 'soar', 'heave', 'shuffle'):
        i = (tick - 28) // 2 % 10
        direction = -1 if tick < 48 or horizontal else 1
        if family == 'soar':
            lift = (0, 0, 2, 4, 5, 5, 4, 3, 1, 0)[i]
            return direction * (int(2 <= i <= 8) + int(4 <= i <= 6)), lift, int(1 <= i <= 4), 1
        if family == 'heave':
            return direction * int(3 <= i <= 6), int(2 <= i <= 4), int(2 <= i <= 7), 1
        if family == 'shuffle':
            return direction * max(0, min(i, 2, 7-i)), int(i in (1, 6)), int(i in (1, 2, 6, 7)), 1
        if family == 'breeze':
            dx = int(3 <= i <= 8) + int(5 <= i <= 7)
            return direction * dx, min(i, 9-i), int(2 <= i <= 6), 1
        if family == 'scan':
            lift = int(1 <= i <= 7) + int(2 <= i <= 4)
            return direction * max(0, min(i-1, 3, 9-i)), lift, int(4 <= i <= 7), 1
        if family == 'perch':
            lift = (0, 0, 2, 4, 4, 3, 1, 0, 0, 0)[i]
            return direction * int(3 <= i <= 7), lift, int(i == 1 or 4 <= i <= 7), 1
        if family == 'feint':
            dx = (0, -1, -1, -1, 1, 3, 2, 1, 0, 0)[i]
            return direction * dx, int(i in (4, 5)), int(4 <= i <= 6), 1
        if family == 'greet':
            dx = int(1 <= i <= 7) + int(3 <= i <= 5)
            return direction * dx, int(i in (6, 7)), int(1 <= i <= 5), 1
        if family == 'skip':
            lift = max(0, 3 - (i - 2)**2) if i < 5 else 2 - abs(i - 7)
            return direction * max(0, min(i-1, 2, 8-i)), max(0, lift), int(lift > 0), 1
        if family == 'brace':
            return direction * min(i // 2, 2, (10-i) // 2), int(i in (3, 4)), int(2 <= i <= 7), 1
        if family == 'peek':
            look = int(3 <= i <= 6)
            return direction * look, min(i, 3, max(0, 8-i)), look, 1
        if family == 'drift':
            dx = int(1 <= i <= 8) + int(3 <= i <= 7)
            lift = int(3 <= i <= 8) + int(5 <= i <= 7)
            return direction * dx, lift, int(1 <= i <= 5), 1
        return direction * min(i // 2, 2, (10-i) // 2), int(6 <= i <= 8), int(2 <= i <= 6), 1
    if family == 'prance':
        i = (tick - 28) // 2
        dx = [0,0,1,1,2,3,3,2,2,2,2,2,3,3,2,1,1,0,0,0][i]
        lift = [0,0,0,1,2,2,2,1,0,0,0,1,2,2,1,0,0,0,0,0][i]
        return -dx, lift, int(i in (3,4,5,6,7,11,12,13,14)), 1
    if family == 'focus':
        i = (tick - 28) // 2
        lift = int(2 <= i < 17) + int(5 <= i < 14)
        return -int(3 <= i <= 15) - int(5 <= i <= 12), lift, int(2 <= i < 17), 1
    if family == 'shiver':
        i = (tick - 28) // 2
        dx = [0,1,2,1,0,2,1,0,2,1,0,0,0,1,2,1,0,1,1,0][i]
        return -dx, int(i in (2,5,8,14)), int(i in (2,3,5,6,8,9,14,15,17,18)), 1
    if family == 'rock':
        i = (tick - 28) // 2
        dx = [0,0,1,2,3,3,3,2,1,0,0,0,1,1,2,2,2,1,1,0][i]
        return dx * (-1 if horizontal or i < 10 else 1), int(dx >= 2), int(i in (3,4,5,6,7,14,15,16)), 1
    if family == 'scurry':
        i = (tick - 28) // 2
        distance = [0,1,2,3,3,3,3,2,1,0,0,0,1,1,2,2,2,1,1,0][i]
        return distance * (-1 if i < 10 or horizontal else 1), int(i in (2,3,6,7,12,13,16,17)), int(i in (2,3,6,7,12,13,16,17)), 1
    if family == 'stomp':
        i = (tick - 28) // 2
        rise = int(i in (3,4,5,13,14,15))
        return (-2 if 4 <= i <= 13 else -1 if 2 <= i <= 15 else 0), rise, int(5 <= i < 15), 1
    if family in ('sway', 'jab'):
        phase = (tick - 28) // 2 % 10
        if family == 'sway':
            distance = min(phase // 2, 2, (10-phase) // 2)
            return distance * (-1 if tick < 48 or horizontal else 1), int(phase in (4,5)), int(tick < 48), 1
        distance = [0,0,0,1,3,3,2,1,0,0][phase]
        return -distance, int(distance >= 2), int(4 <= phase <= 6), 1
    if family == 'splash':
        phase = (tick - 28) // 2
        height = [0,0,1,2,2,3,3,2,2,1,0,0,0,1,2,2,2,1,0,0][phase]
        return -max(0, height - 1), height, int(height > 0), 1
    if family == 'sidestep':
        phase = (tick - 28) // 2
        distance = min(3, phase % 10, 9 - phase % 10)
        return distance * (-1 if phase < 10 or horizontal else 1), 0, int(phase%10 in (1,2,5,6)), 1
    if family in ('leap', 'slither'):
        phase = (tick - 28) // 2
        if family == 'leap':
            x = [0,0,0,-1,-1,-2,-2,-3,-3,-3,-3,-3,-3,-2,-2,-1,-1,0,0,0][phase]
            height = [0,0,1,2,3,4,4,3,2,1,0,0,1,2,3,3,2,1,0,0][phase]
            return x, height, int(height > 0), 1
        offset = [0,1,2,3,3,3,3,2,1,0][phase%10]
        return offset * (-1 if horizontal or phase < 10 else 1), int(phase%10 in (2,3,4)), int(phase%10 in (2,3,4,5,6)), 1
    if family in ('trot', 'stretch'):
        i = (tick - 28) // 2
        x = [0,0,-1,-2,-2,-3,-3,-3,-3,-3,-3,-3,-3,-2,-2,-1,-1,0,0,0][i]
        if family == 'trot':
            y = [0,1,2,2,1,0,0,0,0,0,0,1,2,3,3,2,1,0,0,0][i]
            return x, y, int(y > 0), 1
        y = [0,0,0,1,1,2,2,2,2,1,1,0,0,0,1,1,1,0,0,0][i]
        return x, y, int(3 <= i <= 10), 1
    phase = ((tick - 28) % 20) // 2
    sway = [0,1,2,2,2,2,2,1,1,0][phase] * (1 if tick < 48 else -1)
    if family == 'grass':
        return sway, int(3 <= phase <= 6), int(tick >= 48), 1
    if family == 'water':
        return sway, [0,0,0,1,1,2,2,2,1,0][phase], int(phase >= 5), 1
    lift = [0,1,2,3,4,4,3,2,1,0][phase]
    return 0, lift if tick < 48 else lift//2, int(2 <= phase <= 7), 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--baseline', type=Path, help='Path to the old party_follower.c')
    parser.add_argument('--quick', action='store_true')
    motion = parser.add_mutually_exclusive_group()
    # Share the CLI selection, sample groups and shortened surf probes.
    profiles = {
        'paws': (PAWS, [('absol','trot'), ('delcatty','stretch')]),
        'ground': (GROUND, [('politoed','leap'), ('wurmple','slither')]),
        'shore': (SHORE, [('feebas','splash'), ('paras','sidestep')]),
        'grove': (GROVE, [('roselia','sway'), ('mankey','jab')]),
        'hills': (HILLS, [('minun','scurry'), ('rhydon','stomp')]),
        'alphabet': ({'scan': ' '.join(['unown'] * 28)}, []),
        'glyphs': ({'scan': 'unown', 'shuffle': 'rattata'}, [('unown','scan'), ('rattata','shuffle')]),
        'summit': (SUMMIT, [('articuno','soar'), ('regice','heave'), ('bagon','shuffle')]),
        'sky': (SKY, [('flygon','breeze'), ('beldum','scan')]),
        'woodland': (WOODLAND, [('natu','perch'), ('scyther','feint')]),
        'greetings': (GREETINGS, [('ampharos','greet'), ('spinda','skip')]),
        'caves': (CAVES, [('onix','brace'), ('trapinch','peek')]),
        'reef': (REEF, [('mantine','drift'), ('swalot','pulse')]),
        'meadow': (MEADOW, [('raikou','prance'), ('gardevoir','focus')]),
        'frost': (FROST, [('togepi','shiver'), ('cloyster','rock')]),
    }
    for name, (groups, _) in profiles.items():
        motion.add_argument('--'+name, dest='profile', action='store_const', const=name,
                            help='Use the '+' and '.join(k for k in groups if k != 'control')+' groups')
    parser.add_argument('--portraits', action='store_true', help='Capture icons in the open plaza instead of the beach')
    parser.add_argument('--turn', action='store_true', help='Approach from the east and interrupt the idle by walking')
    parser.add_argument('--horizontal', action='store_true', help='Check the second arc with the trainer directly east')
    args = parser.parse_args()
    if args.turn and not (args.portraits and args.profile):
        parser.error('--turn requires --portraits and a motion profile')
    if args.horizontal and (args.profile in (None, 'paws') or not args.portraits or args.turn):
        parser.error('--horizontal requires a non-paws profile with --portraits without --turn')
    build, out = args.build.resolve(), args.out.resolve()
    if build == journey.GAME or not (build/'pokefirered.elf').exists() or journey.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out.mkdir(parents=True, exist_ok=True)
    families, interrupts = profiles.get(args.profile, (FAMILIES, [
        ('treecko','grass'), ('torchic','fire'), ('mudkip','water')]))
    # Rattata, the recurring reference, now has a short two-step idle.
    cases = [(species, 'shuffle' if group == 'control' else group) for group, names in families.items()
             for species in names.split()[:1 if args.quick else None]]
    count = len(cases)
    route, origin, probe = PATH, (TOWN,18,11), PROBE
    if args.portraits:
        origin = (TOWN,4,7)
        route = [('RIGHT','POS',TOWN,5,7,0), ('UP','POS',TOWN,5,6,0)]
        probe = PROBE.replace('MAP_OFFSET + 19','MAP_OFFSET + 5').replace(
            'MAP_OFFSET + 10','MAP_OFFSET + 6').replace('MAP_OFFSET + 11','MAP_OFFSET + 7')
        if args.horizontal:
            origin = (TOWN,3,7)
            route = [('RIGHT','POS',TOWN,4,7,0), ('RIGHT','POS',TOWN,5,7,0)]
            probe = probe.replace('sLeaderY == MAP_OFFSET + 6', 'sLeaderY == MAP_OFFSET + 7')
        if args.turn:
            origin = (TOWN,6,7)
            route[0] = ('LEFT','POS',TOWN,5,7,0)
            route.append(('RIGHT','POS',TOWN,6,6,0))
            count = 0
            probe += TURN
    else:
        cases += interrupts
    party = ', '.join('SPECIES_'+sp.upper() for sp, _ in cases)
    setup = journey.SETUP.replace('    u16 move = MOVE_SURF;', '''
    extern volatile u32 gPilotCase;
    static const u16 species[] = {''' + party + '''};
    u16 move = MOVE_SURF;''').replace('CreateMon(&gPlayerParty[0], SPECIES_BLASTOISE', 'CreateMon(&gPlayerParty[0], species[gPilotCase-1]')
    setup = setup.replace('    CalculatePlayerPartyCount();', '''
    CreateMon(&gPlayerParty[1], SPECIES_BLASTOISE, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    CalculatePlayerPartyCount();''').replace('SetMonData(&gPlayerParty[0], MON_DATA_MOVE1', 'SetMonData(&gPlayerParty[1], MON_DATA_MOVE1')
    if args.profile == 'alphabet':
        # Personality bits 0:1, 8:9 and 16:17 encode the first 28 icon variants.
        setup = journey.replace_once(setup, '    u16 move = MOVE_SURF;', '''
    u32 form = gPilotCase - 1;
    u32 personality = (form & 3) | ((form & 12) << 6) | ((form & 48) << 12);
    u16 move = MOVE_SURF;''')
        setup = journey.replace_once(setup, 'species[gPilotCase-1], 100, 31, FALSE, 0',
                                     'species[gPilotCase-1], 100, 31, TRUE, personality')
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = journey.replace_once(journey.HOOK, anchor, CHECK_WATER + anchor)
    hook = journey.replace_once(hook, 'if (++sCoastIdle < 30) return;',
        f'if (++sCoastIdle < (sCoastIndex == 2 ? (gPilotCase <= {count} ? 105 : {60 if args.turn else 53}) : 30)) return;')
    with patch.object(journey,'HOOK',hook), patch.object(journey,'SETUP',setup):
        journey.instrument(build, route, origin)
    source = args.baseline or journey.GAME/'src/party_follower.c'
    anchor = '    sprite->invisible = FALSE;'
    (build/'src/party_follower.c').write_text(journey.replace_once(source.read_text(),anchor,anchor+probe)+FIND)
    run_cases(build,out,len(cases))
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    assert len(records) == len(cases)
    for i, ((num, raw),(sp, group)) in enumerate(zip(records,cases),1):
        row = bytes.fromhex(raw)
        assert int(num) == i and row[:2] == bytes([len(route)+1,0]), (sp, list(row[:24]))
        if args.turn:
            assert row[4:8] == bytes([6,6,0,0]) and row[15] >= 14, (sp, list(row[:24]))
        elif args.portraits:
            assert row[4:8] == bytes([5,7 if args.horizontal else 6,0,0]), (sp, list(row[:24]))
        else:
            assert row[4:9] == bytes([18,11,0,0,3]), (sp, list(row[:24]))
            assert row[11:15] == bytes([1,0,6,0]), (sp, list(row[:24]))
        assert row[23] == (80 if i <= count else 55), (sp, row[23])
        for tick,v in enumerate(row[24:24+row[23]]):
            actual = ((v>>5)+4)%8-4, (v>>2)&7, (v>>1)&1, v&1
            target = expected('control' if args.baseline else group, tick, args.horizontal)
            if args.turn:
                target = -target[0], target[1], target[2], 0
            assert actual == target, (sp, tick, actual, target)
        print('PASS', i, sp, row[23], 'plaza samples' if args.portraits else 'samples, Surf, Route 107, return')


if __name__ == '__main__':
    main()
