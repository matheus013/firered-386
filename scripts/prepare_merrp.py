"""Stage the selected local Merrp art for subsequent GBA and desktop builds."""
from pathlib import Path
import argparse
import subprocess
import sys
import tempfile
import shutil

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graphics', type=Path)
    args = parser.parse_args()
    graphics = args.graphics.resolve()
    output = ROOT/'output'
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        folder = Path(temp)
        stage = folder/'overlay'
        for script, params in [
            ('import_partner_pack', ['--output', folder/'partners.4bpp']),
            ('import_merrp_people', [stage]),
            ('import_merrp_items', [stage]),
            ('import_merrp_effects', [stage, '--arrows', '--preview', output/'efeitos87.html']),
        ]:
            subprocess.run([sys.executable, '-B', ROOT/'scripts'/f'{script}.py',
                            graphics, *params], check=True)
        local = ROOT/'games/super-fire-red/output'
        local.mkdir(exist_ok=True)
        shutil.copytree(stage, local/'merrp', dirs_exist_ok=True)
        shutil.copyfile(folder/'partners.4bpp', local/'partners.4bpp')


if __name__ == '__main__':
    main()
