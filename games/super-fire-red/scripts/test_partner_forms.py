"""Run 28 Unown and controlled Castform weather cases in a disposable mGBA build."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import test_follower_corner as corner

LETTERS = [*'abcdefghijklmnopqrstuvwxyz', 'exclamation', 'question']
WEATHER = {'none': 385, 'sunny': 440, 'rain': 441, 'rain_thunderstorm': 441,
           'snow': 442, 'downpour': 441, 'drought': 440, 'shade': 385}
CASES = {'unown_' + c: 412 + i if i else 201 for i, c in enumerate(LETTERS)}
CASES.update({'castform_' + kind: value for kind, value in WEATHER.items()})


def check_form(row, folder, case, baseline, _):
    case = case.removeprefix('probe_')
    expected = 385 if baseline and case.startswith('castform_') else CASES[case]
    actual = int.from_bytes(row[20:22], 'little')
    if case.startswith('castform_') and not baseline:
        assert row[104] == 1 and int.from_bytes(row[105:107], 'little') == 385, case
    assert actual == expected, (case, expected, actual)
    assert all(row[24+5*i] == 1 for i in range(16)), (case, row[24:104])
    assert len(list(folder.glob('corner-case1-step*.png'))) == 8, case
    print('PASS', case, actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--baseline', action='store_true', help='Legacy pack with only normal Castform')
    args = parser.parse_args()
    build = args.build.resolve()
    driver = corner.journey
    if build == driver.GAME.resolve() or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    assert ('#define GWORLD_CASTFORM' in (build/'include/party_follower.h').read_text()) != args.baseline
    # Map test-only roster names to actual species, then generate personalities
    # through CreateMon so GetIconSpecies takes the ordinary Unown path.
    roster = ''.join(f'#define SPECIES_PROBE_{n.upper()} SPECIES_{n.split("_")[0].upper()}\n'
                     for n in CASES)
    ids = [(i & 3) | ((i & 12) << 6) | ((i & 48) << 12) for i in range(28)] + [0] * len(WEATHER)
    roster += 'static const u32 sFormPid[] = {' + ','.join(map(str, ids)) + '};\n'
    # The corner helper prepends its roster, so put the aliases at the top
    # of the instrumented overworld source before compiling.
    instrument = driver.instrument

    def prepare(*params, **kwargs):
        with patch.object(driver, 'SETUP', roster + driver.SETUP):
            return instrument(*params, **kwargs)

    setup = driver.replace_once(driver.SETUP, 'SPECIES_BLASTOISE, 100, 31, FALSE, 0,',
                                'SPECIES_BLASTOISE, 100, 31, TRUE, sFormPid[gPilotCase-1],')
    probe = corner.PROBE.replace('sample[0] = 1;', '''if (remaining == 10)
        {
            gPilotResult[104] = 1;
            gPilotResult[105] = sprite->sIcon;
            gPilotResult[106] = sprite->sIcon >> 8;
        }
        gPilotResult[20] = sprite->sIcon;
        gPilotResult[21] = sprite->sIcon >> 8;
        sample[0] = animationFrame < 6 && size == 512
            && tiles == gPartnerFrames[sprite->sIcon].frames[animationFrame];''')
    source = (build/'src/party_follower.c').read_text()
    if not args.baseline:
        # Replace only the weather input. Do not change the map or start a
        # weather effect such as FireRed's unfinished drought animation.
        weather = ', '.join('WEATHER_' + name.upper() for name in WEATHER)
        source = driver.replace_once(source, 'return CastformSheet(GetCurrentWeather());',
            '''{
        extern volatile u32 gPilotCase;
        static const u8 conditions[] = {''' + weather + '''};
        extern u8 gPilotResult[];
        return CastformSheet(gPilotResult[104] ? conditions[gPilotCase - 29] : WEATHER_NONE);
    }''')
    names = ['probe_' + n for n in CASES]
    with TemporaryDirectory() as temp:
        src = Path(temp)/'party_follower.c'
        src.write_text(source)
        with patch.dict(corner.BANKS, {'forms': names}), patch.object(driver, 'SETUP', setup), \
                patch.object(driver, 'instrument', prepare), patch.object(corner, 'PROBE', probe), \
                patch.object(corner, 'check_corner', check_form):
            corner.run(build, src, args.out.resolve(), args.baseline, bank='forms')


if __name__ == '__main__':
    main()
