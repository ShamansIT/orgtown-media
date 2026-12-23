#!/usr/bin/env python3
"""Build OrgTown holiday Shorts in the format of the week 2 clips.
Usage: build.py <clip-key>
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
REF = os.path.join(SCR, 'ref')
SHOTS = '/home/claude/orgtown-media/screenshots'
OUT = os.path.join(SCR, 'out')
os.makedirs(OUT, exist_ok=True)

W, H = 1080, 1920
BG = (8, 11, 3)
WHITE = (238, 239, 229)
LIME = (0x98, 0xC7, 0x39)
FONT_HOOK = '/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'
FONT_SUB = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
BOX_TOP, BOX_BOTTOM, BOX_W = 500, 1840, 1000

CLIPS = {
    'object_jump': {
        'src': 'orgtown-salesforce-jump-to-object-from-explorer.gif',
        'hook': ('BIG ORG MAP?', 'JUMP TO ANY OBJECT'),
        'segments': [
            # start, end, crop x, y, w, h, subtitle
            (1.90, 2.85, 0, 0, 540, 575, 'Open menu, then Object Explorer'),
            (2.85, 4.75, 190, 60, 720, 515, 'Each object gets its own jump button'),
            (4.75, 7.00, 120, 20, 600, 565, 'One click. Map moves to Account'),
            (7.00, 9.30, 120, 20, 600, 565, 'Fields and lookups, right on its card'),
        ],
    },
    'reverse_related': {
        'src': 'orgtown-salesforce-reverse-related-objects.gif',
        'hook': ('WHAT POINTS AT', 'THIS OBJECT?'),
        'segments': [
            (0.00, 0.45, 380, 100, 520, 540, 'Six objects point at Loan Account'),
            (0.45, 1.40, 380, 100, 600, 565, 'Six objects point at Loan Account'),
            (1.40, 5.20, 380, 100, 600, 565, 'Turn on Card and Statement'),
            (5.20, 7.40, 430, 150, 750, 490, 'Card appears, linked to Loan Account'),
            (7.40, 9.30, 60, 150, 1120, 470, 'Statement too. Both links now on canvas'),
        ],
    },
    'build_map': {
        'src': 'orgtown-salesforce-object-explorer.gif',
        'hook': ('BUILD YOUR MAP', 'OBJECT BY OBJECT'),
        'segments': [
            (1.40, 3.30, 190, 55, 720, 520, 'Object Explorer. Show only objects you need'),
            (3.30, 6.00, 190, 55, 720, 520, 'One eye icon per object'),
            (6.30, 8.00, 190, 140, 720, 410, 'Filter by letter. L finds Loan objects'),
            (8.80, 11.00, 0, 100, 870, 440, 'Card and Loan Account, already linked'),
            (11.00, 13.30, 0, 100, 960, 440, 'Follow lookup to add Bank Branch'),
        ],
    },
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(' '.join(cmd)); print(r.stderr[-3000:]); sys.exit(1)
    return r.stdout


def text_w(draw, s, font):
    b = draw.textbbox((0, 0), s, font=font)
    return b[2] - b[0], b


def hook_png(l1, l2, path):
    im = Image.new('RGBA', (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    size = 80
    while True:
        f = ImageFont.truetype(FONT_HOOK, size)
        if text_w(d, l2, f)[0] + 80 + 34 <= 820 and text_w(d, l1, f)[0] <= 940:
            break
        size -= 2
    # line 1, white
    tw, b = text_w(d, l1, f)
    d.text(((W - tw) / 2 - b[0], 98 - b[1]), l1, font=f, fill=WHITE)
    # line 2 on a lime parallelogram, 84 px tall, skew 34 px
    tw, b = text_w(d, l2, f)
    top, bot, skew, pad = 178, 262, 34, 40
    x0 = (W - tw) / 2 - pad
    x1 = (W + tw) / 2 + pad
    d.polygon([(x0 + skew / 2, top), (x1 + skew / 2, top), (x1 - skew / 2, bot), (x0 - skew / 2, bot)], fill=LIME)
    # recentre the plate: shift so that its mid-height centre equals W/2
    th = b[3] - b[1]
    d.text(((W - tw) / 2 - b[0] + 4, top + (bot - top - th) / 2 - b[1]), l2, font=f, fill=BG)
    im.save(path)


def sub_png(s, path):
    im = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_SUB, 40)
    words, lines, cur = s.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if text_w(d, t, f)[0] > 900 and cur:
            lines.append(cur); cur = w_
        else:
            cur = t
    lines.append(cur)
    lh = 52
    y = 100 - (len(lines) * lh) / 2
    for ln in lines:
        tw, b = text_w(d, ln, f)
        d.text(((W - tw) / 2 - b[0], y - b[1] + 6), ln, font=f, fill=WHITE)
        y += lh
    im.save(path)


def build(key):
    c = CLIPS[key]
    wd = os.path.join(OUT, key); os.makedirs(wd, exist_ok=True)
    hook = os.path.join(wd, 'hook.png'); hook_png(*c['hook'], hook)
    seg_files = []
    t = 0.0
    srt = []
    for i, (s, e, cx, cy, cw, ch, sub) in enumerate(c['segments']):
        sp = os.path.join(wd, f'sub{i}.png'); sub_png(sub, sp)
        scale = min(BOX_W / cw, (BOX_BOTTOM - BOX_TOP) / ch)
        sw, sh = int(round(cw * scale / 2) * 2), int(round(ch * scale / 2) * 2)
        top = BOX_TOP + max(0, int((1100 - sh) / 2))
        out = os.path.join(wd, f'seg{i}.mp4')
        dur = e - s
        fg = (f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,fps=30,crop={cw}:{ch}:{cx}:{cy},scale={sw}:{sh}:flags=lanczos,format=rgba[c];"
              f"color=c=0x{BG[0]:02x}{BG[1]:02x}{BG[2]:02x}:s={W}x{H}:r=30:d={dur:.3f}[bg];"
              f"[bg][c]overlay=x=(W-w)/2:y={top}:shortest=1[v1];"
              f"[v1][1:v]overlay=0:0[v2];[v2][2:v]overlay=0:{400-100}[v3];[v3]format=yuv420p,setsar=1[v]")
        run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(SHOTS, c['src']),
             '-loop', '1', '-i', hook, '-loop', '1', '-i', sp, '-filter_complex', fg, '-map', '[v]',
             '-t', f'{dur:.3f}', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-an', out])
        seg_files.append(out)
        srt.append((t, t + dur, sub)); t += dur
    main_dur = t
    # concat main video
    lst = os.path.join(wd, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in seg_files))
    mainv = os.path.join(wd, 'main_v.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', mainv])
    # bed audio: calm part of the intro track, -3 dB, fade over the last 0.7 s
    bed = os.path.join(wd, 'bed.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '4.35', '-t', f'{main_dur:.3f}', '-i', os.path.join(REF, 'intro.mp4'),
         '-vn', '-af', f'volume=-3dB,afade=t=out:st={max(0, main_dur-0.7):.3f}:d=0.7', '-ar', '48000', '-ac', '2', bed])
    main = os.path.join(wd, 'main.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', mainv, '-i', bed, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
         '-shortest', main])
    # shared outro: last 3.413 s of the LWC field Short v2 (v6 card, logo reveal sound)
    outro = os.path.join(OUT, 'outro.mp4')
    if not os.path.exists(outro):
        run(['ffmpeg', '-v', 'error', '-y', '-ss', '7.0', '-i', os.path.join(REF, 'OrgTown_lwc_field_short_9x16_v2.mp4'),
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', outro])
    final = os.path.join(OUT, f'OrgTown_{key}_short_9x16.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', main, '-i', outro, '-filter_complex',
         '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final])
    json.dump({'main_dur': main_dur, 'srt': srt}, open(os.path.join(wd, 'timeline.json'), 'w'))
    print(final, main_dur)


if __name__ == '__main__':
    for k in sys.argv[1:]:
        build(k)
