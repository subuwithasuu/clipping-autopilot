"""The owner joins a campaign, the rest happens without the Mac (scripts/new_campaign.py, recipe_director.next_campaign, sources.brand_films). No network, no model. Run: python tests/test_new_campaign.py"""
import json
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE / "scripts"), str(HERE / "pipeline")]
import new_campaign as N  # noqa: E402
import recipe_director as D  # noqa: E402
import sources  # noqa: E402

T = Path(tempfile.mkdtemp())
for d in ("config", "state/new_campaigns", "state/shots", "campaigns/_template", "campaigns/old"):
    (T / d).mkdir(parents=True)
(T / "campaigns/_template/posted.csv").write_text("clip_id\n")
shutil.copy(HERE / "config" / "channels.yaml", T / "config"); shutil.copy(HERE / "config" / "format_study.yaml", T / "config")
CH = """# keep me
per_day: 3
youtube:
  full: {key: a.json, campaigns: [old]}
  asleep: {key: a.json, weak: true, campaigns: []}
  nokey: {key: a.json, new: true, campaigns: []}
  one: {key: a.json, campaigns: []}      # a note
  two: {key: a.json, campaigns: []}
  three: {key: a.json, campaigns: []}
meta_page: {campaigns: [old]}
instagram:
  other: {campaigns: []}              # a second note
  one: {campaigns: []}
  full: {campaigns: [old]}
"""
(T / "config/channels.yaml").write_text(CH); (T / "state/channel_keys.json").write_text(json.dumps(["full", "one", "two", "three", "asleep"]))
N.ROOT = D.ROOT = sources.ROOT = T; N.cr.ROOT = T
sources.folder = lambda u, kind="video": ["https://drive.google.com/file/d/IN-folder_1/view"] if kind == "video" else []


def page(i, **more):
    real = {"name": f"Brand {i}", "pay": {"youtube": [2.0, 4.0, 100.0], "instagram": [2.0, 4.0, 100.0]}, "budget": 1000.0, "spent": 100.0, "draft_first": False, "topics": ["business"], "rules": "Tag @brand."} | more
    (T / "state/new_campaigns" / f"{i}.json").write_text(json.dumps({"url": f"https://x/c/campaigns/{i}", "real": real, "links": ["https://drive.google.com/drive/folders/F1", "https://www.youtube.com/watch?v=abcdefghijk"]}))


refuse, films = "", ["https://www.youtube.com/watch?v=abcdefghijk"]


def ask(client, prompt, schema):
    if "refuse" in schema["properties"]:
        return {"youtube": ["brand", "house tour"], "footage": "a film", "rules": "Tag @brand: always.", "never": ["rival", "stock"], "brief": "A box.", "refuse": refuse}
    t = ("folder", "name", "creator_name", "creator_about", "authorising_text", "caption_rules", "style_notes")
    return {**{k: [] for k in schema["properties"]}, **{k: "New One" for k in t}, "folder": N.cr.re.search(r"Brand (\w+)", prompt)[0], "rate_per_1k_usd": 77, "min_seconds": 15, "max_seconds": 60, "drafts_need_preapproval": False, "face_min_share": .5, "video_list": films, "required_hashtags": None}


# 1. joined: rules, study, two channels with a key and two pages, a mail without a question
page("aaa"); assert N.todo() == ["aaa"]
made = N.main(ask, None); assert made == ["brand-aaa"] and N.todo() == [], made
r = yaml.safe_load((T / "campaigns/brand-aaa/rules.yaml").read_text()); assert r["clip"]["required_hashtags"] == [] and r["payout"]["rate_per_1k_views_usd"] == 2.0 and "status" not in r
text = (T / "config/channels.yaml").read_text(); c = yaml.safe_load(text)
assert [k for k, v in c["youtube"].items() if "brand-aaa" in v["campaigns"]] == ["one", "two"] and [k for k, v in c["instagram"].items() if "brand-aaa" in v["campaigns"]] == ["other", "one"], text
assert text.replace("[brand-aaa]", "[]") == CH                                            # nothing else changed, every comment is still there
s = yaml.safe_load((T / "config/format_study.yaml").read_text())["brand-aaa"]; assert s["youtube"][0] == "brand" and D.re.search(s["never"], "a RIVAL house", D.re.I) and not D.re.search(s["never"], "arrival", D.re.I)
mail = (T / "work/joined/brand-aaa.md").read_text(); assert mail.startswith("You joined Brand aaa. It runs by itself now\n") and "one, two" in mail and "see every reel first" not in mail, mail
assert "as soon as they have their key from Meta" in mail, mail                      # never promise a post on a page that cannot post yet
(T / "state/ig_keys.json").write_text('["other", "one"]'); assert "key from Meta" not in N.mail("brand-aaa", {"name": "B"}, r, {"youtube": ["one"], "instagram": ["other", "one"]})
print("ok  a joined campaign is set up completely")

