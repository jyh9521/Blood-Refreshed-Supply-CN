import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import voxels


def level(shape, slabs):
    """One detail level; slabs is {(x, y): [(top, colours)]}."""
    wide, deep, tall = shape
    body, columns, rows = b'', [], []
    for x in range(wide):
        columns.append(4 * (wide + 1) + 2 * wide * (deep + 1) + len(body))
        start = len(body)
        for y in range(deep):
            rows.append(len(body) - start)
            for top, colours in slabs.get((x, y), []):
                body += bytes([top, len(colours), 0]) + bytes(colours)
        rows.append(len(body) - start)
    columns.append(4 * (wide + 1) + 2 * wide * (deep + 1) + len(body))
    data = struct.pack('<6i', wide, deep, tall, 0, 0, 0)
    data += struct.pack(f'<{len(columns)}i', *columns) + struct.pack(f'<{len(rows)}H', *rows) + body
    return struct.pack('<i', len(data)) + data


class VoxelTest(unittest.TestCase):
    def setUp(self):
        palette = bytes(v // 4 for v in range(256) for _ in range(3))
        self.data = level((2, 2, 2), {(0, 0): [(0, [10, 11])], (0, 1): [(0, [20, 21])], (1, 1): [(1, [30])]}) + palette

    def test_front_is_the_far_side(self):
        image, seen = voxels.Model(self.data).face(voxels.FRONT)
        self.assertEqual(image.tolist(), [[20, 255], [21, 30]])
        self.assertEqual(seen[1, 1], (1, 1, 1))

    def test_back_is_mirrored(self):
        image, _ = voxels.Model(self.data).face(voxels.BACK)
        self.assertEqual(image.tolist(), [[255, 10], [30, 11]])

    def test_only_the_named_voxel_changes(self):
        model = voxels.Model(self.data)
        model.recolour({(1, 1, 1): 99})
        changed = [i for i, (a, b) in enumerate(zip(self.data, model.data)) if a != b]
        self.assertEqual([model.data[i] for i in changed], [99])

    def test_model_list_reads_back(self):
        entries = {5: (1, b'list.txt', [(b'filename', b'a.kvx')]), 7: (1, b'list.txt', [(b'filename', b'b.kvx'), (b'rotate', b'TRUE')])}
        self.assertEqual(voxels.read_defs(voxels.write_defs(entries)), entries)


if __name__ == '__main__':
    unittest.main()
