"""Enqueue all pre-approval campaign clips (Psyopanime + Parrot) into state/draft_queue.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DQ_PATH = ROOT / "state" / "draft_queue.json"


def main() -> int:
    dq = json.loads(DQ_PATH.read_text()) if DQ_PATH.exists() else []
    seen = {x["id"] for x in dq}
    added = 0

    # 1. Psyopanime (80 clips across 90sovaarchive & retroanimedispatchhq)
    psy_manifest = ROOT / "work" / "psyopanime" / "finals" / "psyopanime_manifest.json"
    if psy_manifest.exists():
        items = json.loads(psy_manifest.read_text())
        accts = ["90sovaarchive", "retroanimedispatchhq"]
        for idx, it in enumerate(items):
            if it["id"] in seen:
                continue
            rel = str(Path(it["file"]).relative_to(ROOT))
            dq.append({
                "id": it["id"],
                "campaign": "psyopanime",
                "file": rel,
                "caption": it["caption"],
                "hook": it["hook"],
                "pages": [accts[idx % 2]],
                "created": "2026-12-29T18:00+00:00",
                "status": "ready",
            })
            seen.add(it["id"])
            added += 1

    # 2. Parrot / Shark Tank (43 clips, prioritizing YouTube across all 7 channels)
    par_manifest = ROOT / "work" / "parrot" / "finals_50" / "parrot_manifest.json"
    if par_manifest.exists():
        items = json.loads(par_manifest.read_text())
        yt_pages = [
            "pitchroomdaily-d7h",
            "dealdeskdaily-w9c",
            "founderpitchdaily",
            "startupstagedaily",
            "boardroomdailyhq",
            "ventureclipdaily",
            "capitalbriefdailyhq",
        ]
        for idx, it in enumerate(items):
            if it["id"] in seen:
                continue
            rel = str(Path(it["file"]).relative_to(ROOT))
            dq.append({
                "id": it["id"],
                "campaign": "parrot-finance",
                "file": rel,
                "caption": it["caption_yt"],
                "hook": it["hook"],
                "pages": [yt_pages[idx % len(yt_pages)]],
                "priority_platform": "youtube",
                "created": "2026-12-29T18:00+00:00",
                "status": "ready",
            })
            seen.add(it["id"])
            added += 1

    DQ_PATH.write_text(json.dumps(dq, indent=1))
    print(f"ENQUEUED_DRAFTS added={added} total_queue={len(dq)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
