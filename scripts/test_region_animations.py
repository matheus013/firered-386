import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from PIL import Image
from prepare_hoenn_animations import required_tracks, read_tracks
from prepare_hoenn_doors import encode_4bpp

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / 'games/super-fire-red'
HEADER = GAME / 'src/data/tilesets/hoenn_pilot_anims.h'
TRACKS = json.loads((ROOT / 'docs/map-audits/hoenn-animations.json').read_text())['tracks']
CC = shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')


class AnimationTests(unittest.TestCase):
    def test_installed_frames_match_emerald_indices(self):
        self.assertEqual({track['name'] for track in TRACKS},
                         {'Flower', 'Water', 'SandWaterEdge', 'Waterfall', 'LandWaterEdge'})
        for track in TRACKS:
            hashes = set()
            for frame in track['frames']:
                path = GAME / 'data/tilesets/primary/hoenn_pilot/anim' / frame['file']
                with Image.open(path.with_suffix('.png')) as image:
                    data = encode_4bpp(image)
                self.assertEqual(len(data), track['count'] * 32)
                digest = hashlib.sha256(data).hexdigest()
                self.assertEqual(digest, frame['sha256'], path)
                hashes.add(digest)
            self.assertGreater(len(hashes), 1, track['name'])

    @unittest.skipUnless(CC, 'native C compiler required')
    def test_runtime_schedule_and_dma_ranges(self):
        # Compile the real callback with only asset loading and the DMA queue stubbed.
        # Distinct frame IDs reveal wrong animation order and repeated frame errors.
        ids = {f['file']: i for i, f in enumerate(
            (frame for t in TRACKS for frame in t['frames']), 1)}
        header = re.sub(r'INCBIN_U16\("([^"]+)"\)',
                        lambda m: '{' + str(ids[Path(m[1]).name]) + '}', HEADER.read_text())
        source = r'''
#include <stdio.h>
typedef unsigned short u16;
#define ARRAY_COUNT(a) (sizeof(a)/sizeof(*(a)))
#define TILE_SIZE_4BPP 32
#define TILE_OFFSET_4BPP(t) ((t)*TILE_SIZE_4BPP)
static unsigned char BG_VRAM[640 * TILE_SIZE_4BPP];
static u16 sPrimaryTilesetAnimCounter, sPrimaryTilesetAnimCounterMax;
static u16 sSecondaryTilesetAnimCounter, sSecondaryTilesetAnimCounterMax;
static void (*sPrimaryTilesetAnimCallback)(u16), (*sSecondaryTilesetAnimCallback)(u16);
static void AppendTilesetAnimToBuffer(const u16 *src, u16 *dst, u16 size) {
    printf("%u %u %td %u\n", sPrimaryTilesetAnimCounter, src[0],
           (unsigned char *)dst - BG_VRAM, size);
}
''' + header + r'''
int main(void) {
    InitTilesetAnim_HoennPilot();
    InitTilesetAnim_HoennPetalburgPilot();
    if (sPrimaryTilesetAnimCounterMax != 256) return 1;
    for (int i = 0; i < 512; i++) {
        if (++sPrimaryTilesetAnimCounter >= sPrimaryTilesetAnimCounterMax)
            sPrimaryTilesetAnimCounter = 0;
        sPrimaryTilesetAnimCallback(sPrimaryTilesetAnimCounter);
    }
    return 0;
}
'''
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / ('animation-test.exe' if os.name == 'nt' else 'animation-test')
            subprocess.run([CC, '-std=c99', '-x', 'c', '-', '-o', str(exe)],
                           input=source, text=True, check=True)
            calls = subprocess.check_output([str(exe)], text=True).splitlines()
        expected = []
        for tick in range(1, 513):
            timer = tick % 256
            for track in TRACKS:
                if timer % 16 == track['phase']:
                    seq = track['sequence']
                    frame = seq[(timer // 16) % len(seq)]
                    key = f"{track['name']}_{frame}.4bpp"
                    expected.append((timer, ids[key], track['start'] * 32, track['count'] * 32))
        self.assertEqual([tuple(map(int, c.split())) for c in calls], expected)

    def test_source_sequence_and_timing(self):
        source = 'void InitTilesetAnim_General(void) { sPrimaryTilesetAnimCounterMax = 256; }\n'
        source += 'void InitTilesetAnim_Petalburg(void) { sSecondaryTilesetAnimCallback = NULL; }\n'
        for phase, name in enumerate(('Flower', 'Water', 'SandWaterEdge', 'Waterfall', 'LandWaterEdge')):
            prefix = 'gTilesetAnims_General_' + name
            source += f'const u16 *const {prefix}[] = {{{prefix}_Frame0, {prefix}_Frame1, {prefix}_Frame0}};\n'
            for frame in (0, 1):
                source += f'{prefix}_Frame{frame}[] = INCGFX_U16("anim/{name}/{frame}.png", ".4bpp");\n'
            source += f'if (timer % 16 == {phase})\n QueueAnimTiles_General_{name}(timer / 16);\n'
            source += f'AppendTilesetAnimToBuffer({prefix}[i], (u16 *)(BG_VRAM + TILE_OFFSET_4BPP(508)), 4 * TILE_SIZE_4BPP);\n'
        tracks = read_tracks(source)
        self.assertEqual(len(tracks), 5)
        self.assertEqual(tracks[0]['sequence'], ['0', '1', '0'])
        self.assertEqual(tracks[4]['phase'], 4)
        self.assertEqual(tracks[0]['paths']['1'], 'anim/Flower/1.png')
        with self.assertRaises(ValueError):
            read_tracks(source.replace('timer % 16 == 0', 'timer % 8 == 0'))

    def test_half_open_dma_ranges(self):
        tracks = [dict(start=508, count=4)]
        for tile in (508, 509, 510, 511):
            self.assertEqual(required_tracks(tracks, {tile}), tracks)
        self.assertEqual(required_tracks(tracks, {507, 512}), [])

    def test_unrecognized_source_rejected(self):
        with self.assertRaises(ValueError):
            read_tracks('')


if __name__ == '__main__':
    unittest.main()
