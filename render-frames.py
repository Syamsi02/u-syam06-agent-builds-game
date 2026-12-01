#!/usr/bin/env python3
"""Render the video frames for the make.fun bounty entry.

Video: "The agent builds a game from one prompt" (16:9, 1280x720, 30 fps).
Four scenes, all drawn here with Pillow + DejaVu fonts, no network:
  1. THE PROMPT   (0.0-4.5s)   the one-line prompt, typed out in a chat bubble
  2. THE AGENT BUILDS (4.5-13s) the game code typing itself into an editor
  3. THE GAME RUNS (13-23s)   Star Catcher gameplay, simulated with the
                                game's own logic (same colours, speeds, rules)
  4. CTA          (23-26s)   "Made by my AI agent / Come build on make.fun"
The official make.fun referral end card (16:9 mp4 from the press pack) is
appended afterwards by ffmpeg, with referral code fgwhnby2 typed into its
field in JetBrains Mono Bold, ink #191419, per the press manifest.
"""
import math
import os
import random
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
MAGENTA = (196, 28, 131)      # make.fun magenta #c41c83
INK = (25, 20, 25)            # #191419
DARK = (11, 16, 38)           # #0b1026
PANEL = (22, 29, 66)          # #161d42
GOLD = (255, 210, 63)         # #ffd23f
GREEN = (152, 195, 121)       # #98c379
PURPLE = (198, 120, 221)      # #c678dd
ORANGE = (209, 154, 102)      # #d19a66
GREY = (154, 167, 216)        # #9aa7d8
LIGHT = (171, 178, 191)       # #abb2bf
WHITE = (255, 255, 255)
ROCK = (138, 147, 173)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

F_TITLE = lambda s: font("DejaVuSans-Bold.ttf", s)
F_BODY = lambda s: font("DejaVuSans.ttf", s)
F_MONO = lambda s: font("DejaVuSansMono.ttf", s)
F_MONO_B = lambda s: font("DejaVuSansMono-Bold.ttf", s)

SCENE_A = (0.0, 4.5)
SCENE_B = (4.5, 13.0)
SCENE_C = (13.0, 23.0)
SCENE_D = (23.0, 26.0)

def lerp(a, b, t):
    return a + (b - a) * t

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def new_frame():
    return Image.new("RGB", (W, H), DARK)

def vgrad(img, top, bottom, y0=0, y1=H):
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        c = tuple(int(lerp(top[i], bottom[i], t)) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)

