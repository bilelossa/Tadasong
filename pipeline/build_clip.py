"""Monte un clip vertical (1080x1920) : images animées + chanson + paroles synchronisées.

Entrées dans le dossier du clip :
  song.mp3          la chanson
  transcript.json   transcription avec timings mot à mot (faster-whisper)
  lyrics.txt        paroles officielles (balises [Verse] etc. ignorées)
  scenes.json       liste [{"image": "images/01.png", "from_line": 0}, ...]
  config.json       {"title": "...", "intro_image": "...", "outro_line": ...}
Sortie : clip.mp4
"""
import json, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ".")
POLICE_MAC = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
POLICES_LIBRES = ("Nunito-Black.ttf", "Nunito-ExtraBold.ttf", "VarelaRound-Regular.ttf")   # pipeline/polices/ (OFL)


def choisir_police():
    """Police des paroles et des titres : variable TADASONG_POLICE, sinon celle du Mac, sinon une police libre rangée
    dans pipeline/polices/ (routine cloud, boutique/ROUTINE-CLOUD.md §7.1 ; voir pipeline/polices/LISEZMOI.md)."""
    import os
    v = os.environ.get("TADASONG_POLICE", "").strip()
    if v:
        if not Path(v).is_file():
            raise SystemExit(f"TADASONG_POLICE : fichier introuvable ({v})")
        return v
    if Path(POLICE_MAC).is_file():
        return POLICE_MAC
    for nom in POLICES_LIBRES:
        p = Path(__file__).resolve().parent / "polices" / nom
        if p.is_file():
            return str(p)
    raise SystemExit("Aucune police : ni TADASONG_POLICE, ni la police du Mac, ni pipeline/polices/ "
                     "(" + ", ".join(POLICES_LIBRES) + ") : voir pipeline/polices/LISEZMOI.md")


FONT = choisir_police()


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def load_lines():
    lines = []
    for raw in (ROOT / "lyrics.txt").read_text().splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("["):
            continue
        lines.append(raw)
    return lines


def align(lines, transcript):
    words = [(norm(w), s, e) for seg in transcript for (w, s, e) in seg["words"]]
    words = [w for w in words if w[0]]
    lyr = []  # (normalized word, line index)
    for i, l in enumerate(lines):
        for w in l.split():
            if norm(w):
                lyr.append((norm(w), i))
    sm = SequenceMatcher(None, [w[0] for w in lyr], [w[0] for w in words], autojunk=False)
    times, first_pos = {}, {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            li = lyr[a + k][1]
            s, e = words[b + k][1], words[b + k][2]
            t = times.setdefault(li, [s, e])
            t[0], t[1] = min(t[0], s), max(t[1], e)
            first_pos[li] = min(first_pos.get(li, a + k), a + k)
    # mots non reconnus en début de ligne (ex. prénom) : on avance le début
    line_start = {}
    for idx, (_, li) in enumerate(lyr):
        line_start.setdefault(li, idx)
    for li in sorted(times):
        missing = first_pos[li] - line_start[li]
        if missing > 0:
            prev_end = max((times[j][1] for j in times if j < li), default=0)
            times[li][0] = max(prev_end + 0.05, times[li][0] - 0.42 * missing)
    # interpole les lignes non reconnues (ex. prénom mal transcrit)
    out = []
    for i in range(len(lines)):
        if i in times:
            out.append(times[i])
        else:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if j in times), 0)
            nxt = next((times[j][0] for j in range(i + 1, len(lines)) if j in times), prev + 3)
            out.append([prev, nxt])
    return out


def text_png(text, path, size=64):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    font = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(img)
    # retour à la ligne automatique
    words, rows, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) > W - 160:
            rows.append(cur)
            cur = w
        else:
            cur = test
    rows.append(cur)
    lh = int(size * 1.3)
    y0 = int(H * 0.78) - lh * len(rows) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for r, row in enumerate(rows):
        x = (W - d.textlength(row, font=font)) / 2
        sd.text((x, y0 + r * lh), row, font=font, fill=(90, 40, 120, 230), stroke_width=10, stroke_fill=(90, 40, 120, 230))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(shadow)
    d = ImageDraw.Draw(img)
    for r, row in enumerate(rows):
        x = (W - d.textlength(row, font=font)) / 2
        d.text((x, y0 + r * lh), row, font=font, fill="white", stroke_width=4, stroke_fill=(150, 80, 190))
    img.save(path)


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main():
    cfg = json.loads((ROOT / "config.json").read_text())
    lines = load_lines()
    transcript = json.loads((ROOT / "transcript.json").read_text())
    times = align(lines, transcript)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ROOT / "song.mp3")]))

    build = ROOT / "build"
    build.mkdir(exist_ok=True)

    # 1. plans animés (Ken Burns) : chaque scène démarre à sa ligne de paroles
    scenes = json.loads((ROOT / "scenes.json").read_text())
    starts = [0.0] + [max(0.0, times[s["from_line"]][0] - 0.4) for s in scenes[1:]]
    ends = starts[1:] + [dur]
    XF = 0.6
    clips = []
    for k, (sc, s, e) in enumerate(zip(scenes, starts, ends)):
        d = e - s + (XF if k < len(scenes) - 1 else 0)
        frames = int(d * FPS) + 1
        zin = k % 2 == 0
        z = "1+0.10*on/%d" % frames if zin else "1.10-0.10*on/%d" % frames
        out = build / f"scene_{k:02d}.mp4"
        if out.exists() and "--reuse" in sys.argv:
            clips.append((out, d))
            continue
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(ROOT / sc["image"]), "-vf",
             f"scale={W*2}:{H*2},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p",
             "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(out)])
        clips.append((out, d))

    # 2. enchaînement en fondu
    inputs, filt, last, offset = [], [], "0:v", 0.0
    for i, (c, d) in enumerate(clips):
        inputs += ["-i", str(c)]
    for i in range(1, len(clips)):
        offset += clips[i - 1][1] - XF
        filt.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={offset:.3f}[v{i}]")
        last = f"v{i}"
    if not ((build / "base.mp4").exists() and "--reuse" in sys.argv):
      run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", f"[{last}]", "-t", f"{dur:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(build / "base.mp4")])

    # 3. paroles + titre en surimpression
    overlays = [(cfg["title"], 0.8, max(3.0, times[0][0] - 0.5), 92)]
    for i, (l, (s, e)) in enumerate(zip(lines, times)):
        nxt = times[i + 1][0] if i + 1 < len(lines) else dur
        overlays.append((l, s - 0.15, min(max(e + 0.6, s + 1.5), nxt - 0.05), 64))
    inputs, filt, last = ["-i", str(build / "base.mp4"), "-i", str(ROOT / "song.mp3")], [], "0:v"
    for k, (t, s, e, size) in enumerate(overlays):
        p = build / f"txt_{k:02d}.png"
        text_png(t, p, size)
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{e - s:.2f}", "-i", str(p)]
        n = k + 2
        filt.append(f"[{n}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={e-s-0.25:.2f}:d=0.25:alpha=1,setpts=PTS+{s:.2f}/TB[t{k}]")
        filt.append(f"[{last}][t{k}]overlay=0:0:eof_action=pass:enable='between(t,{s:.2f},{e:.2f})'[o{k}]")
        last = f"o{k}"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", f"[{last}]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", str(ROOT / "clip.mp4")])

    for l, (s, e) in zip(lines, times):
        print(f"{s:6.2f}-{e:6.2f}  {l}")


if __name__ == "__main__":
    main()
