"""How each tile with lettering is redrawn. See artwork.Canvas for the operations."""
import numpy as np
from PIL import Image, ImageDraw

from artwork import blur, grown

BASE = {}     # tiles000.art to tiles018.art
CRYPTIC = {}  # the Cryptic Passage add-on's own tiles
MARROW = {}   # the MARROW add-on's own tiles
BLACK = (12, 12, 12)


def tile(number, table=BASE):
    def add(function):
        table[number] = function
        return function
    return add


@tile(14)
def brain_storage(c):
    c.erase((3, 2, 105, 16), ink=('light', 25))
    c.text('大脑储藏室', 54, 9, 13, 'black', shadow=(-1, 1), shade=(40, 40, 40), gap=6)
    c.erase((1, 18, 107, 27), 'dark', 16, along='h', soft=1)
    c.small('僵尸禁止入内', 54, 22.5, height=8, gap=6, fill=(51, 19, 0), noise=0)


@tile(19)
def test_subjects(c):
    c.erase((4, 5, 73, 16), ink=('light', 30))
    c.text('实验对象', 38.5, 10, 11, 'sans', shadow=(-1, 1), shade=(43, 43, 43), gap=6, sharp=1.8)


@tile(66)
def infirmary(c):
    c.erase((4, 5, 77, 17), ink=('light', 18))
    c.text('医务室', 40.5, 10.5, 14, 'black', gap=7, shadow=(-1, 1), shade=(45, 18, 14))


@tile(74)
def k_marche(c):
    blue = lambda p: p[..., 2] > p[..., 0] * 1.1
    c.sample((30, 8, 108, 26), lambda p: blue(p) & (p[..., 2] > 125))
    c.heal((27, 6, 111, 28), whole=True, grain=(30, 3, 90, 8))
    c.text('超市', 66, 16.5, 21, 'serif', gap=8, shadow=[(-1, 1), (-2, 2)], shade=(43, 43, 43))


@tile(133)
def suicide_ward(c):
    c.heal((5, 4, 123, 16), 'light', 9, grow=1)
    c.text('协助自杀病房', 64, 9.8, 9.5, 'sans', gap=8, sharp=1.9, fill=(99, 99, 99), noise=.2, shadow=(-1, 1), shade=(23, 23, 23))


@tile(143)
def east_wing(c):
    c.erase((4, 4, 75, 16), ink=('light', 25), limit=16)
    c.text('东翼楼', 39.5, 9.5, 13, 'black', gap=8, shadow=(-1, 1), shade=(20, 14, 12))


@tile(151)
def hospital_information(c):
    c.erase((4, 4, 71, 30), ink=('light', 25), limit=14)
    c.text('医院咨询处', 37.5, 10.5, shadow=(-1, 1), shade=(60, 60, 60), gap=1)
    c.text('入院登记处', 37.5, 23.5, shadow=(-1, 1), shade=(60, 60, 60), gap=1)


def on_drum(middle, radius, rise=0):
    """The wall of a drum turns away towards its edges; seen from above, a line also climbs there."""
    def warp(x, y):
        across = np.clip((x - middle) / radius, -.999, .999)
        return middle + radius * np.arcsin(across), y + rise * (1 - np.sqrt(1 - across ** 2))
    return warp


@tile(201)
def toxic_drum(c):
    ink = dict(fill=(43, 43, 43), noise=.15, strength=.9, warp=on_drum(28, 28, 5), sharp=1.7)
    ink['bold'] = .3
    c.heal((18, 39, 54, 48), whole=True, follow='v', power=.5, grain=(20, 34, 40, 38))
    c.heal((40, 36, 54, 39), whole=True, follow='v', power=.5, grain=(20, 34, 40, 38))
    c.text('当心', 36, 43, 12, 'sans', gap=2, **ink)
    c.heal((27, 59, 54, 67), whole=True, follow='v', power=.5, grain=(20, 34, 40, 38))
    c.text('有毒', 35.5, 63, 13, 'sans', gap=1, **{**ink, 'bold': 0, 'sharp': 2.2, 'fill': (36, 36, 36)})


@tile(353)
def emergency_room(c):
    c.erase((5, 3, 75, 23), ink=('light', 30), limit=16)
    c.text('急诊室', 40, 13, 17, 'black', gap=4, shadow=(-1, 1), shade=(95, 45, 15))


@tile(359)
def westbound(c):
    c.erase((3, 13, 113, 21), 'dark', 9, ink=('dark', 25), skip=[lambda p: p[..., 0] < p[..., 2] * 1.6], along='h')
    for char, x in zip('西行慢车', (15, 39, 76, 100)):
        c.small(char, x, 17, height=8, fill=(51, 23, 11), noise=.2)


@tile(402)
def punch_o_meter(c):
    c.sample((5, 5, 100, 13), 'light', 25)
    c.heal((5, 5, 100, 13), 'light', 9, grow=1)
    c.small('测测你的力气', 52, 8.5, height=8, gap=6, noise=.3, shadow=(-1, 1), shade=(45, 16, 8))
    c.sample((6, 15, 97, 28), near=[(85, 105, 165), (100, 120, 180)], limit=40)
    c.erase((5, 14, 98, 29), limit=8)
    c.text('拳力计！', 52, 21.5, 13, 'black', gap=6, shadow=(-1, 1), shade=(25, 25, 60))


def ward(name):
    def draw(c):
        c.keep((5, 5, 57, 24))
        c.sample((8, 5, 52, 13), 'light', 15)
        c.erase((5, 5, 57, 24), limit=10)
        c.text(name, 31, 14, 13, 'black', gap=0, shadow=(-1, 1), shade=(28, 28, 28))
        c.release()
    return draw


for number, name in ((423, '麻风病房'), (425, '疥疮病房'), (426, '梅毒病房')):
    tile(number)(ward(name))


@tile(431)
def arrivals(c):
    """The rule below the headings moves down one row to give the characters some air."""
    c.heal((4, 8, 39, 15), 'light', 8, grow=0, power=.5)
    c.heal((41, 8, 82, 15), 'light', 14, grow=0, power=.5)
    c.rgb[16, 3:82] = c.rgb[15, 3:82]
    c.rgb[15, 3:39], c.rgb[15, 41:82] = c.rgb[14, 3:39], c.rgb[14, 41:82]
    c.changed[15:17, 3:82] = True
    lamp = [(99, 99, 99), (115, 115, 115)]
    c.small('到站', 22, 12, height=6, gap=5, fill=lamp)
    c.small('发车', 61, 12, height=6, gap=5, fill=lamp)


@tile(505)
def waste(c):
    blood = lambda p: p[..., 0] > p[..., 1] * 1.35
    c.keep((3, 20, 33, 42), blood)
    c.heal((3, 26, 33, 36), whole=True, follow='v', power=.5, grain=(6, 36, 20, 42))
    c.text('废物', 17.5, 31.5, 13, 'sans', gap=0, fill=(43, 43, 47), noise=.15, strength=.9, sharp=1.8, warp=on_drum(17, 17, 3))
    c.release()


def random_sign(word):
    def draw(c):
        c.erase((2, 3, 39, 21), lambda p: (p[..., 2] > 60) | (p.max(-1) < 42), ink=('light', 40))
        c.text('随机', 20.5, 7, 11, 'black', gap=2, shadow=(1, 1), shade=(60, 28, 10))
        c.text(word, 20.5, 17.5, 11, 'black', gap=2, shadow=(1, 1), shade=(60, 28, 10))
    return draw


tile(527)(random_sign('武器'))


@tile(821)
def random_dude(c):
    """Bright letters standing out from the wood, with their shade to the lower right."""
    c.heal((2, 2, 39, 23), lambda p: (p[..., 2] > 60) | (p.max(-1) < 45), grow=1, power=1)
    for word, y in (('随机', 7), ('路人', 17.5)):
        c.text(word, 20.5, y, 10.5, 'sans', gap=3, fill=[(203, 171, 143), (175, 131, 119), (160, 108, 98)], noise=.4, sharp=1.8,
               shadow=[(1, 0), (0, 1), (1, 1)], shade=(39, 15, 0), depth=1)


@tile(225)
def shadow_show(c):
    pink = lambda p: (p[..., 2] > 75) & (p[..., 0] > p[..., 2] * 1.1)
    letters = lambda p: pink(p) | (p.max(-1) < 62)
    c.sample((26, 6, 180, 30), pink)
    y, x = np.indices(c.solid.shape)
    eye = ((x - 101) / 10.5) ** 2 + ((y - 28.5) / 9.5) ** 2 < 1
    trim = lambda p: (p[..., 0] > 70) & (p[..., 0] > p[..., 1] * 2.5)  # the red and gold border
    other = [(56, 22, 148, 33), lambda p: eye, trim, lambda p: p[..., 2] > p[..., 0]]
    c.erase((22, 5, 184, 31), letters, skip=other, grow=2)
    c.erase((19, 27, 191, 50), letters, skip=other, grow=2)
    style = dict(gap=7, bold=.5, shadow=[(-1, 1), (-1, 2)], shade=(35, 12, 6), depth=1)
    c.text('库格与达克的', 102, 14.5, 15, 'marker', arc=7, **style)
    c.text('群魔皮影戏', 102, 42, 15, 'marker', arc=-5, **style)


@tile(335)
def spine_crusher(c):
    c.erase((8, 8, 105, 32), 'dark', 22, ink=('dark', 25))
    c.text('即将推出', 56, 15, 13, 'black', gap=5)
    c.text('史上最恐怖的过山车', 56, 28, 10, 'black', gap=0)
    c.erase((8, 32, 105, 62), limit=14, ink=('light', 25))
    c.text('超级碎脊机！', 58, 47, 19, 'marker', gap=-3, lean=.15, bold=.4, shadow=(-1, 1), shade=(80, 25, 8))


