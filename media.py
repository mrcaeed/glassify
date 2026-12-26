"""Now playing, for the music bar on Glassy's taskbar.

Reads Windows' own media session (the same one the Windows volume flyout shows): Spotify, browsers (YouTube,
SoundCloud...), Windows Media Player, VLC and every app that tells Windows what it plays. Nothing is installed and
no app is touched. Runs in one background thread with its own event loop; the taskbar only reads the last state.
"""
import asyncio
import base64
import threading

_state = {"started": False, "now": None, "loop": None, "wake": None, "cmds": []}
_lock = threading.Lock()


def start(log=None):
    """Start the reader once (later calls do nothing)."""
    with _lock:
        if _state["started"]:
            return
        _state["started"] = True
    threading.Thread(target=_run, args=(log or (lambda m: None),), daemon=True).start()


def now():
    """{title, artist, playing, thumb, key} of what plays (or is paused) right now, or None."""
    return _state["now"]


def command(cmd):
    """"play" (play/pause), "next" or "prev": sent to the app at once."""
    if cmd not in ("play", "next", "prev") or not _state["loop"]:
        return False
    _state["cmds"].append(cmd)
    n = _state["now"]
    if n and cmd == "play":                                   # the bar shows the new state right away
        _state["now"] = dict(n, playing=not n["playing"])
    _state["loop"].call_soon_threadsafe(_state["wake"].set)
    return True


async def _thumb(ref):
    """The album picture as a data URL (once per song)."""
    if ref is None:
        return ""
    st = await ref.open_read_async()
    n = int(st.size)
    if not n or n > 6_000_000:
        return ""
    from winrt.windows.storage.streams import Buffer, InputStreamOptions
    buf = await st.read_async(Buffer(n), n, InputStreamOptions.READ_AHEAD)
    try:
        data = bytes(memoryview(buf))
    except TypeError:
        from winrt.windows.storage.streams import DataReader
        data = bytearray(buf.length)
        DataReader.from_buffer(buf).read_bytes(data)
        data = bytes(data)
    mime = st.content_type if (st.content_type or "").startswith("image/") else "image/png"
    return "data:%s;base64,%s" % (mime, base64.b64encode(data).decode())


def _run(log):
    try:
        from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as Manager
    except Exception as e:
        log("media: not available (%s)" % e)
        return

    async def main():
        _state["loop"] = asyncio.get_running_loop()
        _state["wake"] = asyncio.Event()
        mgr = await Manager.request_async()
        log("media ready")
        last, thumb, errors = None, "", 0
        while True:
            try:
                s = mgr.get_current_session()
                while _state["cmds"]:
                    c = _state["cmds"].pop(0)
                    if s:
                        if c == "play":
                            await s.try_toggle_play_pause_async()
                        elif c == "next":
                            await s.try_skip_next_async()
                        else:
                            await s.try_skip_previous_async()
                        await asyncio.sleep(0.25)                    # let the app catch up before reading it back
                if not s:
                    _state["now"] = None
                else:
                    p = await s.try_get_media_properties_async()
                    status = int(s.get_playback_info().playback_status)      # 4 playing, 5 paused
                    key = "%s|%s|%s" % (s.source_app_user_model_id, p.title, p.artist)
                    if key != last:
                        last = key
                        try:
                            thumb = await _thumb(p.thumbnail)
                        except Exception as e:
                            thumb = ""
                            log("media thumb: %s" % e)
                    if p.title and status in (4, 5):
                        _state["now"] = {"title": p.title, "artist": p.artist or p.album_title or "", "playing": status == 4,
                                         "thumb": thumb, "key": key}
                    else:
                        _state["now"] = None
                errors = 0
            except Exception as e:
                errors += 1
                if errors in (1, 20):
                    log("media: %s" % e)
            _state["wake"].clear()
            try:
                await asyncio.wait_for(_state["wake"].wait(), 1.0 if not _state["cmds"] else 0.05)
            except asyncio.TimeoutError:
                pass

    try:
        asyncio.run(main())
    except Exception as e:
        log("media stopped: %s" % e)
