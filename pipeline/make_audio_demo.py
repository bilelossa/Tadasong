"""Vidéo de démo « Pack Chanson » (audio seul) : 1080x1920, 30 i/s, durée de la chanson.

Pochette titrée centrée sur un fond flou/assombri, halo qui respire avec le volume,
lecteur audio (titre, barre de progression, commandes), égaliseur animé piloté par
l'audio réel (FFT + RMS par image, numpy), ligne de paroles courante centrée.

Entrées (dossier de ce script) : song.mp3, cover_titled.png, lyrics.txt, transcript.json
Sortie : demo_theo_audio.mp4
Usage : python make_audio_demo.py            (rendu complet)
        python make_audio_demo.py --preview 12 40 80   (images PNG de contrôle dans build/)
"""
import json, math, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
OUT = ROOT / "demo_theo_audio.mp4"
W, H, FPS = 1080, 1920, 30
SR = 44100

ROUNDED = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"  # 0 Bold, 2 DemiBold, 5 Medium, 7 Regular

TITLE = "Le roi des dinos"
SUBTITLE = "Chanson personnalisée pour Théo"
PLAYER_SUB = "Pour Théo · anniversaire des 6 ans"
PACK_LINE = "Pack Chanson · audio MP3"
BRIEF_LABEL = "PERSONNALISÉE POUR"
# brief client complet (Margot est chantée dans le couplet 2) : une phrase par ligne
BRIEF_ROWS = ["Théo, 6 ans, fan de dinosaures et de foot, fête son anniversaire.",
              "Il a une grande sœur, Margot."]
# mots courts qu'on évite de laisser en fin de ligne (article, préposition…)
WEAK = {"le", "la", "les", "l'", "un", "une", "des", "de", "du", "d'", "ce", "cet", "cette", "son", "sa", "ses",
        "ton", "ta", "tes", "on", "et", "à", "au", "aux", "en", "il", "elle", "que", "qui", "tout", "tous", "comme"}
TAGLINE = "Chanson 100 % personnalisée"
# lignes chantées absentes de lyrics.txt (intro) ou répétées (outro), timings lus dans transcript.json
EXTRA_LINES = [(6.25, 9.8, "Joyeux anniversaire Théo !"),
               (111.0, 116.3, "Rooaaar ! Joyeux anniversaire Théo !")]

GOLD = (255, 205, 90)
WARM = [(255, 222, 100), (255, 160, 60), (255, 100, 120)]  # dégradé des barres (centre -> bords)

# ---------- géométrie ----------
COVER = 800
COVER_Y = 356
COVER_X = (W - COVER) // 2
LEFT, RIGHT = COVER_X, COVER_X + COVER
TITLE_Y = COVER_Y + COVER + 44
PROG_Y = TITLE_Y + 150
CTRL_Y = PROG_Y + 108
VIS_Y = CTRL_Y + 128      # ligne centrale de l'égaliseur
VIS_AMP = 62
LYR_Y = VIS_Y + 150       # centre du bloc paroles
N_BANDS = 20              # 20 bandes -> 40 barres en miroir


def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)


# ---------- paroles ----------
def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def load_lines():
    return [l.strip() for l in (ROOT / "lyrics.txt").read_text().splitlines()
            if l.strip() and not l.strip().startswith("[")]