@tile(356)
def book_signing(c):
    curl = [lambda p: np.add(*np.indices(p.shape[:2])[::-1]) < 13]
    c.heal((4, 2, 49, 20), 'dark', 12, skip=curl)
    c.text('乔乔亲临', 28, 11.5, 10, 'black', gap=0, fill=(38, 38, 38), noise=.2, sharp=1.8)
    c.erase((1, 67, 51, 74), 'dark', 22, ink=('dark', 30))
    c.text('签名售书', 26, 71, 9.5, 'black', gap=1, sharp=1.8)


@tile(420)
def northbound(c):
    edge = grown(~c.solid, 3)
    c.sample((5, 10, 65, 29), 'light', 45)
    c.heal((5, 11, 64, 30), lambda p: (p[..., 0] > 85) | (p.mean(-1) < 52), grow=1, skip=[lambda p: edge])
    c.copy((14, 27, 15, 28), 3, 0)
    c.text('北行特快', 34, 18.5, 12, 'black', gap=1, fill=(131, 131, 151), noise=.3, shadow=(-1, 1), shade=(26, 28, 55), depth=1)


@tile(440)
def monkey_wrestling(c):
    c.heal((3, 1, 50, 9), 'dark', 12, grow=1)
    c.small('今晚！', 26, 4.5, height=7, gap=4, fill=(43, 43, 43))
    c.erase((2, 11, 50, 23), 'dark', 14)
    c.text('猴子摔跤', 26, 16.5, fill=(40, 40, 40), bold=.4)


@tile(444)
def tax_dollars(c):
    c.erase((5, 4, 78, 19), 'dark', 20, ink=('dark', 28))
    c.text('税款用在此处', 41.5, 11.5, bold=.5)
    c.erase((5, 25, 78, 60), 'dark', 20)
    c.text('交通部', 41.5, 34, gap=3, bold=.5)
    c.text('换轨工程', 41.5, 50.5, gap=3, bold=.5)


@tile(453)
def possum_gallo(c):
    c.erase((2, 1, 42, 15), 'light', 28, ink=('light', 45))
    c.text('波萨姆', 16, 4.8, 9, 'sans', gap=0)
    c.text('加洛', 32, 12.5, 9, 'sans', gap=0)


@tile(575)
def wreath_banner(c):
    pink = lambda p: p[..., 0] > p[..., 2] * 1.25
    c.erase((0, 0, 70, 7), pink, grow=0)
    c.small('永怀', 35, 3.5, height=6, gap=16, fill=(155, 104, 84), noise=.2)


@tile(631)
def prison_suit(c):
    c.heal((5, 4, 32, 11), lambda p: p[..., 0] < 128, grow=1, follow='v', power=.5)
    c.small('金布尔', 18, 8, height=8, gap=0, fill=(51, 19, 0), noise=0)


@tile(633)
def rest_in_pieces(c):
    ink = lambda p: p[..., 0] < 82
    for box in ((3, 25, 19, 32), (19, 26, 30, 33), (31, 24, 56, 31)):
        c.erase(box, ink, grow=0, along='h', soft=1)
    for char, x, y in (('死', 11, 28.5), ('无', 25, 29.5), ('全', 38, 27.5), ('尸', 49, 27.5)):
        c.small(char, x, y, height=6, fill=(55, 25, 12), noise=0)


@tile(645)
def telephone(c):
    c.sample((8, 12, 57, 27), lambda p: p[..., 0] > 85)
    c.erase((7, 11, 57, 28), limit=8)
    c.text('公用电话', 32, 19.5, 12, 'black', gap=0, shadow=(-1, 1), shade=(35, 38, 70))


@tile(646)
def miskatonic(c):
    c.sample((8, 7, 256, 24), lambda p: (p[..., 0] < p[..., 2] * 1.3) & (p[..., 0] > 60))
    c.erase((7, 6, 257, 25), 'light', 8)
    c.text('密斯卡托尼克车站', 132, 15.5, 19, 'black', gap=11, outline=(125, 35, 10))


@tile(647)
def railfreight(c):
    c.sample((8, 0, 146, 16), lambda p: (p[..., 0] > 100) & (p[..., 0] > p[..., 2] * 1.05))
    bar = c.indices[:, 2:3].copy()
    c.clear()
    c.solid[:] = bar != 255
    c.rgb[:] = c.palette[c.indices[:, 1:7]][:, c.rng.integers(0, 6, c.rgb.shape[1])]
    c.text('AJ铁路货运公司', 77, 7.5, 15, 'serif', gap=3, shadow=[(-1, 1), (-1, 0)], shade=(0, 0, 0), depth=1)


@tile(653)
def house_of_horrors(c):
    c.erase((12, 5, 188, 22), 'dark', 11, ink=('dark', 22), along='h', soft=1.2)
    c.text('恐怖之屋', 100, 13.5, 19, 'serif', gap=14, bold=.4, shadow=(1, 1), shade=(165, 105, 55), depth=.5)
    blue = lambda p: p[..., 2] > p[..., 0] * 1.05
    c.erase((142, 18, 206, 42), lambda p: p.mean(-1) < 85, skip=[lambda p: p[..., 0] > p[..., 2] * 1.25], ink=(blue, 0))
    c.text('概不退款', 173.5, 30, 11, 'black', gap=2, angle=13.5, fill=(45, 48, 95))


@tile(658)
def extinguisher(c):
    c.heal((4, 71, 43, 77), 'dark', 8, grow=1)
    c.small('如有', 14, 74, height=6, gap=3, fill=(35, 35, 35), noise=.2)
    c.paint((15, 77, 32, 85), (48, 48, 48), .5)
    c.small('火灾', 23.5, 81, height=6, gap=1, fill=(147, 38, 24), noise=.2)


@tile(695)
def hospital(c):
    """Drawn over the sign from Compliance.kpf, where the crosses are blue."""
    c.erase((14, 3, 92, 17), limit=12, ink=('light', 28))
    c.text('医院', 53, 10.5, 15, 'black', gap=16, shadow=(-1, 1), shade=(40, 40, 40))


def grave(box, word, x, y, size=15, face='serif', limit=9, grain=None, kind='both', grow=2, ink=(43, 43, 43), **form):
    def draw(c):
        c.heal(box, kind, limit, grow=grow, grain=grain)
        c.text(word, x, y, size, face, fill=ink, noise=.2, sunk=((27, 27, 27), (115, 115, 115)), **form)
    return draw


tile(701)(grave((4, 14, 40, 32), '安息', 21.5, 23, 14, gap=2, grain=(12, 4, 32, 14)))
tile(702)(grave((16, 16, 48, 28), '安息', 32, 21.6, 12.5, gap=3, kind='dark', grow=1))
tile(704)(grave((13, 15, 44, 32), '安息', 28.5, 23.5, 13, 'pen', gap=2, lean=-.12, wide=.92, bold=.4, grain=(16, 33, 42, 43)))
tile(706)(grave((9, 25, 46, 43), '安息', 27.5, 33.5, 14, gap=2, grain=(14, 17, 40, 25)))
tile(4829)(grave((12, 15, 44, 30), '安息', 27.5, 22, 13, gap=2, limit=7, ink=(15, 15, 15), grain=(26, 6, 34, 14)))


@tile(740)
def pickman(c):
    c.sample((22, 6, 72, 14), 'light', 18)
    c.heal((23, 5, 71, 15), 'both', 9, grow=1, follow='h', power=.5)
    c.small('皮克曼', 46.5, 9, height=8, gap=5, fill=(185, 135, 120), noise=.3, shadow=(-1, 1), shade=(95, 55, 20))
    c.heal((6, 15, 88, 23), 'dark', 10, grow=1, follow='h', power=.5)
    c.small('珍本与地图', 46.5, 19, height=7, gap=5, fill=(71, 43, 7), noise=.2)


