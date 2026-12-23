"""Wordless comedy, stdlib only: a grey cat sits proudly beside an
overturned flowerpot, chalk outline and paw-print trail included.

No lettering anywhere; the gag is staged like a crime scene the cat
is posing for. Rendered at 2x with scanline shapes, box-downsampled
to 1024x1024, PNG via zlib+struct (no PIL on the grader).
"""
import math
import os
import struct
import zlib
from pathlib import Path

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)


def span(y, x0, x1, c):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if 0 <= y < H and x1 >= x0:
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t <= 1:
            dx = rx * math.sqrt(1 - t)
            span(yy, (cx - dx) * S, (cx + dx) * S, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(yy, a * S, b * S, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    for i in range(61):
        a = math.radians(a0 + (a1 - a0) * i / 60)
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, w / 2, c)


def leaf(cx, cy, length, angle, c):
    a = math.radians(angle)
    tip = (cx + length * math.cos(a), cy + length * math.sin(a))
    px, py = -math.sin(a), math.cos(a)
    wdt = length * 0.30
    poly([(cx, cy),
          (cx + length * 0.45 * math.cos(a) + wdt * px,
           cy + length * 0.45 * math.sin(a) + wdt * py),
          tip,
          (cx + length * 0.45 * math.cos(a) - wdt * px,
           cy + length * 0.45 * math.sin(a) - wdt * py)], c)
    line(cx, cy, tip[0], tip[1], 5, (46, 110, 58))


# palette
WALL = (214, 232, 222); FLOOR = (196, 164, 128); FLOOR_D = (168, 136, 102)
FUR = (128, 138, 152); FUR_D = (96, 106, 122); CREAM = (240, 242, 244)
PINK = (240, 160, 160); INK = (40, 42, 48); WHITE = (255, 255, 255)
TERRA = (196, 104, 66); TERRA_D = (160, 78, 46); TERRA_L = (222, 138, 92)
SOIL = (92, 64, 42); SOIL_D = (70, 47, 30)
GREEN = (74, 160, 88); GREEN_D = (52, 128, 68)
CHALK = (250, 250, 246); TENT = (250, 200, 60); SHADOW = (172, 148, 114)


def paw_print(x, y, scale, c):
    ellipse(x, y, 17 * scale, 13 * scale, c)
    for dx, dy in [(-20, -14), (-7, -20), (7, -20), (20, -14)]:
        ellipse(x + dx * scale, y + dy * scale, 7 * scale, 9 * scale, c)


def scene():
    rect(0, 0, 1024, 1024, WALL)
    rect(0, 660, 1024, 364, FLOOR)
    for y in range(730, 1024, 74):
        rect(0, y, 1024, 5, FLOOR_D)
    rect(0, 652, 1024, 10, (188, 214, 200))
    ellipse(330, 900, 260, 48, SHADOW)
    ellipse(720, 905, 280, 50, SHADOW)

    # chalk outline around the scene of the crime (dashed ellipse)
    for i in range(90):
        if i % 3 == 2:
            continue
        a = math.radians(i * 4)
        ellipse(715 + 285 * math.cos(a), 855 + 105 * math.sin(a),
                9, 6, CHALK)

    # spilled soil
    ellipse(690, 862, 200, 56, SOIL)
    ellipse(640, 842, 130, 42, SOIL_D)
    ellipse(835, 895, 105, 30, SOIL)
    for x, y, r in [(520, 895, 13), (905, 845, 12), (770, 930, 10),
                    (585, 935, 9), (945, 905, 8)]:
        ellipse(x, y, r, r * 0.6, SOIL_D)

    # overturned terracotta pot, mouth spilling soil leftward
    poly([(655, 700), (855, 655), (895, 800), (700, 850)], TERRA)
    poly([(655, 700), (855, 655), (868, 700), (668, 748)], TERRA_L)
    poly([(700, 850), (895, 800), (888, 828), (708, 875)], TERRA_D)
    ellipse(668, 775, 30, 78, TERRA_D)                  # open mouth
    ellipse(668, 775, 20, 62, SOIL_D)                   # soil inside
    line(760, 690, 800, 815, 7, TERRA_D)                # crack
    line(800, 760, 845, 745, 6, TERRA_D)
    poly([(560, 845), (615, 838), (600, 872)], TERRA)   # broken shard

    # the plant, sprawled but dramatic
    line(640, 800, 545, 720, 11, GREEN_D)
    line(640, 800, 590, 690, 9, GREEN_D)
    leaf(545, 720, 120, 205, GREEN)
    leaf(560, 705, 105, 160, GREEN_D)
    leaf(590, 690, 115, 115, GREEN)
    leaf(600, 700, 90, 70, GREEN_D)
    leaf(530, 745, 85, 245, GREEN_D)

    # blank yellow evidence tents (no lettering, per the brief)
    for x, y in [(505, 905), (925, 790)]:
        poly([(x, y), (x + 34, y - 62), (x + 68, y)], TENT)
        poly([(x + 34, y - 62), (x + 68, y), (x + 34, y)], (232, 178, 44))

    # paw-print trail from the pot straight to the suspect
    paw_print(545, 915, 0.9, SOIL_D)
    paw_print(480, 885, 0.95, SOIL_D)
    paw_print(425, 920, 1.0, SOIL_D)

    # --- the suspect: chest out, chin up, eyes closed, proud ---
    pts = [(150, 855), (135, 930), (235, 968), (375, 960), (470, 920)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 54, FUR)
    for x, y in [(165, 912), (270, 956), (395, 946)]:
        line(x, y - 23, x + 8, y + 23, 12, FUR_D)
    ellipse(320, 795, 195, 168, FUR)                    # haunches
    ellipse(320, 648, 158, 200, FUR)                    # torso, puffed
    ellipse(320, 700, 112, 165, CREAM)                  # proud chest
    for x in (238, 402):                                # front legs
        ellipse(x, 822, 40, 108, FUR)
        ellipse(x, 924, 50, 29, CREAM)
        for dx in (-17, 0, 17):
            line(x + dx, 907, x + dx, 929, 5, FUR_D)
    # one paw planted possessively on a soil clump
    ellipse(492, 838, 38, 72, FUR)
    ellipse(505, 898, 48, 28, CREAM)
    ellipse(505, 922, 52, 16, SOIL)
    for x, y, a in [(190, 705, 28), (450, 705, -28),
                    (178, 792, 24), (462, 792, -24)]:
        line(x, y, x + a, y + 52, 13, FUR_D)

    # head held high
    poly([(192, 318), (218, 158), (320, 250)], FUR)
    poly([(448, 318), (422, 158), (320, 250)], FUR)
    poly([(222, 288), (233, 198), (292, 250)], PINK)
    poly([(418, 288), (407, 198), (348, 250)], PINK)
    ellipse(320, 392, 178, 158, FUR)
    ellipse(320, 468, 104, 74, CREAM)
    for dx in (-50, 0, 50):
        line(320 + dx, 246, 320 + dx * 0.8, 298, 12, FUR_D)
    for sx in (-1, 1):
        line(320 + sx * 160, 422, 320 + sx * 122, 440, 10, FUR_D)
        line(320 + sx * 154, 470, 320 + sx * 118, 480, 10, FUR_D)
    # closed, smug eyes: two contented arcs
    arc(252, 398, 40, 30, 15, 165, 10, INK)
    arc(388, 398, 40, 30, 15, 165, 10, INK)
    poly([(303, 458), (337, 458), (320, 479)], PINK)    # nose
    arc(320, 478, 34, 24, 20, 160, 7, INK)              # smug smile
    for sx in (-1, 1):
        for dy, tilt in [(-13, -15), (2, 0), (17, 15)]:
            line(320 + sx * 74, 466 + dy, 320 + sx * 205,
                 466 + dy + tilt, 4, WHITE)
    # a single leaf stuck on the head: the tell
    leaf(395, 252, 72, -18, GREEN)


def png_bytes():
    scene()
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = r0 + 6 * x; i1 = r1 + 6 * x
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


if __name__ == "__main__":
    data = png_bytes()
    assert len(data) <= 1_048_576, len(data)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(data)
