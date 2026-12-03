"""Transcribe on a free Kaggle GPU (faster-whisper large-v3). Usage: kaggle_transcribe.py VIDEO OUT.json [model] [hint]
Same JSON format as pipeline/transcribe.py. Needs ~/.kaggle/kaggle.json and a phone-verified Kaggle account."""
import json, os, subprocess, sys, tempfile, time, pathlib

video, out = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else "large-v3"
hint = sys.argv[4] if len(sys.argv) > 4 else ""
user = json.load(open(os.path.expanduser("~/.kaggle/kaggle.json")))["username"]
tag = f"clip-audio-{int(time.time())}"
work = pathlib.Path(tempfile.mkdtemp(prefix="kg_"))
ds, kn = work / "ds", work / "kn"
ds.mkdir(); kn.mkdir()

def sh(*a): return subprocess.run(a, check=True, capture_output=True, text=True).stdout

sh("ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-c:a", "libmp3lame", "-b:a", "48k", str(ds / "audio.mp3"))
json.dump({"title": tag, "id": f"{user}/{tag}", "licenses": [{"name": "CC0-1.0"}], "isPrivate": True}, open(ds / "dataset-metadata.json", "w"))
sh("kaggle", "datasets", "create", "-p", str(ds))

(kn / "run.py").write_text(f'''
import subprocess, json, glob, sys
import numpy as np
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "faster-whisper", "nvidia-cublas-cu12", "nvidia-cudnn-cu12"], check=True)
import ctypes, os, nvidia.cublas.lib as _cb, nvidia.cudnn.lib as _cd
for _d in (_cb, _cd):
    for _f in sorted(os.listdir(list(_d.__path__)[0])):
        if ".so" in _f:
            try: ctypes.CDLL(os.path.join(list(_d.__path__)[0], _f), mode=ctypes.RTLD_GLOBAL)
            except OSError: pass
from faster_whisper import WhisperModel
f = glob.glob("/kaggle/input/**/audio.mp3", recursive=True)[0]
a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout, np.int16).astype(np.float32)/32768.0
m = WhisperModel({model!r}, device="cuda", compute_type="float16")
segs, info = m.transcribe(a, beam_size=5, word_timestamps=True, vad_filter=True, initial_prompt={hint!r} or None)
res = {{"model": {model!r}, "duration": info.duration, "segments": []}}
for s in segs:
    res["segments"].append({{"start": round(s.start,2), "end": round(s.end,2), "text": s.text.strip(),
      "words": [{{"w": w.word.strip(), "s": round(w.start,2), "e": round(w.end,2), "p": round(w.probability,3)}} for w in (s.words or [])]}})
json.dump(res, open("/kaggle/working/transcript.json", "w"))
''')
json.dump({"id": f"{user}/{tag}-run", "title": f"{tag}-run", "code_file": "run.py", "language": "python", "kernel_type": "script",
           "is_private": True, "enable_gpu": True, "enable_internet": True, "dataset_sources": [f"{user}/{tag}"]}, open(kn / "kernel-metadata.json", "w"))
sh("kaggle", "kernels", "push", "-p", str(kn))
t0 = time.time()
while True:
    st = sh("kaggle", "kernels", "status", f"{user}/{tag}-run")
    print(f"{time.time()-t0:.0f}s {st.strip()}", flush=True)
    if "COMPLETE" in st or "ERROR" in st or "CANCEL" in st: break
    time.sleep(20)
res = work / "res"
sh("kaggle", "kernels", "output", f"{user}/{tag}-run", "-p", str(res))
if not (res / "transcript.json").exists():
    sys.exit(f"kernel failed, see {res}")
pathlib.Path(out).write_bytes((res / "transcript.json").read_bytes())
sh("kaggle", "datasets", "delete", f"{user}/{tag}", "-y") if False else None
print("done", out)
