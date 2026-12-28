#!/usr/bin/env python3
"""OrgTown New Year Short v3: kinetic typography in the urban promo style,
tree of green blocks on the beat, 2026 turns into 2027, then the v6 outro.
Usage: render_tree_v3.py <outdir> <intro track video> <lwc_field_short_9x16_v2.mp4>
"""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUTDIR, INTRO, OUTRO_SRC = sys.argv[1:4]
FR = os.path.join(OUTDIR, 'frames_v3'); os.makedirs(FR, exist_ok=True)
for f_ in os.listdir(FR): os.remove(os.path.join(FR, f_))

W, H, FPS = 1080, 1920, 30
BEAT = 0.8                      # intro track, 75 BPM
DUR = 13 * BEAT                 # 10.4 s, bed = intro 8.4 to 18.8 s
BED_START = 8.4
INK = (9, 12, 5)
WHITE = (241, 243, 234)
LIME = (0x98, 0xC7, 0x39)
DARK = (67, 91, 29)
MID = (120, 165, 45)
MINT = (198, 224, 159)
PALE = (218, 235, 193)
GREY = (153, 153, 153)
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'

random.seed(2027)


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f); return b[2] - b[0], b


_scratch = ImageDraw.Draw(Image.new('L', (8, 8)))


def font_fit(lines, cap, maxw):
    size = cap
    while size > 40:
        f = ImageFont.truetype(FONT, size)
        if all(tw(_scratch, s, f)[0] + extra <= maxw for s, extra in lines): return f
        size -= 2
    return ImageFont.truetype(FONT, size)


# ---------- static hook (brand rule: centred, white line + lime plate) ----------
def hook_img():
    im = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    l1, l2 = 'HAPPY NEW YEAR', 'FROM ORGTOWN'
    f = font_fit([(l1, 0), (l2, 114)], 80, 940)
    w1, b = tw(d, l1, f)
    d.text(((W - w1) / 2 - b[0], 98 - b[1]), l1, font=f, fill=WHITE)
    w2, b = tw(d, l2, f)
    top, bot, skew, pad = 178, 262, 34, 40
    x0, x1 = (W - w2) / 2 - pad, (W + w2) / 2 + pad
    d.polygon([(x0 + skew / 2, top), (x1 + skew / 2, top), (x1 - skew / 2, bot), (x0 - skew / 2, bot)], fill=LIME)
    th = b[3] - b[1]
    d.text(((W - w2) / 2 - b[0] + 4, top + (bot - top - th) / 2 - b[1]), l2, font=f, fill=INK)
    return im


HOOK_IM = hook_img()


# ---------- kinetic slogans ----------
def white_line(s, f):
    w_, b = tw(_scratch, s, f); h_ = b[3] - b[1]
    im = Image.new('RGBA', (w_ + 40, h_ + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - b[0], 20 - b[1]), s, font=f, fill=WHITE)
    return im


def plate_line(s, f, fill=LIME, ink=INK, padx=44):
    w_, b = tw(_scratch, s, f); h_ = b[3] - b[1]
    pady, skew = int(h_ * 0.32), int(h_ * 0.42)
    PW, PH = w_ + 2 * padx + skew, h_ + 2 * pady
    im = Image.new('RGBA', (PW + 20, PH + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(10 + skew, 10), (10 + PW, 10), (10 + PW - skew, 10 + PH), (10, 10 + PH)], fill=fill)
    d.text((10 + skew / 2 + padx - b[0], 10 + pady - b[1]), s, font=f, fill=ink)
    return im


L1_Y, L2_Y = 445, 590            # centre lines of the kinetic zone (340 to 760)

SLOGANS = []  # (t_in, t_out, img1, img2)
for (a, b_), t_in, t_out in [(('BLOCK', 'BY BLOCK'), 0.0, 2.3), (('THANK YOU', 'FOR 2026'), 2.4, 4.7)]:
    f = font_fit([(a, 40), (b_, 40 + 88 + 60)], 160, 980)
    SLOGANS.append((t_in, t_out, white_line(a, f), plate_line(b_, f)))

