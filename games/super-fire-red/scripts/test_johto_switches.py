"""Walk two puzzle routes from Johto streets to the leader positions and back."""
import argparse
from unittest.mock import patch
from pathlib import Path

import test_dewford_journey as driver
from test_johto_platforms import trip
from test_victory_road import run_paths


def paths():
    trials = []
    for city,street,entry,legs in (
        ('VIOLET_CITY',(23,37),(9,19),'U6 L3 R5 U2 L5 U2 R6 L3 U4'),
        ('CIANWOOD_CITY',(15,45),(10,15),'U5 L6 U2 R6 U2 R4 L9 U2 R5 U2'),
    ):
        route = ''.join(s[0]*int(s[1:]) for s in legs.split())
        back = route[::-1].translate(str.maketrans('UDLR','DURL'))
        trials.append(trip('MAP_JOHTO_'+city,street,entry,route+back,{}))
    return trials


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build==driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/('sky-pre' if args.baseline else 'sky-post')
    out.mkdir(exist_ok=True)
    hook = driver.HOOK
    if not args.baseline:
        # Check both the initially blocked gates and the order of their release.
        marker = '        if (step->shot) gPilotShot = step->shot;'
        checks = """
        if (step->shot > 1 && sCoastIndex+1 < sStops[gPilotCase])
        {
            int n = step->shot - 1;
            if (gPilotCase == 1)
            {
                if (!!MapGridGetCollisionAt(11+MAP_OFFSET,12+MAP_OFFSET) != (n < 10)
                    || !!MapGridGetCollisionAt(9+MAP_OFFSET,8+MAP_OFFSET) != (n < 30))
                    gPilotResult[7] = 5;
            }
            else if (!!MapGridGetCollisionAt(10+MAP_OFFSET,7+MAP_OFFSET) != (n < 14)
                  || !!MapGridGetCollisionAt(17+MAP_OFFSET,7+MAP_OFFSET) != (n < 14)
                  || !!MapGridGetCollisionAt(10+MAP_OFFSET,5+MAP_OFFSET) != (n < 26)
                  || !!MapGridGetCollisionAt(10+MAP_OFFSET,3+MAP_OFFSET) != (n < 37))
                gPilotResult[7] = 6;
        }
"""
        hook = '#include "fieldmap.h"\n' + driver.replace_once(hook,marker,checks+marker)
    with patch.object(driver,'HOOK',hook):
        run_paths(build,out,paths())
