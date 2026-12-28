"""Copy the built packages into the game folder, or remove them. No original file is touched."""
import argparse
import shutil
import sys
from pathlib import Path

from settings import ADDONS

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = 'BloodCN.kpf'
PLACES = [Path('mods')] + [Path('addons') / name for name in ADDONS]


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
    return done


def remove(game):
    done = []
    for place in PLACES:
        if (game / place / PACKAGE).exists():
            (game / place / PACKAGE).unlink()
            done.append(place / PACKAGE)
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
    done = remove(args.game) if args.remove else install(args.game, args.dist)
    print('\n'.join(p.as_posix() for p in done) or 'nothing to do')


if __name__ == '__main__':
    sys.exit(main())
