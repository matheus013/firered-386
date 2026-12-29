"""Measure automatic and A-button greetings with different friendship values."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases
from test_follower_flight import TOWN, STEPS

CASES = [('rattata',0), ('rattata',219), ('rattata',220), ('pikachu',255),
         ('taillow',255), ('taillow',70), ('rattata',255)]

PAUSE = """
        if (sCoastIndex == 4)
        {
            if (sCoastIdle == 38) gPilotKeys = DPAD_DOWN;
            if (sCoastIdle >= 60 && sCoastIdle <= 88) gPilotKeys = A_BUTTON;
            if (++sCoastIdle < (gPilotCase == 7 ? 64 : 96)) return;
        }
        else if (++sCoastIdle < 30) return;"""

PROBE = """
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        struct Sprite *player = &gSprites[gPlayerAvatar.spriteId];
        if (greeting && sprite->sLeaderY == MAP_OFFSET + 4 && sprite->sLeaderX == MAP_OFFSET + 5)
        {
            u8 i = gPilotResult[8]++;
            if (i < 100)
                gPilotResult[16+i] = 22 + (info ? 2 : 0) - (sprite->y - player->y);
            if (info && i >= 22 && i < 37)
                gPilotResult[100+i-22] = frame | sprite->oam.matrixNum;
            if (i == 25) gPilotShot = 21;
            if (i == 33) gPilotShot = 22;
        }
        if (remaining && greeting)
            gPilotResult[9] = 1;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--before-turn', action='store_true')
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    build, out = args.build.resolve(), args.out.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out.mkdir(exist_ok=True, parents=True)
    setup = driver.SETUP.replace('SPECIES_BLASTOISE', 'species[gPilotCase-1]').replace(
        '    u16 move = MOVE_SURF;', '''
    extern volatile u32 gPilotCase;
    static const u16 species[] = {''' + ', '.join('SPECIES_'+s.upper() for s,_ in CASES) + '''};
    u8 friendship[] = {''' + ', '.join(str(n) for _,n in CASES) + '''};
    u16 move = MOVE_SURF;''')
    setup = setup.replace( '    CalculatePlayerPartyCount();', '''
    SetMonData(&gPlayerParty[0], MON_DATA_FRIENDSHIP, &friendship[gPilotCase-1]);
    CalculatePlayerPartyCount();''',1)
    hook = driver.replace_once(driver.HOOK, '        if (++sCoastIdle < 30) return;', PAUSE)
    steps = [(key, mode, area, x, y-2, surf) for key,mode,area,x,y,surf in STEPS]
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        driver.instrument(build, steps, (TOWN,2,5))
    source = args.baseline or driver.GAME/'src/party_follower.c'
    anchor = '    if (sprite->invisible || sprite->animCmdIndex != animationFrame)'
    p = build/'src/party_follower.c'
    saved = p.read_bytes()
    try:
        p.write_text(driver.replace_once(source.read_text(),anchor,PROBE+anchor))
        run_cases(build,out,len(CASES))
    finally:
        p.write_bytes(saved)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    assert len(records) == len(CASES)
    single = [1,2,3,4,4,4,4,3,2,1,0]
    double = [1,2,3,3,2,1,0,1,2,3,4,3,2,1,0]
    for i, (num, raw) in enumerate(records):
        row = bytes.fromhex(raw)
        species, friendship = CASES[i]
        assert int(num) == i+1
        assert row[:2] == bytes([9,0]) and row[4:8] == bytes([3,4,0,0]), (num,list(row[:10]))
        length = 26 if i == 6 else 58
        assert row[8] == length and not row[9], (num,list(row[:10]))
        # Turn toward companion, wait until grounded, hold A for 29 frames.
        # In the final case resume walking four frames into the gesture.
        response = [] if args.baseline else (double if friendship >= 220 else single)
        expected = single + [0]*11 + response + [0]*36
        assert list(row[16:16+length]) == expected[:length], (num,list(row[16:16+length]))
        if species == 'pikachu' and not args.baseline:
            expected_faces = [1]*15 if args.before_turn else [10]*6 + [1] + [2]*7 + [1]
            assert list(row[100:115]) == expected_faces, list(row[100:115])
        print('PASS', species, friendship, length, 'frames')


if __name__ == '__main__':
    main()