def align(lines, transcript):
    """Début/fin de chaque ligne de lyrics.txt d'après les timings mot à mot du transcript."""
    words = [(norm(w), s, e) for seg in transcript for (w, s, e) in seg["words"]]
    words = [w for w in words if w[0]]
    lyr = [(norm(w), i) for i, l in enumerate(lines) for w in l.split() if norm(w)]
    sm = SequenceMatcher(None, [w[0] for w in lyr], [w[0] for w in words], autojunk=False)
    times, first_pos = {}, {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            li = lyr[a + k][1]
            s, e = words[b + k][1], words[b + k][2]
            t = times.setdefault(li, [s, e])
            t[0], t[1] = min(t[0], s), max(t[1], e)
            first_pos[li] = min(first_pos.get(li, a + k), a + k)
    line_start = {}
    for idx, (_, li) in enumerate(lyr):
        line_start.setdefault(li, idx)
    for li in sorted(times):  # mots de début de ligne mal transcrits : on avance le début
        missing = first_pos[li] - line_start[li]
        if missing > 0:
            prev_end = max((times[j][1] for j in times if j < li), default=0)
            times[li][0] = max(prev_end + 0.05, times[li][0] - 0.42 * missing)
    out = []
    for i in range(len(lines)):
        if i in times:
            out.append(times[i])
        else:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if j in times), 0)
            nxt = next((times[j][0] for j in range(i + 1, len(lines)) if j in times), prev + 3)
            out.append([prev, nxt])
    return out


def lyric_windows(dur):
    lines = load_lines()
    tl = align(lines, json.loads((ROOT / "transcript.json").read_text()))
    ev = [(s, e, txt) for (s, e), txt in zip(tl, lines)] + EXTRA_LINES
    ev.sort()
    wins = []
    for i, (s, e, txt) in enumerate(ev):
        nxt = ev[i + 1][0] if i + 1 < len(ev) else dur
        ws = s - 0.25
        we = min(e + 1.6, nxt - 0.3)
        wins.append(dict(s=ws, e=max(we, ws + 1.0), text=txt, kind="lyric"))
    first = wins[0]["s"]
    wins.insert(0, dict(s=0.4, e=first - 0.3, text=TAGLINE, kind="tag"))
    last = wins[-1]["e"]
    if dur - last > 2.5:
        wins.append(dict(s=last + 0.4, e=dur - 0.2, text=TAGLINE, kind="tag"))
    return wins


# ---------- analyse audio ----------
def audio_features():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "song.mp3"), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, dtype=np.float32)
    dur = len(x) / SR
    nf = int(dur * FPS)
    hop = SR / FPS
    N = 2048
    win = np.hanning(N).astype(np.float32)
    xp = np.pad(x, (N, N))
    freqs = np.fft.rfftfreq(N, 1 / SR)
    edges = np.geomspace(45, 11000, N_BANDS + 1)
    idx = [np.where((freqs >= edges[b]) & (freqs < edges[b + 1]))[0] for b in range(N_BANDS)]
    idx = [ii if len(ii) else np.array([np.argmin(abs(freqs - edges[b]))]) for b, ii in enumerate(idx)]
    bands = np.zeros((nf, N_BANDS), np.float32)
    rms = np.zeros(nf, np.float32)
    for f in range(nf):
        c = int((f + 0.5) * hop) + N
        seg = xp[c - N // 2: c + N // 2]
        spec = np.abs(np.fft.rfft(seg * win))
        bands[f] = [spec[ii].mean() for ii in idx]
        a = int(f * hop) + N
        fr = xp[a: a + int(hop)]
        rms[f] = np.sqrt(np.mean(fr * fr) + 1e-12)
    db = 20 * np.log10(bands + 1e-6)
    lo = np.percentile(db, 28, axis=0)
    hi = np.percentile(db, 99.5, axis=0)
    v = np.clip((db - lo) / np.maximum(hi - lo, 1e-3), 0, 1) ** 1.5
    # léger lissage entre bandes voisines (évite les « trous » isolés)
    vp = np.pad(v, ((0, 0), (1, 1)), mode="edge")
    v = 0.22 * vp[:, :-2] + 0.56 * vp[:, 1:-1] + 0.22 * vp[:, 2:]
    # lissage attaque rapide / retombée douce (calculé sur toute la chanson -> identique dans chaque morceau)
    sm = np.zeros_like(v)
    cur = np.zeros(N_BANDS, np.float32)
    for f in range(nf):
        cur = np.where(v[f] > cur, cur + (v[f] - cur) * 0.65, cur * 0.84 + v[f] * 0.16)
        sm[f] = cur
    r = 20 * np.log10(rms + 1e-6)
    r = np.clip((r - np.percentile(r, 10)) / (np.percentile(r, 99.5) - np.percentile(r, 10)), 0, 1)
    rs = np.zeros_like(r)
    c = 0.0
    for f in range(nf):
        c = c + (r[f] - c) * (0.5 if r[f] > c else 0.12)
        rs[f] = c
    return dur, nf, sm, rs


# ---------- éléments graphiques ----------
def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def text_shadow(img, xy, text, fnt, fill, shadow=(0, 0, 0), blur=6, alpha=150, off=(0, 3), anchor="la"):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0] + off[0], xy[1] + off[1]), text, font=fnt, fill=shadow + (alpha,), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(lay)
    ImageDraw.Draw(img).text(xy, text, font=fnt, fill=fill, anchor=anchor)


