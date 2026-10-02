import sys, json
from faster_whisper import WhisperModel
folder, prompt = sys.argv[1], sys.argv[2]
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(f"{folder}/song.mp3", language="fr", word_timestamps=True, initial_prompt=prompt)
out = []
for s in segs:
    out.append({"start": s.start, "end": s.end, "text": s.text, "words": [[w.word, round(w.start, 2), round(w.end, 2)] for w in s.words]})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text.strip()}")
json.dump(out, open(f"{folder}/transcript.json", "w"), ensure_ascii=False)
