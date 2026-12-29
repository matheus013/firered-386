"""Enable a local companion pack in a disposable FireRed build."""
from pathlib import Path
import argparse
import shutil

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('pack', type=Path)
    args = parser.parse_args()
    if args.build.resolve() == Path(__file__).resolve().parents[1]:
        parser.error('Use a disposable build')
    data = args.pack.read_bytes()
    if len(data) not in (440*3140, 443*3140):
        parser.error('Regenerate with scripts/prepare_merrp.py (palette and spacing data required)')
    overlay = args.pack.parent/'merrp'
    if overlay.is_dir():
        # Never copy arbitrary scripts from the graphics directory.
        files = ['src/data/item_icon_table.h', 'src/data/graphics/items.h', 'include/graphics.h']
        files += [f'graphics/object_events/pics/people/{n}.png'
                  for n in ('nurse','little_boy','fat_man','woman_3','old_woman')]
        files += [f'graphics/field_effects/pics/{n}.png' for n in ('arrow', 'tall_grass')]
        files += [f'graphics/items/icons/{n}.png' for n in ('hm','magma_emblem','old_sea_map')]
        files += [f'graphics/items/icon_palettes/{n}.pal' for n in ('magma_emblem','old_sea_map')]
        for name in files:
            shutil.copyfile(overlay/name, args.build/name)
    header = args.build/'include/party_follower.h'
    events = args.build/'data/event_scripts.s'
    if 'gPartnerFrames:' not in events.read_text():
        with events.open('a') as stream:
            stream.write('\n.align 2\n.global gPartnerFrames\ngPartnerFrames:\n.incbin "data/partners.4bpp"\n')
    (args.build/'data/partners.4bpp').write_bytes(data)
    # Also clear this option when reinstalling a legacy pack on the same build.
    define = '#define GWORLD_CASTFORM 1\n'
    old = header.read_text()
    text = old.replace(define, '')
    if '#define GWORLD_PARTNERS' not in text:
        text += '\n#define GWORLD_PARTNERS 1\n'
    if len(data) == 443*3140:
        text += define
    if text != old:
        header.write_text(text)

if __name__ == '__main__':
    main()
