"""Check the first party icon during the existing mGBA round trip.

Run like test_dewford_journey.py, optionally with DEWFORD_ACTIVE=1.
Only the disposable build gets a probe, called after each settled input.
"""
import json
from unittest.mock import patch
import test_dewford_journey as coast


PROBE = """
extern u8 gPilotResult[];
void CheckPartyFollower(bool8 surfing, bool8 final)
{
    u8 i, count = 0;
    bool8 inside = GetCurrentMapType() == MAP_TYPE_INDOOR;
    for (i = 0; i < MAX_SPRITES; i++)
    {
        struct Sprite *s = &gSprites[i];
        if (!s->inUse || s->template != &sFollowerTemplate)
            continue;
        count++;
        if (!s->invisible)
        {
            struct ObjectEvent *p = &gObjectEvents[gPlayerAvatar.objectEventId];
            if (s->sIcon != GetMonData(&gPlayerParty[0], MON_DATA_SPECIES)
                || abs(p->currentCoords.x - s->sTrailX) + abs(p->currentCoords.y - s->sTrailY) != 1)
                gPilotResult[20] = 1;
            gPilotResult[21] = 1;
            if (final)
                gPilotResult[22] = 1;
        }
    }
    if (count > 1 || ((surfing || inside) && count))
        gPilotResult[20] = 1;
    if (surfing)
        gPilotResult[23] = 1;
    if (inside)
        gPilotResult[24] = 1;
    if (final && (gPilotResult[20] || !gPilotResult[21] || !gPilotResult[22]
                  || !gPilotResult[23] || !gPilotResult[24]))
        gPilotResult[7] = 4;
}
"""


def add_probe(build):
    source = build / 'src/party_follower.c'
    source.write_text(source.read_text() + PROBE)
    main = build / 'src/main.c'
    anchor = '        if (step->shot) gPilotShot = step->shot;'
    call = '''        CheckPartyFollower(surf, sCoastIndex + 1 == ARRAY_COUNT(sCoastSteps));
'''
    text = coast.replace_once(main.read_text(), '#include "global.h"',
                              '#include "global.h"\nvoid CheckPartyFollower(bool8, bool8);')
    main.write_text(coast.replace_once(text, anchor, call + anchor))


def main():
    original = coast.instrument

    def instrument(build, steps):
        shots = original(build, steps)
        add_probe(build)
        return shots

    out = coast.OUT.parent / ('follower-active' if coast.ACTIVE else 'follower')
    with patch.object(coast, 'OUT', out), patch.object(coast, 'instrument', instrument):
        coast.main()
    report = json.loads((out / 'results.json').read_text())
    print('Follower checks passed:', report['inputs'], 'inputs')


if __name__ == '__main__':
    main()
