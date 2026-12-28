"""Build the Chinese packages from an installed copy of the game. The game folder is only read."""
import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image

import catalog
import fonts
import images
import voxels
from settings import ADDONS, KEPT, KFONTS, KPF_TILES, OLD_CUTS, TITLE, TTFS

ROOT = Path(__file__).resolve().parent.parent
LOC = 'localization/loc_english.txt'
PACKAGE = 'BloodCN.kpf'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_kpf(path, files):
    """The engine reads stored (uncompressed) entries. Fixed dates keep builds identical."""
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_STORED) as z:
        for name in sorted(files):
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), files[name])


def text_chars(table, subtitles):
    texts = [r['target'] for r in table.values()]
    texts += [r['target'] for rows in subtitles.values() for r in rows]
    return {c for t in texts for c in t.replace('\\n', '') if ord(c) > 0x7F}


def common_chars():
    """The 3755 everyday characters of GB 2312, for text typed by players."""
    codes = ((row, cell) for row in range(0xB0, 0xD8) for cell in range(0xA1, 0xFF))
    return set(''.join(bytes(c).decode('gb2312', 'ignore') for c in codes))


def verify_entries(path, files):
    with zipfile.ZipFile(path) as z:
        if z.testzip() or sorted(z.namelist()) != sorted(files):
            raise SystemExit(f'{path}: package check failed')
        if any(i.compress_type != zipfile.ZIP_STORED for i in z.infolist()):
            raise SystemExit(f'{path}: compressed entries')
        if wrong := [n for n in files if n.startswith('tiles/') and not images.check(z.read(n))]:
            raise SystemExit(f'{path}: not an indexed image: {", ".join(wrong)}')


def verify_subtitles(folder, files):
    for name, rows in files.items():
        blocks = catalog.split_srt((folder / name).read_bytes().decode('utf-8-sig'))
        if [t for *_, t in blocks] != [r['target'].replace('\\n', '\n') for r in rows]:
            raise SystemExit(f'{name} does not read back')


def verify(path, table, chars):
    with zipfile.ZipFile(path) as z:
        if catalog.parse_loc(z.read(LOC).decode('utf-8')) != {k: r['target'] for k, r in table.items()}:
            raise SystemExit('translated text does not read back')
        for name in KFONTS:
            _, _, glyphs = fonts.parse_kfont(z.read(f'fonts/{name}.kfont').decode('ascii'))
            image = Image.open(io.BytesIO(z.read(f'fonts/{name}.png')))
            if any(x + w > image.width or y + h > image.height for x, y, w, h, _ in glyphs.values()):
                raise SystemExit(f'{name}: a glyph is outside the sheet')
            if missing := {c for c in chars if ord(c) not in glyphs}:
                raise SystemExit(f'{name}: missing glyphs {"".join(sorted(missing))}')
        for name in TTFS:
            cmap = TTFont(io.BytesIO(z.read(f'fonts/{name}'))).getBestCmap()
            if missing := {c for c in chars if ord(c) not in cmap}:
                raise SystemExit(f'{name}: missing glyphs {"".join(sorted(missing))}')


def read_inputs(game, font_dir, expected):
    with zipfile.ZipFile(game / 'BloodEX.kpf') as z:
        source = {name: z.read(name) for name in expected['kpf_entries']}
    for name in expected['files']:
        kept = game / (name + KEPT)  # present once the translation is installed
        source[name] = (kept if kept.exists() else game / name).read_bytes()
    for number, name in KPF_TILES.items():
        with zipfile.ZipFile(game / name) as z:
            source[images.tile_name(number)] = z.read(images.tile_name(number))
    checks = expected['kpf_entries'] | expected['files'] | expected['kpf_tiles']
    wrong = [n for n, data in source.items() if digest(data) != checks[n]]
    wrong += [n for n, h in expected['fonts'].items() if digest((font_dir / n).read_bytes()) != h]
    if wrong:
        raise SystemExit('unsupported input: ' + ', '.join(wrong))
    return source


def build_fonts(source, chars, font_dir):
    files = {}
    for name, spec in KFONTS.items():
        kfont, sheet = fonts.build_kfont(name, source[f'fonts/{name}.kfont'].decode('latin-1'),
                                         Image.open(io.BytesIO(source[f'fonts/{name}.png'])),
                                         chars, spec, font_dir / spec['file'])
        png = io.BytesIO()
        sheet.save(png, 'PNG')
        files[f'fonts/{name}.kfont'] = kfont.encode('ascii')
        files[f'fonts/{name}.png'] = png.getvalue()
    cuts = {}
    for name, spec in TTFS.items():
        wanted = chars | common_chars() if spec.get('common') else chars
        key = spec['file'], spec['weight'], len(wanted)
        if key not in cuts:
            cuts[key] = fonts.chinese_source(font_dir / spec['file'], wanted, spec['weight'])
        files[f'fonts/{name}'] = fonts.merge_ttf(source[f'fonts/{name}'], cuts[key], wanted,
                                                 spec['scale'], spec.get('replace', ''))
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game', required=True, type=Path, help='game folder')
    ap.add_argument('--fonts', required=True, type=Path, help='folder with the Chinese font files')
    ap.add_argument('--out', type=Path, default=ROOT / 'dist')
    args = ap.parse_args()

    expected = json.loads((ROOT / 'docs/inputs.json').read_text(encoding='utf-8'))
    source = read_inputs(args.game, args.fonts, expected)
    text = source[LOC].decode('utf-8')
    table = catalog.load_table(ROOT / 'locales/zh-CN/strings.tsv')
    subtitles = catalog.load_subtitles(ROOT / 'locales/zh-CN/subtitles.tsv')
    if problems := catalog.check(catalog.parse_loc(text), table):
        raise SystemExit('\n'.join(problems))

    files = {LOC: catalog.translate_loc(text, table).encode('utf-8')}
    loose = {name: catalog.translate_srt(source[name], rows)
             for name, rows in catalog.subtitle_files(subtitles, OLD_CUTS).items()}
    chars = text_chars(table, subtitles) | set(TITLE)
    files |= build_fonts(source, chars, args.fonts)
    pictures = images.render(source, args.game, args.fonts)
    files |= pictures.pop('')
    files |= voxels.render(source, args.game, args.fonts)

    main_package = args.out / 'mods' / PACKAGE
    packages = {main_package: files}
    packages |= {args.out / 'addons' / addon / PACKAGE: pictures[addon] for addon in ADDONS if pictures[addon]}
    for target, entries in packages.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        write_kpf(target, entries)
        verify_entries(target, entries)
    for name, data in loose.items():
        (args.out / name).parent.mkdir(parents=True, exist_ok=True)
        (args.out / name).write_bytes(data)
    verify(main_package, table, chars)
    verify_subtitles(args.out, catalog.subtitle_files(subtitles, OLD_CUTS))
    for target, entries in packages.items():
        print(f'{target}  {len(entries)} files  {target.stat().st_size} bytes  sha256 {digest(target.read_bytes())}')
    print(f'{len(loose)} subtitle files')


if __name__ == '__main__':
    sys.exit(main())