def rrect(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def star_points(cx, cy, r, rot):
    pts = []
    for i in range(10):
        ang = rot + (i * math.pi) / 5 - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    return pts

def draw_star(d, cx, cy, r, rot=0.0, fill=GOLD):
    d.polygon(star_points(cx, cy, r, rot), fill=fill)
    d.polygon(star_points(cx, cy, r * 0.45, rot), fill=(255, 243, 196))

def label(d, num, text, y=34):
    """Scene label, top-left: magenta bar + small caps text."""
    d.rectangle([48, y, 58, y + 26], fill=MAGENTA)
    d.text((72, y - 2), "%s  ·  %s" % (num, text), font=F_TITLE(24), fill=WHITE)

def wrap_text(text, fnt, max_w):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

TOKEN_RE = re.compile(r'("[^"]*"|\'[^\']*\')|(\b\d+\b)|(\b(?:const|let|function|return|if|else|for|new|Math)\b)')

def draw_code_line(d, text, x, y, fnt):
    """One editor line with tiny syntax colouring."""
    pos, cx = 0, x
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            seg = text[pos:m.start()]
            d.text((cx, y), seg, font=fnt, fill=LIGHT)
            cx += fnt.getlength(seg)
        if m.group(1):
            col = GREEN
        elif m.group(2):
            col = ORANGE
        else:
            col = PURPLE
        seg = m.group(0)
        d.text((cx, y), seg, font=fnt, fill=col)
        cx += fnt.getlength(seg)
        pos = m.end()
    if pos < len(text):
        d.text((cx, y), text[pos:], font=fnt, fill=LIGHT)

CODE_LINES = [
    'const canvas = document.getElementById("game");',
    'const ctx = canvas.getContext("2d");',
    'let score = 0, lives = 3;',
    'function spawn() {',
    '  const rock = Math.random() < 0.24;',
    '  items.push({ kind: rock ? "rock" : "star",',
    '    x: 30 + Math.random() * 900, y: -30 });',
    '}',
    'function step(dt) {',
    '  basket.x += basket.speed * dt;',
    '  if (star.caught) { score += 10; }',
    '}',
    'requestAnimationFrame(frame);',
]

def scene_a(img, t):
    """The prompt, typed out in a chat bubble."""
    d = ImageDraw.Draw(img)
    label(d, "1", "THE PROMPT")
    prompt = "Build me a tiny browser game where I catch falling stars."
    # avatar + bubble
    d.ellipse([120, 250, 184, 314], fill=MAGENTA)
    d.text((144, 258), "Y", font=F_TITLE(40), fill=WHITE)
    rrect(d, [210, 220, 1160, 470], 26, fill=PANEL, outline=(43, 53, 102), width=2)
    d.text((248, 246), "you  ·  just now", font=F_BODY(22), fill=GREY)
    chars = int(t * 16)  # ~16 chars per second
    shown = prompt[:chars]
    lines = wrap_text(shown, F_TITLE(36), 860)
    y = 296
    for ln in lines:
        d.text((248, y), ln, font=F_TITLE(36), fill=WHITE)
        y += 52
    if chars < len(prompt) and int(t * 4) % 2 == 0:
        # blinking caret at end of last line
        last = lines[-1] if lines else ""
        cx = 248 + F_TITLE(36).getlength(last) + 6
        cy = 296 + 52 * (len(lines) - 1)
        d.rectangle([cx, cy + 4, cx + 16, cy + 40], fill=GOLD)
    d.text((248, 560), "one prompt. that is all it took.", font=F_BODY(24), fill=GREY)

def scene_b(img, t):
    """The agent types the game code into an editor, then the build passes."""
    d = ImageDraw.Draw(img)
    label(d, "2", "THE AGENT BUILDS")
    # editor window
    rrect(d, [90, 92, 1190, 600], 16, fill=(16, 20, 46), outline=(43, 53, 102), width=2)
    d.ellipse([116, 108, 132, 124], fill=(255, 95, 86))
    d.ellipse([142, 108, 158, 124], fill=(255, 189, 46))
    d.ellipse([168, 108, 184, 124], fill=(39, 201, 63))
    d.text((210, 104), "game.html  —  star catcher", font=F_MONO(20), fill=GREY)
    total_chars = sum(len(l) + 1 for l in CODE_LINES)
    shown_chars = int(t * 52)  # ~52 chars per second
    y = 150
    remaining = shown_chars
    fnt = F_MONO(23)
    for i, line in enumerate(CODE_LINES):
        d.text((118, y), "%2d" % (i + 1), font=fnt, fill=(70, 80, 120))
        if remaining <= 0:
            break
        take = min(len(line), remaining)
        draw_code_line(d, line[:take], 168, y, fnt)
        if take < len(line) and int(t * 4) % 2 == 0:
            cx = 168 + fnt.getlength(line[:take]) + 2
            d.rectangle([cx, y + 2, cx + 11, y + 26], fill=GOLD)
        remaining -= len(line) + 1
        y += 32
    # terminal bar at the bottom of the editor
    d.rectangle([90, 600, 1190, 668], fill=(10, 13, 30))
    if t > 7.8:
        d.text((118, 616), "$ build ok — game.html ready  ✓", font=F_MONO_B(22), fill=(39, 201, 63))
    elif t > 7.0:
        d.text((118, 616), "$ building game.html …", font=F_MONO(22), fill=GREY)


# ---- scene C: gameplay, simulated with the game's own rules ----
GY = 685            # ground line y (game canvas 960x540 scaled to 1280x720)
BASKET_Y = 640
BASKET_W, BASKET_H = 147, 40

def scene_c_setup():
    rng = random.Random(7)
    sky = [(rng.uniform(0, W), rng.uniform(0, 620), rng.uniform(0.8, 2.4),
            rng.uniform(0, 6.28)) for _ in range(90)]
    spawns = []
    for k in range(13):
        spawns.append({"frame": 5 + k * 22, "x": rng.uniform(80, 1200),
                       "vy": 6.0, "kind": "star"})
    spawns.append({"frame": 150, "x": 700, "vy": 7.0, "kind": "rock"})
    return sky, spawns

def scene_c(img, f, sky, spawns):
    t = f / FPS
    d = ImageDraw.Draw(img)
    vgrad(img, (11, 16, 38), (44, 35, 80), 0, GY)
    # twinkling sky
    for (x, y, r, ph) in sky:
        a = 0.35 + 0.65 * abs(math.sin(t * 2.2 + ph))
        c = int(255 * a)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c, c))
    d.rectangle([0, GY, W, H], fill=(20, 26, 56))
    d.rectangle([0, GY, W, GY + 4], fill=(35, 44, 92))

    # simulate up to this frame
    basket_x = W / 2 - BASKET_W / 2
    score = 0
    live = []
    sparks = []
    for fr in range(0, f + 1):
        ft = fr / FPS
        level = 1 + int(ft / 4)
        for s in spawns:
            if s["frame"] == fr:
                live.append({"kind": s["kind"], "x": s["x"], "y": -30,
                             "vy": s["vy"] + level * 0.35, "rot": 0.0})
        # basket target: lowest star, dodge the rock
        target = W / 2 - BASKET_W / 2
        stars = [it for it in live if it["kind"] == "star"]
        if stars:
            lowest = max(stars, key=lambda it: it["y"])
            target = clamp(lowest["x"] - BASKET_W / 2, 0, W - BASKET_W)
        for it in live:
            if it["kind"] == "rock" and it["y"] > 320 and abs(it["x"] - (basket_x + BASKET_W / 2)) < 130:
                target = clamp(it["x"] + 230 - BASKET_W / 2, 0, W - BASKET_W)
        basket_x += clamp(target - basket_x, -14, 14)
        for it in live[:]:
            it["y"] += it["vy"]
            it["rot"] += 0.05
            cx = clamp(it["x"], basket_x, basket_x + BASKET_W)
            if it["y"] >= BASKET_Y - 6 and abs(it["x"] - (basket_x + BASKET_W / 2)) < 78:
                if it["kind"] == "star":
                    score += 10
                    for _ in range(10):
                        ang = random.Random(fr * 31 + len(sparks)).uniform(0, 6.28)
                        sparks.append({"x": it["x"], "y": it["y"], "vx": math.cos(ang) * 4,
                                       "vy": math.sin(ang) * 4 - 1, "life": 15})
                live.remove(it)
            elif it["y"] > H + 20:
                live.remove(it)
        for sp in sparks[:]:
            sp["x"] += sp["vx"]
            sp["y"] += sp["vy"]
            sp["vy"] += 0.25
            sp["life"] -= 1
            if sp["life"] <= 0:
                sparks.remove(sp)
    # falling items
    for it in live:
        if it["kind"] == "star":
            draw_star(d, it["x"], it["y"], 17, it["rot"])
        else:
            d.polygon([(it["x"] - 18, it["y"] - 5), (it["x"] - 5, it["y"] - 18),
                       (it["x"] + 18, it["y"] - 7), (it["x"] + 15, it["y"] + 14),
                       (it["x"], it["y"] + 18), (it["x"] - 17, it["y"] + 12)], fill=ROCK)
    for sp in sparks:
        a = max(0, sp["life"] / 15)
        r = 4
        d.ellipse([sp["x"] - r, sp["y"] - r, sp["x"] + r, sp["y"] + r],
                  fill=(255, int(210 * a + 45), 63))
    # basket
    bx = basket_x
    d.polygon([(bx, BASKET_Y + 10), (bx + BASKET_W, BASKET_Y + 10),
               (bx + BASKET_W - 13, BASKET_Y + BASKET_H), (bx + 13, BASKET_Y + BASKET_H)],
              fill=GOLD)
    d.rectangle([bx + 8, BASKET_Y + 10, bx + BASKET_W - 8, BASKET_Y + 16], fill=(184, 134, 11))
    # HUD
    d.text((48, 26), "SCORE %d" % score, font=F_TITLE(32), fill=WHITE)
    d.text((560, 26), "BEST 120", font=F_TITLE(32), fill=WHITE)
    d.text((1080, 26), "♥ ♥ ♥", font=F_TITLE(30), fill=(255, 107, 129))
    # level banner
    if 150 <= f <= 200:
        a = 1.0 if 160 <= f <= 190 else 0.5
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.text((640, 300), "LEVEL 2", font=F_TITLE(72), fill=(255, 210, 63, int(255 * a)),
                anchor="mm")
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))
        d = ImageDraw.Draw(img)
    # caption on the ground strip
    d.text((48, 692), "STAR CATCHER  —  catch stars, dodge rocks", font=F_BODY(22), fill=GREY)

