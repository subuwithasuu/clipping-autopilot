"""Gate a reel before posting: does it move in the first 0.5 s, and is any stretch near-still? Not a view predictor.

Usage: python3 scripts/hook_check.py a.mp4 [b.mp4 ...]
"""
import subprocess
import sys

W, H, FPS = 54, 96, 10
MOVE = 3.0       # mean pixel change (0-255) between frames below this counts as still; calibrated on our near-still posts
MAX_STILL = 1.5  # seconds


def motion(diffs):
    """(mean change in first 0.5 s, longest still stretch in s) from per-frame differences."""
    head = diffs[: FPS // 2]
    longest = run = 0
    for d in diffs:
        run = run + 1 if d < MOVE else 0
        longest = max(longest, run)
    return (sum(head) / len(head) if head else 0.0), longest / FPS


def diffs_of(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    n = W * H
    frames = [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)]
    return [sum(abs(a - b) for a, b in zip(x, y)) / n for x, y in zip(frames, frames[1:])]


if __name__ == "__main__":
    assert motion([0.0] * 30) == (0.0, 3.0) and motion([9.0] * 30) == (9.0, 0.0)
    for p in sys.argv[1:]:
        head, still = motion(diffs_of(p))
        ok = head >= MOVE and still <= MAX_STILL
        print(f"{'PASS' if ok else 'FAIL'}  first0.5s={head:5.1f}  longest_still={still:4.1f}s  {p.split('/')[-1]}")