def draw_note(d, x, y, s, fill):
    """Petite double-croche dessinée (x, y = coin haut gauche, s = hauteur)."""
    w = s * 0.34
    d.ellipse((x, y + s * 0.70, x + w * 1.25, y + s), fill=fill)
    d.ellipse((x + s * 0.55, y + s * 0.58, x + s * 0.55 + w * 1.25, y + s * 0.88), fill=fill)
    st = s * 0.09
    d.rectangle((x + w * 1.25 - st, y + s * 0.12, x + w * 1.25, y + s * 0.84), fill=fill)
    d.rectangle((x + s * 0.55 + w * 1.25 - st, y, x + s * 0.55 + w * 1.25, y + s * 0.72), fill=fill)
    d.polygon([(x + w * 1.25 - st, y + s * 0.12), (x + s * 0.55 + w * 1.25, y),
               (x + s * 0.55 + w * 1.25, y + s * 0.2), (x + w * 1.25 - st, y + s * 0.32)], fill=fill)


def wrap(text, fnt, max_w):
    rows, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and fnt.getlength(t) > max_w:
            rows.append(cur)
            cur = w
        else:
            cur = t
    rows.append(cur)
    return rows


def balanced_wrap(text, fnt, max_w):
    rows = wrap(text, fnt, max_w)
    if len(rows) == 2:  # rééquilibre deux lignes, coupe de préférence après une virgule
        words = text.split()
        best = None
        for k in range(1, len(words)):
            a, b = " ".join(words[:k]), " ".join(words[k:])
            m = max(fnt.getlength(a), fnt.getlength(b))
            cost = m
            if a[-1] in ",;:!?.":
                cost -= 260
            if words[k - 1].lower() in WEAK:
                cost += 400
            if m <= max_w and (best is None or cost < best[0]):
                best = (cost, [a, b])
        if best:
            rows = best[1]
    return rows