@tile(741)
def amontillado(c):
    grey = lambda p: (p[..., 0] < p[..., 2] * 1.45) & (p[..., 0] > 85)
    c.sample((10, 5, 118, 28), grey)
    # lay the bricks again: courses every nine rows, joints staggered
    y, x = np.indices(c.solid.shape)
    wall = c.region((9, 5, 124, 45))
    joints = np.where(((y - 1) // 9 % 2 == 0)[..., None], x[..., None] == np.array([21, 43, 66, 88, 107]),
                      x[..., None] == np.array([11, 32, 55, 78, 98])).any(-1)
    mortar = (y % 9 == 1) | joints
    c.scatter(wall & ~mortar, (147, 43, 11), (135, 43, 15))
    c.scatter(wall & mortar, (111, 39, 7), (99, 35, 15))
    fall = dict(shadow=[(-1, 1), (-2, 2)], shade=(75, 31, 11), depth=1)
    c.text('一桶', 22, 10, 10.5, 'sans', gap=0, sharp=1.8, **fall)
    c.text('阿蒙蒂亚多', 77, 16.5, 17, 'brush', gap=-1, bold=.5, **fall)
    c.text('酒吧烧烤', 64.5, 35, 14, 'serif', gap=9, fill=[(200, 140, 95), (165, 105, 60)], bold=.3, **fall)


@tile(742)
def notice(c):
    c.heal((2, 13, 30, 23), 'dark', 10, grow=1)
    c.small('告示', 16, 18, height=8, gap=4, fill=(55, 55, 55), noise=.2)


@tile(743)
def news(c):
    """The wooden strip grows by one row at the bottom to keep a margin below the characters."""
    c.erase((20, 1, 42, 6), whole=True, source=(18, 1, 21, 6), along='h', soft=2)
    c.rgb[7, 18:44], c.rgb[6, 18:44] = c.rgb[6, 18:44], c.rgb[5, 18:44]
    c.changed[6:8, 18:44] = True
    c.small('日报', 31, 4, height=6, gap=4, fill=(51, 51, 51), noise=.2)


@tile(744)
def warning(c):
    c.scatter(c.region((13, 6, 49, 13)), (147, 43, 11), (135, 43, 15), (135, 43, 15))
    c.small('当心！', 31, 9.5, height=6, gap=5, fill=(59, 27, 7), noise=0)


@tile(751)
def manager(c):
    c.sample((4, 3, 41, 9), 'light', 18)
    c.heal((3, 2, 41, 10), 'light', 6, grow=1, power=.6)
    c.small('经理', 22, 5.5, height=7, gap=7, noise=.4)


@tile(752)
def admission(c):
    c.heal((5, 3, 55, 20), 'dark', 12, grow=1)
    c.small('入场', 29.5, 7, height=8, gap=6, fill=(45, 20, 16), noise=.2)
    c.small('10', 17.5, 16, height=8, gap=1, fill=(39, 15, 10), noise=.2)
    c.small('张票', 35.5, 16, height=8, gap=4, fill=(39, 15, 10), noise=.2)


@tile(761)
def exit_sign(c):
    green = lambda p: p[..., 1] > p[..., 0] * 1.5
    c.erase((3, 3, 28, 12), green, ink=(green, 0), grow=0, whole=False)
    c.text('出口', 15.5, 7.5, 9.5, 'black', gap=2, sharp=1.8)


@tile(789)
def loving_memory(c):
    c.erase((5, 5, 79, 14), 'light', 14, ink=('light', 25))
    c.text('深切悼念', 42, 9.5, 9.5, 'sans', gap=6)


@tile(790)
def dismembered_momma(c):
    c.erase((5, 5, 91, 14), 'light', 14, ink=('light', 25))
    c.text('我肢解了老妈', 48, 9.5, 9.5, 'sans', gap=4)


@tile(801)
def gasoline(c):
    y, x = np.indices(c.solid.shape)
    ink = c.region((4, 6, 31, 34)) & (np.abs(x + y - 38.5) < 7) & (c.rgb[..., 0] < 128) & (c.rgb[..., 2] < 60)
    c.scatter(ink, (171, 43, 11), (171, 43, 11), (159, 43, 11), (183, 39, 7))
    c.text('汽油', 19, 19.5, 11.5, 'sans', angle=45, gap=1, fill=(59, 24, 7), noise=.1, sharp=2.4)


@tile(809)
def tnt_box(c):
    red = lambda p: (p[..., 0] > 85) & (p[..., 0] > p[..., 1] * 2.2)
    c.erase((5, 7, 35, 20), lambda p: red(p) | (p.max(-1) < 55), grow=0)
    c.text('炸药', 20, 13.5, 11, 'sans', gap=3, fill=[(145, 45, 15), (123, 39, 15)], noise=.3, outline=(23, 14, 10), sharp=1.8)


def plate(c, box, colours, spread=6):
    """Lay a clean label ground in box, mottled like the original one."""
    area = c.region(box)
    c.scatter(area, *colours)
    c.rgb[area] += c.rng.normal(0, spread, (area.sum(), 1))


def move_rows(c, x0, x1, rows):
    """Draw row b where row a was, for {a: b}. This gives a label a little more height."""
    before = c.rgb.copy()
    for a, b in rows.items():
        c.rgb[a, x0:x1] = before[b, x0:x1]
        c.changed[a, x0:x1] = c.solid[a, x0:x1]


@tile(812)
def shells(c):
    move_rows(c, 3, 33, {15: 16, 25: 24})
    plate(c, (4, 16, 32, 25), [(51, 23, 11), (59, 27, 7), (43, 19, 12)], 3)
    c.small('散弹', 18, 20, height=7, gap=2, fill=(171, 115, 71), noise=.1)
def ammo_box(word):
    def draw(c):
        move_rows(c, 1, 32, {16: 17})
        plate(c, (2, 17, 31, 26), [(67, 67, 67), (75, 75, 75), (71, 71, 75)], 3)
        c.small(word, 16.5, 21, height=7, gap=3, fill=(11, 11, 11), noise=0)
    return draw


tile(814)(ammo_box('子弹'))
tile(815)(ammo_box('弹药'))
def flare_box(top, dark):
    """The label grows by two rows upwards and one downwards; top is its first row."""
    def draw(c):
        ground = c.region((7, top, 32, top + 7)) & (c.rgb.max(-1) > np.percentile(c.rgb[top:top + 7, 7:32].max(-1), 45))
        colours = np.unique(c.rgb[ground], axis=0) * .85
        move_rows(c, 5, 34, {top - 3: top - 1, top + 8: top + 7})
        plate(c, (6, top - 2, 33, top + 8), colours, 0)
        c.small('信号', 19.5, top + 3, height=8, gap=3, fill=dark, noise=0)
    return draw


for number in (816, 818, 819):
    tile(number)(flare_box(9, (27, 11, 0)))


@tile(823)
def no_admittance(c):
    rivets = [(4, 2, 9, 7), (55, 2, 60, 7), (4, 17, 9, 21), (55, 17, 60, 21)]
    c.heal((5, 4, 59, 19), 'dark', 7, grow=2, skip=rivets)
    c.text('禁止入内', 32, 11.3, 11.5, 'black', gap=2, fill=(35, 35, 40), noise=.2)


def paint_over(word_boxes, clean=None, transparent=False, size=16, gap=0):
    def draw(c):
        red = lambda p: p[..., 0] > p[..., 1] * 2.4
        c.sample((0, 0, c.solid.shape[1], c.solid.shape[0]), red)
        if transparent:
            c.clear()
        else:
            c.erase(clean, lambda p: red(p) & (p[..., 0] > 70), along='h', soft=1)
        for word, x, y, angle in word_boxes:
            c.text(word, x, y, size, 'brush', angle=angle, bold=.5, gap=gap)
    return draw


tile(826)(paint_over([('闲人', 21, 8.5, 5), ('免进', 30, 23, 4)], transparent=True, size=15, gap=2))


@tile(836)
def decoy(c):
    """The name plate reaches four rows higher, over the empty black part, to hold two readable characters."""
    c.paint((0, 25, 23, 38), (159, 123, 75), 0)
    c.paint((1, 26, 22, 37), (223, 187, 103), 0)
    c.small('诱饵', 11.5, 31.5, height=9, gap=1, fill=(75, 31, 11), noise=0)


@tile(844)
def under_construction(c):
    c.erase((8, 5, 73, 21), 'dark', 18, ink=('dark', 28), skip=[lambda p: p[..., 0] > p[..., 2] * 1.3])
    c.text('正在施工', 40, 13, 13, 'black', gap=2)


@tile(849)
def freaks(c):
    blue = lambda p: p[..., 2] > p[..., 0] * 1.12
    gold = lambda p: p[..., 0] > p[..., 2] * 1.35
    c.keep((4, 19, 26, 29))
    c.heal((3, 3, 94, 26), lambda p: blue(p) | gold(p), grow=2, grain=(40, 24, 78, 28))
    c.text('怪胎秀', 48, 14, 19, 'black', gap=9, outline=[(63, 71, 119), (51, 55, 95)], corners=True, noise=.4,
           fill=[(171, 135, 79), (155, 119, 75), (127, 87, 59)])
    c.release()


@tile(905)
def ticket_prices(c):
    c.heal((2, 2, 54, 11), 'dark', 12, grow=1)
    c.small('票价', 28, 6.5, height=8, gap=9, fill=(30, 30, 30), noise=.2)
    for word, y in (('大人', 17), ('小孩', 25)):
        c.erase((2, y - 3, 25, y + 3), whole=True, source=(26, 15, 40, 19))
        c.small(word, 12, y, height=6, gap=3, fill=[(147, 147, 147), (115, 115, 115)], noise=.4)


@tile(907)
def tnt_barrel(c):
    red = lambda p: (p[..., 0] > 74) & (p[..., 0] > p[..., 1] * 2.1)
    c.erase((5, 15, 30, 23), red, along='v', soft=1, skip=[lambda p: p[..., 0] < p[..., 2] * 1.5])
    c.small('炸药', 16.5, 19, height=7, gap=2, fill=[(135, 43, 15), (111, 39, 15)], outline=(19, 12, 10), depth=.9)


@tile(824)
def keep_out(c):
    red = lambda p: (p[..., 0] > 75) & (p[..., 0] > p[..., 1] * 3)
    c.sample((6, 3, 46, 31), lambda p: (p[..., 0] > 100) & (p[..., 1] < 25))
    c.erase((6, 3, 46, 31), red, along='v', soft=1)
    for char, x, y, turn in (('禁', 17, 9.5, 4), ('止', 34, 9, -3), ('入', 19, 23.5, -4), ('内', 34, 24, 3)):
        c.text(char, x, y, 12.5, 'toy', angle=turn, bold=.7)


@tile(826)
def stay_out(c):
    c.sample((0, 0, 49, 31), lambda p: p[..., 0] > 60)
    c.clear()
    c.text('闲人', 19, 8.5, 15, 'marker', angle=6, bold=.7, gap=2, wobble=.6)
    c.text('免进', 29, 22, 15, 'marker', angle=4, bold=.7, gap=2, wobble=-.6)


@tile(930)
def river_ride(c):
    c.sample((24, 6, 108, 34), lambda p: p[..., 2] > 85)
    c.erase((23, 6, 109, 35), lambda p: p[..., 2] > 72)
    c.text('激流之旅', 65.5, 20, 18, 'black', gap=3)
    c.erase((9, 34, 121, 52), lambda p: (p[..., 2] > 60) | (p[..., 0] > 45))
    c.text('惊魂！', 67, 43.5, 23, 'marker', lean=.25, gap=6, bold=.7, fill=[(150, 95, 85), (120, 80, 25)],
           outline=(75, 85, 145))
    c.paint((18, 86, 113, 92), (122, 74, 58), .6)
    c.small('小心湿身！', 65.5, 88.5, gap=8, fill=(30, 14, 8))


@tile(931)
def hey_kids(c):
    y, x = np.indices(c.solid.shape)
    outside = np.hypot((x - 20.5) / 14.5, (y - 15.5) / 11) > 1
    c.heal((7, 5, 35, 25), lambda p: p[..., 2] > p[..., 0] * .62, grow=2, skip=[lambda p: outside], power=.25)
    c.text('小朋', 20.5, 10, 10, 'black', gap=1, fill=(45, 55, 110), noise=.2, sharp=1.8)
    c.text('友！', 22, 20, 10, 'black', gap=1, fill=(45, 55, 110), noise=.2, sharp=1.8)
    c.sample((3, 43, 39, 78), 'dark', 32)
    c.erase((10, 43, 30, 52), 'dark', 22, soft=3)
    c.erase((3, 51, 40, 78), 'dark', 22, soft=3)
    c.text('身高', 20, 48, 10.5, 'sans', gap=2, bold=.3)
    c.text('达到这里', 20, 59, 9, 'sans', gap=0, bold=.3)
    c.text('方可乘坐', 20, 69.5, 9, 'sans', gap=0, bold=.3)
    red = lambda p: (p[..., 0] > 95) & (p[..., 1] < 48)
    c.erase((10, 78, 40, 87), red, ink=(red, 0))
    c.text('哈哈', 25, 82, 10, 'marker', angle=4, gap=4, bold=.5)


@tile(932)
def sloth_poster(c):
    c.erase((3, 3, 85, 13), 'dark', 14, ink=('dark', 24), along='h', soft=2)
    c.text('眼见为实！', 43.5, 7.5, 10, 'black', gap=4)
    c.erase((3, 16, 85, 22), 'dark', 12, along='h', soft=2, grow=0)
    red = lambda p: p[..., 0] > p[..., 2] * 1.4
    c.sample((6, 24, 82, 42), lambda p: red(p) & (p[..., 0] > 100))
    # both red rules move one row away from the line between them
    c.rgb[14], c.rgb[24] = c.rgb[15].copy(), c.rgb[23].copy()
    c.rgb[15], c.rgb[23] = c.rgb[17].copy(), c.rgb[21].copy()
    c.changed[14:16] = c.changed[23:25] = True
    c.text('疯狂怪诞的傻大个', 43.5, 19.5, 8, 'sans', gap=1.5, sharp=1.9, fill=(35, 28, 45))
    c.erase((3, 25, 85, 43), lambda p: red(p) | (p.mean(-1) < 52), along='v', soft=2)
    c.text('斯洛斯', 43.5, 34, 17, 'black', gap=8, wide=1.12, shadow=[(-1, 1), (-1, 2)], shade=(35, 25, 45))
    c.erase((3, 44, 85, 54), lambda p: p.mean(-1) < 52, along='v', soft=2)
    c.text('快乐的变种人', 43.5, 49.5, 10.5, 'black', gap=2, fill=(32, 26, 48))


@tile(933)
def danger(c):
    gold = lambda p: p[..., 0] > p[..., 2] * 1.45
    c.sample((5, 5, 55, 16), gold)
    c.heal((5, 5, 55, 17), lambda p: gold(p) | (p.mean(-1) < 56), grow=1, power=.8)
    c.text('危险', 29.5, 10.5, 11.5, 'black', gap=10, outline=(38, 38, 38), shadow=(-1, 1), shade=(35, 35, 35), depth=1, sharp=1.8)


@tile(942)
def danger_bloody(c):
    gold = lambda p: (p[..., 0] > p[..., 2] * 1.45) & (p[..., 1] > 48)
    c.keep((36, 0, 59, 21), lambda p: (p[..., 0] > 60) & (p[..., 0] > p[..., 1] * 1.9))
    c.sample((5, 5, 48, 16), gold)
    c.heal((5, 5, 55, 17), lambda p: gold(p) | (p.mean(-1) < 56), grow=1, power=.8)
    c.text('危险', 27, 10.5, 11.5, 'black', gap=8, outline=(38, 38, 38), shadow=(-1, 1), shade=(35, 35, 35), depth=1, sharp=1.8)
    c.release()


@tile(943)
def tickets(c):
    c.erase((5, 5, 55, 18), 'dark', 16, ink=('dark', 28))
    c.text('售票处', 29.5, 11.3, 13, 'serif', gap=3, bold=.4)


@tile(957)
def members_only(c):
    c.sample((5, 5, 72, 15), 'light', 28)
    c.heal((5, 5, 72, 14), lambda p: (p[..., 0] > 112) | (p.max(-1) < 64), grow=0)
    c.text('仅限会员', 38.5, 9, 10, 'sans', gap=6, bold=.2, sharp=1.8, shadow=(-1, 1), shade=(23, 11, 11), depth=1)


@tile(958)
def bath_house(c):
    c.erase((6, 5, 69, 16), 'light', 14, ink=('light', 22))
    c.text('浴室', 37.5, 10.3, 12.5, 'black', gap=14, shadow=(-1, 1), shade=(20, 20, 20))


@tile(959)
def soap(c):
    c.erase((1, 1, 31, 11), 'dark', 22, ink=('dark', 35))
    c.text('当心', 16, 6, 10.5, 'black', gap=2)
    c.erase((2, 15, 31, 34), 'dark', 20)
    c.text('别掉', 16, 20, 10, 'sans', gap=2, bold=.3)
    c.text('肥皂', 16, 30, 10, 'sans', gap=2, bold=.3)


@tile(965)
def calendar(c):
    c.erase((3, 21, 46, 26), whole=True, source=(3, 27, 40, 41), along='h', soft=3)
    c.small('十月', 24, 24.5, gap=4, fill=(38, 38, 38))


@tile(974)
def funeral_home(c):
    c.erase((8, 27, 95, 36), 'both', 13, ink=('light', 16))
    c.text('欢迎光临', 50, 31.5, 11, 'black', gap=6, shadow=(-1, 1), shade=(75, 38, 18))
    red = lambda p: (p[..., 0] > 70) & (p[..., 1] < 30)
    c.keep((60, 38, 101, 64), red)
    c.erase((8, 40, 98, 59), 'both', 13)
    c.kept = None
    c.erase((60, 38, 101, 63), red, skip=[lambda p: p.sum(-1) > 260])
    c.text('晨边殡仪馆', 42, 49.5, 14, 'black', gap=0, shadow=(-1, 1), shade=(75, 38, 18))
    c.text('地狱', 79, 49, 21, 'marker', angle=17, gap=-2, bold=1, fill=(135, 4, 4), noise=.3, sharp=2)


@tile(981)
def jojo_poster(c):
    c.erase((5, 4, 82, 11), 'dark', 14, ink=('dark', 22))
    c.small('他无法无天！', 43.5, 8, height=6, gap=5, fill=(16, 28, 22), noise=.1)
    gold = lambda p: p[..., 0] > p[..., 1] * 1.05
    c.sample((5, 13, 82, 41), lambda p: gold(p) & (p[..., 0] > 90))
    c.erase((5, 12, 82, 42), lambda p: gold(p) | (p.mean(-1) < 45), soft=4)
    c.text('乔乔', 43.5, 27, 28, 'toy', gap=8, wide=1.1, bold=.7, shadow=[(-1, 1), (-2, 1)], shade=(22, 34, 28))
    c.erase((5, 43, 82, 64), lambda p: p.mean(-1) < 45, soft=4, skip=[lambda p: p[..., 0] > p[..., 1]])
    c.text('白痴', 43.5, 47.5, 11, 'black', gap=6, fill=(16, 28, 22))
    c.text('马戏团小子！', 43.5, 58.5, 11, 'black', gap=1, fill=(16, 28, 22))


@tile(1041)
def horrors_strip(c):
    c.sample((3, 2, 78, 9), 'dark', 30)
    c.paint((3, 3, 78, 8), (135, 85, 48), .5)
    c.small('恐怖之屋', 40.5, 5.5, height=6, gap=8, noise=.3)


@tile(1062)
def morgue(c):
    c.erase((5, 4, 63, 16), 'light', 14, ink=('light', 25))
    c.text('停尸房', 34, 10, 13, 'black', gap=6, shadow=(-1, 1), shade=(40, 14, 12))


@tile(1105)
def sloth_blood(c):
    c.sample((0, 0, 55, 33), lambda p: p[..., 0] > 80)
    c.clear()
    c.text('懒', 14, 13, 25, 'marker', bold=.15, sharp=1.8)
    c.text('惰', 41, 13, 25, 'marker', bold=.15, sharp=1.8)
    y, x = np.indices(c.solid.shape)
    for at in (4, 11, 19, 25, 32, 39, 47, 51):
        foot = np.nonzero(c.solid[:, at])[0]
        if len(foot):
            drip = (x == at) & (y > foot[-1]) & (y <= min(32, foot[-1] + 3 + at * 5 % 6))
            c.scatter(drip, (127, 0, 0), (99, 0, 0))
            c.solid |= drip


@tile(1145)
def igor(c):
    blue = lambda p: p[..., 2] > p[..., 0] * 1.15
    c.sample((22, 3, 113, 21), blue)
    c.erase((22, 2, 113, 21), lambda p: blue(p) | (p.mean(-1) < 58))
    c.text('伊戈尔', 68, 11.5, 19, 'black', gap=6, outline=(32, 34, 50), noise=.3)
    c.erase((22, 21, 113, 30), lambda p: (p.mean(-1) > 118) | (p.mean(-1) < 70), ink=('light', 30))
    c.text('实验用品特卖店', 68, 25.5, 9.5, 'sans', gap=2, sharp=1.8, shadow=(-1, 1), shade=(55, 55, 55))


@tile(1146)
def toys(c):
    c.sample((46, 3, 112, 16), lambda p: (p[..., 0] < p[..., 2] * 1.3) & (p[..., 0] > 80))
    c.erase((45, 3, 113, 35), lambda p: (p[..., 0] < p[..., 2] * 1.4) | (p[..., 1] < 45) | (p[..., 0] < 85)
            | (p[..., 0] > p[..., 2] * 3), soft=4)
    c.text('给我买', 79, 9, 11, 'black', gap=7, outline=(70, 35, 28), noise=.3, sharp=1.8)
    c.text('玩', 66, 26.5, 15, 'black', fill=[(175, 15, 10), (120, 5, 5)], outline=(42, 42, 48))
    c.text('具', 92, 26.5, 15.5, 'sans', fill=[(30, 105, 30), (15, 75, 15)], outline=(42, 42, 48))


@tile(1159)
def draven(c):
    c.erase((10, 19, 54, 30), 'dark', 18, ink=('dark', 28))
    c.text('德雷文', 31.5, 24, 13, 'serif', gap=1, bold=.4, shadow=(1, 1), shade=(130, 130, 130), depth=.4)


@tile(1169)
def crematorium(c):
    c.erase((6, 5, 75, 16), 'light', 12, ink=('light', 20))
    c.text('火葬场', 40.5, 10.3, 12.5, 'black', gap=9, shadow=(-1, 1), shade=(20, 20, 20))


@tile(1259)
def happy_go_pukey(c):
    c.erase((8, 9, 158, 26), 'dark', 12, ink=('dark', 22), soft=3, skip=[lambda p: p[..., 1] > p[..., 0]])
    c.text('开心呕吐机！', 83, 17, 16.5, 'black', gap=6, lean=.2, fill=(60, 36, 6), shadow=(1, 1), shade=(150, 100, 35), depth=.5)


@tile(1667)
def phantom(c):
    c.sample((0, 0, 125, 35), lambda p: (p[..., 0] > 85) & (p[..., 0] > p[..., 1] * .9))
    c.clear()
    c.text('幽灵', 62, 17, 28, 'brush', gap=14, wide=1.35, bold=1, outline=(18, 62, 18), noise=.4,
           shadow=[(1, 0), (-1, 0), (0, 1), (0, -1), (-1, 1)], shade=(0, 0, 0), depth=1)


@tile(1719)
def wash_hands(c):
    c.erase((6, 3, 53, 24), 'dark', 24, ink=('dark', 35))
    c.text('员工', 29.5, 8, 10, 'sans', gap=6, bold=.3)
    c.text('必须洗手', 29.5, 18.5, 10, 'sans', gap=1, bold=.3)


@tile(1725)
def carnival(c):
    c.erase((10, 5, 152, 22), 'dark', 12, ink=('dark', 16), soft=3)
    c.text('嘉年华', 81, 13.5, 17, 'black', gap=22, lean=.2, wide=1.15, fill=(74, 25, 8), noise=.2)


@tile(1726)
def cemetery(c):
    c.sample((14, 24, 142, 50), 'light', 18)
    c.erase((14, 24, 142, 42), 'light', 12, soft=3)
    c.erase((29, 42, 122, 51), 'light', 12, soft=3)
    c.text('晨边公墓', 78, 36, 17.5, 'serif', gap=10, bold=.4, shadow=[(-1, 1), (-2, 1)], shade=(24, 24, 24))


@tile(2013)
def millionth_shopper(c):
    red = lambda p: p[..., 0] > p[..., 1] * 1.25
    c.erase((5, 4, 154, 33), red, grow=2, soft=4)
    for word, y, gap in (('恭喜恭喜！！！', 12, 6), ('您是第一百万位顾客！', 25, 2)):
        c.text(word, 79.5, y, 12, 'black', gap=gap, lean=.12, fill=(225, 5, 3), noise=.1, glow=((130, 8, 5), 1.6, 2.2))


@tile(2070)
def doormat(c):
    c.erase((5, 10, 60, 21), 'dark', 26, ink=('dark', 36))
    c.text('欢迎', 32.5, 15.5, 13, 'black', gap=12)


@tile(2071)
def bloody_doormat(c):
    c.keep((0, 0, 64, 32), lambda p: (p[..., 0] > 50) & (p[..., 1] < 26))
    c.erase((5, 10, 60, 21), 'dark', 26, ink=('dark', 36))
    c.text('欢迎', 32.5, 15.5, 13, 'black', gap=12)
    c.release()


@tile(2072)
def earthquake(c):
    gold = lambda p: p[..., 1] > 60
    c.sample((3, 3, 63, 15), gold)
    c.erase((3, 2, 63, 16), lambda p: gold(p) | (p[..., 0] < 120), soft=4)
    c.text('地', 22, 9, noise=.2, shadow=(1, 1), shade=(90, 0, 0))
    c.text('震', 43, 9, noise=.2, shadow=(1, 1), shade=(90, 0, 0))


@tile(2077)
def respawn(c):
    c.sample((4, 4, 53, 18), lambda p: p[..., 2] > 170)
    c.scatter(c.region((4, 4, 53, 18)), (0, 0, 0))
    c.text('重生', 28.5, 10.5, gap=5, noise=.2, shadow=(-1, 1), shade=(15, 25, 130))


@tile(2129)
def mall(c):
    c.sample((6, 6, 220, 26), 'dark', 25)
    c.erase((6, 6, 220, 26), limit=11, soft=3)
    c.text('绿坡购物中心', 113, 15.8, 16.5, 'serif', gap=16, outline=(105, 130, 110), bold=.4)


@tile(2174)
def radiology(c):
    gold = lambda p: p[..., 0] > p[..., 1] * 1.05
    c.sample((8, 4, 115, 17), gold)
    c.erase((7, 3, 116, 18), lambda p: gold(p) | (p.mean(-1) < 45), soft=3)
    c.text('放射科', 61.5, 10.5, 14.5, 'black', gap=16, fill=[(200, 150, 90), (165, 105, 60)], shadow=(-1, 1), shade=(30, 40, 32))


@tile(2317)
def corporate_plaza(c):
    c.sample((14, 6, 114, 58), 'light', 90)
    c.erase((14, 7, 113, 40), 'light', 18, soft=4)
    c.erase((36, 40, 90, 58), 'light', 18, soft=4)
    c.text('印斯茅斯', 64, 20, 21, 'black', gap=3, noise=.1, sharp=1)
    c.text('商务广场', 64, 43, 14.5, 'black', gap=0, noise=.1, sharp=1)


@tile(2318)
def chalkboard(c):
    y, x = np.indices(c.solid.shape)
    rule = np.abs(y - (29.2 - (x - 9) * .07)) < 1.6
    c.heal((5, 5, 59, 59), 'light', 9, grow=1, skip=[lambda p: rule & (x > 8) & (x < 56)])
    chalk = dict(gap=-1, bold=.5, fill=(150, 165, 155), noise=.5, strength=.9)
    c.text('今日特餐', 32, 15.5, 13.5, 'pen', angle=4, **chalk)
    c.text('杂鱼浓汤', 32, 43.5, 13.5, 'pen', angle=2, **chalk)


@tile(2340)
def halloween_supply(c):
    c.sample((6, 6, 132, 27), 'light', 25)
    c.erase((34, 5, 103, 15), 'light', 14, soft=3)
    c.erase((5, 15, 132, 26), 'light', 14, soft=3)
    c.text('伊卡博德', 68.5, 9.5, 10, 'black', gap=5)
    c.text('万圣节用品店', 68.5, 20.7, 11, 'black', gap=7)


@tile(2341)
def miguels_guns(c):
    red = lambda p: p[..., 0] > p[..., 2] * 1.35
    cut = dict(sunk=((39, 15, 0), (107, 107, 107)), sharp=1.8)
    c.heal((5, 4, 92, 20), red, grow=1, skip=[lambda p: (p[..., 1] > 88)], power=1)
    c.text('米格尔', 47, 11.5, 14, 'black', gap=9, fill=[(123, 39, 15), (99, 35, 15)], noise=.3, **cut)
    c.heal((47, 19, 148, 33), red, grow=1)
    c.text('枪支弹药店', 97, 25.5, 11.5, 'black', gap=5, fill=(115, 38, 14), noise=.2, **cut)


@tile(2345)
def one_eyed_monks(c):
    c.sample((0, 0, 48, 37), lambda p: p[..., 0] > 60)
    c.clear()
    for word, x, y, turn in (('独眼', 14, 6.5, 3), ('和尚', 25, 18.5, -2), ('最牛', 33, 30.5, 2)):
        c.text(word, x, y, 13, 'pen', gap=1, angle=turn, sharp=1.8, bold=.5)


@tile(2356)
def bargain(c):
    gold = lambda p: p[..., 1] > 62
    c.sample((3, 3, 101, 17), gold)
    c.erase((3, 2, 101, 18), lambda p: gold(p) | (p[..., 0] < 100), soft=3)
    for char, x, y, turn in (('跳', 16, 11.3, 6), ('楼', 34, 7.7, -6), ('大', 52, 11.3, 6), ('甩', 70, 7.7, -6), ('卖', 88, 11.3, 6)):
        c.text(char, x, y, 12, 'sans', angle=turn, sharp=2, bold=.3, shadow=[(-1, 1), (-1, 2)], shade=(8, 3, 2), depth=1)


@tile(2357)
def sale(c):
    red = lambda p: p[..., 0] > p[..., 2] * 1.2
    c.sample((12, 3, 84, 19), red)
    c.erase((12, 3, 84, 20), lambda p: red(p) | (p.mean(-1) < 45), soft=3)
    c.text('甩卖', 48, 11.3, 16, 'black', gap=16, shadow=(-1, 1), shade=(35, 30, 60))


@tile(2376)
def weekly_specials(c):
    gold = lambda p: p[..., 0] > p[..., 1] * 1.05
    c.sample((3, 3, 107, 29), gold)
    c.erase((3, 2, 107, 30), lambda p: gold(p) | (p.mean(-1) < 45), soft=4)
    c.text('超值大放送', 55, 8.8, 12.5, 'black', gap=5, shadow=(-1, 1), shade=(30, 42, 34))
    c.text('每周特价！', 55, 22.8, 12.5, 'black', gap=5, shadow=(-1, 1), shade=(30, 42, 34))


@tile(2567)
def guns_icon(c):
    c.scatter(c.region((0, 13, 18, 19)), (0, 0, 0))
    c.text('枪', 9, 14, 8.4, 'sans', sharp=2, fill=(125, 75, 45), noise=.2, outline=(0, 0, 0))


def carve(c, word, x, y, size, **form):
    """Letters sunk into stone: darker surface, shadow on the upper edge, light on the lower one."""
    c.text(word, x + 1, y + 1, size, 'serif', fill=(150, 150, 150), noise=.4, strength=.7, **form)
    c.text(word, x - 1, y - 1, size, 'serif', fill=(8, 8, 8), noise=0, **form)
    c.rgb, saved = c.slab.copy(), c.rgb
    c.text(word, x, y, size, 'serif', tint=.4, **form)
    cover = c.stamp(*c.shape(word, size, 'serif', **form), x, y)[..., None]
    c.rgb = saved * (1 - cover) + c.rgb * cover


def title_slab(c, box, x, y, size, wide, gap, word='血祭'):
    x0, y0, x1, y1 = box
    c.keep((x0, y0 - 12, x1, y0 + 14), lambda p: (p[..., 0] > p[..., 2] * 1.35) & (p[..., 0] > 26))
    c.keep((x0, y0, x1, y1 + 12), lambda p: (p[..., 0] > 48) & (p[..., 0] > p[..., 1] * 1.7))
    c.erase(box, 'dark', 9, soft=5, grow=3)
    c.slab = c.rgb.copy()
    carve(c, word, x, y, size, wide=wide, gap=gap)
    c.release()


@tile(2046)
def title(c):
    title_slab(c, (15, 113, 305, 186), 160, 149, 64, 1.75, 22)


@tile(2518)
def plasma_title(c):
    title_slab(c, (26, 102, 295, 167), 160, 137, 61, 1.7, 19)
    red = lambda p: p[..., 0] > p[..., 1] * 1.5
    c.erase((62, 167, 254, 189), lambda p: red(p) | (p.mean(-1) < 48), soft=4)
    c.text('附赠血浆', 160, 178, 18, 'black', gap=18, wide=1.2, fill=[(30, 26, 26), (110, 8, 8), (130, 5, 5)],
           noise=.4, outline=(125, 125, 125))


@tile(2044)
def hungry_for_more(c):
    black = (0, 0, 0)
    c.sample((125, 15, 300, 64), 'light', 40)
    c.scatter(c.region((122, 10, 320, 70)), black)
    c.text('还没过瘾？...', 215, 40, 27, 'black', gap=0, noise=.6, outline=(38, 38, 38))
    c.sample((139, 94, 177, 112), 'light', 60)
    warm = c.pool
    c.sample((183, 98, 280, 114), 'light', 80)
    pale = c.pool
    c.scatter(c.region((136, 90, 320, 200)), black)
    for y, word in ((108, '关卡！'), (129, '武器！'), (150, '怪物！'), (173, None)):
        c.pool = warm
        c.text('更多', 158, y, 15, 'black', angle=8, noise=.3, shadow=(1, 1), shade=(70, 40, 10))
        if word:
            c.pool = pale
            c.text(word, 214, y - 1, 15, 'black', gap=3, lean=.2, noise=.3)
    c.text('鲜血！...', 243, 174, 25, 'black', gap=2, lean=.2, fill=[(150, 10, 8), (95, 3, 3)], noise=.5,
           outline=(45, 5, 5))
    y, x = np.indices(c.solid.shape)
    for at, top, end in ((190, 180, 196), (199, 184, 199), (209, 182, 192), (221, 184, 199), (232, 183, 195), (240, 184, 199)):
        c.scatter((x == at) & (y >= top) & (y < end), (110, 5, 5), (80, 3, 3))


@tile(2047)
def movie_poster(c):
    c.sample((20, 2, 110, 12), 'light', 60)
    c.scatter(c.region((10, 0, 120, 24)), (0, 0, 0))
    c.text('即将上映', 64, 8, 12, 'black', gap=3, noise=.2)
    c.text('敬请留意附近影院', 64, 19.5, 9, 'sans', noise=.2)
    c.sample((6, 30, 122, 62), 'light', 30)
    c.scatter(c.region((5, 30, 123, 84)), (0, 0, 0))
    c.text('血祭', 64, 48, 34, 'poster', gap=8, wide=1.35, bold=.8, fill=(175, 0, 0), noise=.2, outline=(90, 0, 0))
    c.text('电影版', 64, 75, 13, 'black', gap=4, fill=(165, 0, 0), noise=.2)


CREAM = (255, 243, 175)


def key_sheet(entries):
    def draw(c):
        lettering = lambda p: ((p[..., 0] > 130) & (p[..., 0] > p[..., 2] * 1.12)) | (p.mean(-1) < 26)
        c.erase((8, 4, 312, 195), lettering, soft=3)
        c.text('默认按键', 160, 17, 20, 'serif', gap=8, fill=CREAM, noise=0, shadow=[(-1, 1), (-1, 2)], shade=(0, 0, 0), depth=1)
        half = (len(entries) + 1) // 2
        for i, (key, action) in enumerate(entries):
            x, y = (12, 164)[i // half], 38 + 13 * (i % half)
            if key:
                c.text(key, x, y, fill=CREAM, noise=0, left=True, shadow=(-1, 1), shade=(0, 0, 0), depth=1)
                c.text(action, x + 52, y, fill=CREAM, noise=0, left=True, shadow=(-1, 1), shade=(0, 0, 0), depth=1)
            else:
                c.text(action, x, y, 12.5, 'black', fill=CREAM, noise=0, left=True, shadow=(-1, 1), shade=(0, 0, 0), depth=1)
    return draw


tile(2570)(key_sheet([
    ('方向键', '移动'), ('空格', '使用／开门'), ('TAB', '自动地图'), ('F', '地图跟随'), ('SHIFT', '奔跑'),
    ('CAPS', '自动奔跑'), ('ALT', '横移'), (',', '向左横移'), ('.', '向右横移'), ('CTRL', '主要开火'), ('X', '次要开火'),
    ('A', '跳跃'), ('Z', '蹲下'), ('退格', '转身'), ('[ ]', '切换物品'), ('回车', '使用选中物品'), ('PGUP', '向上看'),
    ('PGDN', '向下看'), ('HOME', '向上瞄准'), ('END', '向下瞄准'), ('+ -', '调整画面大小'), ('U', '鼠标瞄准'), ('I', '准星')]))
tile(2571)(key_sheet([
    (None, '热键'), ('B', '野兽视觉'), ('C', '水晶球'), ('J', '跳跃靴'), ('M', '医生包'), ('P', '感应炸弹'),
    ('R', '遥控炸弹'), (None, '多人游戏'), ('T', '发送消息'), ('T+F1-10', '发送快捷语'), ('W', '显示对手武器'), ('K', '合作视角'),
    ('F1', '帮助'), ('F2', '保存'), ('F3', '读取'), ('F4', '音量'), ('F5', '选项菜单'), ('F6', '快速保存'), ('F7', '追尾视角'),
    ('F8', '显示模式'), ('F9', '快速读取'), ('F10', '退出'), ('F11', '亮度'), ('F12', '截图')]))


def credit_roll(headings):
    """Role headings of the 1997 credits; the names stay as they are."""
    def draw(c):
        wide = c.solid.shape[1]
        for word, top, bottom in headings:
            c.clear((0, top, wide, bottom))
            y = 5.5 if not top else bottom - 6
            c.text(word, wide / 2, y, fill=(0, 0, 0), noise=0)
            if top:
                half = sum(3 if ord(ch) < 128 else 6 for ch in word)
                line = c.region((wide // 2 - half, bottom + 1, wide // 2 + half, bottom + 2))
                c.scatter(line, (0, 0, 0))
                c.solid |= line
    return draw


tile(2575)(credit_roll([
    ('游戏设计', 0, 9), ('项目经理', 27, 36), ('BUILD 引擎与工具', 54, 73), ('首席程序员', 91, 100), ('游戏程序', 118, 127),
    ('网络层与安装程序', 154, 173), ('关卡设计', 200, 209), ('补充关卡设计', 236, 245), ('首席美术', 281, 290),
    ('补充美术', 308, 317), ('角色建模', 335, 344), ('音效引擎', 362, 371)]))
tile(2576)(credit_roll([
    ('音效制作', 0, 9), ('作曲', 54, 63), ('补充音乐', 90, 99), ('配音', 127, 136), ('邪教徒语言设计', 154, 173),
    ('三维动画', 191, 200), ('三维协调', 272, 281), ('BLOOD 网站', 299, 308)]))
tile(2577)(credit_roll([
    ('质量保证', 0, 9), ('首席分析师', 108, 117), ('GTIS 制作人兼氛围师', 135, 155), ('特别感谢', 173, 182)]))


def notice_page(lines):
    """Text pages of the shareware edition, drawn on a transparent tile."""
    def draw(c):
        c.clear()
        for word, y, size, face, fill, outline in lines:
            c.text(word, c.solid.shape[1] / 2, y, size, face, fill=fill, noise=0, outline=outline)
    return draw


PALE, RUST, ORANGE = (200, 200, 200), (115, 45, 15), (215, 120, 20)
tile(2572)(notice_page([
    ('订购《血祭》完整版', 6, 12, 'pixel', PALE, None),
    ('共享版《血祭》只是疯狂之旅的开端。', 27, 12, 'pixel', RUST, None),
    ('旅途尽头是顿悟大厅，你终将直面切尔诺伯格！', 41, 12, 'pixel', ORANGE, None),
    ('立即订购，看这场噩梦如何收场！', 60, 12, 'pixel', PALE, None),
    ('四个章节，共 34 关：雪中宅邸、战火之城、异界黑域', 79, 12, 'pixel', ORANGE, None),
    ('更有专为快节奏对战设计的血浴关卡', 93, 12, 'pixel', ORANGE, None),
    ('新武器：特斯拉炮、巫毒娃娃、吸命杖、喷雾罐、炸弹', 107, 12, 'pixel', ORANGE, None),
    ('新敌人、新首领、新音效、新美术', 121, 12, 'pixel', ORANGE, None),
    ('附带 MAPEDIT 关卡编辑器，可自制或修改关卡', 135, 12, 'pixel', RUST, None),
    ('精美过场动画，震撼 CD 音轨', 149, 12, 'pixel', RUST, None),
    ('另外，第一章也已加入全部武器', 163, 12, 'pixel', RUST, None)]))
tile(2592)(notice_page([
    ('预订完整版', 7, 12, 'pixel', PALE, None),
    ('血祭', 35, 40, 'serif', (235, 0, 0), (60, 0, 0)),
    ('请前往合作软件零售店＊', 69, 17, 'sans', (120, 120, 120), (40, 40, 40)),
    ('或', 86, 12, 'pixel', (180, 100, 50), None),
    ('直接致电 GT Interactive Software 订购部', 104, 15, 'sans', (120, 120, 120), (40, 40, 40)),
    ('800-432-3493 转 A702', 128, 18, 'black', (235, 0, 0), (60, 0, 0)),
    ('完整版已于 1997 年 5 月 23 日发售', 149, 12, 'pixel', RUST, None),
    ('（送货约需 6 至 8 周）', 163, 12, 'pixel', RUST, None),
    ('＊注：并非所有零售店都接受预订', 185, 12, 'pixel', RUST, None)]))


@tile(2593)
def online(c):
    c.clear((0, 0, 315, 28))
    c.text('访问 GT Interactive 与 Monolith Productions 网站', 157, 7, fill=(0, 0, 155), noise=0)
    c.text('获取支持与产品信息', 157, 21, fill=(0, 0, 155), noise=0)


@tile(2046, CRYPTIC)
def cryptic_title(c):
    red = lambda p: p[..., 0] > p[..., 1] * 1.6
    for box in ((2, 2, 153, 78), (2, 78, 108, 85), (2, 85, 68, 108)):
        c.erase(box, lambda p: red(p) & (p[..., 0] > 26), soft=4, grow=2)
    c.text('隐秘', 74, 33, 38, 'scrawl', angle=16, gap=8, bold=.8, fill=(150, 25, 18), noise=.4, wide=1.1)
    c.text('通道', 80, 68, 47, 'black', angle=16, gap=10, fill=[(170, 0, 0), (125, 5, 5), (165, 0, 0)], noise=.6,
           outline=(85, 50, 25))
    c.keep((66, 128, 252, 196), lambda p: (p[..., 0] > 48) & (p[..., 0] > p[..., 1] * 1.4))
    c.erase((69, 145, 250, 190), 'dark', 9, soft=4, grow=2)
    c.slab = c.rgb.copy()
    carve(c, '血祭', 159, 167, 38, wide=1.75, gap=13)
    c.release()


# The MARROW logo is cut with blades: every stroke is x, y, width there, then the same for its far end.
BONE = [(24, 10, 9, 80, 5, 2), (28, 2, 3, 27, 40, 8), (71, 3, 10, 69, 40, 7), (46, 22, 6, 70, 21, 6), (48, 20, 6, 47, 40, 6),
        (12, 36, 9, -4, 66, 0), (6, 42, 6, 90, 38, 9), (92, 34, 10, 80, 60, 0),
        (30, 52, 9, 24, 90, 9), (24, 88, 9, 2, 138, 0), (24, 56, 7, 78, 54, 7), (73, 50, 9, 77, 90, 11),
        (77, 88, 11, 98, 140, 0), (28, 72, 5, 74, 71, 6), (26, 87, 5, 76, 87, 6)]
MARROW_RIGHT = [(60, 16, 3, 112, 11, 9), (84, -8, 9, 66, 44, 0), (76, 30, 7, 75, 78, 7), (72, 32, 6, 106, 30, 7),
                (103, 26, 8, 105, 84, 9), (77, 46, 5, 103, 45, 5), (77, 60, 5, 103, 60, 5),
                (50, 8, 1, 60, 26, 9), (48, 42, 5, 64, 38, 7), (62, 38, 8, 54, 66, 5), (54, 62, 5, 64, 80, 7),
                (62, 76, 7, 42, 96, 0), (58, 84, 8, 100, 96, 10), (98, 96, 10, 146, 84, 0)]


def blades(c, strokes, left, top, wide, tall, scale):
    """Coverage of tapering strokes; wide and tall stretch the skeleton without thickening it."""
    n = 8
    image = Image.new('L', (c.solid.shape[1] * n, c.solid.shape[0] * n))
    draw = ImageDraw.Draw(image)
    for x0, y0, w0, x1, y1, w1 in strokes:
        x0, x1 = left + x0 * wide, left + x1 * wide
        y0, y1 = top + y0 * tall, top + y1 * tall
        length = np.hypot(x1 - x0, y1 - y0)
        nx, ny = (y0 - y1) / length / 2 * scale, (x1 - x0) / length / 2 * scale
        points = [(x0 + nx * w0, y0 + ny * w0), (x1 + nx * w1, y1 + ny * w1),
                  (x1 - nx * w1, y1 - ny * w1), (x0 - nx * w0, y0 - ny * w0)]
        draw.polygon([(x * n, y * n) for x, y in points], fill=255)
    return np.asarray(image.resize(c.solid.shape[::-1], Image.BOX), float) / 255


@tile(2046, MARROW)
def marrow_title(c):
    c.erase((92, 62, 222, 152), lambda p: p[..., 0] > 60, soft=4, grow=2)
    cover = np.maximum.reduce([blades(c, BONE, 98, 71, .54, .56, .62),
                               blades(c, BONE, 156, 71, .25, .56, .5),
                               blades(c, MARROW_RIGHT, 160, 73, .44, .66, .5)])
    c.blend(cover, np.array((240, 0, 0), float))


@tile(4013, CRYPTIC)
def opera_house(c):
    warm = lambda p: (p[..., 0] > 95) & (p[..., 0] > p[..., 2] * 2)
    c.erase((41, 6, 88, 24), lambda p: warm(p) | (p.mean(-1) < 22), soft=3, skip=[(41, 6, 44, 24), (85, 6, 88, 24)])
    c.erase((52, 24, 74, 102), lambda p: warm(p) | (p.mean(-1) < 22), soft=3, grow=2)
    c.erase((32, 102, 96, 121), lambda p: warm(p), soft=3, grow=2)
    dark = (5, 20, 5)
    c.text('古老的', 63.5, 14.5, 14, 'carved', gap=0, bold=.6, fill=(250, 170, 40), noise=.2, outline=dark)
    for word, y, wide in (('歌', 39, 1), ('剧', 62, 1.12), ('院', 85, 1)):
        c.text(word, 63, y, 23, 'carved', wide=wide, bold=.8, fill=[(255, 90, 30), (225, 30, 10)], noise=.2, outline=dark)
    c.text('欢迎光临', 63.5, 112, 17, 'carved', gap=-1, bold=.6, fill=[(255, 200, 60), (235, 140, 10)], noise=.2, outline=dark)


@tile(4029, CRYPTIC)
def artifacts(c):
    y, x = np.indices(c.solid.shape)
    band = np.abs((y - 56.5) - (x - 64) * .5) < 17
    for top, bottom in ((26, 28), (32, 58), (61, 88)):
        c.erase((14, top, 115, bottom), lambda p: (p.mean(-1) < 50) & band, along='h', soft=1.5, grow=3)
    c.copy((17, 28, 27, 32), 40, 0)
    c.copy((54, 57, 72, 62), -24, 0)
    c.copy((56, 44, 72, 58), 28, 0)
    c.text('文物', 65, 57, 33, 'black', gap=16, wide=1.1, angle=-26, fill=(8, 8, 8), noise=0, strength=.93)


@tile(4030, CRYPTIC)
def menu_board(c):
    c.scatter(c.region((9, 13, 252, 66)), (0, 0, 0))
    red, white = (195, 0, 0), (225, 225, 225)
    for word, price, y in (('僵尸血小酌', '3.99', 21), ('青柠拌幼虫', '4.99', 38.5), ('鼠蝠鸡尾酒', '5.99', 56)):
        c.text(word, 13, y, 15, 'carved', gap=2, bold=.5, fill=red, noise=.2, left=True)
        c.text('. ' * 17, 108, y + 5, 10, 'sans', fill=(120, 0, 0), noise=0, left=True)
        c.text(price, 232, y, 14, 'carved', gap=1, bold=.4, fill=white, noise=.1)
    c.scatter(c.region((22, 74, 250, 121)), (0, 0, 0))
    c.text('蛆虫污秽拼盘', 130, 85, 21, 'carved', gap=9, bold=.5, fill=red, noise=.2)
    c.text('6.66 ... 图钉另计', 132, 110, 18, 'carved', gap=3, bold=.4, fill=white, noise=.1)


@tile(4032, CRYPTIC)
def riverboat(c):
    lettering = lambda p: p[..., 0] > 118
    gold = lambda p: (p[..., 0] > 125) & (p[..., 2] < 125) & (p[..., 1] > 85)
    c.sample((12, 16, 242, 34), gold)
    c.erase((10, 16, 246, 34), lettering, along='h', soft=2, grow=2)
    c.text('河船俱乐部会员', 128, 25, 18, 'serif', gap=11, bold=.3, noise=.5, shadow=(-1, 1), shade=(25, 10, 8))
    c.sample((100, 34, 152, 49), lambda p: p[..., 0] > 170)
    c.erase((98, 34, 154, 51), lambda p: p[..., 0] > 105, along='h', soft=2, grow=2)
    c.text('专用', 127, 42, 13.5, 'black', gap=10, noise=.4)
    c.sample((20, 65, 235, 112), lettering)
    c.erase((10, 66, 246, 88), lettering, along='h', soft=2, grow=2)
    c.erase((10, 92, 246, 112), lettering, along='h', soft=2, grow=2)
    c.text('腐烂与死气沉沉', 128, 76.5, 18, 'serif', gap=11, bold=.3, noise=.5, shadow=(-1, 1), shade=(25, 10, 8))
    c.text('会员休息厅', 128, 102, 18, 'serif', gap=13, bold=.3, noise=.5, shadow=(-1, 1), shade=(25, 10, 8))


@tile(4057, CRYPTIC)
def blood_beer(c):
    c.sample((9, 5, 119, 21), lambda p: p[..., 0] > 60)
    c.scatter(c.region((8, 4, 120, 21)), (0, 0, 0))
    c.text('血祭啤酒', 64, 12.5, 18, 'black', gap=9, wide=1.05, noise=.35)


def signpost(word, x, y, box, slope, size, gap, middle):
    def draw(c):
        yy, xx = np.indices(c.solid.shape)
        band = np.abs((yy - y) - (xx - x) * slope) < middle
        torn = xx < box[2] - 4 - c.rng.integers(0, 14, c.solid.shape[0])[:, None]  # no straight edge at the splintered end
        red = lambda p: (p[..., 0] > 45) & (p[..., 0] > p[..., 1] * 1.75) & band
        c.sample(box, red)
        c.erase(box, lambda p: (red(p) | ((p.mean(-1) < 36) & torn)) & band, along=slope, soft=2, grow=2)
        core = c.changed & (np.abs((yy - y) - (xx - x) * slope) < middle * .55)
        dusk = 1 - .5 * np.clip((xx - box[2] + 34) / 34, 0, 1)
        c.rgb[core] *= dusk[core][:, None]
        c.text(word, x, y, size, 'marker', angle=-np.degrees(np.arctan(slope)), gap=gap, bold=1, noise=.5,
               shadow=(1, 1), shade=(30, 8, 5), depth=.7)
    return draw


tile(4061, CRYPTIC)(signpost('沼泽溪', 137, 26.5, (50, 10, 226, 44), .075, 28, 18, 14))
tile(4063, CRYPTIC)(signpost('危险', 133, 110, (50, 80, 214, 142), -.21, 38, 26, 19))


@tile(4062, CRYPTIC)
def mountain_pass(c):
    y, x = np.indices(c.solid.shape)
    board = np.abs((y - 37) - (x - 130) * .215) < 14.5
    red = lambda p: (p[..., 0] > 45) & (p[..., 0] > p[..., 1] * 1.75) & board
    c.sample((40, 8, 222, 64), red)
    c.heal((40, 10, 222, 64), lambda p: red(p) | ((p.mean(-1) < 40) & (x < 212)), grow=1, skip=[lambda p: ~board])
    c.text('山间隘口', 128, 36.5, 27, 'marker', angle=-12.1, gap=14, bold=.45, noise=.5, shadow=(1, 1), shade=(30, 8, 5), depth=.7)


@tile(4064, CRYPTIC)
def faust(c):
    dark = lambda p: p.mean(-1) < 75
    c.erase((14, 3, 50, 30), dark, soft=3, grow=2)
    c.text('老歌剧院', 32, 16, 12.5, 'black', gap=0, fill=(15, 10, 8), noise=0)
    red = lambda p: (p[..., 0] > 120) & (p[..., 1] < 85)
    c.erase((13, 31, 52, 57), red, soft=3, grow=2)
    c.text('浮士德', 32, 43.5, 17, 'black', tall=1.35, gap=-1, fill=(195, 10, 10), noise=.2)
    c.erase((5, 59, 60, 77), dark, soft=3, grow=2)
    c.text('本季大热', 32, 68, 13, 'black', gap=0, fill=(15, 10, 8), noise=0)


@tile(4065, CRYPTIC)
def phantasm(c):
    red = lambda p: (p[..., 0] > 58) & (p[..., 0] > p[..., 1] * 1.7)
    c.sample((60, 10, 208, 50), red)
    y, x = np.indices(c.solid.shape)
    skull = y > np.interp(x, [66, 75, 85, 98, 131, 165, 176, 183, 189], [42, 35, 31, 29.3, 30, 30.5, 31, 34, 41])
    for side in (skull, ~skull):
        c.melt((60, 9, 206, 86), lambda p: (p[..., 0] > p[..., 1] * 1.35) & ((y < 74) | (p[..., 0] > 78)), grow=2, within=side)
    c.text('歌剧', 128, 28, 33, 'carved', gap=12, bold=.7, noise=.5, shadow=(1, 1), shade=(50, 5, 5), depth=.7)
    c.text('幽魂', 128, 65, 36, 'carved', gap=12, bold=.7, noise=.5, shadow=(1, 1), shade=(50, 5, 5), depth=.7)
    c.scatter(c.region((52, 236, 204, 250)), (24, 24, 24), (28, 28, 28))
    c.text('NECROS CARNUS 出品', 128, 243, 12, 'serif', gap=1, fill=(230, 205, 185), noise=.2)


@tile(4066, CRYPTIC)
def holy_order(c):
    """Raised metal letters: light falls on the upper left edges, a soft shadow lies to the lower right."""
    c.quilt((34, 11, 224, 51), [(11, 11, 35, 50), (223, 11, 246, 50)])
    cover = np.zeros(c.solid.shape)
    for word, y in (('喀尔巴阡', 21), ('圣教团', 41.5)):
        cover = np.maximum(cover, c.stamp(*c.shape(word, 20.5, 'serif', gap=7), 128, y))
    cover = np.clip((cover - .5) * 1.4 + .5, 0, 1)
    for step in (1, 2, 3):
        c.blend(blur(np.roll(cover, (step, step), (0, 1))[..., None], .5, .5)[..., 0], np.array((8, 14, 12.)), .8)
    height = blur(cover[..., None], .7, .7)[..., 0]
    down, right = np.gradient(height)
    glint = np.clip((down + right) * 420, -70, 125)[..., None]
    grain = c.rng.normal(0, 7, cover.shape + (1,))
    c.blend(cover, np.clip(np.array((128, 138, 131)) + glint + grain, 0, 255))


def number_label(c, word, x0, x1, top, middle, edges):
    """The number window gives up its last row, which the digits do not reach."""
    c.erase((x0, top + 2, x1, top + 7), lambda p: p.mean(-1) < 62, soft=1.5, grow=0)
    move_rows(c, *edges, {top - 1: top, top: top + 1, top + 7: top + 2})
    c.small(word, middle, top + 4, height=7, fill=(0, 0, 0), noise=0, gap=3)


@tile(2200)
def status_bar(c):
    """ARMOR, HEALTH and AMMO on the full status bar."""
    c.erase((43, 22, 67, 29), lambda p: p.mean(-1) < 60, soft=1.5, grow=0)
    c.small('护甲', 54, 25, height=7, fill=(0, 0, 0), noise=0, gap=3)
    number_label(c, '生命', 84, 106, 46, 95, (80, 109))
    number_label(c, '弹药', 214, 236, 46, 225, (211, 241))


@tile(2201)
def status_words(c):
    """HEALTH and AMMO below the status bar numbers."""
    number_label(c, '生命', 6, 28, 16, 17, (2, 32))
    number_label(c, '弹药', 40, 62, 16, 51, (36, 66))


@tile(1167)
def newspaper(c):
    c.heal((7, 1, 29, 9), 'dark', 8, grow=1, power=.6)
    c.small('时报', 18, 5, height=6, gap=3, fill=(67, 67, 75), noise=.3)
