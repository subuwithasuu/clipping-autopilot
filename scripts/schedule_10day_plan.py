"""Generate the 10-day 4.8h-cadence posting schedule across all 5 focus campaigns.

Cadence rules:
- New accounts (harley, psyopanime): 2/day for Days 1-3, then 5/day (every 4.8h) for Days 4-10 (41 clips/account).
- Warmed accounts (boxabl, pokemon, parrot): 5/day (every 4.8h) for Days 1-10 (50 clips/account).
- Platforms: YT + IG + FB (subset allowed per campaign).
- YouTube Audio Library genre attachment: enabled for boxabl/parrot/harley, disabled for original_only (psyopanime/pokemon).
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "state" / "ten_day_schedule.json"

IST = timezone(timedelta(hours=5, minutes=30))

CAMPAIGN_CONFIG = {
    "boxabl": {
        "manifest": ROOT / "work" / "boxabl" / "finals" / "boxabl_manifest.json",
        "platforms": ["youtube", "instagram"],
        "accounts": ["boxabl-1", "boxabl-2"],
        "warmed": True,
        "yt_audio_genre": "cinematic dramatic beat",
        "needs_draft_preapproval": False,
    },
    "parrot": {
        "manifest": ROOT / "work" / "parrot" / "finals_50" / "parrot_manifest.json",
        "platforms": ["youtube", "instagram"],
        "accounts": ["boardroom", "startupstage", "capitalbrief", "founderpitch", "ventureclip", "pitchroom", "dealdesk"],
        "warmed": True,
        "yt_audio_genre": "dramatic tension cinematic",
        "needs_draft_preapproval": True,
        "priority_platform": "youtube",
    },
    "pokemon": {
        "manifest": ROOT / "work" / "pokemon" / "finals_extra" / "pokemon_extra_manifest.json",
        "platforms": ["youtube", "instagram"],
        "accounts": ["pokemon", "pokemon-2"],
        "warmed": True,
        "yt_audio_genre": None,
        "needs_draft_preapproval": False,
    },
    "harley": {
        "manifest": ROOT / "work" / "harley-cameron" / "finals" / "harley_manifest.json",
        "platforms": ["youtube", "instagram", "facebook"],
        "accounts": ["harley-1", "harley-2"],
        "warmed": False,
        "yt_audio_genre": "rock guitar",
        "needs_draft_preapproval": False,
    },
    "psyopanime": {
        "manifest": ROOT / "work" / "psyopanime" / "finals" / "psyopanime_manifest.json",
        "platforms": ["youtube", "instagram"],
        "accounts": ["psyop-1", "psyop-2"],
        "warmed": False,
        "yt_audio_genre": None,  # original_only per rules.yaml
        "needs_draft_preapproval": True,
    },
}


def build_schedule() -> list[dict]:
    start_day = datetime.now(IST).replace(hour=9, minute=0, second=0, microsecond=0)
    slots: list[dict] = []
    for camp, cfg in CAMPAIGN_CONFIG.items():
        mpath: Path = cfg["manifest"]
        items = json.loads(mpath.read_text()) if mpath.exists() else []
        idx = 0
        for day in range(10):
            per_day = 5 if (cfg["warmed"] or day >= 3) else 2
            step_hours = 24.0 / per_day  # 12h for 2/day, 4.8h for 5/day
            for acct in cfg["accounts"]:
                for k in range(per_day):
                    if idx >= len(items):
                        break
                    item = items[idx]
                    idx += 1
                    post_dt = start_day + timedelta(days=day, hours=k * step_hours)
                    slots.append({
                        "campaign": camp,
                        "account": acct,
                        "day": day + 1,
                        "scheduled_ist": post_dt.isoformat(),
                        "scheduled_utc": post_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "platforms": cfg["platforms"],
                        "yt_audio_genre": cfg["yt_audio_genre"],
                        "needs_draft_preapproval": cfg["needs_draft_preapproval"],
                        "clip": item,
                        "status": "scheduled",
                    })
    return slots


def main() -> int:
    slots = build_schedule()
    OUT.write_text(json.dumps(slots, indent=2))
    by_camp: dict[str, int] = {}
    for s in slots:
        by_camp[s["campaign"]] = by_camp.get(s["campaign"], 0) + 1
    print(f"SCHEDULE_WRITTEN total={len(slots)} breakdown={by_camp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
