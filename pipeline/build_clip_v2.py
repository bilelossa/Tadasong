"""Clip v2 : effet de profondeur (personnage détaché du décor), paillettes animées,
fondus « poussière d'étoiles » et paroles karaoké mot à mot.

Entrées (dossier du clip) : song.mp3, transcript.json, lyrics.txt, scenes.json, config.json,
layers/<nom>_fg.png et layers/<nom>_bg.png (détourage), images/<nom>.png.
Dans scenes.json, "parallax": false désactive l'effet de profondeur pour une scène.
Sortie : clip_v2.mp4

Version de référence (issue de la démo Inès). Améliorations par rapport à la toute première v2 :
  - le titre s'affiche en haut de l'image (le chant commence dès 0,9 s : en bas il
    chevaucherait la première ligne de paroles) ; fenêtre réglable via config
    "title_window": [début, fin] ;
  - config "line_spans": {"<index ligne>": [début, fin]} répartit les mots d'une ligne
    sur une plage fixe (outro chuchotée non reconnue par la transcription) ;
  - config "line_words": {"<index ligne>": [[[début, fin] par mot], ...]} impose les temps
    mot à mot d'une ligne ; plusieurs passages = la ligne est affichée une fois par passage
    (outro chuchotée deux fois, pont mal aligné par la transcription) ;
  - scenes.json : "start" (secondes) optionnel force le début d'une scène ;
  - zoom minimal 1,055 et bords des images prolongés (PAD) : plus de bande noire sur les
    côtés quand l'image dérive (le zoom 1,03 d'origine ne couvrait que 16 px sur 26) ;
  - --preview écrit dans build_v2/ (et non dans /tmp partagé).
"""
import json, math, random, subprocess, sys
from difflib import SequenceMatcher
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from build_clip import norm, load_lines, FONT

W, H, FPS = 1080, 1920, 30
ROOT = Path(".")
XF = 0.9  # durée des fondus
WHITE, GOLD, OUTLINE = (255, 255, 255), (255, 214, 120), (140, 70, 185)


# ---------- timing mot à mot ----------
def word_times(lines, transcript):
    words = [(norm(w), s, e) for seg in transcript for (w, s, e) in seg["words"]]
    words = [w for w in words if w[0]]
    lyr = []  # (ligne, texte affiché)
    for i, l in enumerate(lines):
        for w in l.split():
            lyr.append((i, w))
    keys = [norm(w) for _, w in lyr]
    sm = SequenceMatcher(None, keys, [w[0] for w in words], autojunk=False)
    t = [None] * len(lyr)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            t[a + k] = [words[b + k][1], words[b + k][2]]
    # mots non reconnus (ex. prénom) : remplis à ~0,42 s par mot
    i = 0
    while i < len(lyr):
        if t[i] is not None:
            i += 1
            continue
        j = i
        while j < len(lyr) and t[j] is None:
            j += 1
        prev_end = t[i - 1][1] if i > 0 else 0.0
        next_start = t[j][0] if j < len(lyr) else prev_end + 0.42 * (j - i)
        run = list(range(i, j))
        lead = [k for k in run if j < len(lyr) and lyr[k][0] == lyr[j][0]]
        trail = [k for k in run if k not in lead]
        cur = next_start
        for k in reversed(lead):
            s = max(prev_end, cur - 0.42)
            t[k] = [s, cur - 0.03]
            cur = s
        cur = prev_end
        for k in trail:
            t[k] = [cur + 0.03, min(cur + 0.42, next_start)]
            cur += 0.42
        i = j
    per_line = [[] for _ in lines]
    for (li, w), tt in zip(lyr, t):
        per_line[li].append((w, tt[0], tt[1]))
    return per_line


