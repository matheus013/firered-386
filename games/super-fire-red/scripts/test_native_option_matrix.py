"""All text speeds x frames in English and PT-BR, with native acceleration sampled 1x to 10x."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

from PIL import Image
from test_native_options import CASES, GAME, OPEN, record


def capture(args, case):
    language, speed, frame = case
    folder = GAME/'output/options-matrix'/args.platform/language
    folder.mkdir(parents=True, exist_ok=True)
    exe = GAME/'output/pc'/args.platform/('pokemon-g-world.exe' if args.platform == 'windows' else 'pokemon-g-world')
    name = f'{language}-{speed}-{frame}'
    inputs = [16]*speed + [128]*5 + [16]*frame + [128]*2 + [16]*frame
    keys = OPEN + [(3300+i*10, key) for i, key in enumerate(inputs)]
    CASES[name] = keys, keys[-1][0]+30
    record(exe, folder, getattr(args, language), name)
    with Image.open(folder/(name+'.png')) as im:
        shot = im.convert('RGB').crop((160,40,1120,680)).resize((240,160),Image.Resampling.NEAREST)
        def crop(box):
            return shot.crop(box).tobytes()
        return (crop((145,60,210,70)), crop((145,110,210,120)),
                crop((145,130,210,140)), crop((8,48,16,157)), crop((20,23,100,39)))


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--platform', choices=['windows','linux'], required=True)
    for lang in ('en','ptbr'):
        p.add_argument('--'+lang, type=Path, required=True)
    args = p.parse_args()
    with ThreadPoolExecutor(max_workers=4) as pool:
        cases = list(product(('en','ptbr'), range(3), range(10)))
        results = dict(zip(cases, pool.map(lambda c: capture(args,c), cases)))
    for lang in ('en','ptbr'):
        for col, count in enumerate((3,10,10,10,1)):
            values = {results[lang,s,f][col] for s in range(3) for f in range(10)}
            assert len(values) == count, (lang,col,len(values))
            for s,f in product(range(3),range(10)):
                ref = results[lang,s,0] if col == 0 else results[lang,0,f]
                assert results[lang,s,f][col] == ref[col], (lang,s,f,col)
    assert results['en',0,0][4] != results['ptbr',0,0][4]
    print('PASS 60 combinations; 3 text speeds, 10 frame types, 10 acceleration values per language')