def fmt_time(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def build_static(dur):
    cover = Image.open(ROOT / "cover_titled.png").convert("RGB")
    # fond : pochette agrandie, floutée, assombrie + dégradé bleu nuit
    bg = cover.resize((H, H), Image.LANCZOS).crop(((H - W) // 2, 0, (H - W) // 2 + W, H))
    bg = bg.filter(ImageFilter.GaussianBlur(46))
    bg = Image.eval(bg, lambda v: int(v * 0.46))
    grad = Image.new("L", (1, H))
    for y in range(H):
        k = abs(y / H - 0.42) / 0.58
        grad.putpixel((0, y), int(40 + 150 * k ** 1.6))
    bg.paste(Image.new("RGB", (W, H), (12, 18, 48)), (0, 0), grad.resize((W, H)))
    base = bg.convert("RGBA")

    # ombre portée de la pochette
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((LEFT, COVER_Y + 22, RIGHT, COVER_Y + COVER + 22), radius=40, fill=190)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    base.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (0, 0), sh)

    # halo (version pleine intensité, mélangée selon le volume)
    halo_img = base.copy()
    hl = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hl).rounded_rectangle((LEFT - 26, COVER_Y - 26, RIGHT + 26, COVER_Y + COVER + 26),
                                         radius=60, fill=235)
    hl = hl.filter(ImageFilter.GaussianBlur(40))
    halo_img.paste(Image.new("RGBA", (W, H), (255, 196, 90, 255)), (0, 0), hl)

    cov = cover.resize((COVER, COVER), Image.LANCZOS)
    m = rounded_mask((COVER, COVER), 38)
    for im in (base, halo_img):
        im.paste(cov, (LEFT, COVER_Y), m)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((LEFT, COVER_Y, RIGHT - 1, COVER_Y + COVER - 1), radius=38,
                            outline=(255, 255, 255, 70), width=2)

    for im in (base, halo_img):
        draw_chrome(im, dur)
    return base.convert("RGB"), halo_img.convert("RGB")


def draw_chrome(im, dur):
    """Éléments fixes du lecteur. Les formes semi-transparentes sont dessinées sur un calque
    puis composées (ImageDraw ne mélange pas l'alpha directement sur une image RGBA)."""
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # badge « Pack Chanson · audio MP3 »
    bf = font(AVENIR, 34, 2)
    tw = bf.getlength(PACK_LINE)
    bw, bh = tw + 110, 64
    bx, by = (W - bw) / 2, 96
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh / 2, fill=(255, 255, 255, 34),
                        outline=(255, 255, 255, 90), width=2)
    draw_note(d, bx + 30, by + 15, 34, GOLD)
    d.text((bx + 82, by + bh / 2 + 1), PACK_LINE, font=bf, fill=(255, 255, 255), anchor="lm")

    # brief client
    lf = font(AVENIR, 25, 0)
    label = " ".join(BRIEF_LABEL)  # espacement des lettres
    d.text((W / 2, 206), label, font=lf, fill=GOLD, anchor="mm")
    df = font(AVENIR, 32, 2)
    rows = BRIEF_ROWS
    im.alpha_composite(ov)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    y = 250
    for r in rows:
        text_shadow(im, (W / 2, y), r, df, (255, 255, 255), anchor="mm", blur=5, alpha=160)
        y += 48

    # titre + sous-titre (lecteur)
    tf = font(ROUNDED, 54)
    text_shadow(im, (LEFT + 4, TITLE_Y), TITLE, tf, (255, 255, 255), blur=6, alpha=150)
    sf = font(AVENIR, 31, 5)
    d.text((LEFT + 4, TITLE_Y + 72), PLAYER_SUB, font=sf, fill=(255, 255, 255, 185))
    # cœur
    hx, hy, hs = RIGHT - 44, TITLE_Y + 50, 20
    d.ellipse((hx - hs, hy - hs * 0.9, hx, hy + hs * 0.1), fill=(255, 110, 140))
    d.ellipse((hx, hy - hs * 0.9, hx + hs, hy + hs * 0.1), fill=(255, 110, 140))
    d.polygon([(hx - hs * 0.98, hy - hs * 0.25), (hx + hs * 0.98, hy - hs * 0.25), (hx, hy + hs * 1.05)],
              fill=(255, 110, 140))

    # piste de la barre de progression + durée totale
    d.rounded_rectangle((LEFT, PROG_Y - 4, RIGHT, PROG_Y + 4), radius=4, fill=(255, 255, 255, 60))
    tf2 = font(AVENIR, 27, 5)
    d.text((RIGHT, PROG_Y + 24), fmt_time(dur), font=tf2, fill=(255, 255, 255, 170), anchor="ra")

    # commandes : précédent / pause / suivant
    cx = W / 2
    d.ellipse((cx - 52, CTRL_Y - 52, cx + 52, CTRL_Y + 52), fill=(255, 255, 255))
    d.rounded_rectangle((cx - 17, CTRL_Y - 20, cx - 6, CTRL_Y + 20), radius=3, fill=(20, 30, 70))
    d.rounded_rectangle((cx + 6, CTRL_Y - 20, cx + 17, CTRL_Y + 20), radius=3, fill=(20, 30, 70))
    for sgn in (-1, 1):
        x0 = cx + sgn * 170
        tri = [(x0 + sgn * 14, CTRL_Y), (x0 - sgn * 14, CTRL_Y - 18), (x0 - sgn * 14, CTRL_Y + 18)]
        d.polygon(tri, fill=(255, 255, 255, 220))
        tri2 = [(x0 + sgn * 14 - sgn * 22 + 0, CTRL_Y), (x0 - sgn * 14 - sgn * 22, CTRL_Y - 18),
                (x0 - sgn * 14 - sgn * 22, CTRL_Y + 18)]
        d.polygon(tri2, fill=(255, 255, 255, 220))
        bxx = x0 + sgn * 17
        d.rounded_rectangle((min(bxx, bxx + sgn * 6), CTRL_Y - 18, max(bxx, bxx + sgn * 6), CTRL_Y + 18),
                            radius=2, fill=(255, 255, 255, 220))
    # icônes discrètes : aléatoire / répéter (simples)
    for x0, kind in ((LEFT + 22, "shuffle"), (RIGHT - 22, "repeat")):
        col = (255, 255, 255, 120)
        if kind == "repeat":
            d.rounded_rectangle((x0 - 18, CTRL_Y - 12, x0 + 18, CTRL_Y + 12), radius=10, outline=col, width=4)
            d.polygon([(x0 + 4, CTRL_Y - 20), (x0 + 14, CTRL_Y - 12), (x0 + 4, CTRL_Y - 4)], fill=col)
        else:
            d.line((x0 - 18, CTRL_Y - 12, x0 + 12, CTRL_Y + 12), fill=col, width=4)
            d.line((x0 - 18, CTRL_Y + 12, x0 + 12, CTRL_Y - 12), fill=col, width=4)
            d.polygon([(x0 + 10, CTRL_Y - 20), (x0 + 20, CTRL_Y - 11), (x0 + 8, CTRL_Y - 6)], fill=col)
            d.polygon([(x0 + 10, CTRL_Y + 20), (x0 + 20, CTRL_Y + 11), (x0 + 8, CTRL_Y + 6)], fill=col)
    im.alpha_composite(ov)


