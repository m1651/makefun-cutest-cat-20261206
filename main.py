"""Cutest Cat Photo Contest entry.

An original, program-drawn illustration of a kitten, rendered with only the
Python standard library. The scene is drawn at twice the final resolution
and averaged down, which gives smooth anti-aliased edges without any image
library. The finished 800x800 PNG is written to /output/entry.png.
"""

import math
import os
import struct
import zlib

OUT = "/output/entry.png"
SIZE = 800          # final image is SIZE x SIZE
SS = 2              # supersampling factor
W = SIZE * SS
H = SIZE * SS

# Warm, friendly palette.
CREAM = (255, 243, 223)
FUR = (249, 178, 107)        # soft ginger
FUR_DARK = (226, 124, 62)    # tabby stripes
FUR_LIGHT = (255, 224, 178)
PINK = (244, 114, 140)
PINK_SOFT = (252, 183, 196)
BROWN = (92, 52, 40)
TEAL = (110, 190, 175)
TEAL_LIGHT = (164, 219, 205)
GREEN = (47, 122, 96)
WHITE = (255, 255, 255)
BLACK = (38, 28, 30)

canvas = bytearray(W * H * 3)


def _put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            canvas[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                canvas[i + c] = int(canvas[i + c] * (1 - alpha) + color[c] * alpha)


def ellipse(cx, cy, rx, ry, color, rot=0.0, alpha=1.0):
    """Filled ellipse, optionally rotated (degrees), in final-image coords."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    rad = math.radians(rot)
    cos_r, sin_r = math.cos(rad), math.sin(rad)
    reach = int(max(rx, ry)) + 2
    for y in range(int(cy) - reach, int(cy) + reach + 1):
        for x in range(int(cx) - reach, int(cx) + reach + 1):
            dx, dy = x - cx, y - cy
            u = dx * cos_r + dy * sin_r
            v = -dx * sin_r + dy * cos_r
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                _put(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha=alpha)


def polygon(points, color, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                _put(x, y, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    """Thick line with round caps."""
    x1, y1, x2, y2 = x1 * SS, y1 * SS, x2 * SS, y2 * SS
    r = width * SS / 2
    dx, dy = x2 - x1, y2 - y1
    length_sq = dx * dx + dy * dy or 1.0
    for y in range(int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 2)):
        for x in range(int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 2)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length_sq))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                _put(x, y, color, alpha)


def curve(p0, p1, p2, p3, width, color, alpha=1.0):
    """Cubic Bezier stroke, stamped with small circles."""
    steps = 90
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        circle(x, y, width / 2, color, alpha)


def heart(cx, cy, size, color, alpha=1.0):
    circle(cx - size * 0.42, cy - size * 0.25, size * 0.48, color, alpha)
    circle(cx + size * 0.42, cy - size * 0.25, size * 0.48, color, alpha)
    polygon([(cx - size * 0.85, cy - size * 0.05),
             (cx + size * 0.85, cy - size * 0.05),
             (cx, cy + size * 0.95)], color, alpha)


def sparkle(cx, cy, size, color):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        r = size if i % 2 == 0 else size * 0.28
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    polygon(pts, color)


def background():
    top = (255, 233, 210)
    bottom = (255, 201, 166)
    for y in range(H):
        t = y / (H - 1)
        color = bytes(int(top[c] * (1 - t) + bottom[c] * t) for c in range(3))
        row = y * W * 3
        for x in range(W):
            canvas[row + x * 3:row + x * 3 + 3] = color
    # Soft halo behind the kitten and gentle bokeh dots.
    circle(400, 385, 305, CREAM, alpha=0.75)
    circle(400, 385, 262, (255, 248, 235), alpha=0.8)
    for cx, cy, r in [(92, 120, 26), (700, 105, 34), (745, 300, 20),
                      (70, 330, 18), (150, 640, 22), (690, 560, 16)]:
        circle(cx, cy, r, WHITE, alpha=0.35)
    heart(118, 215, 26, PINK, alpha=0.75)
    heart(688, 205, 20, PINK, alpha=0.65)
    heart(655, 430, 15, PINK_SOFT, alpha=0.9)
    sparkle(165, 105, 20, (255, 196, 86))
    sparkle(625, 92, 16, (255, 196, 86))
    sparkle(105, 470, 15, (255, 205, 110))


def rug_and_shadow():
    ellipse(400, 705, 330, 82, TEAL)
    ellipse(400, 700, 292, 66, TEAL_LIGHT)
    ellipse(400, 712, 205, 42, BROWN, alpha=0.16)


def tail():
    # A curled tail sweeping up on the kitten's left (viewer's right),
    # kept clear of the body so its curl reads at a glance.
    curve((535, 675), (665, 665), (700, 535), (648, 452), 56, FUR)
    curve((648, 452), (628, 420), (592, 420), (588, 452), 46, FUR_LIGHT)
    for x1, y1, x2, y2 in [(640, 606, 672, 590), (662, 540, 690, 530),
                           (650, 486, 674, 466)]:
        line(x1, y1, x2, y2, 15, FUR_DARK)


def body():
    ellipse(400, 615, 172, 148, FUR)
    ellipse(400, 640, 105, 108, CREAM)          # pale belly
    # Feet with toe lines.
    for cx in (292, 508):
        ellipse(cx, 735, 72, 38, FUR_LIGHT)
        for dx in (-26, 0, 26):
            line(cx + dx, 716, cx + dx, 738, 6, FUR_DARK)
    # Front paw resting on the belly, tucked to one side.
    ellipse(492, 662, 36, 54, FUR_LIGHT, rot=-16)
    for dx in (-14, 2, 18):
        line(492 + dx, 624, 487 + dx, 644, 5, FUR_DARK)


def raised_paw():
    # One paw raised in a wave beside the cheek, showing pink toe beans.
    # Drawn after the head so the wave is never hidden behind it.
    line(252, 600, 158, 486, 70, FUR)
    ellipse(146, 448, 50, 58, FUR_LIGHT, rot=-14)
    ellipse(146, 466, 23, 18, PINK)             # main pad
    for dx, dy in [(-29, 422), (-10, 408), (12, 408), (30, 424)]:
        ellipse(146 + dx, dy, 10, 13, PINK)


def ears():
    # Wide, softly rounded ears (narrow ones read as horns).
    polygon([(200, 292), (172, 112), (362, 182)], FUR)
    circle(178, 120, 13, FUR)
    polygon([(220, 254), (204, 148), (322, 196)], PINK_SOFT)
    polygon([(600, 292), (628, 112), (438, 182)], FUR)
    circle(622, 120, 13, FUR)
    polygon([(580, 254), (596, 148), (478, 196)], PINK_SOFT)


def bow():
    # A coral bow perched at the base of the right ear.
    ellipse(540, 168, 38, 24, PINK, rot=-26)
    ellipse(606, 150, 38, 24, PINK, rot=22)
    circle(574, 160, 16, (224, 82, 112))
    circle(568, 154, 6, PINK_SOFT)


def head():
    ellipse(400, 368, 238, 208, FUR)
    # Cheek fluff.
    circle(196, 440, 52, FUR)
    circle(604, 440, 52, FUR)
    # Pale muzzle, kept small so the ginger face stays the subject.
    ellipse(400, 472, 118, 72, CREAM)
    # Forehead tabby stripes.
    for x, tilt in [(352, -10), (400, 0), (448, 10)]:
        line(x, 182, x + tilt, 232, 17, FUR_DARK)
    # Side stripes.
    line(188, 360, 238, 372, 14, FUR_DARK)
    line(612, 360, 562, 372, 14, FUR_DARK)


def eye(cx):
    ellipse(cx, 378, 46, 62, WHITE)
    ellipse(cx, 382, 40, 56, GREEN)
    ellipse(cx, 386, 23, 40, BLACK)
    circle(cx - 13, 356, 13, WHITE)             # big catchlight
    circle(cx + 12, 404, 7, WHITE)              # small catchlight
    # Upper lash line.
    curve((cx - 46, 366), (cx - 30, 314), (cx + 30, 314), (cx + 46, 366),
          9, BROWN)


def face():
    eye(308)
    eye(492)
    # Tiny pink nose.
    polygon([(378, 440), (422, 440), (400, 466)], PINK)
    circle(400, 442, 10, PINK)
    # Little "w" mouth under the nose.
    curve((400, 466), (392, 486), (368, 488), (358, 472), 7, BROWN)
    curve((400, 466), (408, 486), (432, 488), (442, 472), 7, BROWN)
    # One tiny fang peeking from the mouth.
    polygon([(414, 484), (428, 482), (420, 500)], WHITE)
    # Blush.
    ellipse(258, 462, 44, 24, PINK, alpha=0.45)
    ellipse(542, 462, 44, 24, PINK, alpha=0.45)
    # Whiskers.
    for side in (-1, 1):
        for dy, tilt in [(-16, -12), (2, 0), (20, 14)]:
            line(400 + side * 88, 452 + dy,
                 400 + side * 198, 452 + dy + tilt, 4, BROWN, alpha=0.45)


def collar():
    # A teal collar with a gold bell, for a touch of character.
    curve((292, 540), (340, 584), (460, 584), (508, 540), 22, TEAL)
    circle(400, 588, 21, (250, 193, 74))
    circle(393, 580, 6, (255, 226, 150))
    line(386, 596, 414, 596, 5, (196, 138, 38))
    circle(400, 604, 4, (196, 138, 38))


def yarn():
    # A ball of pink yarn with a loose strand reaching toward the paw.
    curve((618, 700), (540, 745), (470, 712), (500, 668), 7, PINK)
    circle(648, 682, 60, PINK)
    for p in [((600, 650), (640, 618), (690, 640), (700, 678)),
              ((596, 688), (645, 655), (692, 678), (696, 716)),
              ((612, 724), (650, 690), (688, 706), (684, 738)),
              ((626, 630), (612, 682), (628, 724), (656, 740))]:
        curve(*p, 7, (224, 82, 112))
    circle(626, 656, 12, PINK_SOFT, alpha=0.8)


def draw():
    background()
    rug_and_shadow()
    tail()
    body()
    ears()
    head()
    collar()
    raised_paw()
    bow()
    face()
    yarn()
    heart(150, 560, 17, PINK, alpha=0.8)
    sparkle(700, 505, 14, (255, 196, 86))


def downsample():
    """Average each SS x SS block into one final pixel."""
    rows = []
    for y in range(SIZE):
        row = bytearray(SIZE * 3)
        for x in range(SIZE):
            for c in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * W + x * SS) * 3 + c
                    for dx in range(SS):
                        total += canvas[base + dx * 3]
                row[x * 3 + c] = total // (SS * SS)
        rows.append(bytes(row))
    return rows


def png_bytes(rows):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows)
    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes(downsample())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as fh:
        fh.write(data)
    os.chmod(OUT, 0o644)


if __name__ == "__main__":
    main()