# 2. one channel left, a brand that wants to see everything first
page("bbb", draft_first=True, bio_link="https://brand.example/x"); N.main(ask, None); mail = (T / "work/joined/brand-bbb.md").read_text()
assert "I need your help with a few things" in mail.split("\n")[0] and "brand.example/x" in mail and "see every reel first" in mail and "three" in mail and "make 1 more YouTube channel" in mail and yaml.safe_load((T / "config/channels.yaml").read_text())["instagram"]["full"]["campaigns"] == ["old"], mail
print("ok  missing channels are said in the mail")

# 3. nothing for adults, no gambling: no channel, no reels
refuse = "gambling"; before = (T / "config/channels.yaml").read_text(); page("ccc"); assert N.main(ask, None) == []
assert yaml.safe_load((T / "campaigns/brand-ccc/rules.yaml").read_text())["status"] == "paused" and (T / "config/channels.yaml").read_text() == before and "not started" in (T / "work/joined/brand-ccc.md").read_text()
refuse = ""; page("ddd", topics=["casino"]); assert N.main(ask, None) == []
print("ok  gambling and adult campaigns are not started")

# 4. only YouTube films: set up, but the mail says what is missing. A model without an answer: the campaign waits for the next hour
keep, sources.folder = sources.folder, lambda u, kind="video": []; page("eee"); N.main(ask, None); sources.folder = keep; assert "Google Drive link" in (T / "work/joined/brand-eee.md").read_text()
page("fff"); assert N.main(lambda *a: None, None) == [] and N.todo() == ["fff"] and not (T / "campaigns/brand-fff").exists(); (T / "state/new_campaigns/fff.json").unlink()
print("ok  no film, no answer: nothing is lost")

# 5. the films a brand shares by link
assert sources.brand_films("brand-aaa") == {"IN-folder_1": "https://drive.google.com/file/d/IN-folder_1/view"}, sources.brand_films("brand-aaa")

r["sources"] = {"video_list": ["https://www.dropbox.com/scl/fo/abc/folder?rlkey=1", "https://www.dropbox.com/scl/fi/xyz9/one.mp4?rlkey=2"]}; (T / "campaigns/brand-aaa/rules.yaml").write_text(yaml.safe_dump(r)); assert list(sources.brand_films("brand-aaa")) == ["xyz9"]      # a folder there cannot be opened, a single film can

# 6. which campaign GitHub makes reels for
now = datetime(2027, 1, 2, 9, tzinfo=timezone.utc); q = T / "state/post_queue.json"; q.write_text("[]"); (T / "state/draft_queue.json").write_text("[]")
(T / "config/channels.yaml").write_text("per_day: 3\nyoutube:\n  a: {campaigns: [brand-aaa]}\n  b: {campaigns: [brand-bbb]}\n  c: {campaigns: [hand]}\n"); (T / "config/format_study.yaml").write_text("brand-aaa: {youtube: []}\nbrand-bbb: {youtube: []}\nhand: {youtube: [], cloud: false}\nnochannel: {youtube: []}\n")
q.write_text(json.dumps([{"campaign": "brand-aaa", "youtube": "ready"}] * 2)); assert D.next_campaign(now) == "brand-bbb"                                      # the emptier line first
(T / "state/reel_tries.json").write_text(json.dumps({"brand-bbb": "2027-01-02T08:01:00+00:00"})); assert D.next_campaign(now) == "brand-aaa"                       # once per day of the free models
(T / "state/reel_tries.json").write_text(json.dumps({"brand-bbb": "2027-01-02T07:59:00+00:00"})); assert D.next_campaign(now) == "brand-bbb"                       # that was yesterday's
q.write_text(json.dumps([{"campaign": "brand-aaa", "youtube": "ready"}] * 18)); (T / "state/draft_queue.json").write_text(json.dumps([{"campaign": "brand-bbb", "status": "draft_pending"}] * 18)); assert D.next_campaign(now) == ""
q.write_text("[]"); (T / "state/draft_queue.json").write_text("[]"); (T / "state/reel_tries.json").write_text(json.dumps({"brand-aaa": "2027-01-02T08:01:00+00:00", "brand-bbb": "2027-01-02T08:01:00+00:00", "brand-bbb empty": "2027-01-02T08:30:00+00:00"}))
assert D.next_campaign(now) == "" and D.next_campaign(now.replace(hour=11, minute=31)) == "brand-bbb"                                                                 # no reel came out (the free models were busy or used up): again after three hours, not only tomorrow
print("ok  the emptiest line gets new reels, once a day")
shutil.rmtree(T)
