import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import catalog  # noqa: E402
import fonts  # noqa: E402

LOC = '// comment\r\n[menu]\r\none = "One"   \r\n[game]\r\none = "Two {}\\nlines"\r\n$two <ps4> = "Pad"\r\n'
KEYS = {'a': 'menu/one', 'b': 'game/one', 'p': 'game/$two <ps4>'}
SRT = '\ufeff1\r\n00:00:01,000 --> 00:00:02,000\r\nHello\r\n\r\n2\r\n00:00:02,500 --> 00:00:04,000\r\nTwo\r\nlines\r\n'


def table(**targets):
    src = catalog.parse_loc(LOC)
    return {KEYS[k]: dict(id=KEYS[k], role='other', source_sha256=catalog.sha(src[KEYS[k]]), target=v)
            for k, v in targets.items()}


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.src = catalog.parse_loc(LOC)

    def test_round_trip_is_exact(self):
        self.assertEqual(sorted(self.src), sorted(KEYS.values()))
        same = {k: {'target': v} for k, v in self.src.items()}
        self.assertEqual(catalog.translate_loc(LOC, same), LOC)

    def test_good_table(self):
        t = table(a='一', b='二{}\\n行', p='手柄')
        self.assertEqual(catalog.check(self.src, t), [])
        self.assertIn('one = "一"   \r\n', catalog.translate_loc(LOC, t))

    def test_problems_are_found(self):
        cases = {'missing translation': table(a='一', b='二{}\\n行'),
                 'placeholders differ': table(a='一', b='二\\n行', p='手柄'),
                 'count of': table(a='一', b='二{}行', p='手柄'),
                 'quote': table(a='一"', b='二{}\\n行', p='手柄'),
                 'full stop': table(a='保存成功。', b='二{}\\n行', p='手柄'),
                 'dash': table(a='一——', b='二{}\\n行', p='手柄'),
                 'empty': table(a='', b='二{}\\n行', p='手柄')}
        for word, t in cases.items():
            with self.subTest(word):
                self.assertIn(word, '\n'.join(catalog.check(self.src, t)))

    def test_changed_source(self):
        t = table(a='一', b='二{}\\n行', p='手柄')
        t['menu/one']['source_sha256'] = '0' * 64
        self.assertIn('source text changed', catalog.check(self.src, t)[0])

    def test_unreadable_line_is_refused(self):
        with self.assertRaises(ValueError):
            catalog.parse_loc('one = "a\r\n')

    def test_subtitles_keep_timing(self):
        rows = [dict(file='x', source_sha256=catalog.sha(s), target=t)
                for s, t in (('Hello', '你好'), ('Two\nlines', '两\\n行'))]
        out = catalog.split_srt(catalog.translate_srt(SRT.encode('utf-8'), rows).decode('utf-8-sig'))
        self.assertEqual(out, [('1', '00:00:01,000 --> 00:00:02,000', '你好'),
                               ('2', '00:00:02,500 --> 00:00:04,000', '两\n行')])
        rows[0]['source_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            catalog.translate_srt(SRT.encode('utf-8'), rows)


class ShippedTablesTest(unittest.TestCase):
    """Rules that can be checked without the game files."""

    def test_strings(self):
        rows = catalog.load_table(ROOT / 'locales/zh-CN/strings.tsv').values()
        self.assertGreater(len(rows), 2000)
        for r in rows:
            with self.subTest(r['id']):
                self.assertTrue(r['target'].strip())
                self.assertRegex(r['source_sha256'], '^[0-9a-f]{64}$')
                self.assertNotIn('—', r['target'])
                if r['role'] == 'other':
                    self.assertEqual(catalog.bare_stops(r['target']), [])

    def test_subtitles(self):
        for rows in catalog.load_subtitles(ROOT / 'locales/zh-CN/subtitles.tsv').values():
            for r in rows:
                self.assertTrue(r['target'].strip())
                self.assertIsNone(re.search('—', r['target']))


class FontTest(unittest.TestCase):
    def test_kfont(self):
        text = 'texture "x"\nscale 0.5\nunicode\npadwidth 2.0\n\nmapchar\n{\n  65 0 1 22 14 -2 // A\n}\n'
        self.assertEqual(fonts.parse_kfont(text), (0.5, 2.0, {65: (0, 1, 22, 14, -2)}))


if __name__ == '__main__':
    unittest.main()
