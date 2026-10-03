#!/usr/bin/env python3
"""Contrôle de durée d'un clip livré (Clip illustré ET Premium dessin animé 3D) : RÈGLE « clip = chanson ».

  python3 pipeline/controle_clip.py <clip.mp4> <song.mp3> [--extrait]
Affiche un JSON {duree_clip, duree_chanson, ecart, audio, video, verdict, problemes} ; code 0 = ok, 1 = à refaire.
Vérifie : durée du clip = durée du MP3 à 1 s près (décision du 02/10/2026 : le Premium anime TOUTE la chanson,
comme le Clip) ; piste audio présente ; image 1080×1920 (vertical). --extrait (démo seulement) : clip plus court accepté.
"""
import json
import subprocess
import sys
from pathlib import Path

TOLERANCE_S = 1.0


def sonder(chemin):
    sortie = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                      "format=duration:stream=codec_type,width,height", "-of", "json", str(chemin)])
    return json.loads(sortie)


def controler(clip, chanson, extrait=False):
    problemes = []
    try:
        c, s = sonder(clip), sonder(chanson)
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError) as e:
        return {"verdict": "a_refaire", "problemes": [f"lecture impossible : {e}"]}
    dc = float(c.get("format", {}).get("duration") or 0)
    ds = float(s.get("format", {}).get("duration") or 0)
    flux = c.get("streams", [])
    audio = any(x.get("codec_type") == "audio" for x in flux)
    video = next((x for x in flux if x.get("codec_type") == "video"), {})
    taille = f"{video.get('width')}x{video.get('height')}"
    ecart = round(dc - ds, 2)
    if extrait:
        if dc > ds + TOLERANCE_S:
            problemes.append(f"clip plus long que la chanson ({dc:.1f} s > {ds:.1f} s)")
    elif abs(ecart) > TOLERANCE_S:
        problemes.append(f"le clip ({dc:.1f} s) ne couvre pas toute la chanson ({ds:.1f} s) : écart {ecart:+.1f} s")
    if not audio:
        problemes.append("pas de piste audio")
    if taille != "1080x1920":
        problemes.append(f"image {taille} au lieu de 1080x1920")
    return {"duree_clip": round(dc, 2), "duree_chanson": round(ds, 2), "ecart": ecart, "audio": audio,
            "video": taille, "extrait": extrait, "verdict": "a_refaire" if problemes else "ok",
            "problemes": problemes}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    extrait = "--extrait" in argv
    argv = [x for x in argv if x != "--extrait"]
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 1
    if not all(Path(x).is_file() for x in argv):
        print(json.dumps({"verdict": "a_refaire", "problemes": ["fichier introuvable"]}, ensure_ascii=False))
        return 1
    r = controler(argv[0], argv[1], extrait)
    print(json.dumps(r, ensure_ascii=False))
    return 0 if r["verdict"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
