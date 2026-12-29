"""Pack the built translation into a zip that players unpack over the game folder."""
import argparse
import hashlib
import zipfile
from pathlib import Path

from install import PACKAGE, PLACES, subtitles

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / 'docs/release'


def contents(dist, version):
    """Return {path in the zip: bytes}."""
    names = [place / PACKAGE for place in PLACES] + subtitles(dist, '.srt')
    files = {name.as_posix(): (dist / name).read_bytes() for name in names}
    for note in sorted(NOTES.glob('*.txt')):
        text = note.read_text(encoding='utf-8').replace('{version}', version)
        files[note.name] = text.replace('\n', '\r\n').encode('utf-8-sig')
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('version')
    ap.add_argument('--dist', type=Path, default=ROOT / 'dist')
    args = ap.parse_args()
    target = args.dist / f'Blood_CN_{args.version}.zip'
    with zipfile.ZipFile(target, 'w') as z:
        for name, data in contents(args.dist, args.version).items():
            entry = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))  # fixed dates keep builds identical
            z.writestr(entry, data, zipfile.ZIP_DEFLATED, 9)
    print(f'{target}  {target.stat().st_size} bytes  sha256 {hashlib.sha256(target.read_bytes()).hexdigest()}')


if __name__ == '__main__':
    main()
