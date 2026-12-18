"""Sound design for finished clips: synthesized (so royalty-free) whooshes on cuts + a soft music bed.

Rivals all have a beat and SFX on hits (docs/competitor-benchmark.md gap 3); our clips were voice only.
add_sound(mp4, rules) mixes under the voice in place. Only when the campaign rules say music.mode == royalty_free.
Everything is generated with numpy: no downloads, no licence. Cut times come from ffmpeg scene detection on the clip itself.

  python pipeline/sound.py IN.mp4 OUT.mp4 [--force]      (test)
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000


def whoosh(dur=0.35) -> np.ndarray:
    n = int(SR * dur)
    rng = np.random.default_rng(7)
    x = rng.standard_normal(n)
    k = np.cumsum(np.hanning(2001)); k /= k[-1]
    sweep = np.convolve(x, np.diff(np.concatenate([[0], k])), mode="same")   # low-passed noise
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    return (x * 0.5 + sweep * 3) * env * np.linspace(0.6, 1, n)


def free_whoosh() -> np.ndarray | None:
    """A cached CC0 whoosh from Openverse (scripts/openverse_sfx.py, licence logged in state/sound_sources.json), else None -> synthesized whoosh."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
        import openverse_sfx
        f = openverse_sfx.cached("whoosh")
        if not f:
            return None
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-t", "1.2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
        return x / max(1e-6, np.abs(x).max()) * 0.8 if len(x) > SR // 20 else None
    except Exception:  # noqa: BLE001 - any trouble: fall back to the synthesized whoosh
        return None


def pop(freq=520.0, dur=0.12) -> np.ndarray:
    t = np.arange(int(SR * dur)) / SR
    return np.sin(2 * np.pi * (freq + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 35)


def music(dur: float, bpm=92) -> np.ndarray:
    """Soft minor pad + muted pulse. Deterministic."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in (110.0, 130.81, 164.81):                        # A minor triad, low
        out += np.sin(2 * np.pi * f * t) * 0.18 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.2 * t))
    beat = 60.0 / bpm
    pulse = np.exp(-((t % beat) * 14)) * np.sin(2 * np.pi * 55 * t)
    return out + pulse * 0.35


def cuts(mp4: str) -> list[float]:
    r = subprocess.run(["ffmpeg", "-i", mp4, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def duration(mp4: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


# bed volume, whoosh volume, opening pop volume. Learned per campaign from views (scripts/learn.py -> state/sound_weights.json)
PROFILES = {"bed_soft": (0.09, 0.18, 0.15), "sfx_only": (0.0, 0.22, 0.15), "punchy": (0.06, 0.32, 0.25)}


def add_sound(src: str, dst: str, profile: str = "bed_soft") -> None:
    bed, wh, pp = PROFILES.get(profile, PROFILES["bed_soft"])
    dur = duration(src)
    buf = np.zeros(int(SR * dur) + SR)
    m = music(dur)
    buf[:len(m)] += m * bed                                   # bed well under the voice
    w = free_whoosh()
    w = whoosh() if w is None else w
    for t in cuts(src):
        i = int(t * SR)
        buf[i:i + len(w)] += w[:len(buf) - i] * wh
    p = pop()
    buf[: len(p)] += p * pp                                  # tiny pop on the very first frame
    buf = np.clip(buf[: int(SR * dur)], -1, 1)
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "fx.wav"
        with wave.open(str(wav), "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
            f.writeframes((buf * 32767).astype(np.int16).tobytes())
        tmp = Path(d) / "o.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", str(wav), "-filter_complex",
                        "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(tmp)], check=True)
        Path(dst).write_bytes(tmp.read_bytes())


def mix_growth(mp4: str, music_file: str, gain: float, seg_starts: list, key_times: list) -> bool:
    """Growth reel audio (voice-led, owner 2026-12-18): whoosh on every layout change, pop on every number/key word, music bed
    DUCKED under the voice (sidechain), then -14 LUFS. In place. False on any failure (caller falls back to the flat bed)."""
    try:
        dur = duration(mp4)
        buf = np.zeros(int(SR * dur) + SR)
        w = free_whoosh()
        w = whoosh() if w is None else w
        for t in seg_starts:
            i = int(t * SR)
            if 0 < i < len(buf) - len(w):
                buf[i:i + len(w)] += w * 0.22
        p = pop()
        for t in key_times:
            i = int(t * SR)
            if 0 <= i < len(buf) - len(p):
                buf[i:i + len(p)] += p * 0.18
        buf = np.clip(buf[: int(SR * dur)], -1, 1)
        with tempfile.TemporaryDirectory() as d:
            wav, tmp = Path(d) / "fx.wav", Path(d) / "o.mp4"
            with wave.open(str(wav), "wb") as f:
                f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
                f.writeframes((buf * 32767).astype(np.int16).tobytes())
            fc = (f"[0:a]asplit=2[v1][v2];[2:a]volume={gain},afade=t=in:d=1[m];[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
                  "[v2][md][1:a]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14[a]")
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-i", str(wav), "-stream_loop", "-1", "-i", music_file, "-filter_complex", fc,
                                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(tmp)], capture_output=True, text=True)
            if r.returncode:
                print("mix_growth failed:", r.stderr[-150:]); return False
            Path(mp4).write_bytes(tmp.read_bytes())
        return True
    except Exception as e:  # noqa: BLE001
        print("mix_growth error:", str(e)[:120]); return False


if __name__ == "__main__":
    add_sound(sys.argv[1], sys.argv[2])
    print("ok")
