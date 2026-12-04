"""Transcribe a video with word timestamps (faster-whisper, CPU). Usage: transcribe.py VIDEO OUT.json [model] ["Names, terms hint"]"""
import json
import subprocess
import os
import sys
import time

video, out = sys.argv[1], sys.argv[2]


def groq_transcribe(video, out, hint):
    """Groq whisper-large-v3-turbo (free tier): ~10 s for a 15 min source instead of 12 min of CPU on a runner.
    Returns True if it wrote OUT. Any failure -> False and the local faster-whisper path runs."""
    key = os.environ.get("GROQ_API_KEY")
    if not key or os.environ.get("GROQ_WHISPER", "1") == "0":
        return False
    try:
        import requests
        mp3 = out + ".mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "16000", "-b:a", "32k", mp3], check=True)
        if os.path.getsize(mp3) > 24_000_000:          # free-tier upload cap 25 MB (~100 min at 32 kbps)
            return False
        t0 = time.time()
        with open(mp3, "rb") as f:
            r = requests.post("https://api.groq.com/openai/v1/audio/transcriptions", headers={"Authorization": f"Bearer {key}"},
                              files={"file": ("a.mp3", f, "audio/mpeg")}, timeout=300,
                              data=[("model", "whisper-large-v3-turbo"), ("response_format", "verbose_json"), ("language", "en"),
                                    ("temperature", "0"), ("timestamp_granularities[]", "word"), ("timestamp_granularities[]", "segment"),
                                    *([("prompt", hint[:400])] if hint else [])])
        os.remove(mp3)
        if r.status_code != 200:
            print(f"groq whisper HTTP {r.status_code}: {r.text[:150]}", flush=True); return False
        j = r.json()
        words, segs = j.get("words") or [], j.get("segments") or []
        if not words or not segs:
            return False
        result = {"model": "groq-whisper-large-v3-turbo", "duration": j.get("duration"), "segments": []}
        wi = 0
        for sg in segs:
            ws = []
            while wi < len(words) and words[wi]["start"] < sg["end"] - 0.01:
                w = words[wi]; wi += 1
                ws.append({"w": w["word"].strip(), "s": round(w["start"], 2), "e": round(w["end"], 2), "p": 0.9})
            result["segments"].append({"start": round(sg["start"], 2), "end": round(sg["end"], 2), "text": sg["text"].strip(), "words": ws})
        if sum(len(x["words"]) for x in result["segments"]) < 0.8 * len(words):
            return False
        json.dump(result, open(out, "w"), indent=0)
        print(f"done: {len(segs)} segments via groq in {time.time()-t0:.0f}s", flush=True)
        return True
    except Exception as e:  # noqa: BLE001 - local model is the fallback
        print(f"groq whisper failed: {str(e)[:150]}", flush=True)
        return False


if groq_transcribe(video, out, sys.argv[4] if len(sys.argv) > 4 else ""):
    sys.exit(0)
import numpy as np  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

model_name = sys.argv[3] if len(sys.argv) > 3 else "medium.en"
t0 = time.time()
# Decode with ffmpeg (the bundled PyAV build is incompatible with faster-whisper's own decoder).
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("WHISPER_THREADS", 3)))  # cooler Mac
segments, info = model.transcribe(audio, beam_size=5, word_timestamps=True, vad_filter=True,
                                  initial_prompt=(sys.argv[4] if len(sys.argv) > 4 else None))  # names hint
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
