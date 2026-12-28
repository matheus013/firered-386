"""Walk outdoors, through interior warps and back; check the cosmetic companion."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_victory_road import run_paths
from test_rustboro_interiors import Walk
from test_hoenn_landmarks import L, SHOP
from test_mr_pokemon import ROAD, ROOM

PROBE = """
u8 FollowerProbe(void)
{
    u8 i, state = 0;
    u8 palette = IndexOfSpritePaletteTag(TAG_FOLLOWER);
    for (i = 0; i < MAX_SPRITES; i++)
    {
        struct Sprite *sprite = &gSprites[i];
        struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];
        if (!sprite->inUse || sprite->template != &sFollowerTemplate)
            continue;
        if (state || palette != sprite->oam.paletteNum)
            return 9;
        state = sprite->invisible ? 1 : 2;
        if (state == 2 && (abs(sprite->sLeaderX - sprite->sTrailX) + abs(sprite->sLeaderY - sprite->sTrailY) != 1
            || sprite->sLeaderX != player->currentCoords.x || sprite->sLeaderY != player->currentCoords.y))
            return 8;
    }
    if (!state && palette != 0xFF)
        return 7;
    return state;
}
"""

MENU = """
    if (gPilotCase == 1 && sCoastIndex == LIFT_STEP && sCoastFrames <= 160)
    {
        if (sCoastFrames == 1) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 45)
        {
            gPilotShot = 91;
            gPilotResult[120] = field ? 0 : 1 + FollowerProbe();
        }
        if (sCoastFrames >= 60 && sCoastFrames < 108 && sCoastFrames % 12 == 0)
            gPilotKeys = DPAD_DOWN;
        if (sCoastFrames == 130) gPilotKeys = A_BUTTON;
        return;
    }
"""


def routes():
    shop = Walk(27,7,SHOP+'1F',(8,7),L)
    shop.path[:1] = [(L,27,9),('UP',L,27,8),('UP',L,27,7)]
    shop.go('U3 R8 U2')
    for floor, turn in enumerate(['L3','R3','L3','R3'], 2):
        shop.stairs(SHOP+str(floor)+'F')
        shop.go(turn)
    shop.path.append(('UP',SHOP+'ROOFTOP',13,4))
    shop.go('L2 R2')
    shop.path.append(('UP',SHOP+'5F',16,2))
    shop.go('D2 L12 U1 L2 U1')
    lift = len(shop.path)
    shop.path.append(('UP',SHOP+'1F',2,2))
    shop.go('D2 R6 D3')
    shop.leave()
    shop.go('D2')

    home = Walk(35,5,ROOM,(5,8),ROAD)
    home.path[:1] = [(ROAD,32,5),('RIGHT',ROAD,33,5),('RIGHT',ROAD,34,5),('RIGHT',ROAD,35,5)]
    home.go('U3 L3 U3 D3 R3 D3')
    home.leave()
    home.go('L3')

    motel = L+'_COVE_LILY_MOTEL_'
    hotel = Walk(37,25,motel+'1F',(5,8),L)
    hotel.path[:1] = [(L,37,27),('UP',L,37,26),('UP',L,37,25)]
    hotel.go('U6 L3')
    hotel.stairs(motel+'2F')
    hotel.go('R3 D2 U2 L3')
    hotel.stairs(motel+'1F')
    hotel.go('R4 D6')
    hotel.leave()
    hotel.go('D2')
    return [shop.path, home.path + home.path[1:], hotel.path], lift


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out = build/'follower-interiors'
    out.mkdir(exist_ok=True)
    paths, lift = routes()
    assert max(map(len, paths)) < 90
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, MENU.replace('LIFT_STEP',str(lift)) + anchor)
    shot = '        if (step->shot) gPilotShot = step->shot;'
    hook = driver.replace_once(hook, shot, '        gPilotResult[8 + step->shot - 1] = FollowerProbe();\n' + shot)
    hook = 'u8 FollowerProbe(void);\n' + hook
    setup = driver.replace_once(driver.SETUP, 'SPECIES_BLASTOISE',
        '(gPilotCase == 1 ? SPECIES_PIKACHU : gPilotCase == 2 ? SPECIES_EEVEE : SPECIES_TAILLOW)')
    p = build/'src/party_follower.c'
    saved = p.read_bytes()
    try:
        p.write_text((driver.GAME/'src/party_follower.c').read_text() + PROBE)
        with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
            run_paths(build,out,paths)
    finally:
        p.write_bytes(saved)
    records = re.findall(r'case=\d+ stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    for case, (path, record) in enumerate(zip(paths,records),1):
        row = bytes.fromhex(record)
        if case == 1 and row[120] != 1:
            raise RuntimeError(f'Missing menu probe or follower residue in elevator: {row[120]}')
        street = path[0][0]
        previous = None
        for i, step in enumerate(path):
            area = step[-3]
            # After a door, wait for a real step before drawing a trail.
            expected = 0 if area != street else (2 if previous == street else 1)
            if row[8+i] != expected:
                raise RuntimeError((case, i, step, 'actual', row[8+i], 'expected', expected))
            previous = area
        print(f'PASS case {case}: {len(path)} sprite and palette checks')


if __name__ == '__main__':
    main()
