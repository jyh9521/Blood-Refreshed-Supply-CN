"""Install the built translation into the game folder, or remove it.

Packages are added beside the game's own files. Subtitles can only be read from the loose
.srt files, so those are replaced and the originals are kept as <name>.original.
"""
import argparse
import os
import re
import shutil
import sys
from pathlib import Path

from settings import ADDONS, KEPT

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = 'BloodCN.kpf'
PLACES = [Path('mods')] + [Path('addons') / name for name in ADDONS]


def subtitles(folder, ending):
    """Relative paths of the subtitle files below movie and addons that have this ending."""
    found = [p for top in ('movie', 'addons') for p in (folder / top).rglob('*' + ending)]
    return sorted(p.relative_to(folder) for p in found)


def is_chinese(path):
    return bool(re.search('[\u4e00-\u9fff]', path.read_bytes().decode('utf-8', 'ignore')))


def kept_copy(path):
    return path.with_name(path.name + KEPT)


def install(game, dist):
    if not (dist / 'mods' / PACKAGE).exists():
        raise SystemExit(f'{dist / "mods" / PACKAGE} not found, run build.py first')
    done = []
    for place in PLACES:
        source = dist / place / PACKAGE
        # an add-on the player does not have is skipped
        if source.exists() and (place == PLACES[0] or (game / place).is_dir()):
            (game / place).mkdir(exist_ok=True)
            shutil.copyfile(source, game / place / PACKAGE)
            done.append(place / PACKAGE)
    for name in subtitles(dist, '.srt'):
        target = game / name
        if target.exists():
            # an original file is kept again after a game update has put it back
            if not is_chinese(target):
                shutil.copyfile(target, kept_copy(target))
            shutil.copyfile(dist / name, target)
            done.append(name)
    return done


def remove(game):
    done = []
    for place in PLACES:
        if (game / place / PACKAGE).exists():
            (game / place / PACKAGE).unlink()
            done.append(place / PACKAGE)
    for name in subtitles(game, '.srt' + KEPT):
        target = (game / name).with_name(name.name.removesuffix(KEPT))
        if target.exists() and not is_chinese(target):
            (game / name).unlink()
        else:
            os.replace(game / name, target)
        done.append(name.with_name(target.name))
    mods = game / PLACES[0]
    if done and mods.is_dir() and not any(mods.iterdir()):
        mods.rmdir()
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game', required=True, type=Path, help='game folder')
    ap.add_argument('--dist', type=Path, default=ROOT / 'dist')
    ap.add_argument('--remove', action='store_true', help='remove the translation')
    args = ap.parse_args()
    if not (args.game / 'BloodEX.kpf').exists():
        raise SystemExit('BloodEX.kpf not found, check the game folder')
    try:
        done = remove(args.game) if args.remove else install(args.game, args.dist)
    except PermissionError as error:
        raise SystemExit(f'cannot write {error.filename}, close the game and run this again')
    print('\n'.join(p.as_posix() for p in done) or 'nothing to do')


if __name__ == '__main__':
    sys.exit(main())
