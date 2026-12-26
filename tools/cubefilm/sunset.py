from math import sin, hypot

def sunset(x, y):
    # 0 white, 1 yellow, 2 orange, 3 red, 4 deep blue, 5 medium blue; y=0 is the bottom
    bayer = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
    d = (bayer[y % 4][x % 4] + .5) / 16

    def noise(n):
        return sin(n * 127.1 + 311.7) * 43758.5453 % 1

    def ridge(base, amp, width, seed):
        i, f = divmod(x / width + seed, 1)
        a, b = noise(i + seed), noise(i + seed + 1)
        return (base + amp * (a + (b - a) * f)
                + 1.6 * abs((x * .37 + seed) % 2 - 1) + noise(x + 9 * seed))

    side = abs(x - 31)
    far = ridge(19, 8, 9, 3) + max(0, side - 10) * .25 - max(0, 11 - side) * .5
    near = ridge(17, 3, 5, 8) + max(0, side - 7) * .27
    r = hypot(x - 31, y - 31)  # sun: centre (31, 31), radius 13

    # Water: broken sun reflection and undulating ripples
    if y < 17:
        depth = 17 - y
        wave = sin(y * 2.3 + 1.7 * sin(x * .19 + y * .6)) + .6 * sin(x * .47 - y * 1.3)
        off = abs(x - 31 + 2.2 * sin(y * 1.9))
        width = 12 - depth * .38 + 2.5 * sin(y * 2.7)
        if off < width and wave > -.55:
            if off < width * .35 and wave > .65:
                return 0
            return 1 if off < width * .65 else 2
        if wave > 1.05:
            return 2 if depth < 7 else 3 if depth < 11 else 5
        if wave > .55:
            return 3 if depth < 7 else 5
        return 4

    # Two layers of jagged mountains
    if y < near:
        return 4
    if y < far:
        if far - y < 1:
            return 3
        return 5 if d < (y - near) / 14 else 4

    # Thin, tapered clouds with glowing undersides
    for cy, cx, length, phase in ((53, 14, 17, 0), (48, 47, 19, 2), (42, 9, 15, 4),
                                  (37, 49, 17, 1), (33, 20, 14, 5)):
        taper = 1 - ((x - cx) / length) ** 2
        v = y - cy - 1.4 * sin(x * .13 + phase)
        if taper > 0 and abs(v) < 1.5 * taper + .15 * sin(x * .8 + phase):
            if v < -.3:
                return 1 if cy < 44 else 2
            return 3 if cy > 44 or r < 16 else 4

    # Sun and halo
    if r <= 13.3:
        return 0 if hypot(x - 28, y - 35) < 3.5 + d else 1
    if r < 15.2:
        return 2

    # Dithered sky gradient
    t = (y - 22) / 40 + max(0, r - 14) * .004 + .025 * sin(x * .11 + y * .31)
    stops = ((0, 1), (.13, 2), (.36, 3), (.66, 5), (.9, 4))
    for (a, low), (b, high) in zip(stops, stops[1:]):
        if t < b:
            k = (t - a) / (b - a)
            return high if d < (k - .25) * 2 else low
    return 4

