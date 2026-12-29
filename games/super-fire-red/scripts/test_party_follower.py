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
            if (s->sIcon == SPECIES_PIKACHU)
            {
                s16 dx = p->currentCoords.x - s->sTrailX;
                s16 dy = p->currentCoords.y - s->sTrailY;
                if ((HasPartnerFrames(s->sIcon)
                     ? s->oam.size != SPRITE_SIZE(32x32)
                     : !FieldGraphics(s->sIcon) || s->oam.size != SPRITE_SIZE(16x16))
                    || ((s->sPose >> 5) & 3) != (dx ? 2 : (dy < 0))
                    || s->oam.matrixNum != (dx > 0 ? 8 : 0))
                    gPilotResult[20] = 1;
                gPilotResult[25] |= dx > 0 ? 1 : dx < 0 ? 2 : dy > 0 ? 4 : 8;
            }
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
    if (final && GetMonData(&gPlayerParty[0], MON_DATA_SPECIES) == SPECIES_PIKACHU
        && gPilotResult[25] != 15)
        gPilotResult[20] = 1;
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
    import os
    directional = os.environ.get("FOLLOWER_DIRECTIONS") == "1"
    if directional:
        if coast.ACTIVE:
            raise ValueError("Run FOLLOWER_DIRECTIONS without DEWFORD_ACTIVE")
        from test_surf_mount import configure
        configure()
    original = coast.instrument

    def instrument(build, steps):
        # The journey normally builds from bare sources. Opt into the local art.
        if os.environ.get("FOLLOWER_PACK") == "1":
            import subprocess
            import sys
            subprocess.run([sys.executable, str(coast.GAME / "scripts/install_partner_pack.py"),
                            str(build), str(coast.GAME / "output/partners.4bpp")], check=True)
        shots = original(build, steps)
        add_probe(build)
        return shots

    out = coast.OUT.parent / ('follower-active' if coast.ACTIVE else 'follower')
    if directional:
        out = out.parent / 'follower-directions'
    with patch.object(coast, 'OUT', out), patch.object(coast, 'instrument', instrument):
        coast.main()
    report = json.loads((out / 'results.json').read_text())
    print('Follower checks passed:', report['inputs'], 'inputs')


if __name__ == '__main__':
    main()
