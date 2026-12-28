#!/usr/bin/env python3
"""OrgTown New Year Short: tree of green blocks, hook on top, then v6 outro."""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUTDIR = sys.argv[1]
INTRO = sys.argv[2]      # intro track source (bed audio)
OUTRO_SRC = sys.argv[3]  # lwc_field_short_9x16_v2.mp4, outro from 7.0 s
os.makedirs(OUTDIR, exist_ok=True)
FR = os.path.join(OUTDIR, 'frames'); os.makedirs(FR, exist_ok=True)

W, H, FPS = 1080, 1920, 30
DUR = 8.6
BG = (8, 11, 3)
WHITE = (238, 239, 229)
LIME = (0x98, 0xC7, 0x39)
DARK = (63, 88, 25)
MID = (120, 165, 45)
LIGHT = (194, 222, 155)
PALE = (214, 233, 190)
GREY = (151, 151, 151)
FONT_HOOK = '/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'
FONT_SUB = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'

HOOK = ('HAPPY NEW YEAR', 'FROM ORGTOWN')
SUBS = [(0.0, 3.0, 'Block by block, like every org map'),
        (3.0, 6.0, 'Thank you for every install and every note'),
        (6.0, DUR, 'See you in 2027')]


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f); return b[2] - b[0], b


def hook_img():
    im = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    l1, l2 = HOOK; size = 80
    while True:
        f = ImageFont.truetype(FONT_HOOK, size)
        if tw(d, l2, f)[0] + 114 <= 820 and tw(d, l1, f)[0] <= 940: break
        size -= 2
    w1, b = tw(d, l1, f)
    d.text(((W - w1) / 2 - b[0], 98 - b[1]), l1, font=f, fill=WHITE)
    w2, b = tw(d, l2, f)
    top, bot, skew, pad = 178, 262, 34, 40
    x0, x1 = (W - w2) / 2 - pad, (W + w2) / 2 + pad
    d.polygon([(x0 + skew / 2, top), (x1 + skew / 2, top), (x1 - skew / 2, bot), (x0 - skew / 2, bot)], fill=LIME)
    th = b[3] - b[1]
    d.text(((W - w2) / 2 - b[0] + 4, top + (bot - top - th) / 2 - b[1]), l2, font=f, fill=BG)
    return im


def sub_img(s):
    im = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_SUB, 40)
    words, lines, cur = s.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if tw(d, t, f)[0] > 900 and cur: lines.append(cur); cur = w_
        else: cur = t
    lines.append(cur)
    y = 100 - len(lines) * 52 / 2
    for ln in lines:
        w_, b = tw(d, ln, f)
        d.text(((W - w_) / 2 - b[0], y - b[1] + 6), ln, font=f, fill=WHITE); y += 52
    return im


HOOK_IM = hook_img()
SUB_IMS = [(a, b, sub_img(s)) for a, b, s in SUBS]

# tree layout: rows from the bottom, 7 blocks wide to 1
BS, GAP = 120, 10
ROWS = [7, 6, 5, 4, 3, 2, 1]
TRUNK_Y = 1700            # top of trunk block
BASE_Y = TRUNK_Y - BS - GAP  # top of bottom tree row
palette = [DARK, MID, LIGHT, DARK, PALE, MID, LIGHT]
random.seed(2027)
blocks = []  # (x, y_final, color, t_start)
t0, step = 0.35, 0.155
k = 0
for r, n in enumerate(ROWS):
    y = BASE_Y - r * (BS + GAP)
    x_start = (W - (n * BS + (n - 1) * GAP)) / 2
    order = list(range(n)); random.shuffle(order)
    for j in order:
        x = x_start + j * (BS + GAP)
        col = palette[(r * 3 + j * 2) % len(palette)]
        blocks.append((x, y, col, t0 + k * step)); k += 1
trunk = ((W - BS) / 2, TRUNK_Y, GREY, 0.15)
TOP_Y = BASE_Y - (len(ROWS) - 1) * (BS + GAP)
STAR_T = t0 + k * step + 0.1
STAR_C = (W / 2, TOP_Y - 70)
FALL = 0.45

snow = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 5), random.uniform(30, 80), random.uniform(0, 6.28)) for _ in range(70)]
lights = []
for x, y, c, t in blocks:
    if random.random() < 0.55:
        lights.append((x + random.uniform(22, BS - 22), y + random.uniform(22, BS - 22), random.uniform(0, 6.28)))


