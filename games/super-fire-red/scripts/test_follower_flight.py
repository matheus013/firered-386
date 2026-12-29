"""Measure icon motion in mGBA during walking, turning and a greeting."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_sea_routes import run_cases

GLIDE = 'taillow swellow wingull swablu murkrow noctowl zubat golbat crobat'.split()
FLUTTER = 'butterfree beedrill venomoth ledyba ledian yanma beautifly dustox ninjask masquerain volbeat illumise'.split()
CONTROL = ['doduo', 'rattata', 'natu', 'magnemite']
TOWN = 'MAP_HOENN_DEWFORD_TOWN'
STEPS = [(key, 'POS', TOWN, x, y, 0) for key, x, y in (
    ('RIGHT',3,7), ('RIGHT',4,7), ('RIGHT',5,7), ('UP',5,6),
    ('DOWN',5,7), ('LEFT',4,7), ('LEFT',3,7), ('UP',3,6))]

# Begin a new step before the previous cycle ends. Interrupt
# the northward idle by facing the follower, press A and resume walking.
PAUSE = """
        if (sCoastIndex == 4)
        {
            if (sCoastIdle == 38) gPilotKeys = DPAD_DOWN;
            if (sCoastIdle == 60) gPilotKeys = A_BUTTON;
            if (++sCoastIdle < 84) return;
        }
        else if (++sCoastIdle < (sCoastIndex == 3 ? 47 : 30)) return;"""

PROBE = """
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        struct Sprite *player = &gSprites[gPlayerAvatar.spriteId];
        s16 shift = -sprite->y2;
        if (sprite->oam.priority != player->oam.priority || shift < 0 || shift > 4)
            gPilotResult[17] = 1;
        if (!sprite->invisible && abs(shift - gPilotResult[16]) > 1)
            gPilotResult[17] = 2;
        gPilotResult[16] = shift;
        if (shift > gPilotResult[18]) gPilotResult[18] = shift;
        if (!remaining && sprite->sLeaderX == MAP_OFFSET + 3)
        {
            if (sprite->sLeaderY == MAP_OFFSET + 7 && sprite->sTrailX == MAP_OFFSET + 4)
                gPilotResult[19] = shift;
            if (sprite->sLeaderY == MAP_OFFSET + 6)
                gPilotResult[20] = shift;
        }
    }
    if (sprite->sLeaderX == MAP_OFFSET + 5)
    {
        extern volatile u32 gPilotShot;
        extern u8 gPilotResult[];
        struct Sprite *player = &gSprites[gPlayerAvatar.spriteId];
        s16 x = sprite->x - player->x, y = sprite->y - player->y;
        if (sprite->sLeaderY == MAP_OFFSET + 7 && sprite->sTrailX == MAP_OFFSET + 4)
        {
            u8 i = gPilotResult[8]++;
            if (!i) gPilotResult[9] = tick;
            if (i < 48)
            {
                if (x != -16) gPilotResult[15] = 1;
                gPilotResult[24+i] = (((6-y) & 15) << 4) | frame | sprite->oam.matrixNum;
            }
            if (remaining == 8) gPilotShot = 21;
            if (i == 28)
            {
                gPilotResult[21] = -sprite->y2;
                gPilotShot = 22;
            }
        }
        if (sprite->sLeaderY == MAP_OFFSET + 6 && sprite->sTrailY == MAP_OFFSET + 7)
        {
            u8 i = gPilotResult[10]++;
            if (!i) gPilotResult[11] = tick;
            if (i < 40)
            {
                if (x != -remaining) gPilotResult[15] = 2;
                gPilotResult[72+i] = (((22-remaining-y) & 15) << 4) | frame | sprite->oam.matrixNum
                                      | 4;
            }
            if (remaining == 8) gPilotShot = 23;
            if (i == 33)
            {
                gPilotResult[22] = -sprite->y2;
                gPilotShot = 24;
            }
            if (greeting)
            {
                u8 j = gPilotResult[12]++;
                if (j < 12) gPilotResult[112+j] = 22-y;
                if (j == 5) gPilotShot = 25;
                if (j == 21) gPilotShot = 26;
            }
        }
    }
