"""Check ground response on controlled Dewford tiles in a disposable mGBA build."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import test_follower_corner as corner

# The trail tile at (5, 7) defaults to sand. Use actual Hoenn tiles for every case.
CASES = ["pikachu", "bulbasaur", "squirtle", "charmander", "magnemite", "eevee"]
GROUND = [0x21, 2, 0x16, 0x17, 2, 0x21]
TILES = """
    if (!sCoastIndex && field && !gPilotResult[118])
    {
        static const u16 tiles[] = {0x124, 0x0d, 0xc9, 0x157, 0x0d, 0x124};
        MapGridSetMetatileIdAt(MAP_OFFSET+5, MAP_OFFSET+7, tiles[gPilotCase-1]);
        CurrentMapDrawMetatileAt(MAP_OFFSET+5, MAP_OFFSET+7);
        gPilotResult[118] = 1;
    }
"""
START = """
    if (sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6)
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotCase;
        // The leader has already stepped off this tile. Model the lower end
        // of a stair without making the approach path inaccessible.
        if (gPilotCase == 6)
            MapGridSetMetatileEntryAt(sprite->sTrailX, sprite->sTrailY, 0x4124);
        gPilotResult[119] = MapGridGetMetatileBehaviorAt(sprite->sTrailX, sprite->sTrailY);
    }
"""
OCCUPANCY = """
    // Place a test-only object on the companion tile, first below the stairs,
    // then on the same layer. Restore its slot before rendering the real step.
    if (sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6 && elevation == 4)
    {
        extern u8 gPilotResult[];
        u8 slot;
        for (slot = 0; slot < OBJECT_EVENTS_COUNT; ++slot)
        {
            struct ObjectEvent *npc = &gObjectEvents[slot];
            if (!npc->active)
            {
                struct ObjectEvent backup = *npc;
                npc->active = TRUE;
                npc->currentCoords.x = sprite->sTrailX;
                npc->currentCoords.y = sprite->sTrailY;
                npc->currentElevation = 3;
                if (GetObjectEventIdByPosition(sprite->sTrailX, sprite->sTrailY, elevation) == OBJECT_EVENTS_COUNT)
                    gPilotResult[121] |= 1;
                npc->currentElevation = 4;
                if (GetObjectEventIdByPosition(sprite->sTrailX, sprite->sTrailY, elevation) == slot)
                    gPilotResult[121] |= 2;
                *npc = backup;
                break;
            }
        }
    }
"""
BEFORE = """
    {
        s16 originalY = sprite->y;
"""
AFTER = """
        if (sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6)
        {
            extern u8 gPilotResult[];
            gPilotResult[24 + remaining] = sprite->y - originalY + 8;
        }
    }
"""
SHOT = """
    if (sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6 && remaining % 2 == 0)
    {
        extern volatile u32 gPilotShot;
        gPilotShot = 1 + remaining;
    }
"""


def check(row, folder, name, baseline, _):
    assert row[119] == GROUND[CASES.index(name)], (name, row[119])
    offsets = [value - 8 for value in row[24:40]]
    expected = [0] * 16
    if not baseline and name != "magnemite":
        if name in ("pikachu", "eevee"):
            expected[2:6] = [1] * 4
        else:
            expected[4:13] = [-1] * 9
    assert offsets == expected, (name, offsets)
    if name == "eevee":
        # Ground level 3 maps to priority 2, stair level 4 maps to 1. Read
        # this before the separate 32px eave correction lowers both by one.
        assert row[120] == (2 if baseline else 1), row[120]
        if not baseline:
            assert row[121] == 3, row[121]
    for i in range(0, 16, 2):
        assert (folder / f"corner-case1-step{i}.png").stat().st_size > 0
    print("PASS", name, row[119], offsets, row[120])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--source", type=Path, default=corner.journey.GAME / "src/party_follower.c")
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    driver = corner.journey
    code = args.source.read_text(encoding="utf8")
    start = "    if ((x == sprite->sTrailX" if args.baseline else "    terrain = MapGridGetMetatileBehaviorAt(sprite->sTrailX"
    code = driver.replace_once(code, start, START + start)
    if not args.baseline:
        anchor = "    elevation = TrailElevation(sprite, player->previousElevation);"
        code = driver.replace_once(code, anchor, anchor + OCCUPANCY)
    layer = "    EaseEaveOffset(sprite, remaining);"
    code = driver.replace_once(code, layer, """
    {
        extern u8 gPilotResult[];
        gPilotResult[120] = sprite->oam.priority;
    }
""" + layer)
    move = "" if args.baseline else "    sprite->y += TerrainStep(sprite, terrain, remaining);\n"
    draw = "    DrawFollower(sprite, remaining);"
    code = driver.replace_once(code, move + draw, BEFORE + move + AFTER + draw)
    anchor = "    if (arrived && field && surf == step->surfing)"
    hook = '#include "field_camera.h"\n#include "fieldmap.h"\n' + driver.replace_once(driver.HOOK, anchor, TILES + anchor)
    with TemporaryDirectory() as tmp, patch.dict(corner.BANKS, {"terrain": CASES}), \
            patch.object(driver, "HOOK", hook), patch.object(corner, "check_corner", check), \
            patch.object(corner, "PROBE", SHOT):
        source = Path(tmp) / "party_follower.c"
        source.write_text(code, encoding="utf8")
        corner.run(args.build.resolve(), source, args.out.resolve(), args.baseline, bank="terrain")


if __name__ == "__main__":
    main()
