"""Monte le clip animé : plans vidéo Kling calés sur les paroles + chanson + karaoké.

Entrées : song.mp3, transcript.json, lyrics.txt, shots.json
  shots.json = [{"video": "shots/s1.mp4", "from_line": 0}, ...]
Sortie : clip_anime.mp4 (coupé à "end" secondes, défini dans shots.json via le dernier plan)
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))  # build_clip_v2.py et build_clip.py sont dans le même dossier
import build_clip_v2 as v2  # karaoké, paillettes, timing mot à mot
from build_clip import norm

W, H, FPS = 1080, 1920, 30
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()  # dossier du clip
XF = 0.35


def load_lines():
    return [l.strip() for l in (ROOT / "lyrics.txt").read_text().splitlines() if l.strip() and not l.startswith("[")]


def main():
    cfg = json.loads((ROOT / "shots.json").read_text())
    shots, end = cfg["shots"], cfg["end"]
    lines = load_lines()
    per_line = v2.word_times(lines, json.loads((ROOT / "transcript.json").read_text()))
    starts = [0.0] + [per_line[s["from_line"]][0][1] - 0.25 for s in shots[1:]]
    ends = starts[1:] + [end]

    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    # 1. chaque plan recadré en 1080x1920 et ajusté à la durée de son segment
    parts = []
    for k, (sh, s, e) in enumerate(zip(shots, starts, ends)):
        need = e - s + (XF if k < len(shots) - 1 else 0)
        src = ROOT / sh["video"]
        have = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)]))
        speed = min(1.0, have / need)  # ralentit légèrement si le plan est trop court
        out = build / f"part_{k}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf",
                        f"setpts=PTS/{speed:.4f},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},format=yuv420p",
                        "-t", f"{need:.3f}", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "fast", str(out)], check=True)
        parts.append((out, need))
    # 2. enchaînement en fondus courts
    inputs, filt, last, off = [], [], "0:v", 0.0
    for p, _ in parts:
        inputs += ["-i", str(p)]
    for i in range(1, len(parts)):
        off += parts[i - 1][1] - XF
        filt.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[v{i}]")
        last = f"v{i}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", f"[{last}]",
                    "-t", f"{end:.2f}", "-c:v", "libx264", "-crf", "18", "-preset", "fast", str(build / "base.mp4")], check=True)

    # 3. karaoké + paillettes image par image
    texts = []
    for i, pl in enumerate(per_line):
        s = pl[0][1] - 0.3
        nxt = per_line[i + 1][0][1] - 0.35 if i + 1 < len(per_line) else end
        texts.append(dict(kind="line", text=lines[i], s=s, e=min(max(pl[-1][2] + 1.2, s + 1.2), nxt), size=68, words=pl))
    sparkles = v2.Sparkles()
    sparkles.ambient = sparkles.ambient[:25]  # plus discret sur de la vraie animation
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(build / "base.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", str(ROOT / "song.mp3"), "-map", "0:v", "-map", "1:a", "-t", f"{end:.2f}",
                            "-af", f"afade=t=out:st={end-1.5:.2f}:d=1.5", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                            str(ROOT / "clip_anime.mp4")], stdin=subprocess.PIPE)
    f = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        t = f / FPS
        frame = Image.frombytes("RGB", (W, H), raw)
        sparkles.draw(frame, t, starts[1:])
        for txt in texts:
            if txt["s"] <= t <= txt["e"]:
                v2.draw_text(frame, txt, t)
        if t > end - 1.2:  # fondu au noir final
            frame = Image.blend(frame, Image.new("RGB", (W, H)), min(1, (t - (end - 1.2)) / 1.2))
        enc.stdin.write(frame.tobytes())
        f += 1
    enc.stdin.close()
    enc.wait()
    for txt in texts:
        print(f"{txt['s']:6.2f}-{txt['e']:6.2f}  {txt['text']}")


if __name__ == "__main__":
    main()