def ease_bounce(p):
    if p >= 1: return 1.0
    if p < 0.75: return (p / 0.75) ** 2
    q = (p - 0.75) / 0.25
    return 1 - 0.06 * math.sin(q * math.pi)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def draw_block(d, x, y, c, a=255):
    r = 16
    d.rounded_rectangle([x, y, x + BS, y + BS], r, fill=c + (a,))
    d.rounded_rectangle([x, y, x + BS, y + 16], 8, fill=shade(c, 1.18) + (a,))
    d.rectangle([x + BS - 14, y + 18, x + BS - 4, y + BS - 10], fill=shade(c, 0.82) + (a,))


def star_pts(cx, cy, R, rr, rot=0):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5 + rot
        rad = R if i % 2 == 0 else rr
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return pts


n_frames = int(round(DUR * FPS))
for fi in range(n_frames):
    t = fi / FPS
    im = Image.new('RGBA', (W, H), BG + (255,))
    # snow behind
    sl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
    for sx, sy, sr, sv, ph in snow:
        y = (sy + sv * t) % H; x = sx + 14 * math.sin(t * 0.8 + ph)
        if y < 330: continue
        sd.ellipse([x - sr, y - sr, x + sr, y + sr], fill=WHITE + (70,))
    im.alpha_composite(sl)
    d = ImageDraw.Draw(im)
    # trunk and blocks
    for x, yf, c, ts in [trunk] + blocks:
        if t < ts: continue
        p = min(1.0, (t - ts) / FALL)
        y0 = 520
        y = y0 + (yf - y0) * ease_bounce(p) if p < 1 else yf
        a = int(255 * min(1, p * 3))
        draw_block(d, x, y, c, a)
    # star
    if t >= STAR_T:
        p = min(1.0, (t - STAR_T) / 0.35)
        s = 1 + 0.25 * math.sin(p * math.pi) if p < 1 else 1.0
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.ellipse([STAR_C[0] - 90, STAR_C[1] - 90, STAR_C[0] + 90, STAR_C[1] + 90], fill=LIME + (int(90 * p),))
        glow = glow.filter(ImageFilter.GaussianBlur(28)); im.alpha_composite(glow)
        d = ImageDraw.Draw(im)
        d.polygon(star_pts(*STAR_C, 62 * s, 26 * s), fill=LIME)
    # lights after the tree is up
    if t >= STAR_T + 0.2:
        ll = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(ll)
        fade = min(1, (t - STAR_T - 0.2) / 0.5)
        for lx, ly, ph in lights:
            b = 0.5 + 0.5 * math.sin(t * 4 + ph)
            rr = 7 + 3 * b
            ld.ellipse([lx - rr * 2.2, ly - rr * 2.2, lx + rr * 2.2, ly + rr * 2.2], fill=(255, 236, 160, int(70 * b * fade)))
            ld.ellipse([lx - rr, ly - rr, lx + rr, ly + rr], fill=(255, 244, 200, int(255 * (0.55 + 0.45 * b) * fade)))
        im.alpha_composite(ll.filter(ImageFilter.GaussianBlur(1.2)))
    # hook and subtitle
    im.alpha_composite(HOOK_IM, (0, 0))
    for a, b, si in SUB_IMS:
        if a <= t < b:
            im.alpha_composite(si, (0, 300))
    im.convert('RGB').save(os.path.join(FR, f'{fi:04d}.png'))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); sys.exit(1)

mainv = os.path.join(OUTDIR, 'main_v.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(FR, '%04d.png'),
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', mainv])
bed = os.path.join(OUTDIR, 'bed.wav')
run(['ffmpeg', '-v', 'error', '-y', '-ss', '4.35', '-t', f'{DUR:.3f}', '-i', INTRO, '-vn', '-af',
     f'volume=-3dB,afade=t=in:d=0.3,afade=t=out:st={DUR - 0.7:.3f}:d=0.7', '-ar', '48000', '-ac', '2', bed])
main = os.path.join(OUTDIR, 'main.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', mainv, '-i', bed, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', main])
outro = os.path.join(OUTDIR, 'outro.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-ss', '7.0', '-i', OUTRO_SRC, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
     '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', outro])
final = os.path.join(OUTDIR, 'OrgTown_new_year_2027_9x16.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', main, '-i', outro, '-filter_complex',
     '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
     '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final])
print(final, STAR_T)