SEE_T = 4.8
F_SEE = font_fit([('SEE YOU IN', 40)], 124, 980)
SEE_Y = 398
NUM_Y = 648
SEE_IM = white_line('SEE YOU IN', F_SEE)
F_NUM = ImageFont.truetype(FONT, 210)
NUM_IN, SIX_OUT, SEVEN_IN = 5.6, 7.2, 7.6
w202, b202 = tw(_scratch, '202', F_NUM)
w7, b7 = tw(_scratch, '7', F_NUM)
w6, b6 = tw(_scratch, '6', F_NUM)
GAP_D = 30
NUM_X0 = (W - (w202 + GAP_D + w7)) / 2      # 202, gap, last digit
IM_202 = white_line('202', F_NUM)
IM_6 = white_line('6', F_NUM)
IM_7 = plate_line('7', F_NUM, padx=18)


def safe_comp(dst, s_, px, py):
    x0, y0 = max(0, -px), max(0, -py)
    x1, y1 = min(s_.width, W - px), min(s_.height, H - py)
    if x1 <= x0 or y1 <= y0: return
    dst.alpha_composite(s_.crop((x0, y0, x1, y1)), (px + x0, py + y0))


def ease_out_back(p, s=1.6):
    p -= 1; return p * p * ((s + 1) * p + s) + 1


def ease_in(p): return p * p * p


def slide(t, t_in, t_out, from_left, dur_in=0.28, dur_out=0.18):
    """x offset for a line: in from one side, out to the other."""
    side = -1 if from_left else 1
    if t < t_in: return None
    if t < t_in + dur_in:
        p = (t - t_in) / dur_in
        return side * W * (1 - ease_out_back(p)), (t - t_in) < dur_in * 0.6
    if t < t_out: return 0, False
    if t < t_out + dur_out:
        p = (t - t_out) / dur_out
        return -side * W * ease_in(p), True
    return None


def paste_smear(im, src, cx, cy, dx_vel, moving):
    x, y = int(cx - src.width / 2), int(cy - src.height / 2)
    def comp(s_, px):
        # alpha_composite refuses negative destinations, so crop instead
        if px >= W or px + s_.width <= 0: return
        if px < 0: s_ = s_.crop((-px, 0, s_.width, s_.height)); px = 0
        if px + s_.width > W: s_ = s_.crop((0, 0, W - px, s_.height))
        im.alpha_composite(s_, (px, y))
    if moving:
        for k, a in ((3, 50), (2, 80), (1, 120)):
            ghost = src.copy(); ghost.putalpha(ghost.getchannel('A').point(lambda v, a=a: v * a // 255))
            comp(ghost, x - int(dx_vel * k))
    comp(src, x)


# ---------- tree of blocks, rows land on eighth notes ----------
BS, GAP = 96, 10
ROWS = [7, 6, 5, 4, 3, 2, 1]
TRUNK_Y = 1720
BASE_Y = TRUNK_Y - BS - GAP
palette = [DARK, MID, MINT, DARK, PALE, MID, MINT]
blocks = []
for r, n in enumerate(ROWS):
    y = BASE_Y - r * (BS + GAP)
    xs = (W - (n * BS + (n - 1) * GAP)) / 2
    land = 0.8 + 0.4 * r
    for j in range(n):
        order = abs(j - (n - 1) / 2)
        blocks.append((xs + j * (BS + GAP), y, palette[(r * 3 + j * 2) % 7], land + 0.035 * order))
trunk = ((W - BS) / 2, TRUNK_Y, GREY, 0.4)
TOP_Y = BASE_Y - (len(ROWS) - 1) * (BS + GAP)
STAR_T = 4.0
STAR_C = (W / 2, TOP_Y - 66)
FALL = 0.32
lights = [(x + random.uniform(20, BS - 20), y + random.uniform(20, BS - 20), random.uniform(0, 6.28))
          for x, y, c, t in blocks if random.random() < 0.55]
snow = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 4.5), random.uniform(40, 90), random.uniform(0, 6.28)) for _ in range(60)]

# confetti from the 7 slam
SLAM_C = (NUM_X0 + w202 + GAP_D + w7 / 2, NUM_Y)
confetti = [(random.uniform(-1, 1) * 900, random.uniform(-1.2, -0.2) * 900, random.choice([LIME, MINT, PALE, MID]),
             random.uniform(14, 26), random.uniform(-8, 8)) for _ in range(34)]

HITS = [(0.0, 10), (0.8, 6), (2.4, 10), (4.0, 14), (4.8, 8), (5.6, 12), (SEVEN_IN, 22)]
FLASHES = [(STAR_T, 0.28), (SEVEN_IN, 0.45)]
SPEED = [0.0, 2.4, 4.8, SEVEN_IN]

