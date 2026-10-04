"""Transcription horodatée d’une chanson (faster-whisper « small », mots horodatés) → <dossier>/transcript.json.

Usage : python3 pipeline/transcribe.py <dossier> "<prénoms, mots clés>" [fr|en|es]
  La langue est celle de la CHANSON (paroles). Sans 3e argument : brief.json du dossier, puis du dossier parent
  (ex. commandes/1001/clip → commandes/1001/brief.json) → « langue_chant », sinon « langue », sinon « fr » (comme avant).
  Le modèle « small » est multilingue : rien de plus à installer.
"""
import json
import sys
from pathlib import Path

LANGUES = ("fr", "en", "es")


def langue_du_brief(dossier):
    for d in (Path(dossier), Path(dossier).parent):
        p = d / "brief.json"
        if p.is_file():
            try:
                b = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(b, dict):
                return str(b.get("langue_chant") or b.get("langue") or "fr")
    return "fr"


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    folder, prompt = argv[0], argv[1]
    langue = (argv[2] if len(argv) > 2 else langue_du_brief(folder)).strip().lower()[:2]
    if langue not in LANGUES:
        print(f"Erreur : langue « {langue} » non prise en charge (fr, en, es)", file=sys.stderr)
        return 2
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(f"{folder}/song.mp3", language=langue, word_timestamps=True, initial_prompt=prompt)
    out = []
    for s in segs:
        out.append({"start": s.start, "end": s.end, "text": s.text,
                    "words": [[w.word, round(w.start, 2), round(w.end, 2)] for w in s.words]})
        print(f"{s.start:6.2f}-{s.end:6.2f} {s.text.strip()}")
    json.dump(out, open(f"{folder}/transcript.json", "w"), ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
