"""Exercise the GBA marker projection against every registered expansion map."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'
DATA = GAME / 'src/data/region_map'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def cases():
    groups = read(GAME / 'data/maps/map_groups.json')
    layouts = {e['id']: e for e in read(GAME / 'data/layouts/layouts.json')['layouts'] if 'id' in e}
    sections = {e['id']: e for e in read(DATA / 'region_map_sections.json')['map_sections']}
    for group in groups['group_order']:
        for name in groups[group]:
            if not name.startswith(('Hoenn_', 'Johto_')):
                continue
            m = read(GAME / f'data/maps/{name}/map.json')
            sec = sections[m['region_map_section']]
            prefix = 'hoenn_' if name.startswith('Hoenn_') else ''
            box = [sec[prefix + key] for key in ('x', 'y', 'width', 'height')]
            layout = layouts[m['layout']]
            yield name, sec['id'], box, layout['width'], layout['height']


class RegionMarkers(unittest.TestCase):
    def test_section_positions(self):
        overlays = {
            'MAPSEC_PETALBURG_WOODS': ([0, 8, 1, 1], 'MAPSEC_ROUTE_104'),
            'MAPSEC_GRANITE_CAVE': ([1, 13, 1, 1], 'MAPSEC_ROUTE_106'),
            'MAPSEC_RUSTURF_TUNNEL': ([2, 5, 1, 1], 'MAPSEC_ROUTE_116'),
            'MAPSEC_SKY_PILLAR': ([19, 10, 1, 1], 'MAPSEC_ROUTE_131'),
            'MAPSEC_CAVE_OF_ORIGIN': ([21, 7, 1, 1], 'MAPSEC_SOOTOPOLIS_CITY'),
            'MAPSEC_VICTORY_ROAD': ([27, 9, 1, 1], 'MAPSEC_EVER_GRANDE_CITY'),
            'MAPSEC_JAGGED_PASS': ([6, 2, 1, 1], 'MAPSEC_MT_CHIMNEY'),
            'MAPSEC_JAGGED_PASS2': ([6, 2, 1, 1], 'MAPSEC_MT_CHIMNEY'),
            'MAPSEC_AQUA_HIDEOUT_OLD': ([19, 3, 1, 1], 'MAPSEC_LILYCOVE_CITY'),
            'MAPSEC_ISLAND_CAVE': ([0, 10, 1, 1], 'MAPSEC_ROUTE_105'),
            'MAPSEC_DESERT_RUINS': ([8, 3, 1, 1], 'MAPSEC_ROUTE_111'),
            'MAPSEC_ANCIENT_TOMB': ([13, 2, 1, 1], 'MAPSEC_ROUTE_120'),
            'MAPSEC_METEOR_FALLS2': ([6, 8, 1, 1], 'MAPSEC_ROUTE_103'),
            'MAPSEC_SCORCHED_SLAB': ([13, 0, 1, 1], 'MAPSEC_ROUTE_120'),
            'MAPSEC_SEAFLOOR_CAVERN': ([24, 9, 1, 1], 'MAPSEC_ROUTE_128'),
        }
        for name, section, box, width, height in cases():
            x, y, w, h = box
            self.assertTrue(min(w, h, width, height) > 0, name)
            region = name.split('_')[0].lower()
            grid = [line.strip(' {},').split(', ') for line in
                    (DATA / f'region_map_layout_{region}.h').read_text().splitlines()
                    if line.startswith('    {')]
            if section in overlays:
                expected_box, surface = overlays[section]
                self.assertEqual(box, expected_box)
                self.assertEqual(grid[y][x], surface)
            else:
                points = [(i, j) for j, row in enumerate(grid) for i, s in enumerate(row) if s == section]
                self.assertTrue(points, name)
                self.assertTrue(all(x <= i < x+w and y <= j < y+h for i, j in points), name)

    @unittest.skipUnless(shutil.which('gcc'), 'host gcc required')
    def test_compiled_projection(self):
        source = (GAME / 'src/region_map.c').read_text()
        project = source[source.index('static void PositionPlayerOnPage('):]
        project = project[:project.index('\n}') + 2]
        route26 = source[source.index('        if (gMapHeader.regionMapSectionId == MAPSEC_ROUTE_26)'):]
        route26 = route26[:route26.index('        PositionPlayerOnPage(')]
        maps = list(cases())
        heights = {name: height for name, _, _, _, height in maps}
        ids = [e['id'] for e in read(DATA / 'region_map_sections.json')['map_sections']]
        if 'MAPSEC_NONE' not in ids:
            ids.append('MAPSEC_NONE')
        harness = """
