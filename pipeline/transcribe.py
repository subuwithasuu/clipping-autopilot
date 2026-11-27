"""Transcribe a video with word timestamps (faster-whisper, CPU). Usage: transcribe.py VIDEO OUT.json [model]"""
import json
import subprocess
import sys
import time

import numpy as np
from faster_whisper import WhisperModel

video, out = sys.argv[1], sys.argv[2]
model_name = sys.argv[3] if len(sys.argv) > 3 else "medium.en"
t0 = time.time()
# Decode with ffmpeg (the bundled PyAV build is incompatible with faster-whisper's own decoder).
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
model = WhisperModel(model_name, device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, beam_size=5, word_timestamps=True, vad_filter=True,
                                  initial_prompt="Jason Wojo, Wojo Media, William Stern, Stern Talk. Paid ads, "
                                                 "agency, coaches, consultants, clients, funnel.")
result = {"model": model_name, "duration": info.duration, "segments": []}
for s in segments:
    result["segments"].append({
        "start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
        "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2), "p": round(w.probability, 3)}
                  for w in (s.words or [])],
    })
    if len(result["segments"]) % 50 == 0:
        print(f"{s.end/60:.1f} min done, {time.time()-t0:.0f}s elapsed", flush=True)
json.dump(result, open(out, "w"), indent=0)
print(f"done: {len(result['segments'])} segments in {time.time()-t0:.0f}s", flush=True)