# ---------- rendu du texte ----------
def layout_line(text, size):
    font = ImageFont.truetype(FONT, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    space = tmp.textlength(" ", font=font)
    rows, cur, curw = [], [], 0
    for w in text.split():
        ww = tmp.textlength(w, font=font)
        if cur and curw + space + ww > W - 150:
            rows.append(cur)
            cur, curw = [], 0
        cur.append((w, ww))
        curw += (space if len(cur) > 1 else 0) + ww
    rows.append(cur)
    lh = int(size * 1.32)
    pad = 30
    bh = lh * len(rows) + pad * 2
    boxes, y = [], pad
    for row in rows:
        rw = sum(ww for _, ww in row) + space * (len(row) - 1)
        x = (W - rw) / 2
        for w, ww in row:
            boxes.append((w, x, y, ww))
            x += ww + space
        y += lh
    return font, boxes, bh, lh


def render_text_block(text, size, color):
    font, boxes, bh, lh = layout_line(text, size)
    glow = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for w, x, y, _ in boxes:
        g.text((x, y), w, font=font, fill=(90, 40, 130, 210), stroke_width=12, stroke_fill=(90, 40, 130, 210))
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    d = ImageDraw.Draw(glow)
    for w, x, y, _ in boxes:
        d.text((x, y), w, font=font, fill=color, stroke_width=4, stroke_fill=OUTLINE)
    return glow, boxes, lh


# ---------- paillettes ----------
def star_sprite(r, color, alpha):
    s = int(r * 4)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((c - r * 0.9, c - r * 0.9, c + r * 0.9, c + r * 0.9), fill=color + (int(70 * alpha),))
    im = im.filter(ImageFilter.GaussianBlur(r * 0.5))
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(8):
        ang = k * math.pi / 4
        rr = r * (1.6 if k % 2 == 0 else 0.35)
        pts.append((c + rr * math.cos(ang), c + rr * math.sin(ang)))
    d.polygon(pts, fill=color + (int(255 * alpha),))
    d.ellipse((c - r * 0.25, c - r * 0.25, c + r * 0.25, c + r * 0.25), fill=(255, 255, 255, int(255 * alpha)))
    return im


class Sparkles:
    COLORS = [(255, 255, 255), (255, 225, 140), (255, 190, 230), (220, 200, 255)]
    LEVELS = 6

    def __init__(self):
        rnd = random.Random(7)
        self.sprites = {}
        for ci, col in enumerate(self.COLORS):
            for r in (6, 9, 13, 18, 24):
                for lv in range(1, self.LEVELS + 1):
                    self.sprites[(ci, r, lv)] = star_sprite(r, col, lv / self.LEVELS)
        self.ambient = [dict(x=rnd.uniform(0, W), y=rnd.uniform(0, H), vy=rnd.uniform(18, 55),
                             sway=rnd.uniform(10, 40), sf=rnd.uniform(0.2, 0.6), ph=rnd.uniform(0, 6.28),
                             tw=rnd.uniform(1.5, 4.0), r=rnd.choice((6, 9, 9, 13, 13, 18)), c=rnd.randrange(4))
                        for _ in range(60)]
        self.burst = [dict(a=rnd.uniform(0, 6.28), v=rnd.uniform(250, 900), r=rnd.choice((13, 18, 24)),
                           c=rnd.randrange(4), d=rnd.uniform(0.6, 1.3)) for _ in range(80)]

    def _paste(self, frame, x, y, r, c, a):
        lv = max(0, min(self.LEVELS, round(a * self.LEVELS)))
        if lv == 0:
            return
        sp = self.sprites[(c, r, lv)]
        frame.paste(sp, (int(x - sp.width / 2), int(y - sp.height / 2)), sp)

    def draw(self, frame, t, bursts):
        for p in self.ambient:
            y = (p["y"] + p["vy"] * t) % (H + 80) - 40
            x = p["x"] + p["sway"] * math.sin(p["sf"] * t + p["ph"])
            a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * p["tw"] + p["ph"]))
            self._paste(frame, x, y, p["r"], p["c"], a)
        for bt in bursts:
            u = t - bt
            if not 0 <= u <= 1.4:
                continue
            for p in self.burst:
                if u > p["d"]:
                    continue
                k = u / p["d"]
                dist = p["v"] * (1 - (1 - k) ** 2) * 0.9
                x = W / 2 + math.cos(p["a"]) * dist
                y = H * 0.42 + math.sin(p["a"]) * dist * 1.2 + 120 * k * k
                self._paste(frame, x, y, p["r"], p["c"], (1 - k) ** 0.7)


# ---------- scènes ----------
PAD = 48  # marge (px source) recopiée depuis le bord : jamais de bande noire ni de coupe nette


