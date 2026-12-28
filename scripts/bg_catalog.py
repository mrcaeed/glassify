"""Build step: fetch the first pages of every background category from Wikimedia Commons and keep them in
ui/data/commons, so Glassy shows them at once even where Commons is slow or hard to reach."""
import os
import sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["GLASSY_BUNDLE_CACHE"] = os.path.join(root, "ui", "data", "commons")
sys.path.insert(0, root)
import app  # noqa: E402

a = app.Api()
n = 0
for key in a._VID_CATS:
    r = a.bg_videos(key, "")
    n += len(r.get("items", []))
    if r.get("cont"):
        a.bg_videos(key, r["cont"])                 # the second page too
    print("video", key, len(r.get("items", [])), r.get("error", ""))
for cat in a._BG_CATS:
    r = a.bg_photos(cat, "")
    n += len(r.get("items", []))
    print("photo", cat, len(r.get("items", [])), r.get("error", ""))
print("bundled", len(os.listdir(os.environ["GLASSY_BUNDLE_CACHE"])), "answers,", n, "items")
