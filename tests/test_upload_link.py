"""YouTube Studio may reload itself right after "Done". The video is public by then: its link must come back at once, or the 30 minutes for Content Rewards run out."""
import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import youtube_upload as Y

LINK = "https://youtube.com/shorts/abcdefghijk"


def page(done_fails: bool):
    p, parts = MagicMock(), {}
    p.url = f"https://studio.youtube.com/channel/{Y.CHANNEL}"
    p.get_by_text.return_value.count.return_value = 0
    p.content.return_value = "<html></html>"

    def part(sel, **_):
        m = parts.setdefault(sel, MagicMock()); m.first = m; m.count.return_value = 1
        m.get_attribute.return_value = "https://youtu.be/abcdefghijk"
        if sel == "#done-button" and done_fails:
            m.click.side_effect = TimeoutError("waiting for navigation to finish")
        return m
    p.locator.side_effect = part
    return p


Y.set_file = Y.studio = Y.mark = lambda *a, **k: None
Y.on_channel = lambda _t: LINK
assert Y._upload(MagicMock(), page(False), "a.mp4", "T", "D") == LINK
assert Y._upload(MagicMock(), page(True), "a.mp4", "T", "D") == LINK
Y.on_channel = lambda _t: ""
try:
    Y._upload(MagicMock(), page(True), "a.mp4", "T", "D"); raise SystemExit("a video that is not public was reported as posted")
except RuntimeError:
    pass
print("PROVEN")
