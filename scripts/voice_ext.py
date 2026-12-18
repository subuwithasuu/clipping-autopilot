#!/usr/bin/env python3
"""Local human-voice engines for the GROWTH voice (owner liked both, 2026-12-18). Run with the tool venv's python:
  ~/tools/chatterbox/.venv/bin/python scripts/voice_ext.py chatterbox out.wav '["line 1","line 2"]'   (MIT, slow on Mac ~6 min / 10 s, Perth watermark)
  ~/tools/kyutai/.venv/bin/python   scripts/voice_ext.py kyutai      out.wav '["line 1"]' [voice]     (Pocket TTS, MIT code / CC BY 4.0 voices, seconds)
Writes one 24 kHz mono wav with 0.3 s (0.42 s after '?') pauses. growth_reel.voice_local() calls this and falls back on any failure."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

engine, out, lines = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
SR, parts = 24000, []
if engine == "chatterbox":
    import torch
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    _ld = torch.load
    torch.load = lambda *a, **k: _ld(*a, **{**k, "map_location": torch.device(dev)})
    m = ChatterboxTTS.from_pretrained(device=dev)
    for line in lines:
        w = ta.functional.resample(m.generate(line, exaggeration=0.5, cfg_weight=0.4).cpu(), m.sr, SR)
        parts.append(w.squeeze(0).numpy())
elif engine == "kyutai":
    voice = sys.argv[4] if len(sys.argv) > 4 else "marius"
    exe = Path(sys.executable).parent / "pocket-tts"
    for line in lines:
        with tempfile.TemporaryDirectory() as d:
            f = f"{d}/l.wav"
            subprocess.run([str(exe), "generate", "-q", "--voice", voice, "--text", line, "--output-path", f], check=True)
            s, sr = sf.read(f, dtype="float32")
            if sr != SR:
                import torch
                import torchaudio as ta
                s = ta.functional.resample(torch.from_numpy(s), sr, SR).numpy()
            parts.append(s if s.ndim == 1 else s.mean(1))
else:
    sys.exit(f"unknown engine {engine}")
out_parts = []
for line, s in zip(lines, parts):
    out_parts += [s, np.zeros(int(SR * (0.42 if line.rstrip().endswith("?") else 0.3)), dtype="float32")]
sf.write(out, np.concatenate(out_parts), SR)