"""


def verify(row, species, baseline, delta):
    assert row[:2] == bytes([9,0]) and row[4:8] == bytes([3,6-delta,0,0]), (species,list(row[:24]))
    assert row[8] >= 48 and row[10] >= 40 and row[12] > 21, (species,list(row[:24]))
    lift = 0 if delta or baseline else 4
    assert row[16:23] == bytes([0,0,lift,lift,0,lift,0]), (species, list(row[:24]))
    if species in CONTROL or baseline:
        return
    assert row[15] == 0, (species,list(row[:24]))
    assert list(row[112:124]) == [1,2,3,4,4,4,4,3,2,1,0,0], (species,list(row[112:124]))
    flutter = species in FLUTTER
    wave = [1,2,3,3,3,2,2,1] if flutter else [1,1,2,3,4,4,4,4,3,3,3,2,2,2,1,1]
    for tick, samples in [(row[9],row[24:72]), (row[11],row[72:112])]:
        # RequestSpriteCopy is only made for a new pose after initial setup.
        flips = [i for i in range(1,len(samples)) if (samples[i]^samples[i-1]) & 1]
        assert len(flips) <= len(samples)//(8 if flutter else 16) + 1
        assert all(b-a == (8 if flutter else 16) for a,b in zip(flips, flips[1:]))
        for i, value in enumerate(samples):
            h = wave[((tick+i)//2) % len(wave)]
            if value & 4:
                h //= 2
            pose = ((tick+i)//(8 if flutter else 16)) % 2
            assert (value >> 4, value & 11) == (h, 8|pose), (species,i,value,tick,h,pose)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--quick', action='store_true')
    parser.add_argument('--plaza', action='store_true', help='Use an open lane away from the Center roof')
    parser.add_argument('--reference', type=Path, help='Compare controls to the --quick baseline emulator.log')
    args = parser.parse_args()
    build, out = args.build.resolve(), args.out.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build with DEWFORD_ACTIVE unset')
    out.mkdir(exist_ok=True,parents=True)
    species = ([GLIDE[0], FLUTTER[0]] if args.quick else GLIDE+FLUTTER) + CONTROL
    setup = driver.SETUP.replace('SPECIES_BLASTOISE', 'species[gPilotCase-1]').replace(
        '    u16 move = MOVE_SURF;', '''
    extern volatile u32 gPilotCase;
    static const u16 species[] = {''' + ', '.join('SPECIES_'+s.upper() for s in species) + '''};
    u16 move = MOVE_SURF;''')
    hook = driver.replace_once(driver.HOOK, '        if (++sCoastIdle < 30) return;', PAUSE)
    delta = 2 if args.plaza else 0
    steps = [(key, mode, area, x, y-delta, surf) for key,mode,area,x,y,surf in STEPS]
    probe = PROBE.replace('MAP_OFFSET + 7', f'MAP_OFFSET + {7-delta}').replace(
        'MAP_OFFSET + 6', f'MAP_OFFSET + {6-delta}')
    with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
        driver.instrument(build, steps, (TOWN,2,7-delta))
    source = args.baseline or driver.GAME/'src/party_follower.c'
    anchor = '    if (sprite->invisible || sprite->animCmdIndex != animationFrame)'
    (build/'src/party_follower.c').write_text(driver.replace_once(source.read_text(),anchor,probe+anchor))
    run_cases(build,out,len(species))
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)',(out/'emulator.log').read_text())
    assert len(records) == len(species)
    if args.reference:
        ref = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', args.reference.read_text())
        assert len(ref) >= len(CONTROL)
        for label, (_, old), (_, new) in zip(CONTROL,ref[-len(CONTROL):],records[-len(CONTROL):]):
            # The roof correction only changes the visual offset (bytes 16-22).
            assert old[:32] == new[:32] and old[46:] == new[46:], ('Control changed', label)
    for i, ((num, raw), sp) in enumerate(zip(records,species),1):
        assert int(num) == i
        row = bytes.fromhex(raw)
        verify(row,sp,args.baseline,delta)
        print('PASS',i,sp,'greeting frames',row[12])


if __name__ == '__main__':
    main()
