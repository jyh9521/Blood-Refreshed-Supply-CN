import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import install  # noqa: E402


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, self.dist = Path(tmp.name) / 'game', Path(tmp.name) / 'dist'
        (self.game / 'addons/MARROW').mkdir(parents=True)
        (self.game / 'addons/MARROW/tiles007.art').write_bytes(b'original')
        for place in install.PLACES:
            (self.dist / place).mkdir(parents=True)
            (self.dist / place / install.PACKAGE).write_bytes(b'new')

    def files(self):
        return sorted(p.relative_to(self.game).as_posix() for p in self.game.rglob('*') if p.is_file())

    def test_twice_then_remove(self):
        before = self.files()
        for _ in range(2):
            install.install(self.game, self.dist)
            self.assertEqual(self.files(), ['addons/MARROW/BloodCN.kpf', 'addons/MARROW/tiles007.art', 'mods/BloodCN.kpf'])
        install.remove(self.game)
        self.assertEqual(self.files(), before)
        self.assertFalse((self.game / 'mods').exists())

    def test_other_mods_stay(self):
        (self.game / 'mods').mkdir()
        (self.game / 'mods/other.kpf').write_bytes(b'x')
        install.install(self.game, self.dist)
        install.remove(self.game)
        self.assertTrue((self.game / 'mods/other.kpf').exists())

    def test_subtitles_are_kept_and_restored(self):
        for folder in (self.game, self.dist):
            (folder / 'movie').mkdir()
        target, kept = self.game / 'movie/cs1.srt', self.game / 'movie/cs1.srt.original'
        target.write_text('Welcome', encoding='utf-8')
        (self.dist / 'movie/cs1.srt').write_text('欢迎', encoding='utf-8')
        for _ in range(2):
            install.install(self.game, self.dist)
            self.assertEqual(target.read_text(encoding='utf-8'), '欢迎')
            self.assertEqual(kept.read_text(encoding='utf-8'), 'Welcome')
        target.write_text('Welcome back', encoding='utf-8')  # the game was updated
        install.install(self.game, self.dist)
        install.remove(self.game)
        self.assertEqual(target.read_text(encoding='utf-8'), 'Welcome back')
        self.assertFalse(kept.exists())

    def test_missing_build(self):
        (self.dist / 'mods' / install.PACKAGE).unlink()
        with self.assertRaises(SystemExit):
            install.install(self.game, self.dist)


if __name__ == '__main__':
    unittest.main()
