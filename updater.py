"""Background updates for Glassify.

A small JSON manifest is checked over HTTPS:
    {"version": "1.0.1", "url": "https://.../Glassify-Setup-1.0.1.exe", "sha256": "<hex>",
     "notes": {"en": "...", "fa": "..."}}
A newer installer is downloaded quietly, its SHA-256 is checked against the manifest, and only then the
user is told it is ready. Installing runs the setup silently; it closes and reopens Glassify by itself.
"""
import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.request

DEFAULT_MANIFEST = "https://github.com/mrcaeed/glassify/releases/latest/download/latest.json"
CHECK_EVERY = 6 * 3600


def _ver(v):
    try:
        return tuple(int(x) for x in str(v).split(".")[:4])
    except ValueError:
        return (0,)


class Updater:
    def __init__(self, data_dir, current, manifest_url=None, on_ready=None, log=print):
        self.dir = os.path.join(data_dir, "updates")
        os.makedirs(self.dir, exist_ok=True)
        self.current = current
        self.url = manifest_url or DEFAULT_MANIFEST
        self.on_ready = on_ready
        self.log = log
        self.ready = None          # {"version", "path", "notes"} once a verified installer is on disk
        self.last = {"state": "idle"}
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    def start(self, enabled=lambda: True):
        def loop():
            time.sleep(30)                      # let Windows finish signing in first
            while True:
                if enabled():
                    self.check()
                time.sleep(CHECK_EVERY)
        threading.Thread(target=loop, daemon=True).start()

    def check(self):
        """Look for a newer version and download it in the background. Returns a status dict."""
        if not self._lock.acquire(blocking=False):
            return {"state": "busy"}
        try:
            req = urllib.request.Request(self.url, headers={"User-Agent": "Glassify/" + self.current})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    m = json.loads(r.read(65536).decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code == 404:                            # nothing newer has been published: this version is the latest
                    self.last = {"state": "latest", "version": self.current, "at": time.time()}
                    return self.last
                raise
            ver, url, sha = str(m.get("version", "")), str(m.get("url", "")), str(m.get("sha256", "")).lower()
            if _ver(ver) <= _ver(self.current):
                self.last = {"state": "latest", "version": self.current, "at": time.time()}
                return self.last
            # https only (a test server on this same PC is allowed too, for trying updates before a release)
            if not (url.startswith("https://") or url.startswith("http://127.0.0.1:")) or len(sha) != 64:
                self.last = {"state": "error", "error": "bad manifest"}
                return self.last
            path = os.path.join(self.dir, "Glassify-Setup-%s.exe" % ver)
            if not (os.path.exists(path) and self._sha(path) == sha):
                self.last = {"state": "downloading", "version": ver}
                tmp = path + ".%s.part" % os.urandom(6).hex()
                req = urllib.request.Request(url, headers={"User-Agent": "Glassify/" + self.current})
                with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
                    while True:
                        chunk = r.read(1 << 16)
                        if not chunk:
                            break
                        f.write(chunk)
                if self._sha(tmp) != sha:              # never keep a file that doesn't match the manifest
                    os.remove(tmp)
                    self.last = {"state": "error", "error": "checksum mismatch"}
                    return self.last
                os.replace(tmp, path)
            self.ready = {"version": ver, "path": path, "sha256": sha, "notes": m.get("notes") or {}}
            self.last = {"state": "ready", "version": ver, "notes": self.ready["notes"]}
            if self.on_ready:
                self.on_ready(self.ready)
            return self.last
        except Exception as e:
            self.log("update check: %s" % e)
            self.last = {"state": "offline"}
            return self.last
        finally:
            self._lock.release()

    @staticmethod
    def _sha(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    def install(self, run_elevated):
        """Run the verified installer silently. Returns True when the setup was started."""
        if not self.ready or not os.path.exists(self.ready["path"]):
            return False
        if self._sha(self.ready["path"]) != self.ready["sha256"]:   # checked again right before running it
            return False
        # the setup closes Glassify itself and opens the new version when it is done
        threading.Thread(target=run_elevated, args=(self.ready["path"], ["/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]),
                         daemon=True).start()
        return True