#include <assert.h>
#include <stdint.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
enum { REGIONMAP_HOENN, REGIONMAP_JOHTO, LAYER_MAP, MAP_HEIGHT=15 };
enum { """ + ','.join(ids) + """ };
#define KANTO_MAPSEC_START MAPSEC_PALLET_TOWN
#include "region_map_layout_hoenn.h"
#include "region_map_layout_johto.h"
static struct { int x,y; } cursor, *sMapCursor = &cursor;
static u16 sHoennMapSectionTopLeftCorners[256][2], sHoennMapSectionDimensions[256][2];
static u16 sMapSectionTopLeftCorners[256][2], sMapSectionDimensions[256][2];
static int scroll;
static int GetRegionMapScroll(int region) { return scroll; }
static int GetPageMapSection(int region,int layer,int y,int x) {
    assert(y>=0 && y<15);
    assert(x>=0 && x<(region==REGIONMAP_HOENN ? REGIONMAP_HOENN_WIDTH : REGIONMAP_JOHTO_WIDTH));
    return region==REGIONMAP_HOENN ? sRegionMapSections_Hoenn[y][x] : sRegionMapSections_Johto[y][x];
}
""" + project + """
#define MAP_NUM(n) (n)
#define MAP(n) (n)
#define Overworld_GetMapHeaderByGroupAndId(n) (&headers[n])
enum { MAP_JOHTO_ROUTE26, MAP_JOHTO_ROUTE26NORTH };
static struct Layout { int height; } layouts[2];
enum { MAP_TYPE_INDOOR = 1 };
struct WarpEvent { int y, warpId; };
static struct Events { int warpCount; struct WarpEvent warps[2]; } doors, indoor;
static struct Header { struct Layout *mapLayout; int regionMapSectionId, mapType; struct Events *events; } headers[2],gMapHeader;
static struct Save { struct { int mapNum; } location; } save, *gSaveBlock1Ptr=&save;
static void check(int region,int section,int left,int top,int w,int h,int width,int mapHeight,int north,int door,int expectedRow) {
    int hoenn=region==REGIONMAP_HOENN;
    int index=hoenn ? section : section-KANTO_MAPSEC_START;
    int limit=(hoenn ? REGIONMAP_HOENN_WIDTH : REGIONMAP_JOHTO_WIDTH)-22;
    u16 *pos=(hoenn ? sHoennMapSectionTopLeftCorners : sMapSectionTopLeftCorners)[index];
    u16 *size=(hoenn ? sHoennMapSectionDimensions : sMapSectionDimensions)[index];
    pos[0]=left; pos[1]=top; size[0]=w; size[1]=h;
    scroll=left<11 ? 0 : left-11>limit ? limit : left-11;
    gMapHeader.regionMapSectionId=section;
    save.location.mapNum=door>=0 ? 2 : north;
    gMapHeader.mapType=door>=0 ? MAP_TYPE_INDOOR : 0;
    gMapHeader.events=&indoor;
    indoor.warpCount=1;
    indoor.warps[0].warpId=door;
    for(int row=0;row<mapHeight;row++) for(int x=0;x<width;x++) {
        int y=row, height=mapHeight;
        struct Header *mapHeader;
""" + route26 + """
        PositionPlayerOnPage(region,section,width,height,x,y);
        assert(cursor.x>=0 && cursor.x<22);
        if(section==MAPSEC_ROUTE_26) {
            int offset=north ? 0 : layouts[1].height;
            assert(cursor.y==top+((door>=0 ? expectedRow : row)+offset)*h/(layouts[0].height+layouts[1].height));
        }
        int tile=GetPageMapSection(region,LAYER_MAP,cursor.y,cursor.x+scroll);
        if(section==MAPSEC_PETALBURG_WOODS) assert(tile==MAPSEC_ROUTE_104);
        else if(section==MAPSEC_GRANITE_CAVE) assert(tile==MAPSEC_ROUTE_106);
        else if(section==MAPSEC_RUSTURF_TUNNEL) assert(tile==MAPSEC_ROUTE_116);
        else if(section==MAPSEC_SKY_PILLAR) assert(tile==MAPSEC_ROUTE_131);
        else if(section==MAPSEC_CAVE_OF_ORIGIN) assert(tile==MAPSEC_SOOTOPOLIS_CITY);
        else if(section==MAPSEC_VICTORY_ROAD) assert(tile==MAPSEC_EVER_GRANDE_CITY);
        else if(section==MAPSEC_JAGGED_PASS) assert(tile==MAPSEC_MT_CHIMNEY);
        else if(section==MAPSEC_JAGGED_PASS2) assert(tile==MAPSEC_MT_CHIMNEY);
        else if(section==MAPSEC_AQUA_HIDEOUT_OLD) assert(tile==MAPSEC_LILYCOVE_CITY);
        else if(section==MAPSEC_ISLAND_CAVE) assert(tile==MAPSEC_ROUTE_105);
        else if(section==MAPSEC_DESERT_RUINS) assert(tile==MAPSEC_ROUTE_111);
        else if(section==MAPSEC_ANCIENT_TOMB) assert(tile==MAPSEC_ROUTE_120);
        else if(section==MAPSEC_METEOR_FALLS2) assert(tile==MAPSEC_ROUTE_103);
        else if(section==MAPSEC_SCORCHED_SLAB) assert(tile==MAPSEC_ROUTE_120);
        else if(section==MAPSEC_SEAFLOOR_CAVERN) assert(tile==MAPSEC_ROUTE_128);
        else assert(tile==section);
    }
}
int main(void) {
"""
        for i, name in enumerate(('Johto_Route26', 'Johto_Route26North')):
            harness += f'layouts[{i}].height={heights[name]};headers[{i}].mapLayout=&layouts[{i}];\n'
        route = read(GAME / 'data/maps/Johto_Route26/map.json')['warp_events']
        self.assertEqual(len(route), 2)
        harness += 'headers[0].events=&doors;doors.warpCount=2;\n'
        for slot, warp in enumerate(route):
            harness += f"doors.warps[{slot}].y={warp['y']};\n"
        for name, section, box, width, height in maps:
            region = name.split('_')[0].upper()
            north = int(name == 'Johto_Route26North')
            door = expected_row = -1
            if name.startswith('Johto_Route26_House'):
                room = read(GAME / 'data/maps' / name / 'map.json')
                self.assertEqual(room['map_type'], 'MAP_TYPE_INDOOR')
                door = int(room['warp_events'][0]['dest_warp_id'])
                expected_row = next(w['y'] for w in route if w['dest_map'] == room['id'])
            harness += f'check(REGIONMAP_{region},{section},{",".join(map(str, box))},{width},{height},{north},{door},{expected_row});\n'
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'markers.exe'
            subprocess.run(['gcc', '-x', 'c', '-', '-I', str(DATA), '-o', str(exe)],
                           text=True, input=harness + 'return 0;}\n', check=True)
            subprocess.run([str(exe)], cwd=tmp, check=True)


if __name__ == '__main__':
    unittest.main()
