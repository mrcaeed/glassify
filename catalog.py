"""Content updates without a new Glassify version.

New taskbar designs and photo categories are published in a small catalog (catalog.json + designs.css) on GitHub.
Glassify checks it once a day and keeps a copy, so new designs appear without installing anything.

Safety: the catalog may only add CSS (no scripts). The CSS is checked before use: no @import, no external url(),
no expressions, and a size limit. Anything that fails the check is ignored and the last good copy is kept.
"""
import json
import os
import re
import time
import urllib.request

DATA = os.path.join(os.environ["LOCALAPPDATA"], "Glassify", "catalog")
BASE = "https://raw.githubusercontent.com/mrcaeed/glassify/main/catalog/"
MAX_CSS = 400_000


def _get(url, limit):
    req = urllib.request.Request(url, headers={"User-Agent": "Glassy catalog (https://github.com/mrcaeed/glassify)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("too large")
    return data.decode("utf-8")


def safe_css(css):
    low = css.lower()
    if len(css) > MAX_CSS or "@import" in low or "expression(" in low or "javascript:" in low or "<" in css:
        return False
    for u in re.findall(r"url\(\s*['\"]?([^'\")]+)", css, re.I):
        if not u.strip().lower().startswith("data:image/"):
            return False
    return True


def refresh(base=BASE, force=False):
    """Fetch the catalog if the copy is older than a day. Returns True when something new was saved."""
    os.makedirs(DATA, exist_ok=True)
    stamp = os.path.join(DATA, "checked")
    if not force and os.path.exists(stamp) and time.time() - os.path.getmtime(stamp) < 86400:
        return False
    open(stamp, "w").close()
    try:
        cat = json.loads(_get(base + "catalog.json", 200_000))
        designs = [[str(k)[:40], str(n)[:40]] for k, n in cat.get("designs", []) if re.fullmatch(r"[a-z0-9-]{2,40}", str(k))]
        css = _get(base + "designs.css", MAX_CSS) if designs else ""
        if css and not safe_css(css):
            return False
        cats = {str(k)[:30]: str(v)[:120] for k, v in (cat.get("photoCategories") or {}).items()
                if re.fullmatch(r"(Category:Featured_pictures_of_[A-Za-z_]+|search:[a-z ]+)", str(v))}
        cams = [{"id": c["id"], "name": str(c.get("name", ""))[:80], "country": str(c.get("country", "other"))[:5].lower(),
                 "tags": [str(x)[:20] for x in (c.get("tags") or [])][:6]}
                for c in (cat.get("cams") or []) if re.fullmatch(r"[\w-]{11}", str(c.get("id", "")))]
        # news for all users: short text only (shown as a notification and a banner), no links to run, no HTML
        msgs = []
        for m in (cat.get("messages") or [])[:10]:
            if not re.fullmatch(r"[\w-]{1,40}", str(m.get("id", ""))):
                continue
            clean = lambda d: {str(k)[:5]: re.sub(r"<[^>]*>", "", str(v))[:400] for k, v in (d or {}).items()} if isinstance(d, dict) else {"en": re.sub(r"<[^>]*>", "", str(d or ""))[:400]}
            link = str(m.get("link", ""))
            msgs.append({"id": m["id"], "title": clean(m.get("title")), "text": clean(m.get("text")),
                         "link": link if re.fullmatch(r"https://[\w./?=&%#-]{1,200}", link) else ""})
        for name, text in (("designs.css", css), ("catalog.json", json.dumps({"version": cat.get("version", 0), "designs": designs, "photoCategories": cats, "cams": cams, "messages": msgs}))):
            tmp = os.path.join(DATA, name + ".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(tmp, os.path.join(DATA, name))
        return True
    except Exception:
        return False


def load():
    """The last good catalog: {"designs": [[key, name]], "css": "...", "photoCategories": {...}}."""
    try:
        with open(os.path.join(DATA, "catalog.json"), encoding="utf-8") as f:
            cat = json.load(f)
        with open(os.path.join(DATA, "designs.css"), encoding="utf-8") as f:
            css = f.read()
        if not safe_css(css):
            css, cat["designs"] = "", []
        cat["css"] = css
        return cat
    except Exception:
        return {"designs": [], "css": "", "photoCategories": {}}
