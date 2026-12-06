"""Transcribe newsreel narration with timestamps.

Usage: python3 tools/transcribe.py <video> <out.json> [language]
language defaults to nl (Polygoon newsreels are Dutch). Uses faster-whisper "small".
Writes [{"s": start, "e": end, "t": text}, ...]. Translate to English yourself.
"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

video, out = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else "nl"
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
model = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = model.transcribe(audio, language=lang)
res = [{"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip()} for s in segs]
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
for r in res:
    print(r["s"], r["e"], r["t"])
