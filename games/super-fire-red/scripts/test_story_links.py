"""Compare regional story guidance in two disposable mGBA builds."""
import argparse
import base64
from pathlib import Path
from unittest.mock import patch

from PIL import Image
import test_dewford_journey as driver
from test_victory_road import run_paths

# Each case starts directly below the speaker, facing north.
VIEWS = [
    ('Rota 15 · retorno', 'ROUTE15_WEST_ENTRANCE_2F', 5, 6, 'FlagSet(FLAG_GOT_EXP_SHARE_FROM_OAKS_AIDE);'),
    ('Ecruteak · invasão Rocket', 'JOHTO_ECRUTEAK_CITY_BATTLE_TOWER_LOBBY', 9, 7,
     'VarSet(VAR_JOHTO_STORY, 3); VarSet(VAR_0x402D, 3);'),
    ('Slateport · após Magma', 'HOENN_SLATEPORT_CITY_STERNS_SHIPYARD_2F', 8, 5, 'VarSet(VAR_HOENN_STORY, 9);'),
    ('Porto de Olivine · antes da Liga', 'JOHTO_OLIVINE_CITY_PORT_INSIDE', 5, 4, 'FlagClear(FLAG_SYS_GAME_CLEAR);'),
    ('National Park · tentativa usada', 'JOHTO_NATIONAL_PARK', 17, 19,
     'gSaveBlock2Ptr->challenge.encounters[MAPSEC_ROUTE_35 / 8] |= 1 << (MAPSEC_ROUTE_35 % 8);'),
    ('Mossdeep · Latios', 'HOENN_MOSSDEEP_CITY', 67, 17, 'FlagSet(FLAG_0x8F9);'),
    ('Centro Espacial · Jirachi', 'HOENN_MOSSDEEP_CITY_SPACE_CENTER_2F', 6, 3, 'FlagSet(FLAG_0x8F9);'),
]
HOME = 'PALLET_TOWN_PLAYERS_HOUSE_1F'
for label, state in [
    ('Pallet · depois da Liga', ''),
    ('Pallet · vitória em Johto', 'VarSet(VAR_JOHTO_STORY, 4);'),
    ('Pallet · vitória em Hoenn', 'VarSet(VAR_HOENN_STORY, 19);'),
    ('Pallet · dois relatórios', 'VarSet(VAR_JOHTO_STORY, 4); VarSet(VAR_HOENN_STORY, 19); VarSet(VAR_REGIONAL_REPORTS, 3);'),
    ('Pallet · transmissão final', 'VarSet(VAR_JOHTO_STORY, 4); VarSet(VAR_HOENN_STORY, 19); VarSet(VAR_REGIONAL_REPORTS, 4); VarSet(VAR_0x40D2, 1);'),
]:
    VIEWS.append((label, HOME, 6, 2, 'FlagSet(FLAG_SYS_GAME_CLEAR); ' + state))

INPUT = """
    if (sCoastIndex == sStops[gPilotCase-1] + 1) {
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 25) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 175) {
            if (field) gPilotResult[7] = 4;
            gPilotShot = 21;
        }
        if (!field && sCoastFrames >= 210 && sCoastFrames % 20 == 0) gPilotKeys = B_BUTTON;
        if (sCoastFrames < 550 || !field) return;
    }
"""


def capture(build, pt):
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        raise ValueError('Use a disposable compiled copy')
    out = build / ('story-pt' if pt else 'story-en')
    out.mkdir(exist_ok=True)
    paths = []
    config = '    WarpIntoMap();\n    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
    if pt:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    config += '    if (gPilotCase >= 5 && gPilotCase <= 7) { Nuzlocke_ChooseMode(GAME_MODE_HARDCORE); Nuzlocke_Start(); }\n'
    checks = [('Film', HOME, 6, 2, 'FlagClear(FLAG_SYS_GAME_CLEAR);')]
    for reports, done in [(0, 0), (1, 0), (2, 0), (4, 0), (5, 1)]:
        checks.append(('Reports', HOME, 6, 2, 'FlagSet(FLAG_SYS_GAME_CLEAR); '
                       'VarSet(VAR_JOHTO_STORY, 4); VarSet(VAR_HOENN_STORY, 19); '
                       f'VarSet(VAR_REGIONAL_REPORTS, {reports}); VarSet(VAR_0x40D2, {done});'))
    checks.append(('Radio', HOME, 6, 2, 'FlagSet(FLAG_SYS_GAME_CLEAR); VarSet(VAR_HOENN_STORY, 18);'))
    for i, (_, name, x, y, code) in enumerate(VIEWS + checks, 1):
        pos = ('MAP_' + name, x, y)
        paths.append([pos, ('UP', *pos)])
        config += f'    if (gPilotCase == {i}) {{ {code} }}\n'
    includes = '#include "game_settings.h"\n#include "nuzlocke.h"\n#include "constants/region_map_sections.h"\n'
    if (build / 'data/maps/PalletTown_PlayersHouse_1F/scripts.inc').read_text().find('PalletNews:') < 0:
        paths = paths[:len(VIEWS)]
    setup = includes + driver.replace_once(driver.SETUP, '    WarpIntoMap();', config)
    marker = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, marker, INPUT + marker)
    # The coastal fixture marks all expansion trainers defeated. Restore the raid state last.
    setup = setup.rstrip().removesuffix('}') + """
    if (gPilotCase == 2) {
        FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
        FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    }
}
"""
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    if len(paths) > len(VIEWS):
        frames = [(out / f"sea-case{i}-step20.png").read_bytes() for i in range(8, len(paths)+1)]
        if len(set(frames)) != len(frames):
            raise AssertionError("Repeated Pallet news across distinct milestones")


def render(a, b, dest):
    html = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G World · Histórias</title>
<style>body{color:#f2fcff;background:#101929;font:16px system-ui;max-width:1040px;margin:3% auto;padding:0 3%}
section{display:grid;gap:16px;grid-template-columns:1fr 1fr}h2{color:#6ce3ca} img{width:100%;image-rendering:pixelated;margin-top:7px;border-radius:5px}
@media(max-width:600px){section{grid-template-columns:1fr}}</style><h1>G World · Histórias das três regiões</h1>
<p>mGBA · PT-BR · Cenários preparados no mesmo local e com o mesmo progresso.</p>''']
    for i, (title, *_) in enumerate(VIEWS, 1):
        html.append(f'<h2>{title}</h2><section>')
        pair = []
        for label, folder in [('Antes · 225f0b83', a), ('Depois', b)]:
            path = folder/f'sea-case{i}-step20.png'
            with Image.open(path) as im:
                rgb = im.convert('RGB')
                if rgb.getcolors(10) is not None:
                    raise ValueError(path)
                pair.append(rgb.crop((0,112,240,160)).tobytes())
            data = base64.b64encode(path.read_bytes()).decode()
            html.append(f'<div>{label}<img alt="{title} · {label}" src="data:image/png;base64,{data}"></div>')
        if pair[0] == pair[1]:
            raise ValueError(f'Unchanged dialogue in case {i}')
        html.append('</section>')
    dest.write_text('\n'.join(html) + '</html>', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ptbr', action='store_true')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--capture', type=Path)
    mode.add_argument('--render', type=Path, nargs=3)
    args = parser.parse_args()
    if args.capture:
        capture(args.capture.resolve(), args.ptbr)
    else:
        render(*args.render)