GRAIN = []
for _ in range(4):
    g = Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).convert('L')
    GRAIN.append(Image.merge('RGBA', (g, g, g, g.point(lambda v: 10))))


def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)


def draw_block(d, x, y, c, a=255):
    d.rounded_rectangle([x, y, x + BS, y + BS], 14, fill=c + (a,))
    d.rounded_rectangle([x, y, x + BS, y + 15], 8, fill=shade(c, 1.18) + (a,))
    d.rectangle([x + BS - 13, y + 17, x + BS - 4, y + BS - 9], fill=shade(c, 0.82) + (a,))


def star_pts(cx, cy, R, rr):
    return [(cx + (R if i % 2 == 0 else rr) * math.cos(-math.pi / 2 + i * math.pi / 5),
             cy + (R if i % 2 == 0 else rr) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]


def speed_lines(im, t):
    for t0 in SPEED:
        if 0 <= t - t0 < 0.32:
            p = (t - t0) / 0.32
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            rnd = random.Random(int(t0 * 100))
            for _ in range(12):
                y = rnd.uniform(330, 780); L = rnd.uniform(220, 520); x = rnd.uniform(-200, W) + p * 900 - 400
                col = LIME if rnd.random() < 0.5 else WHITE
                d.line([(x, y + 60), (x + L, y - 60)], fill=col + (int(200 * (1 - p)),), width=rnd.choice([3, 4, 6]))
            im.alpha_composite(ov)


n_frames = int(round(DUR * FPS))
for fi in range(n_frames):
    t = fi / FPS
    im = Image.new('RGBA', (W, H), INK + (255,))
    # snow
    sl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
    for sx, sy, sr, sv, ph in snow:
        y = (sy + sv * t) % H; x = sx + 14 * math.sin(t * 0.8 + ph)
        if y > 320: sd.ellipse([x - sr, y - sr, x + sr, y + sr], fill=WHITE + (60,))
    im.alpha_composite(sl)
    d = ImageDraw.Draw(im)
    # tree
    for x, yf, c, land in [trunk] + blocks:
        ts = land - FALL
        if t < ts: continue
        p = min(1.0, (t - ts) / FALL)
        y0 = 800
        y = y0 + (yf - y0) * (p * p) if p < 1 else yf
        if 0 <= t - land < 0.12: y -= 8 * math.sin((t - land) / 0.12 * math.pi)
        draw_block(d, x, y, c, int(255 * min(1, p * 3)))
    if t >= STAR_T:
        p = min(1.0, (t - STAR_T) / 0.3)
        s = 1 + 0.35 * math.sin(p * math.pi) if p < 1 else 1 + 0.04 * math.sin(t * 5)
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.ellipse([STAR_C[0] - 95, STAR_C[1] - 95, STAR_C[0] + 95, STAR_C[1] + 95], fill=LIME + (int(110 * p),))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
        d.polygon(star_pts(*STAR_C, 60 * s, 25 * s), fill=LIME)
    if t >= STAR_T + 0.15:
        ll = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(ll)
        fade = min(1, (t - STAR_T - 0.15) / 0.4)
        for lx, ly, ph in lights:
            b_ = 0.5 + 0.5 * math.sin(t * 4 + ph); rr = 6 + 3 * b_
            ld.ellipse([lx - rr * 2.2, ly - rr * 2.2, lx + rr * 2.2, ly + rr * 2.2], fill=(255, 236, 160, int(70 * b_ * fade)))
            ld.ellipse([lx - rr, ly - rr, lx + rr, ly + rr], fill=(255, 244, 200, int(255 * (0.55 + 0.45 * b_) * fade)))
        im.alpha_composite(ll.filter(ImageFilter.GaussianBlur(1.2)))

    speed_lines(im, t)

    # slogans 1 and 2
    for t_in, t_out, i1, i2 in SLOGANS:
        r1 = slide(t, t_in, t_out, True)
        r2 = slide(t, t_in + 0.4, t_out, False)   # plate hits on the next eighth
        if r1: paste_smear(im, i1, W / 2 + r1[0], L1_Y, -60 if r1[1] else 60, r1[1])
        if r2: paste_smear(im, i2, W / 2 + r2[0], L2_Y, 60 if r2[1] else -60, r2[1])

    # finale: SEE YOU IN, 2026 turns into 2027
    r = slide(t, SEE_T, 99, True)
    if r: paste_smear(im, SEE_IM, W / 2 + r[0], SEE_Y, -60, r[1])
    if t >= NUM_IN:
        p = min(1.0, (t - NUM_IN) / 0.22)
        sc = 1.6 - 0.6 * ease_out_back(p, 1.2)
        a = min(1, p * 2)
        def put(src, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
            s_ = src
            if scale != 1.0: s_ = s_.resize((max(1, int(s_.width * scale)), max(1, int(s_.height * scale))), Image.LANCZOS)
            if rot: s_ = s_.rotate(rot, expand=True, resample=Image.BICUBIC)
            if alpha < 1: s_ = s_.copy(); s_.putalpha(s_.getchannel('A').point(lambda v: int(v * alpha)))
            safe_comp(im, s_, int(cx - s_.width / 2), int(cy - s_.height / 2))
        cx202 = NUM_X0 + w202 / 2
        put(IM_202, W / 2 + (cx202 - W / 2) * sc, NUM_Y, sc, a)
        cx_d = NUM_X0 + w202 + GAP_D + w7 / 2
        if t < SIX_OUT:
            put(IM_6, W / 2 + (cx_d - 16 - W / 2) * sc, NUM_Y, sc, a)
        elif t < SIX_OUT + 0.6:
            q = (t - SIX_OUT) / 0.6
            put(IM_6, cx_d - 16 + 120 * q, NUM_Y + 900 * q * q, 1.0, 1 - q, -70 * q)
        if t >= SEVEN_IN - 0.2:
            q = min(1.0, (t - SEVEN_IN + 0.2) / 0.2)
            y7 = NUM_Y - 700 * (1 - q * q)
            sq = 1.0 if q < 1 else 1 + 0.12 * math.exp(-(t - SEVEN_IN) * 9) * math.cos((t - SEVEN_IN) * 30)
            put(IM_7, cx_d, y7, sq)
        if t >= SEVEN_IN:
            q = t - SEVEN_IN
            cd = ImageDraw.Draw(im)
            for vx, vy, col, sz, rv in confetti:
                x = SLAM_C[0] + vx * q; y = SLAM_C[1] + vy * q + 1400 * q * q
                if q < 2.2 and -50 < y < H:
                    a_ = int(255 * max(0, 1 - q / 2.2))
                    cd.rectangle([x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2], fill=col + (a_,))

    im.alpha_composite(HOOK_IM, (0, 0))
    # flashes
    for t0, amt in FLASHES:
        if 0 <= t - t0 < 0.25:
            a = int(255 * amt * (1 - (t - t0) / 0.25))
            im.alpha_composite(Image.new('RGBA', (W, H), WHITE + (a,)))
    im.alpha_composite(GRAIN[fi % 4])
    # camera shake on hits
    dx = dy = 0
    for t0, amp in HITS:
        if 0 <= t - t0 < 0.25:
            k = amp * (1 - (t - t0) / 0.25)
            rnd = random.Random(fi * 7 + int(t0 * 10))
            dx += rnd.uniform(-k, k); dy += rnd.uniform(-k, k)
    out = im.convert('RGB')
    if dx or dy:
        z = out.resize((int(W * 1.03), int(H * 1.03)), Image.BILINEAR)
        ox, oy = int((z.width - W) / 2 + dx), int((z.height - H) / 2 + dy)
        out = z.crop((ox, oy, ox + W, oy + H))
    out.save(os.path.join(FR, f'{fi:04d}.png'))


def run(cmd):
    r_ = subprocess.run(cmd, capture_output=True, text=True)
    if r_.returncode: print(r_.stderr[-2000:]); sys.exit(1)


mainv = os.path.join(OUTDIR, 'main_v3.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(FR, '%04d.png'),
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', mainv])
bed = os.path.join(OUTDIR, 'bed_v3.wav')
run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{BED_START}', '-t', f'{DUR:.3f}', '-i', INTRO, '-vn', '-af',
     f'volume=-2dB,afade=t=out:st={DUR - 0.15:.3f}:d=0.15', '-ar', '48000', '-ac', '2', bed])
main = os.path.join(OUTDIR, 'main_v3.mp4.a.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', mainv, '-i', bed, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', main])
outro = os.path.join(OUTDIR, 'outro.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-ss', '7.0', '-i', OUTRO_SRC, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
     '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', outro])
final = os.path.join(OUTDIR, 'OrgTown_new_year_2027_9x16_v3.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', main, '-i', outro, '-filter_complex',
     '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', '-r', '30',
     '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final])
print(final)
