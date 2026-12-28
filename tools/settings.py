"""Font settings. Sizes, offsets and the cap centre are in the game's own screen units."""

TITLE = '血祭：鲜血焕新'

# Bitmap fonts: em is the size of a Chinese character, middle the row its centre sits on
# inside the original glyph cell, width the advance, sub the atlas pixels per screen unit.
KFONTS = {
    'font_small': dict(style='pixel', file='fusion-pixel-12px-monospaced-zh_hans.ttf',
                       em=12, middle=7.5, width=13, sub=1, atlas=1024),
    'font_big': dict(style='gradient', file='ZCOOLQingKeHuangYou-Regular.ttf',
                     em=14.5, middle=7, width=12, sub=4, atlas=4096),
    'font_tiny1': dict(style='shadow', file='NotoSansSC-VF.ttf', weight=700,
                       em=7.5, middle=5, width=8, sub=4, atlas=2048),
    'font_tiny2': dict(style='flat', file='NotoSansSC-VF.ttf', weight=700,
                       em=7.5, middle=5, width=8, sub=4, atlas=2048),
}

# Vector fonts: Chinese outlines are added to the game's own file, scale is relative to its em.
TTFS = {
    'RobotoMono-Bold.ttf': dict(file='NotoSansSC-VF.ttf', weight=700, scale=1.0, replace='…'),
    'Roboto_Condensed-Bold.ttf': dict(file='NotoSansSC-VF.ttf', weight=700, scale=1.0, replace='…'),
    'RobotoSlab-Bold.ttf': dict(file='NotoSerifSC-VF.ttf', weight=800, scale=1.0, replace='…'),
    'NotoSans-ExtraCondensedMedium.ttf': dict(file='NotoSansSC-VF.ttf', weight=500, scale=1.0, common=True, replace='…'),
    # code page 437 keeps accented letters where the quotes and the ellipsis belong
    'Perfect DOS VGA 437.ttf': dict(file='NotoSansSC-VF.ttf', weight=500, scale=1.0, replace='“”‘’…'),
}

# Images. Most tiles come from the .art files; these two are replaced by a newer picture in a .kpf.
LOGO = 'gfx/logo.png'
KPF_TILES = {695: 'Compliance.kpf', 2201: 'BloodEX.kpf'}
# Voxel models the game shows instead of a tile, and the list that ties them to tile numbers.
MODEL_LIST = 'defs/compiled/userVoxelDefs.bin'
KPF_MODELS = {
    201: 'voxels/0201_TOXICBARREL.KVX',
    431: 'voxels/0431_BILLBOARD.KVX',
    505: 'voxels/0505_WASTE.kvx',
    575: 'voxels/0575_INLOVING.KVX',
    633: 'voxels/0633_RIP.KVX',
    658: 'voxels/0658_EXTINGUISHER.KVX',
    905: 'voxels/0905_SIGN_TICKETS.kvx',
}
# The game reads subtitles next to the videos, never from a package, so these files are replaced.
KEPT = '.original'  # suffix of the untouched copy install.py leaves beside each of them
OLD_CUTS = 'movie/original'  # the 1997 videos have the same lines with their own timing
ADDONS = ['Cryptic Passage', 'Death Wish', 'MARROW']
IMAGE_FONTS = ['LXGWMarkerGothic-Regular.ttf', 'LXGWWenKaiGB-Medium.ttf', 'LongCang-Regular.ttf',
               'MaShanZheng-Regular.ttf', 'ZCOOLKuaiLe-Regular.ttf',
               'ZCOOLQingKeHuangYou-Regular.ttf', 'ZCOOLXiaoWei-Regular.ttf', 'NotoSansSC-VF.ttf',
               'NotoSerifSC-VF.ttf', 'fusion-pixel-12px-monospaced-zh_hans.ttf']
