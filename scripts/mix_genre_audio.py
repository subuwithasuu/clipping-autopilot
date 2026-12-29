"""Mix a low-volume, speech-ducked royalty-free music bed by campaign genre for Instagram Reels.

Never alters `original_only` campaigns (psyopanime, pokemon). Output is written alongside the
original MP4 as `<stem>_ig.mp4` so the clean/original master remains untouched for YouTube Studio.
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUSIC = ROOT / "assets" / "music"

GENRE_TRACKS = {
    "boxabl": MUSIC / "upbeat_corporate.mp3",
    "parrot": MUSIC / "mera_downtempo.mp3",
    "harley": MUSIC / "hiphop2.mp3",
}


def mix_ig_audio(src_mp4: Path, campaign: str, out_mp4: Path) -> Path:
    """Sidechain-duck the genre track under speech so main audio stays dominant."""
    track = GENRE_TRACKS.get(campaign)
    if not track or not track.exists():
        return src_mp4

    cmd = [
        "ffmpeg", "-y",
        "-i", str(src_mp4),
        "-stream_loop", "-1", "-i", str(track),
        "-filter_complex",
        "[1:a]volume=0.14[bg];"
        "[0:a]asplit=2[main][sc];"
        "[bg][sc]sidechaincompress=threshold=0.03:ratio=8:attack=25:release=300[bgd];"
        "[main][bgd]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=11[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out_mp4


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", required=True)
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = mix_ig_audio(args.src, args.campaign, args.out)
    print(f"IG_AUDIO_READY: {res}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