def lerp_col(cols, k):
    k = min(max(k, 0), 1) * (len(cols) - 1)
    i = min(int(k), len(cols) - 2)
    f = k - i
    return tuple(int(cols[i][j] + (cols[i + 1][j] - cols[i][j]) * f) for j in range(3))


# ---------- rendu image par image ----------
STATE = {}


def setup():
    dur, nf, bands, rms = audio_features()
    base, halo = build_static(dur)
    return dict(dur=dur, nf=nf, bands=bands, rms=rms, base=base, halo=halo,
                wins=lyric_windows(dur), cache={}, tfont=font(AVENIR, 27, 5))


def lyric_block(txt, kind, cache):
    key = (txt, kind)
    if key in cache:
        return cache[key]
    if kind == "tag":
        fnt, col, maxw = font(AVENIR, 38, 6), (255, 255, 255, 170), W - 200
    else:
        fnt, col, maxw = font(ROUNDED, 52), (255, 255, 255, 255), W - 150
    rows = balanced_wrap(txt, fnt, maxw)
    lh = int(fnt.size * 1.3)
    bh = lh * len(rows) + 40
    lay = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
    ds, dl = ImageDraw.Draw(sh), ImageDraw.Draw(lay)
    for i, r in enumerate(rows):
        y = 20 + lh * i + lh / 2
        ds.text((W / 2, y + 3), r, font=fnt, fill=(5, 10, 35, 200), anchor="mm")
        dl.text((W / 2, y), r, font=fnt, fill=col, anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    sh.alpha_composite(lay)
    cache[key] = sh
    return sh


def draw_visualizer(frame, lv, t):
    top, bot = VIS_Y - VIS_AMP - 20, VIS_Y + VIS_AMP + 20
    hh = bot - top
    lay = Image.new("RGBA", (W, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    nb = N_BANDS * 2
    bw, gap = 13, 9
    total = nb * bw + (nb - 1) * gap
    x0 = (W - total) / 2
    cy = VIS_Y - top
    for i in range(nb):
        b = abs(i - (nb - 1) / 2)          # 0 au centre -> graves au centre
        band = min(int(b), N_BANDS - 1)
        v = float(lv[band])
        h = 5 + v * VIS_AMP
        x = x0 + i * (bw + gap)
        col = lerp_col(WARM, b / (N_BANDS - 0.5))
        d.rounded_rectangle((x, cy - h, x + bw, cy + h), radius=bw / 2, fill=col + (255,))
    glow = lay.filter(ImageFilter.GaussianBlur(9))
    region = frame.crop((0, top, W, bot)).convert("RGBA")
    region.alpha_composite(glow)
    region.alpha_composite(lay)
    frame.paste(region.convert("RGB"), (0, top))


def frame_at(f):
    st = STATE
    t = f / FPS
    fi = min(f, st["nf"] - 1)
    k = float(st["rms"][fi])
    # halo de la pochette : on ne mélange que la zone concernée
    box = (LEFT - 90, COVER_Y - 90, RIGHT + 90, COVER_Y + COVER + 90)
    frame = st["base"].copy()
    frame.paste(Image.blend(st["base"].crop(box), st["halo"].crop(box), 0.18 + 0.72 * k), box[:2])
    d = ImageDraw.Draw(frame)
    # progression
    p = min(t / st["dur"], 1)
    xk = LEFT + (RIGHT - LEFT) * p
    d.rounded_rectangle((LEFT, PROG_Y - 4, max(xk, LEFT + 8), PROG_Y + 4), radius=4, fill=GOLD)
    d.ellipse((xk - 12, PROG_Y - 12, xk + 12, PROG_Y + 12), fill=(255, 255, 255))
    d.text((LEFT, PROG_Y + 24), fmt_time(t), font=st["tfont"], fill=(225, 225, 235))
    draw_visualizer(frame, st["bands"][fi], t)
    # paroles
    for w in st["wins"]:
        if w["s"] <= t <= w["e"]:
            blk = lyric_block(w["text"], w["kind"], st["cache"])
            a = max(0.0, min(1.0, (t - w["s"]) / 0.25, (w["e"] - t) / 0.25))
            rise = int(10 * (1 - min(1, (t - w["s"]) / 0.25)))
            y0 = int(LYR_Y - blk.height / 2 + rise)
            if a < 1:
                blk = blk.copy()
                blk.putalpha(blk.getchannel("A").point(lambda v: int(v * a)))
            frame.paste(blk, (0, y0), blk)
    return frame


def render_chunk(args):
    idx, f0, f1 = args
    global STATE
    STATE = setup()
    out = BUILD / f"chunk_{idx:02d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), str(out)], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame_at(f).tobytes())
    p.stdin.close()
    p.wait()
    return str(out)


def main():
    BUILD.mkdir(exist_ok=True)
    dur, nf, _, _ = audio_features()
    n = 10
    step = math.ceil(nf / n)
    jobs = [(i, i * step, min(nf, (i + 1) * step)) for i in range(n)]
    with Pool(n) as pool:
        chunks = pool.map(render_chunk, jobs)
    lst = BUILD / "list.txt"
    lst.write_text("".join(f"file '{Path(c).name}'\n" for c in chunks))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(ROOT / "song.mp3"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT)], check=True)
    for w in lyric_windows(dur):
        print(f"{w['s']:6.2f}-{w['e']:6.2f}  {w['text']}")
    print("->", OUT)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--preview":
        BUILD.mkdir(exist_ok=True)
        STATE = setup()
        for t in map(float, sys.argv[2:]):
            frame_at(int(t * FPS)).save(BUILD / f"preview_{t:05.1f}.png")
            print("preview", t)
    else:
        main()
