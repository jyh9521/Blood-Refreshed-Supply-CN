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
    'RobotoMono-Bold.ttf': dict(file='NotoSansSC-VF.ttf', weight=700, scale=1.0),
    'Roboto_Condensed-Bold.ttf': dict(file='NotoSansSC-VF.ttf', weight=700, scale=1.0),
    'RobotoSlab-Bold.ttf': dict(file='NotoSerifSC-VF.ttf', weight=800, scale=1.0),
    'NotoSans-ExtraCondensedMedium.ttf': dict(file='NotoSansSC-VF.ttf', weight=500, scale=1.0, common=True),
    # code page 437 keeps accented letters where the quotes and the ellipsis belong
    'Perfect DOS VGA 437.ttf': dict(file='NotoSansSC-VF.ttf', weight=500, scale=1.0, replace='“”‘’…'),
}
