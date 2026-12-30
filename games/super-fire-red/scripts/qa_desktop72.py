"""Run the issue 72 desktop checks without keyboard or controller input."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

GAME = Path(__file__).resolve().parents[1]
PROBES = (
    ('dex', (), True),
    ('ui', (), False),
    ('mart', (), False),
    ('deposit', (), False),
    ('campaign_hints', (), True),
    ('wild', ('--stage','after'), True),
    ('wild', ('--stage','after','--reserve'), True),
    ('potion', (), False),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['windows','linux'], required=True)
    parser.add_argument('--prepare', action='store_true', help='Compile disposable probes in the Linux build environment')
    parser.add_argument('--save', type=Path, help='QA profile compatible with test_native_lan.py')
    parser.add_argument('--save-ptbr', type=Path, help='PT-BR QA profile for deletion cancellation')
    parser.add_argument('--wsl', help='On Windows use this WSL2 NAT distribution as LAN host')
    parser.add_argument('--list', action='store_true', help='Show commands without running them')
    args = parser.parse_args()
    if not args.prepare and not (args.save and args.save_ptbr):
        parser.error('Playback requires --save (English) and --save-ptbr (Portuguese)')
    if args.wsl and args.platform != 'windows':
        parser.error('--wsl requires the Windows client')

    def check(name, *flags):
        cmd = [sys.executable, str(GAME/'scripts'/('test_native'+name+'.py')), *map(str,flags)]
        print(subprocess.list2cmdline(cmd),flush=True)
        if not args.list:
            subprocess.run(cmd, cwd=GAME, check=True)

    target = ('--platform',args.platform)
    for name, flags, explicit in PROBES:
        action = ('--prepare',) if args.prepare else (('--run',) if explicit else ())
        check('_'+name, *target, *flags, *action)
    if args.prepare:
        return
    save = args.save.resolve()
    for module in ('rfu', 'save_recovery', 'option_matrix'):
        check('_'+module, *target, '--en', save, '--ptbr', args.save_ptbr.resolve())
    check('_choices', *target)
    check('_names', *target)
    check('_bag_action', *target, '--en', save, '--ptbr', args.save_ptbr.resolve())
    check('_field_bag', *target, '--en', save, '--ptbr', args.save_ptbr.resolve())
    if args.platform == 'windows':
        check('_filter_win')
        check('_pad_bag', '--en', save, '--ptbr', args.save_ptbr.resolve())
    check('_language_save', *target, '--en', save, '--ptbr', args.save_ptbr.resolve(), '--cancel')
    check('_language_save', *target, '--en', save, '--ptbr', args.save_ptbr.resolve())
    check('_options', *target, '--en', save, '--ptbr', args.save_ptbr.resolve())
    check('_cancel_save', *target, '--en', save, '--ptbr', args.save_ptbr.resolve())
    check('', *target, '--save',save,'--check-gba',GAME/'output/pokemon-g-world-dev.gba')
    binary = GAME/'output/pc'/args.platform/('pokemon-g-world.exe' if args.platform=='windows' else 'pokemon-g-world')
    peer = ('--wsl',args.wsl) if args.wsl else ()
    with tempfile.TemporaryDirectory(prefix='gw-link-') as folder:
        for mode, frames, suffix in [(1,3000,()),(2,5000,()),(3,4000,()),(1,3000,('--drop',))]:
            test = 'drop' if suffix else str(mode)
            check('_lan',binary,save,mode,frames,Path(folder)/test,*peer,*suffix)


if __name__ == '__main__':
    main()
