"""Generates the three small animated GIFs used beside the website (needs Pillow)."""
import hashlib, math, os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'gifs')
os.makedirs(OUT, exist_ok=True)
BG, DARK, RED, ROSE, BLUSH, WHITE = (255, 241, 243), (122, 12, 30), (196, 22, 47), (236, 123, 138), (252, 214, 219), (255, 255, 255)
S, W = 3, 160      # supersampling factor, final size


def frame():
    im = Image.new('RGB', (W * S, W * S), BG)
    return im, ImageDraw.Draw(im)


def down(im):
    return im.resize((W, W), Image.LANCZOS).convert('P', palette=Image.ADAPTIVE, colors=64)


def save(name, frames, dur):
    frames[0].save(os.path.join(OUT, name), save_all=True, append_images=frames[1:], duration=dur, loop=0, disposal=2)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


# 1. Avalanche: real SHA-256 digests of "trust 0", "trust 1", ... drawn as 16 x 16 bits
def bits(k):
    v = int.from_bytes(hashlib.sha256(f'trust {k}'.encode()).digest(), 'big')
    return [(v >> (255 - i)) & 1 for i in range(256)]


frames, durs, N = [], [], 5
for k in range(N):
    a, b = bits(k), bits((k + 1) % N)
    for step in range(9):
        t = max(0, step - 1) / 8
        im, d = frame()
        for i in range(256):
            r, c = divmod(i, 16)
            local = min(1, max(0, t * 2.2 - (r + c) / 30))        # the change sweeps across diagonally
            col = mix(RED if a[i] else BLUSH, RED if b[i] else BLUSH, local)
            if a[i] != b[i] and 0 < local < 1: col = DARK
            x, y = (12 + c * 8.5) * S, (12 + r * 8.5) * S
            d.rounded_rectangle([x, y, x + 7 * S, y + 7 * S], radius=1.5 * S, fill=col)
        frames.append(down(im)); durs.append(900 if step == 0 else 70)
save('avalanche.gif', frames, durs)

# 2. Shield with a scanning line and a check mark
def shield(cx, cy, k):
    pts = [(cx, cy - 56 * k), (cx + 44 * k, cy - 40 * k)]
    pts += [(cx + 44 * k * math.cos(a) ** .8, cy + 5 * k + 53 * k * math.sin(a)) for a in [i * math.pi / 2 / 14 for i in range(14)]]
    left = [(2 * cx - x, y) for x, y in reversed(pts[1:])]
    return [(x * S, y * S) for x, y in pts + [(cx, cy + 58 * k)] + left]


frames = []
for f in range(40):
    im, d = frame()
    pulse = 1 + .03 * math.sin(f / 40 * 4 * math.pi)
    d.polygon(shield(80, 80, 1.12 * pulse), fill=ROSE)
    d.polygon(shield(80, 80, pulse), fill=DARK)
    d.polygon(shield(80, 80, .84 * pulse), fill=RED)
    if f < 20:
        y = 34 + f * 4.7
        half = 36 if y < 86 else max(4, 36 * math.sqrt(max(0, 1 - ((y - 84) / 48) ** 2)))
        d.rounded_rectangle([(80 - half) * S, (y - 2) * S, (80 + half) * S, (y + 2) * S], radius=2 * S, fill=WHITE)
    else:
        t = min(1, (f - 19) / 7)
        p = [(62, 82), (75, 96), (101, 64)]
        t1, t2 = min(1, t * 3), max(0, (t - 1 / 3) * 1.5)
        q = [p[0], (p[0][0] + (p[1][0] - p[0][0]) * t1, p[0][1] + (p[1][1] - p[0][1]) * t1)]
        if t2: q.append((p[1][0] + (p[2][0] - p[1][0]) * t2, p[1][1] + (p[2][1] - p[1][1]) * t2))
        d.line([(x * S, y * S) for x, y in q], fill=WHITE, width=8 * S, joint='curve')
        for x, y in (q[0], q[-1]): d.ellipse([(x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S], fill=WHITE)
    frames.append(down(im))
save('shield.gif', frames, 80)

# 3. Diffie-Hellman as paint: both sides mix their secret with a public colour, swap, and reach the same colour
PUB, SA, SB = (255, 209, 102), (196, 22, 47), (70, 60, 140)
MA, MB = mix(PUB, SA, .5), mix(PUB, SB, .5)
KEY = tuple(round((p + a + b) / 3) for p, a, b in zip(PUB, SA, SB))


def drop(d, x, y, r, col):
    d.ellipse([(x - r - 2) * S, (y - r - 2) * S, (x + r + 2) * S, (y + r + 2) * S], fill=WHITE)
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col)


ease = lambda t: t * t * (3 - 2 * t)
frames, durs = [], []
for f in range(48):
    im, d = frame()
    d.line([(80 * S, 14 * S), (80 * S, 146 * S)], fill=BLUSH, width=2 * S)
    if f < 14:                                       # public colour falls into both secrets
        t = ease(f / 13)
        drop(d, 38, 100, 24, mix(SA, MA, max(0, t * 3 - 2))); drop(d, 122, 100, 24, mix(SB, MB, max(0, t * 3 - 2)))
        if t < .95:
            drop(d, 80 - 42 * t, 30 + 60 * t, 13 - 4 * t, PUB); drop(d, 80 + 42 * t, 30 + 60 * t, 13 - 4 * t, PUB)
    elif f < 30:                                     # the mixtures travel across in public
        t = ease((f - 14) / 15)
        drop(d, 38, 116, 14, SA); drop(d, 122, 116, 14, SB)
        drop(d, 38 + 84 * t, 78 - 34 * math.sin(math.pi * t), 18, MA); drop(d, 122 - 84 * t, 78 + 14 * math.sin(math.pi * t), 18, MB)
    else:                                            # adding the own secret gives the same key
        t = ease(min(1, (f - 30) / 9))
        for x, m, s in ((38, MB, SA), (122, MA, SB)):
            if t < 1: drop(d, x, 116 - 20 * t, 14, s)
            drop(d, x, 78 + 14 * t, 18 + 10 * t, mix(m, KEY, t))
        if t == 1:
            for y in (87, 97): d.rounded_rectangle([73 * S, (y - 2) * S, 87 * S, (y + 2) * S], radius=2 * S, fill=DARK)
    frames.append(down(im)); durs.append(80)
durs[-1] = 1500
save('key-exchange.gif', frames, durs)
print('gifs written to', os.path.abspath(OUT))