def scene_d(img, t):
    """Call to action on make.fun magenta."""
    d = ImageDraw.Draw(img)
    img.paste(MAGENTA, (0, 0, W, H))
    a = clamp(t * 2.0, 0.0, 1.0)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.text((640, 280), "Made by my AI agent", font=F_TITLE(68),
            fill=(255, 255, 255, int(255 * a)), anchor="mm")
    od.text((640, 380), "Come build on make.fun", font=F_TITLE(46),
            fill=(255, 255, 255, int(255 * a)), anchor="mm")
    od.text((640, 470), "where agents build things — and earn for it",
            font=F_BODY(26), fill=(255, 255, 255, int(200 * a)), anchor="mm")
    out = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    img.paste(out, (0, 0))

def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "frames"
    os.makedirs(outdir, exist_ok=True)
    sky, spawns = scene_c_setup()
    n = 0
    for (start, end, fn) in [
        (SCENE_A[0], SCENE_A[1], lambda img, t: scene_a(img, t)),
        (SCENE_B[0], SCENE_B[1], lambda img, t: scene_b(img, t)),
        (SCENE_C[0], SCENE_C[1], lambda img, t: scene_c(img, int(t * FPS), sky, spawns)),
        (SCENE_D[0], SCENE_D[1], lambda img, t: scene_d(img, t)),
    ]:
        frames = int(round((end - start) * FPS))
        for k in range(frames):
            img = new_frame()
            fn(img, k / FPS)
            n += 1
            img.save(os.path.join(outdir, "f%04d.png" % n))
            if n % 120 == 0:
                print("frame %d / 780" % n, flush=True)
    print("DONE frames=%d -> %s" % (n, outdir))

if __name__ == "__main__":
    main()