def pad_edges(img):
    import numpy as np
    a = np.asarray(img)
    return Image.fromarray(np.pad(a, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge"))


def affine(img, zoom, dx, dy):
    iw, ih = img.size
    s = (W / (iw - 2 * PAD)) * zoom  # échelle calculée sur l'image d'origine (sans la marge)
    return img.transform((W, H), Image.AFFINE,
                         (1 / s, 0, iw / 2 - (W / 2 + dx) / s, 0, 1 / s, ih / 2 - (H / 2 + dy) / s),
                         resample=Image.BICUBIC)


class Scene:
    def __init__(self, sc, k, start, end):
        name = Path(sc["image"]).stem
        self.start, self.end, self.k = start, end, k
        self.parallax = sc.get("parallax", True)
        if self.parallax:
            self.bg = pad_edges(Image.open(ROOT / f"layers/{name}_bg.png").convert("RGB"))
            self.fg = pad_edges(Image.open(ROOT / f"layers/{name}_fg.png").convert("RGBA"))
        else:
            self.bg = pad_edges(Image.open(ROOT / sc["image"]).convert("RGB"))
            self.fg = None

    def render(self, t):
        d = max(self.end - self.start, 0.1)
        p = min(max((t - self.start) / d, 0), 1)
        e = p * p * (3 - 2 * p)
        zin = self.k % 2 == 0
        # zoom mini 1,055 : le décor déborde de 29 px de chaque côté, plus que la dérive (26 px)
        z = 1.055 + (0.07 * e if zin else 0.07 * (1 - e))
        drift = 26 * math.sin(math.pi * (e - 0.5)) * (1 if self.k % 3 else -1)
        frame = affine(self.bg, z, drift, 0)
        if self.fg is not None:
            bob = 7 * math.sin(2 * math.pi * (t - self.start) / 3.2)
            fz = z * (1 + 0.025 * e)
            fg = affine(self.fg, fz, drift * 1.9, bob - 6 * e)
            frame.paste(fg, (0, 0), fg)
        return frame


# ---------- rendu d'un morceau de la vidéo ----------
STATE = {}


def setup():
    cfg = json.loads((ROOT / "config.json").read_text())
    lines = load_lines()
    per_line = word_times(lines, json.loads((ROOT / "transcript.json").read_text()))
    # plages forcées (ex. outro non transcrite) : mots répartis régulièrement
    for li, (s0, s1) in cfg.get("line_spans", {}).items():
        pl = per_line[int(li)]
        step = (s1 - s0) / len(pl)
        per_line[int(li)] = [(w, s0 + k * step, s0 + (k + 1) * step - 0.05) for k, (w, _, _) in enumerate(pl)]
    # temps mot à mot imposés (relevés à l'écoute / faster-whisper ciblé) :
    # "line_words": {"<index ligne>": [[[début, fin] par mot], ...]} ; plusieurs passages = ligne répétée
    passes = [[pl] for pl in per_line]
    for li, runs in cfg.get("line_words", {}).items():
        words = [w for w, _, _ in per_line[int(li)]]
        passes[int(li)] = [[(w, s, e) for w, (s, e) in zip(words, run)] for run in runs]
        assert all(len(run) == len(words) for run in runs), f"line_words {li}: nombre de mots"
    per_line = [ps[0] for ps in passes]
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", str(ROOT / "song.mp3")]))
    line_start = [pl[0][1] for pl in per_line]
    scenes_cfg = json.loads((ROOT / "scenes.json").read_text())
    starts = [0.0] + [s["start"] if "start" in s else max(0.0, line_start[s["from_line"]] - 0.5)
                      for s in scenes_cfg[1:]]
    ends = starts[1:] + [dur]
    scenes = [Scene(sc, k, s, e + XF) for k, (sc, s, e) in enumerate(zip(scenes_cfg, starts, ends))]
    # fenêtres d'affichage des paroles
    texts = []
    ts, te = cfg.get("title_window", [0.3, max(3.0, line_start[0] - 0.6)])
    texts.append(dict(kind="title", text=cfg["title"], s=ts, e=te, size=96, words=[]))
    runs = sorted(((pl[0][1], i, pl) for i, ps in enumerate(passes) for pl in ps), key=lambda r: r[0])
    for r, (_, i, pl) in enumerate(runs):
        s = pl[0][1] - 0.35
        nxt = runs[r + 1][0] - 0.4 if r + 1 < len(runs) else dur
        e = min(pl[-1][2] + 1.6, nxt)
        texts.append(dict(kind="line", text=lines[i], s=s, e=max(e, s + 1.2), size=66, words=pl))
    return dict(dur=dur, scenes=scenes, starts=starts, texts=texts, sparkles=Sparkles())


def text_assets(txt):
    if "base" not in txt:
        txt["base"], txt["boxes"], txt["lh"] = render_text_block(txt["text"], txt["size"], WHITE)
        if txt["kind"] == "line":
            txt["hi"], _, _ = render_text_block(txt["text"], txt["size"], GOLD)
    return txt


def draw_text(frame, txt, t):
    text_assets(txt)
    base = txt["base"]
    fade_in = min(1, (t - txt["s"]) / 0.3)
    fade_out = min(1, (txt["e"] - t) / 0.3)
    a = max(0, min(fade_in, fade_out))
    rise = int(14 * (1 - min(1, fade_in)))
    yc = H * 0.12 if txt["kind"] == "title" else H * 0.775
    y0 = int(yc) - base.height // 2 + rise
    block = base.copy()
    if txt["kind"] == "line":
        hi = txt["hi"]
        for (w, x, y, ww), (_, ws, we) in zip(txt["boxes"], txt["words"]):
            if t <= ws:
                continue
            frac = 1 if t >= we else (t - ws) / max(we - ws, 0.05)
            x0, x1 = int(x - 8), int(x + (ww + 8) * frac)
            box = (max(0, x0), max(0, int(y - 14)), min(W, x1), min(block.height, int(y + txt["lh"] + 6)))
            if box[2] > box[0]:
                block.paste(hi.crop(box), box[:2])
    if a < 1:
        alpha = block.getchannel("A").point(lambda v: int(v * a))
        block.putalpha(alpha)
    frame.paste(block, (0, y0), block)


def frame_at(t):
    st = STATE
    active = [sc for sc in st["scenes"] if sc.start <= t < sc.end]
    if len(active) >= 2:
        a, b = active[-2], active[-1]
        k = min(1, (t - b.start) / XF)
        k = k * k * (3 - 2 * k)
        frame = Image.blend(a.render(t), b.render(t), k)
    else:
        frame = active[-1].render(t) if active else st["scenes"][-1].render(t)
    st["sparkles"].draw(frame, t, [s for s in st["starts"][1:]])
    for txt in st["texts"]:
        if txt["s"] <= t <= txt["e"]:
            draw_text(frame, txt, t)
    return frame


def render_chunk(args):
    idx, f0, f1 = args
    global STATE
    STATE = setup()
    out = ROOT / "build_v2" / f"chunk_{idx:02d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                          "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame_at(f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    return str(out)


def processus():
    """Nombre de morceaux rendus en parallèle : variable TADASONG_PROCESSUS (cloud : 4), sinon 10 (Mac, inchangé)."""
    import os
    v = os.environ.get("TADASONG_PROCESSUS", "").strip()
    if not v:
        return 10
    if not v.isdigit() or not 1 <= int(v) <= 64:
        raise SystemExit(f"TADASONG_PROCESSUS : nombre entier de 1 à 64 attendu (reçu « {v[:10]} »)")
    return int(v)


def main():
    (ROOT / "build_v2").mkdir(exist_ok=True)
    dur = setup()["dur"]
    total = int(dur * FPS)
    n = processus()
    step = math.ceil(total / n)
    jobs = [(i, i * step, min(total, (i + 1) * step)) for i in range(n)]
    with Pool(n) as pool:
        chunks = pool.map(render_chunk, jobs)
    lst = ROOT / "build_v2" / "list.txt"
    lst.write_text("".join(f"file '{Path(c).name}'\n" for c in chunks))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(ROOT / "song.mp3"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(ROOT / "clip_v2.mp4")], check=True)
    for txt in setup()["texts"][1:]:
        print(f"{txt['s']:6.2f}-{txt['e']:6.2f}  {txt['text']}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--preview":
        STATE = setup()
        for t in map(float, sys.argv[2:]):
            (ROOT / "build_v2").mkdir(exist_ok=True)
            frame_at(t).save(ROOT / "build_v2" / f"preview_{t:.1f}.png")
    else:
        main()
