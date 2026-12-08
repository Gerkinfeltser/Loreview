"""📜 Loreview, for SkyrimNet: serves the page plus SkyrimNet's on-disk history.

    python serve.py [SkyrimNet folder]      then open http://localhost:8791

Without a folder it finds SkyrimNet folders itself (see find_modlists, and "skyrimnet:" in config.yaml). The page picks one by name
(ml=<name>, never a path); without ml, the one SkyrimNet wrote to last, which is the game running now.

Reads, never writes (its one file of its own: your config.yaml, see user_config):
  data/SkyrimNet-*.db          one SQLite database per playthrough (the events table)
  logs/openrouter_input*.log   prompts sent to the model (SkyrimNet rotates these, so only the last few files exist)
  logs/openrouter_output*.log  the model's responses, joined to prompts by request id
  <MO2 instance>/profiles/*/saves/*.ess, Documents/My Games/Skyrim*/Saves/*.ess   the game's saves (their headers only)
"""
import contextlib
import errno
import glob
import http.server
import ipaddress
import json
import mimetypes
import os
import re
import sqlite3
import struct
import sys
import threading
import zlib
from datetime import datetime
from urllib.parse import parse_qs, quote, urlparse
from urllib.request import ProxyHandler, build_opener, urlopen

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8791
# SkyrimNet's own server, reached through /sn by the in-game page and pages opened from other devices. It listens on
# IPv4 on some PCs and on IPv6 only on others, so both are tried (the one that answered first), never through a proxy.
SN_APIS = ["http://127.0.0.1:8080", "http://[::1]:8080"]
SN_OPEN = build_opener(ProxyHandler({})).open
SN_SAID = set()  # what the window has said about reaching SkyrimNet, once each
# the read-only calls the page makes there, (path, api): the feed, the request log, and OmniSight's current scene and its picture
SN_CALLS = {("/events", "list"), ("/logs", "requests"), ("/", "recent-events"), ("/omnisight", "list"), ("/omnisight", "image")}


def sn_get(path_query):
    """GET from SkyrimNet: the address that answered last, then the other. Returns (body, content type)."""
    errs = []
    for api in list(SN_APIS):
        try:
            with SN_OPEN(api + path_query, timeout=10) as r:
                body, kind = r.read(), r.headers.get("Content-Type", "")
        except OSError as e:
            errs.append(f"{api}: {getattr(e, 'reason', e)}")
            continue
        if SN_APIS[0] != api:
            SN_APIS.remove(api)
            SN_APIS.insert(0, api)
        sn_say(f"📡 Live feed from SkyrimNet at {api}")
        return body, kind
    raise OSError("; ".join(errs))


def sn_say(text):
    if text not in SN_SAID:
        SN_SAID.add(text)
        print(f"  {paint(DIM, datetime.now().strftime('%H:%M'))}  {text}", flush=True)


def timing(q, ingame):
    """⏱ The page's first Live load, said once in the window: when its events, lines and cards were in (seconds since it
    opened), and how long the prompt log took once asked for (a few seconds after the cards). Numbers only."""
    def sec(k):
        v = q.get(k, [""])[0]
        return v if re.fullmatch(r"\d{1,4}(\.\d)?", v) else None
    steps = [f"{label} {sec(k)}s" for k, label in (("events", "events"), ("drawn", "drawn"), ("cards", "cards"), ("log", "then the prompt log took"))
             if sec(k) is not None]
    n = q.get("n", [""])[0]
    if steps:
        sn_say(f"⏱ First Live load{' in game' if ingame else ''}: " + " · ".join(steps) + (f" ({n} events)" if re.fullmatch(r"\d{1,7}", n) else ""))
    return {}


def no_cache(path):
    """Every response but a picture makes the browser check for a newer page or config.yaml on each load."""
    return not path.startswith(("/local/shot", "/local/savepic"))  # pictures keep their short cache


def host_ok(host):
    """The Host header names this PC: localhost, or with lan on any IP address. A website can't point its own name
    at 127.0.0.1 to read this server through the browser (DNS rebinding): such requests carry its name, not an IP."""
    name = host.rsplit(":", 1)[0] if host.count(":") <= 1 else host.rsplit("]", 1)[0].lstrip("[")  # drop the port
    if name.lower() in ("localhost", "127.0.0.1", "::1"):
        return True
    try:
        ipaddress.ip_address(name)
        return LAN
    except ValueError:
        return False


# The in-game page is a Magelight view: Magelight opens it from its mod folder (origin null) in its Ultralight browser.
# A website can send a null origin too (from a sandboxed frame), but not Ultralight's User-Agent: a browser lets a page
# set that header only after asking this server first (a CORS preflight), and this server never says yes. So the
# Access-Control-Allow-Origin header, which lets a page read an answer, goes only to that pair.
SEEN = set()  # browsers that asked from a page with no origin, each told once in the window


def allow_origin(origin, agent):
    return origin if (origin == "null" or origin.startswith("file:")) and "Ultralight/" in agent else None


def in_game(origin, agent):
    """A request from the in-game page: Magelight's Ultralight, from its own files. Magelight's browser may send no
    Origin at all (or a scheme of its own), so this goes by the browser and lets in anything but a web page's origin.
    It opens /sn (SkyrimNet's read-only calls); the Access-Control-Allow-Origin header still follows allow_origin()."""
    return "Ultralight/" in agent and not origin.startswith(("http:", "https:"))


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # installed: the mod, with SKSE/Plugins/Loreview/ (this) and Magelight/Loreview/
# the default settings: config.default.yaml in the mod (so your config.yaml beside it, in Data, is never the mod's), config.yaml in a copy of the repository
# loreview.bat: the in-game page remembers where it is, to show it while it isn't running (MO2 hides that from the game)
BAT = next((p for p in (os.path.join(ROOT, "loreview.bat"), os.path.join(HERE, "loreview.bat")) if os.path.isfile(p)), None)
DEFAULT_CONFIG = next((p for p in (os.path.join(HERE, n) for n in ("config.default.yaml", "config.yaml")) if os.path.isfile(p)), os.path.join(HERE, "config.yaml"))
MANIFEST = os.path.join("Magelight", "Loreview", "manifest.json")
SHIPPED = ("serve.py", "index.html", "config.yaml", "loreview.bat", "README.md", "CHANGELOG.md", "LICENSE")
PACKED = {"config.yaml": "SKSE/Plugins/Loreview/config.default.yaml", "loreview.bat": "loreview.bat"}  # the rest: SKSE/Plugins/Loreview/


def page_version():
    """The About box's version: 0.2.0, or 0.2.0-rc1."""
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
        return (re.search(r"version (\d+\.\d+\.\d+(?:-[\w.]+)?)", f.read()) or [None, "0.0.0"])[1]


# This window: colours only in a real console (not into a file or another program), and never with NO_COLOR set
FANCY = bool(getattr(sys.stdout, "isatty", lambda: False)()) and not os.environ.get("NO_COLOR")  # no stdout at all under pythonw
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")  # into a file, Windows writes cp1252: 📜 becomes ?, instead of stopping serve.py
GOLD, DIM, LINK, WARN = "1;38;2;217;169;58", "2", "4;38;2;143;176;214", "33"


def paint(code, text):
    return f"\x1b[{code}m{text}\x1b[0m" if FANCY else text


def package(out_dir=None):
    """dist/Loreview-<version>.zip (or in out_dir), one mod for MO2 or Vortex: Magelight/Loreview/ is the in-game view (F7),
    SKSE/Plugins/Loreview/ the viewer (this script, the page, config.default.yaml), where SkyrimNet and
    other mods keep theirs, and loreview.bat at the top to start it. MO2 takes a mod with an SKSE folder as valid."""
    import zipfile
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
        page = f.read()
    version = page_version()
    # Magelight reads a manifest's version as numbers only: 0.2.0, not 0.2.0-rc1
    manifest = {"modId": "Loreview", "name": "Loreview", "version": version.split("-")[0], "minHost": "1.9.0", "network": "loopback",
                "views": {"viewer": {"path": "views/viewer/index.html", "layer": "panel", "fullscreen": True, "hotkey": "F7", "hotkeyPause": True,  # F7 pauses the game
                                     # Magelight 1.11.0+: a row in its mod list (Page Up), with icon.png (128 px); older hosts log and ignore it
                                     "launcher": {"title": "Loreview", "icon": "icon.png"}}}}
    out = os.path.join(out_dir or os.path.join(HERE, "dist"), f"Loreview-{version}.zip")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Magelight/Loreview/manifest.json", json.dumps(manifest, indent=2))
        z.writestr("Magelight/Loreview/views/viewer/index.html", page)
        z.write(os.path.join(HERE, "icon.png"), "Magelight/Loreview/icon.png")  # the mod list's icon (launcher)
        for name in SHIPPED:
            z.write(os.path.join(HERE, name), PACKED.get(name, "SKSE/Plugins/Loreview/" + name))
    return out


def user_config(sn):
    """Your config.yaml: SKSE/Plugins/Loreview/config.yaml beside SkyrimNet's own folder, so in MO2's overwrite (or
    the game's Data folder), where SkyrimNet and other mods keep their settings. Updating the mod leaves it alone."""
    return os.path.join(os.path.dirname(os.path.normpath(sn)), "Loreview", "config.yaml")


CONFIG = None  # your config.yaml once the SkyrimNet being played is known; until then and without one, the default


def config_text():
    for p in (CONFIG, DEFAULT_CONFIG):
        try:
            with open(p, encoding="utf-8") as f:
                return f.read()
        except (OSError, TypeError):
            pass
    return ""


def ingame_hotkey():
    """For ☰: the in-game view's hotkey, from the manifest the game sees. A copy in overwrite (or Data) wins over the mod's."""
    base = os.path.dirname(os.path.dirname(os.path.dirname(folder()))) if MODLISTS else None
    over = os.path.join(base, MANIFEST) if base else None
    # then this copy's own, then (MO2, for a copy that isn't the installed one: this repository, say) the mods beside overwrite
    # ponytail: the newest manifest, not the profile's enabled mod; read modlist.txt if a disabled copy ever wins
    mods = sorted(glob.glob(os.path.join(os.path.dirname(base), "mods", "*", MANIFEST)), key=os.path.getmtime, reverse=True) \
        if base and os.path.basename(base).lower() == "overwrite" else []
    for p in (over, os.path.join(ROOT, MANIFEST), *mods):
        try:
            with open(p, encoding="utf-8") as f:
                m = json.load(f)
        except (OSError, TypeError, ValueError):
            continue
        try:
            key = m["views"]["viewer"]["hotkey"]
        except (KeyError, TypeError):
            key = None  # installed, but no key set
        return {"hotkey": key, "manifest": p, "copy": over}
    return {"hotkey": None}  # no in-game view installed (a copy of the repository, say)


def config_list(text, key):
    """The "- 'value'" lines under "key:" in config.yaml."""
    m = re.search(rf"^{key}:[ \t]*(?:#.*)?\n((?:[ \t]+-.*\n?|[ \t]*(?:#.*)?\n)*)", text, re.M)
    items = re.findall(r"^[ \t]+-[ \t]*(.+?)[ \t]*$", m.group(1), re.M) if m else []
    out = []
    for v in items:  # 'single' ('' is a quote), "double", or plain; a " # note" after it is a comment
        q = re.match(r"'((?:[^']|'')*)'|\"([^\"]*)\"", v)
        out.append(q.group(1).replace("''", "'") if q and q.group(1) is not None else q.group(2) if q else re.sub(r"\s+#.*$", "", v))
    return out


def mo2_overwrite(ini):
    """An MO2 instance's overwrite folder, from its ModOrganizer.ini: overwrite_directory, else <instance>/overwrite."""
    try:
        with open(ini, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    def get(key):
        m = re.search(rf"^{key}=(.*)$", text, re.M)
        if not m:
            return None
        v = m.group(1).strip()
        if v.startswith("@ByteArray(") and v.endswith(")"):
            v = v[11:-1].replace("\\\\", "\\")
        return v or None
    base = get("base_directory") or os.path.dirname(ini)
    return os.path.normpath((get("overwrite_directory") or "%BASE_DIR%/overwrite").replace("%BASE_DIR%", base))


def game_folders():
    """Skyrim SE and VR install folders, for SkyrimNet written straight into Data (Vortex, manual installs)."""
    try:
        import winreg
    except ImportError:
        return []
    out = []
    for game in ("Skyrim Special Edition", "Skyrim VR"):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Bethesda Softworks\{game}") as k:
                out.append(os.path.join(winreg.QueryValueEx(k, "installed path")[0], "Data"))
        except OSError:
            pass
    return out


def folder_name(p):
    """<instance>/overwrite/SKSE/Plugins/SkyrimNet -> instance, <game>/Data/… -> game, <mod>/SKSE/Plugins/SkyrimNet -> mod."""
    parts = os.path.normpath(p).split(os.sep)
    if len(parts) >= 5 and [x.lower() for x in parts[-3:]] == ["skse", "plugins", "skyrimnet"]:
        return parts[-5] if parts[-4].lower() in ("overwrite", "data") else parts[-4]
    return os.path.basename(os.path.dirname(p)) or p


def fixed_drives():
    """Local fixed drives: a network, removable or CD drive can stall a glob."""
    try:
        from ctypes import windll
    except ImportError:
        return []
    return [d for d in "CDEFGHIJKLMNOPQRSTUVWXYZ" if windll.kernel32.GetDriveTypeW(f"{d}:\\") == 3]  # DRIVE_FIXED


def modlist_names(paths):
    """{name: path}, names from folder_name. A name several folders share gets each one's parent folder added
    ("ADT (Modlists)"), or the whole path if that clashes too, so a name never moves to another folder as modlists come and go."""
    def parent(p, name):
        parts = p.split(os.sep)
        i = max((i for i, x in enumerate(parts) if x == name), default=0)
        return f"{name} ({parts[i - 1]})" if i > 0 else f"{name} ({p})"
    names = [folder_name(p) for p in paths]
    names = [parent(p, n) if names.count(n) > 1 else n for p, n in zip(paths, names)]
    names = [f"{folder_name(p)} ({p})" if names.count(n) > 1 else n for p, n in zip(paths, names)]
    return dict(zip(names, paths))


def find_modlists():
    """{modlist name: SkyrimNet folder}. Looked up once at start: restart to see a new modlist.
    A folder given on the command line is the only one. Otherwise, in this order: config.yaml "skyrimnet:" folders,
    MO2 instances (a ModOrganizer.ini up to two folders deep on any drive, or a global instance), the game's Data folder."""
    arg = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
    if arg:
        found = [arg]
    else:
        drives = fixed_drives()
        inis = [p for d in drives
                for p in glob.glob(f"{d}:/*/ModOrganizer.ini") + glob.glob(f"{d}:/*/*/ModOrganizer.ini")]
        inis += glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "ModOrganizer", "*", "ModOrganizer.ini"))
        found = config_list(config_text(), "skyrimnet")
        found += [os.path.join(o, "SKSE", "Plugins", "SkyrimNet") for o in (mo2_overwrite(i) for i in inis) if o]
        found += [os.path.join(g, "SKSE", "Plugins", "SkyrimNet") for g in game_folders()]
        found += [p for d in drives for p in glob.glob(f"{d}:/Modlists/*/overwrite/SKSE/Plugins/SkyrimNet")]  # no readable ModOrganizer.ini
    paths, seen = [], set()
    for p in found:
        p = os.path.normpath(p)
        if os.path.normcase(p) in seen or not os.path.isdir(os.path.join(p, "data")):
            continue
        seen.add(os.path.normcase(p))
        paths.append(p)
    return modlist_names(paths)


MODLISTS = find_modlists()


def newest_db_time(sn):
    return max((os.path.getmtime(p) for p in glob.glob(os.path.join(sn, "data", "SkyrimNet-*.db"))), default=0)


def live_ml():
    """The modlist SkyrimNet wrote to last: the one being played, or played most recently."""
    return max(MODLISTS, key=lambda n: newest_db_time(MODLISTS[n]), default="")


def folder(ml=""):
    ml = ml or live_ml()
    if ml not in MODLISTS:  # a name from /local/modlists, never a path
        raise ValueError("unknown modlist")
    return MODLISTS[ml]


CONFIG = MODLISTS and user_config(folder())  # beside the SkyrimNet being played (or played last)
if config_list(config_text(), "skyrimnet"):  # your config.yaml names SkyrimNet folders: look again with them
    MODLISTS = find_modlists()  # ponytail: CONFIG stays beside the first pass's live folder
TAILNET = ipaddress.ip_network("100.64.0.0/10")  # the addresses Tailscale gives out


def lan_setting(text):
    """config.yaml's lan: no, yes (every network this PC is on), tailscale (its Tailscale address only), or one of
    this PC's addresses. Returns (what it says, the address to listen on besides 127.0.0.1, or None)."""
    m = re.search(r"^lan:[ \t]*['\"]?([^'\"\s#]+)", text, re.M | re.I)  # on its own line: an empty lan: isn't the next line's word
    v = (m.group(1) if m else "no").lower()
    if v in ("yes", "true", "on"):
        return v, "0.0.0.0"
    if v == "tailscale":  # None while Tailscale isn't up (just after a reboot, say)
        import socket
        try:  # the address the route to Tailscale's own DNS leaves from (connect() on UDP sends nothing, asks no DNS):
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:  # Tailscale's while it's up, the home network's when not
                s.connect(("100.100.100.100", 53))
                ip = s.getsockname()[0]
        except OSError:  # no network yet
            return v, None
        return v, ip if ipaddress.ip_address(ip) in TAILNET else None
    try:
        ip = ipaddress.ip_address(v)
    except ValueError:
        return v, None  # no, or something it can't read: this PC only
    return v, None if ip.is_loopback else str(ip)  # 127.0.0.1 or ::1: this PC, which it always answers anyway


LAN_SAYS, LAN_IP = lan_setting(config_text())
LAN = bool(LAN_IP)  # config.yaml: also listen on the network


def modlists():
    live = live_ml()
    return [{"name": n, "live": n == live, "folder": p} for n, p in sorted(MODLISTS.items(), key=lambda x: -newest_db_time(x[1]))]
DB_NAME = re.compile(r"^SkyrimNet-[\d-]+\.db$")
HEADER = re.compile(r"^\[(?P<ts>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d+)\] \[(?P<uc>[^\]]*)\] .*?(?P<dir>request|response) \[(?P<id>req_[^\]]+)\]:$")
_cache = {}  # path -> (mtime, parsed); files are re-read only when they change


def cached(path, parse):
    m = os.path.getmtime(path)
    if path not in _cache or _cache[path][0] != m:
        _cache[path] = (m, parse(path))
    return _cache[path][1]


def read_each(paths, parse, skip=FileNotFoundError):
    """(path, cached(path, parse)) for each file still there. SkyrimNet deletes its oldest prompt log when the current
    one fills up, while the game runs: a file listed a moment ago may be gone, and the rest still count. skip: errors
    that leave out only that file."""
    for p in paths:
        try:
            yield p, cached(p, parse)
        except skip:
            pass


def ro(path):
    """Read-only, and closed when its with block ends (a connection's own with only ends a transaction): SkyrimNet can't
    save while any reader is open, and fails with "database is locked" if one stays open too long."""
    return contextlib.closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True))


def summarize_db(path):
    with ro(path) as c:
        n, first, last = c.execute("select count(*), min(id), max(id) from events").fetchone()
        row = lambda i: c.execute("select location, game_time_str, local_time from events where id=?", (i,)).fetchone() or (None, None, None)
        f, l = row(first), row(last)
        # The character's name, from their latest line ("Prisoner" until they're named in Helgen).
        player = c.execute("""select coalesce(json_extract(event_data, '$.player_name'), json_extract(event_data, '$.speaker'))
                              from events where event_type like 'dialogue_player%' and json_valid(event_data)
                                and coalesce(json_extract(event_data, '$.player_name'), json_extract(event_data, '$.speaker')) is not null
                              order by id desc limit 1""").fetchone()
    return {"db": os.path.basename(path), "events": n, "player": player[0] if player else "", "first_location": f[0], "last_location": l[0],
            "first_time": f[1], "last_time": l[1], "last_local": l[2], "modified": os.path.getmtime(path)}


def playthroughs(sn):
    out = []
    # skipped: gone, locked, or not a SkyrimNet events db
    for _, s in read_each(glob.glob(os.path.join(sn, "data", "SkyrimNet-*.db")), summarize_db, (FileNotFoundError, sqlite3.Error)):
        if s["events"]:
            out.append(s)
    return sorted(out, key=lambda s: s["modified"], reverse=True)


def events(sn, db):
    if not DB_NAME.match(db or ""):  # a bare file name from the list, never a path
        raise ValueError("bad db name")
    path = os.path.join(sn, "data", db)
    with ro(path) as c:
        has = {r[1] for r in c.execute("pragma table_info(events)")}  # an older SkyrimNet's DB has no actor_UUIDs
        rows = c.execute("select id, event_type, event_data, location, game_time, game_time_str, local_time,"
                         " originating_actor_UUID, target_actor_UUID, " + ("actor_UUIDs" if "actor_UUIDs" in has else "null")
                         + " from events order by id").fetchall()
    out = []
    for i, t, d, loc, gt, gts, lt, o, tg, a in rows:
        try:
            data = json.loads(d) if d else {}
        except ValueError:
            data = {"raw": d}
        out.append({"id": i, "type": t, "data": data, "location": loc, "gameTime": gt, "gameTimeStr": gts,
                    "localTime": lt, "originatingActor": o, "targetActor": tg, "actors": _json(a, []),
                    "formatted_text": ""})  # actors: who was there, as SkyrimNet's own feed sends it
    return out


def parse_log(path):
    """{request id: (use_case, local unix ms, body text)} for one log file."""
    entries, cur = {}, None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = HEADER.match(line.rstrip("\r\n"))
            if m:
                ts = int(datetime.strptime(m["ts"], "%Y-%m-%d %H:%M:%S.%f").timestamp() * 1000)
                cur = entries[m["id"]] = [m["uc"], ts, []]
            elif cur:
                cur[2].append(line)
    return {k: (uc, ts, "".join(body).rstrip("\n")) for k, (uc, ts, body) in entries.items()}


def requests(sn):
    """Prompts from the log files, shaped like SkyrimNet's /logs?api=requests entries."""
    logs = os.path.join(sn, "logs")
    outs = {}
    for _, got in read_each(glob.glob(os.path.join(logs, "openrouter_output*.log*")), parse_log):
        outs.update(got)
    out = []
    for p, got in read_each(glob.glob(os.path.join(logs, "openrouter_input*.log*")), parse_log):
        for rid, (uc, ts, body) in got.items():
            try:  # bodies are pretty JSON with raw newlines inside strings, which strict=False accepts
                payload = json.loads(body, strict=False)
            except ValueError:
                payload = None
            resp = outs.get(rid)
            out.append({"request_id": rid, "use_case": uc, "source": os.path.basename(p),
                        "model_name": (payload or {}).get("model", ""),
                        "request_payload": json.dumps(payload) if payload is not None else body,
                        "request_timestamp_unix": ts,
                        "response_payload": resp[2] if resp else "",
                        "response_timestamp_unix": resp[1] if resp else ts,
                        "duration_ms": resp[1] - ts if resp else ""})
    return sorted(out, key=lambda r: r["request_timestamp_unix"])


# ---- conversation_log*.log: every spoken line and thought, across sessions; loading an older save doesn't touch it ----
CONV_HEAD = re.compile(r"^\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d+)\] \[(NPC|PLAYER)\](.*)$")
SESSION_GAP = 20 * 60  # seconds of silence that start a new play session


def bracket(s, i):
    """Name inside [...] starting at s[i] == '[', allowing nested brackets: '[Sirimunda [hunter]]'. Returns (name, end)."""
    depth = 0
    for j in range(i, len(s)):
        depth += {"[": 1, "]": -1}.get(s[j], 0)
        if depth == 0:
            return s[i + 1:j], j + 1
    return None, i


def parse_conv_entry(who, rest):
    """'[Name] to [Listener]: text' / '[Name] Internal thought (unspoken): text' / ': text' / '[Name]: text'."""
    player = who == "PLAYER"
    rest = rest.lstrip(" ")
    if rest.startswith(":"):
        return {"type": "dialogue_player_text" if player else "dialogue", "data": {"speaker": "You" if player else "?", "dialogue": rest[1:].strip()}}
    name, i = bracket(rest, 0) if rest.startswith("[") else (None, 0)
    if name is None:
        return {"type": "conversation_log", "data": {"line": rest}}
    tail = rest[i:]
    if tail.startswith(" Internal thought (unspoken):"):
        return {"type": "player_thoughts" if player else "npc_thoughts",
                "data": {"npc_name": name, "thoughts": tail.split(":", 1)[1].strip()}}
    listener = None
    if tail.startswith(" to ["):
        listener, k = bracket(tail, 4)
        tail = tail[k:]
    text = tail[1:].strip() if tail.startswith(":") else tail.strip()
    return {"type": "dialogue_player_text" if player else "dialogue",
            "data": {"speaker": name, "listener": listener, "dialogue": text}}


def parse_conv(path):
    entries, cur = [], None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = CONV_HEAD.match(line.rstrip("\r\n"))
            if m:
                t = datetime.strptime(m[1], "%Y-%m-%d %H:%M:%S.%f").timestamp()
                cur = {"localTime": t, **parse_conv_entry(m[2], m[3])}
                entries.append(cur)
            elif cur:  # a line can run over several lines (narration, paragraphs)
                key = next(k for k in ("dialogue", "thoughts", "line") if k in cur["data"])
                cur["data"][key] = (cur["data"][key] + "\n" + line.rstrip("\r\n")).strip()
    return entries


def conv_all(sn):
    logs = os.path.join(sn, "logs")
    files = glob.glob(os.path.join(logs, "conversation_log*.log")) + glob.glob(os.path.join(logs, "_archive", "conversation_log*.log"))
    seen, out = set(), []
    for _, got in read_each(files, parse_conv):
        for e in got:
            key = (e["localTime"], e["type"], json.dumps(e["data"], sort_keys=True))
            if key not in seen:  # rotated copies can overlap
                seen.add(key)
                out.append(e)
    return sorted(out, key=lambda e: e["localTime"])


def conversation_days(sn):
    days = {}
    for e in conv_all(sn):
        d = datetime.fromtimestamp(e["localTime"]).strftime("%Y-%m-%d")
        days[d] = days.get(d, 0) + 1
    return [{"day": d, "lines": n} for d, n in sorted(days.items(), reverse=True)]


def conversation(sn, day):
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", day or ""):
        raise ValueError("bad day")
    out, last, session = [], None, ""
    for e in conv_all(sn):
        dt = datetime.fromtimestamp(e["localTime"])
        if dt.strftime("%Y-%m-%d") != day:
            continue
        if last is None or e["localTime"] - last > SESSION_GAP:
            session = "Session from " + dt.strftime("%I:%M %p").lstrip("0")  # becomes the divider and timeline block
        last = e["localTime"]
        out.append({**e, "id": len(out) + 1, "location": session, "formatted_text": "",
                    "gameTimeStr": dt.strftime("%I:%M:%S %p").lstrip("0") + ", " + dt.strftime("%a %d %b %Y") + " (real time)"})
    return out


# ---- NPC memories (memories table): who remembers what, formed from which events ----
# Owners missing from uuid_mappings are named from their own events (as speaker or thinker).
MEM_SQL = """select m.id, m.memory_type,
                    coalesce(u.actor_name, (select coalesce(json_extract(e.event_data, '$.speaker'), json_extract(e.event_data, '$.npc_name'))
                                            from events e where e.originating_actor_UUID = m.actor_uuid and json_valid(e.event_data)
                                              and coalesce(json_extract(e.event_data, '$.speaker'), json_extract(e.event_data, '$.npc_name')) is not null
                                            limit 1), ''),
                    m.content, m.location, m.creation_time,
                    m.related_event_ids, m.emotion, m.importance_score, m.tags
             from memories m left join uuid_mappings u on u.uuid = m.actor_uuid
             where m.memory_type != 'KNOWLEDGE' and m.creation_time between ? and ?{packs}
             order by m.creation_time"""  # KNOWLEDGE rows are world-knowledge entries, not memories
# On a save's first load SkyrimNet copies every knowledge pack (overlay/knowledge/) into its memories table, marked by
# pack_id. Most are typed KNOWLEDGE, but some (disease-awareness's "I've got the Rattles") are EXPERIENCE: skip them all.
# Older databases have no pack_id column, and asking for it would fail the whole query.
NO_PACKS = " and m.pack_id is null"


def _json(s, default):
    try:
        return json.loads(s) if s else default
    except ValueError:
        return default


def memories_in(path, start=0, end=1e12):
    try:
        with ro(path) as c:
            packs = NO_PACKS if any(r[1] == "pack_id" for r in c.execute("pragma table_info(memories)")) else ""
            rows = c.execute(MEM_SQL.format(packs=packs), (start, end)).fetchall()
    except sqlite3.Error:
        return []  # older databases may lack the table or columns
    return [{"id": i, "kind": k, "actor": a, "content": ct, "location": loc, "time": t, "events": _json(ev, []),
             "emotion": emo, "importance": imp, "tags": _json(tags, []), "db": os.path.basename(path)}
            for i, k, a, ct, loc, t, ev, emo, imp, tags in rows]


SHOT_NAME = re.compile(r"^[\w.-]+\.(png|jpg|jpeg|bmp)$", re.I)
SHOT_SQL = """select id, subject_type, subject_name, location_name, capture_time_game, capture_timestamp_local, description, file_path
              from omnisight_screenshots where is_valid and capture_timestamp_local between ? and ? order by capture_timestamp_local"""


# ---- Diaries (diary_entries): what an NPC wrote about a stretch of events, as markdown ----
DIARY_SQL = """select d.id,
                      coalesce(u.actor_name, (select coalesce(json_extract(e.event_data, '$.speaker'), json_extract(e.event_data, '$.npc_name'))
                                              from events e where e.originating_actor_UUID = d.actor_uuid and json_valid(e.event_data)
                                                and coalesce(json_extract(e.event_data, '$.speaker'), json_extract(e.event_data, '$.npc_name')) is not null
                                              limit 1), ''),
                      d.content, d.location, d.creation_time, d.related_event_ids, d.emotion, d.importance_score
               from diary_entries d left join uuid_mappings u on u.uuid = d.actor_uuid
               where d.creation_time between ? and ? order by d.creation_time"""


def diary_in(path, start=0, end=1e12):
    try:
        with ro(path) as c:
            rows = c.execute(DIARY_SQL, (start, end)).fetchall()
    except sqlite3.Error:
        return []  # older databases have no such table
    return [{"id": i, "actor": a, "content": ct, "location": loc, "time": t, "events": _json(ev, []), "emotion": emo,
             "importance": imp, "db": os.path.basename(path)} for i, a, ct, loc, t, ev, emo, imp in rows]


def shots_dir(sn):
    return os.path.join(sn, "screenshots", "omnisight")


def omnisight_in(path, start=0, end=1e12):
    """OmniSight's screenshots: one per subject (an actor, a place…), each with an AI description. SkyrimNet replaces
    a subject's image when it recaptures it, in any playthrough ("Wilderness" is many places): a picture written over a
    minute after the record is a later one: its time is given as "retaken", and for a place it is left out (one place
    name covers many spots), while a person or an item still looks like itself, so theirs stays."""
    try:
        with ro(path) as c:
            rows = c.execute(SHOT_SQL, (start, end)).fetchall()
    except sqlite3.Error:
        return []  # older databases have no such table
    out, shots = [], shots_dir(os.path.dirname(os.path.dirname(path)))  # <SkyrimNet>/data/x.db -> <SkyrimNet>
    for i, kind, name, loc, game, t, desc, files in rows:
        image = next((os.path.basename(f.replace("\\", "/")) for f in _json(files, []) if isinstance(f, str)), "")
        taken = os.path.getmtime(os.path.join(shots, image)) if image and os.path.isfile(os.path.join(shots, image)) else None
        later = taken is not None and taken - (t or 0) > 60  # a matching picture is written within a second or two of its record
        out.append({"id": i, "kind": kind, "name": name, "location": loc, "gameTimeStr": game, "time": t, "description": desc,
                    "image": image if taken and not (later and kind == "location") else "", "retaken": taken if later else None, "db": os.path.basename(path)})
    return out


def from_dbs(sn, read, db="", day=""):
    if day:  # conversation-log view: everything from every playthrough on that real day
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", day):
            raise ValueError("bad day")
        start = datetime.strptime(day, "%Y-%m-%d").timestamp()
        out = [m for p in glob.glob(os.path.join(sn, "data", "SkyrimNet-*.db")) for m in read(p, start, start + 86400)]
        return sorted(out, key=lambda m: m["time"])
    if db == "live":  # the database SkyrimNet is writing right now: the most recently changed file (not playthroughs(),
        # which reads every changed database through, and the live one changes with every line said)
        dbs = [(os.path.getmtime(p), p) for p in glob.glob(os.path.join(sn, "data", "SkyrimNet-*.db")) if os.path.isfile(p)]
        db = os.path.basename(max(dbs)[1]) if dbs else ""
    if not DB_NAME.match(db or ""):
        raise ValueError("bad db name")
    return read(os.path.join(sn, "data", db))


def memories(sn, db="", day=""):
    return from_dbs(sn, memories_in, db, day)


def diary(sn, db="", day=""):
    return from_dbs(sn, diary_in, db, day)


def actors_in(path):  # no time window: from_dbs's day mode would fail here, not answer for every day
    """[[actor id, name], ...] from SkyrimNet's own list: 👥 names NPCs who never spoke."""
    try:
        with ro(path) as c:
            return [list(r) for r in c.execute("select uuid, actor_name from uuid_mappings where actor_name <> ''")]
    except sqlite3.Error:
        return []  # older databases have no such table


def actors(sn, db="", day=""):
    return [] if day else from_dbs(sn, actors_in, db)  # the conversation log has no present lists to name


def omnisight(sn, db="", day=""):
    return from_dbs(sn, omnisight_in, db, day)


# ---- Saves (*.ess): the ones you made. SkyrimNet logs when a save happens, not its name, so the save files are the record.
# SkyrimNet writes its playthrough id into each save's SKSE cosave (<save>.skse), which ties a save to its database exactly ----
AUTO_SAVE = re.compile(r"^(Autosave|Quicksave)\d*_", re.I)  # the game's own saves: left out
MENU_SAVE = re.compile(r"^Save(\d+)_[0-9A-F]{8}_")  # the name the game gives a save made from its menu: shown as "Save 12"


def read_ess(path):
    """A save's header (TESV_SAVEGAME: Skyrim SE, AE and VR): character, level, location, play time, and when it was saved."""
    with open(path, "rb") as f:
        b = f.read(1024)
    if b[:13] != b"TESV_SAVEGAME":
        raise ValueError("not a Skyrim save")
    o = 21  # after the magic, header size and version
    def u32():
        nonlocal o
        o += 4
        return struct.unpack_from("<I", b, o - 4)[0]
    def text():
        nonlocal o
        n = struct.unpack_from("<H", b, o)[0]
        o += 2 + n
        return b[o - n:o].decode("utf-8", "replace")
    number, player, level, location, played, race = u32(), text(), u32(), text(), text(), text()
    filetime = struct.unpack_from("<Q", b, o + 10)[0]  # after sex and two experience floats: 100 ns ticks since 1601, UTC
    name = os.path.basename(path)[:-4]
    m = MENU_SAVE.match(name)
    return {"name": f"Save {m[1]}" if m else name, "file": os.path.basename(path), "number": number, "player": player, "level": level,
            "location": location, "played": played, "race": race, "time": filetime / 1e7 - 11644473600,  # played: hours.minutes.seconds
            "db": cosave_db(path[:-4] + ".skse")}


def save_pic(path):
    """A save's screenshot as PNG bytes, or None when it is black (a save made from the console). The picture follows the
    header uncompressed: RGBA in SE and AE (version 12), RGB in LE; the compression type only covers the rest of the file."""
    with open(path, "rb") as f:
        b = f.read(1024)
        size, version = struct.unpack_from("<II", b, 13)
        w, h = struct.unpack_from("<II", b, 17 + size - (10 if version >= 12 else 8))
        px = 4 if version >= 12 else 3
        if not 0 < w <= 4096 or not 0 < h <= 4096:
            return None
        f.seek(17 + size)
        data = f.read(w * h * px)
    if len(data) < w * h * px:
        return None
    rgb = bytearray(w * h * 3)
    for c in range(3):
        rgb[c::3] = data[c::px]  # the alpha byte isn't a real alpha: dropped
    if max(rgb) < 24:
        return None
    rows = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))  # each row starts with filter 0
    chunk = lambda kind, d: struct.pack(">I", len(d)) + kind + d + struct.pack(">I", zlib.crc32(kind + d))
    return b"\x89PNG\x0d\x0a\x1a\x0a" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(rows))) + chunk(b"IEND", b"")


def save_file(sn, name):
    """The path of a save by its bare file name, from this folder's save folders only; None for anything else."""
    if os.path.basename(name) != name or not name.lower().endswith(".ess"):
        return None
    return next((p for p in (os.path.join(d, name) for d in save_dirs(sn)) if os.path.isfile(p)), None)


SN_COSAVE = (0x53504E53, 0x44494E53)  # SkyrimNet's plugin id and its "unique save id" record in an SKSE cosave


def cosave_db(path):
    """The playthrough database a save belongs to, from SkyrimNet's record in its SKSE cosave; "" without one.
    Other mods' sections are skipped, not read: a cosave can run to megabytes."""
    try:
        with open(path, "rb") as f:
            read = lambda n: struct.unpack("<%dI" % n, f.read(4 * n))
            for _ in range(read(5)[4]):  # magic and versions, then the plugin count
                uid, _records, size = read(3)
                if uid != SN_COSAVE[0]:
                    f.seek(size, 1)
                    continue
                data = f.read(size)
                o = 0
                while o + 12 <= len(data):
                    kind, _ver, n = struct.unpack_from("<3I", data, o)
                    m = re.search(rb"\d+-\d+", data[o + 12:o + 12 + n]) if kind == SN_COSAVE[1] else None
                    if m:
                        return f"SkyrimNet-{m[0].decode()}.db"
                    o += 12 + n
                return ""
    except (OSError, struct.error):
        pass
    return ""


def save_dirs(sn):
    """Where the game writes saves: each MO2 profile's own folder (<instance>/overwrite/SKSE/Plugins/SkyrimNet ->
    <instance>/profiles/*/saves), and Documents/My Games/Skyrim…/Saves for profiles without local saves and other installs."""
    parts = os.path.normpath(sn).split(os.sep)
    mo2 = len(parts) > 4 and parts[-4].lower() == "overwrite"
    # ponytail: misses a custom profiles_directory and a Documents folder moved by OneDrive; read ModOrganizer.ini / the shell folder if that bites
    return ((glob.glob(os.path.join(os.sep.join(parts[:-4]), "profiles", "*", "saves")) if mo2 else []) +
            glob.glob(os.path.join(os.path.expanduser("~"), "Documents", "My Games", "Skyrim*", "Saves")))


def all_saves(sn):
    out = {}
    for d in save_dirs(sn):
        for p in glob.glob(os.path.join(d, "*.ess")):
            if AUTO_SAVE.match(os.path.basename(p)):
                continue
            try:
                s = cached(p, read_ess)
            except (OSError, ValueError, struct.error):
                continue  # unreadable or cut short
            out.setdefault((s["file"], s["time"]), s)  # one save copied into several MO2 profiles (a copied profile keeps its saves): once
    return sorted(out.values(), key=lambda s: s["time"])


def saves(sn, db="", day=""):
    """The saves you made in a playthrough, or on a real day in any of this folder's playthroughs. A save SkyrimNet
    didn't tag (made without it, or before it was installed) belongs to none, so it never shows."""
    if day:
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", day):
            raise ValueError("bad day")
        start = datetime.strptime(day, "%Y-%m-%d").timestamp()
        return [s for s in all_saves(sn) if start <= s["time"] < start + 86400 and s["db"] and os.path.isfile(os.path.join(sn, "data", s["db"]))]
    db = os.path.basename(from_dbs(sn, lambda p: p, db))  # from_dbs checks the name and resolves "live"
    return [s for s in all_saves(sn) if s["db"] == db]


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # Windows would let a second loreview.bat listen on the same port, unnoticed


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)  # static files only from this folder

    def handle(self):
        try:
            super().handle()
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            pass  # the page stopped waiting mid-answer (a reload, another view): nothing to report

    def do_GET(self):
        if not host_ok(self.headers.get("Host", "")):
            return self.send_error(403, "Open this page as http://localhost:8791/ (or by IP address with lan: yes in config.yaml)")
        u = urlparse(self.path)
        q = parse_qs(u.query)
        origin, agent = self.headers.get("Origin", ""), self.headers.get("User-Agent", "")
        self.cors = allow_origin(origin, agent)
        self.ingame = in_game(origin, agent)
        if (self.ingame or origin in ("null", "file://")) and agent not in SEEN:  # once per browser: shows in the window what asked
            SEEN.add(agent)
            said = "🎮 In-game view connected" if self.ingame else paint(WARN, "Not answered: a page opened from disk")
            print(f"  {paint(DIM, datetime.now().strftime('%H:%M'))}  {said}  {paint(DIM, agent + ' (Origin: ' + (origin or 'none') + ')')}", flush=True)
        if u.path == "/config.yaml":  # yours (beside SkyrimNet's folder) or the default
            body = config_text().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/yaml; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        if u.path.startswith("/sn/"):  # SkyrimNet's read-only calls the page makes, for a page on another device or in game
            path, api = u.path[3:], q.get("api", [""])[0]  # in game: Magelight's browser may not reach SkyrimNet on IPv6 (::1) itself
            if not (LAN or self.ingame) or (path, api) not in SN_CALLS:
                sn_say(paint(WARN, f"Refused a live-feed request ({path}?api={api}) from {agent or 'no browser name'} (Origin: {origin or 'none'})"))
                return self.send_error(404)
            try:
                body, kind = sn_get(path + "?" + u.query)
            except OSError as e:
                sn_say(paint(WARN, f"SkyrimNet isn't answering the live feed (game closed?): {e}"))
                return self.send_error(502, "SkyrimNet isn't answering (game closed?)")
            self.send_response(200)
            self.send_header("Content-Type", "image/png" if kind.startswith("image/png") else "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        if u.path == "/local/shot":  # an OmniSight image, by file name only
            name = q.get("name", [""])[0]
            try:
                path = os.path.join(shots_dir(folder(q.get("ml", [""])[0])), name)
            except ValueError:
                return self.send_error(404)
            if not SHOT_NAME.match(name) or not os.path.isfile(path):
                return self.send_error(404)
            with open(path, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "max-age=60")
            self.end_headers()
            return self.wfile.write(data)
        if u.path == "/local/savepic":  # a save's screenshot, by file name only
            try:
                path = save_file(folder(q.get("ml", [""])[0]), q.get("file", [""])[0])
                data = path and save_pic(path)
            except (ValueError, OSError, struct.error):
                data = None
            if not data:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "max-age=60")
            self.end_headers()
            return self.wfile.write(data)
        arg = lambda k: q.get(k, [""])[0]
        sn = lambda: folder(arg("ml"))  # ml=<modlist name>; none: the one being played
        api = {"/local/modlists": lambda: modlists(),
               "/local/playthroughs": lambda: playthroughs(sn()),
               "/local/events": lambda: events(sn(), arg("db")),
               "/local/requests": lambda: requests(sn()),
               "/local/conversation-days": lambda: conversation_days(sn()),
               "/local/conversation": lambda: conversation(sn(), arg("day")),
               "/local/memories": lambda: memories(sn(), arg("db"), arg("day")),
               "/local/omnisight": lambda: omnisight(sn(), arg("db"), arg("day")),
               "/local/diary": lambda: diary(sn(), arg("db"), arg("day")),
               "/local/actors": lambda: actors(sn(), arg("db"), arg("day")),
               "/local/saves": lambda: saves(sn(), arg("db"), arg("day")),
               "/local/hotkey": lambda: {**ingame_hotkey(), "bat": BAT},
               "/local/timing": lambda: timing(q, self.ingame)}.get(u.path)
        if not api:
            return super().do_GET()
        try:
            body, code = json.dumps(api()).encode(), 200
        except (ValueError, OSError, sqlite3.Error) as e:
            body, code = json.dumps({"error": str(e)}).encode(), 400
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    cors = None  # set per request by do_GET
    ingame = False

    def end_headers(self):
        # path is unset for a malformed request line (send_error)
        if no_cache(getattr(self, "path", "")):
            self.send_header("Cache-Control", "no-cache")
        if self.cors:
            self.send_header("Access-Control-Allow-Origin", self.cors)
        super().end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    if "--package" in sys.argv:  # the mod zip for a release
        print(package())
        sys.exit(0)
    assert MODLISTS, "no SkyrimNet folder found: list yours under skyrimnet: in config.yaml, or pass one as an argument"
    SN = folder()
    if "--types" in sys.argv:  # every event type in every playthrough, for config.yaml's "types:" patterns
        counts = {}
        for p in glob.glob(os.path.join(SN, "data", "SkyrimNet-*.db")):
            try:
                with ro(p) as c:
                    for t, n in c.execute("select event_type, count(*) from events group by 1"):
                        counts[t] = counts.get(t, 0) + n
            except sqlite3.Error:
                pass
        for t, n in sorted(counts.items(), key=lambda x: -x[1]):
            print(f"{n:7}  {t}")
        sys.exit(0)
    if "--check" in sys.argv:  # quick self-test against the real folder
        print("modlists:", ", ".join(f"{m['name']}{' (live)' if m['live'] else ''}" for m in modlists()))
        try:
            folder("../ADT")
            raise AssertionError("modlist path accepted")
        except ValueError:
            pass
        p = playthroughs(SN)
        assert p, "no playthrough databases found in " + SN
        ev = events(SN, p[0]["db"])
        assert ev, "newest playthrough has no events"
        with ro(os.path.join(SN, "data", p[0]["db"])) as c:
            has = {r[1] for r in c.execute("pragma table_info(events)")} | {r[0] for r in c.execute("select name from sqlite_master where type='table'")}
        assert "actor_UUIDs" not in has or any(e["actors"] for e in ev), "no event says who was there (👥 present)"
        try:
            events(SN, "../x.db")
            raise AssertionError("path accepted")
        except ValueError:
            pass
        r = requests(SN)
        assert all(isinstance(x["request_payload"], str) for x in r)
        e = parse_conv_entry("NPC", " [Sirimunda [hunter]] to [Orgnar]: Bring out what you have.")
        assert e["data"] == {"speaker": "Sirimunda [hunter]", "listener": "Orgnar", "dialogue": "Bring out what you have."}, e
        assert parse_conv_entry("PLAYER", ": At dawn?")["type"] == "dialogue_player_text"
        assert parse_conv_entry("NPC", " [Delphine] Internal thought (unspoken): Hm.")["data"] == {"npc_name": "Delphine", "thoughts": "Hm."}
        days = conversation_days(SN)
        assert days and conversation(SN, days[0]["day"]), "no conversation log lines"
        print(f"conversation log: {sum(d['lines'] for d in days)} lines over {len(days)} days, newest {days[0]}")
        m = memories(SN, "live")
        assert all(x["kind"] != "KNOWLEDGE" for x in m)
        packed = old = 0  # knowledge-pack rows never show as memories; databases from before pack_id still show theirs
        for q in p:
            path = os.path.join(SN, "data", q["db"])
            with ro(path) as c:
                cols = [r[1] for r in c.execute("pragma table_info(memories)")]
                pack_ids = {r[0] for r in c.execute("select id from memories where pack_id is not null")} if "pack_id" in cols else set()
            shown = memories_in(path)
            assert not pack_ids & {x["id"] for x in shown}, q["db"]
            packed += bool(pack_ids)
            old += "pack_id" not in cols and bool(cols) and bool(shown)
        assert old, "no database from before pack_id kept its memories"
        print(f"knowledge packs: hidden in {packed} playthroughs; {old} older ones without pack_id still show memories")
        print(f"memories: {len(m)} in the newest playthrough, {len(memories(SN, day=days[0]['day']))} formed on {days[0]['day']}")
        dl = [x for q in p[:40] for x in diary(SN, q["db"])]
        assert all(x["content"] and isinstance(x["events"], list) for x in dl)
        print(f"diary: {len(dl)} entries in the 40 newest playthroughs")
        shots = [x for q in p[:40] for x in omnisight(SN, q["db"])]
        assert all(not x["image"] or SHOT_NAME.match(x["image"]) for x in shots)
        assert all(not (x["image"] and x["retaken"] and x["kind"] == "location") for x in shots), "a retaken place picture shown as the record's own"
        assert not SHOT_NAME.match("../x.png") and not SHOT_NAME.match("a/b.png")
        assert {a for _, a in SN_CALLS} <= {"list", "requests", "recent-events", "image"}  # /sn passes on read-only calls only
        assert config_list("a: 1\nskyrimnet:\n  # x\n  - 'D:\\MO2\\it''s'\n  - E:/x\nb: 2\n", "skyrimnet") == ["D:\\MO2\\it's", "E:/x"]
        assert config_list("skyrimnet: []\n", "skyrimnet") == []
        assert config_list("skyrimnet:\n  - 'E:\\x'  # main\n  - \"F:/y\" # b\n  - G:/z  # c\n", "skyrimnet") == ["E:\\x", "F:/y", "G:/z"]
        a, b, c = (os.path.normpath(x) for x in (r"D:\Modlists\ADT\overwrite\SKSE\Plugins\SkyrimNet",
                                                  r"E:\Games\ADT\overwrite\SKSE\Plugins\SkyrimNet", r"F:\Other\SKSE\Plugins\SkyrimNet"))
        assert modlist_names([a, b, c]) == {"ADT (Modlists)": a, "ADT (Games)": b, "Other": c}
        assert modlist_names([b, c, a]) == modlist_names([a, b, c])  # names don't depend on discovery order
        assert folder_name(r"D:\Modlists\ADT\overwrite\SKSE\Plugins\SkyrimNet") == "ADT"
        assert folder_name(r"E:\MO2\mods\SN data\SKSE\Plugins\SkyrimNet") == "SN data"
        assert folder_name(r"D:\Steam\Skyrim Special Edition\Data\SKSE\Plugins\SkyrimNet") == "Skyrim Special Edition"
        assert folder_name(r"E:\Saves\MyGame\SkyrimNet") == "MyGame"
        import tempfile
        with tempfile.TemporaryDirectory() as t:  # MO2 folders moved in its settings, and left at their defaults
            ini = os.path.join(t, "ModOrganizer.ini")
            with open(ini, "w", encoding="utf-8") as f:
                f.write("[Settings]\nbase_directory=E:/MO2data\n")
            assert mo2_overwrite(ini) == os.path.normpath("E:/MO2data/overwrite")
            with open(ini, "w", encoding="utf-8") as f:
                f.write("[Settings]\noverwrite_directory=@ByteArray(F:\\\\Over)\n")
            assert mo2_overwrite(ini) == os.path.normpath("F:/Over")
            with open(ini, "w", encoding="utf-8") as f:
                f.write("[Settings]\n")
            assert mo2_overwrite(ini) == os.path.join(t, "overwrite")
        gone = os.path.join(HERE, "no-such-log.log")  # deleted by SkyrimNet between listing the folder and reading it
        assert [p for p, _ in read_each([gone, os.path.abspath(__file__)], lambda p: 1)] == [os.path.abspath(__file__)]
        def locked(p):
            raise sqlite3.OperationalError("database is locked")
        other = os.path.join(HERE, "LICENSE")  # a file nothing else reads here: cached() keeps results by path
        assert [p for p, _ in read_each([other, gone], locked, (FileNotFoundError, sqlite3.Error))] == []  # each left out alone
        assert host_ok("localhost:8791") and host_ok("127.0.0.1:8791") and host_ok("[::1]:8791")
        assert no_cache("/") and no_cache("/config.yaml") and no_cache("/local/events?db=x") and not no_cache("/local/shot?name=a.png") and not no_cache("/local/savepic?file=a.ess")
        assert not host_ok("evil.example:8791") and not host_ok("") and host_ok("192.168.1.5:8791") == LAN
        assert lan_setting("lan: no") == ("no", None) and lan_setting("x: 1") == ("no", None) and lan_setting("lan: yes # all") == ("yes", "0.0.0.0")
        assert lan_setting("lan: 192.168.1.88") == ("192.168.1.88", "192.168.1.88") and lan_setting("lan: 'TailScale'")[0] == "tailscale"
        assert lan_setting("lan:\nyes: 1") == ("no", None) and lan_setting("lan: # off\ntailscale") == ("no", None)  # never the next line
        assert lan_setting("lan: 127.0.0.1") == ("127.0.0.1", None) and lan_setting("lan: ::1")[1] is None  # this PC: no second address
        assert lan_setting("lan: tailnet") == ("tailnet", None) and lan_setting("lan: 999.1.1.1")[1] is None  # unreadable: this PC only
        ts = lan_setting("lan: tailscale")[1]
        assert ts is None or ipaddress.ip_address(ts) in TAILNET, ts
        # only Magelight's page (no origin, Ultralight browser) may read answers from outside this server's own page
        ul = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/615.1.18.100.1 (KHTML, like Gecko) Ultralight/2.0.0 Version/16.4.1 Safari/615.1.18.100.1"
        chrome = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        assert allow_origin("null", ul) == "null" and allow_origin("file://", ul) == "file://"
        assert allow_origin("null", chrome) is None  # a website's sandboxed frame, or this page opened from disk in a browser
        assert allow_origin("https://evil.example", ul) is None and allow_origin("", ul) is None and allow_origin("", chrome) is None
        assert in_game("", ul) and in_game("null", ul) and in_game("file://", ul)  # Magelight may send no Origin
        assert not in_game("https://evil.example", ul) and not in_game("http://x", ul) and not in_game("", chrome) and not in_game("null", chrome)
        assert user_config(r"D:\Modlists\ADT\overwrite\SKSE\Plugins\SkyrimNet") == os.path.normpath(r"D:\Modlists\ADT\overwrite\SKSE\Plugins\Loreview\config.yaml")
        assert user_config("E:/Steam/Skyrim/Data/SKSE/Plugins/SkyrimNet/") == os.path.normpath("E:/Steam/Skyrim/Data/SKSE/Plugins/Loreview/config.yaml")
        hk = ingame_hotkey()
        print(f"in game: hotkey {hk['hotkey']}; your settings {CONFIG}")
        real = ROOT, folder  # ☰'s three states: nothing installed, a manifest with no key, a key
        with tempfile.TemporaryDirectory() as t:
            ROOT, folder = t, lambda: os.path.join(t, "SKSE", "Plugins", "SkyrimNet")  # its overwrite copy: t/Magelight/...
            mf = os.path.join(t, MANIFEST)
            assert ingame_hotkey() == {"hotkey": None}
            os.makedirs(os.path.dirname(mf))
            for body, key in (({"views": {"viewer": {"path": "x"}}}, None), ({"views": {"viewer": {"hotkey": "F8"}}}, "F8")):
                with open(mf, "w", encoding="utf-8") as f:
                    json.dump(body, f)
                assert ingame_hotkey() == {"hotkey": key, "manifest": mf, "copy": mf if MODLISTS else None}, ingame_hotkey()
            # a copy that isn't installed finds the one in the MO2 modlist's mods
            mo, ROOT = os.path.join(t, "mo"), os.path.join(t, "none")
            folder = lambda: os.path.join(mo, "overwrite", "SKSE", "Plugins", "SkyrimNet")
            mf = os.path.join(mo, "mods", "Loreview-x", MANIFEST)
            os.makedirs(os.path.dirname(mf))
            with open(mf, "w", encoding="utf-8") as f:
                json.dump({"views": {"viewer": {"hotkey": "F9"}}}, f)
            assert ingame_hotkey() == ({"hotkey": "F9", "manifest": mf, "copy": os.path.join(mo, "overwrite", MANIFEST)} if MODLISTS else {"hotkey": None}), ingame_hotkey()
        ROOT, folder = real
        import zipfile
        with tempfile.TemporaryDirectory() as t, zipfile.ZipFile(package(t)) as z:  # the mod: the in-game view and the viewer, nothing else (dist/ untouched)
            names = set(z.namelist())
            assert names == {"Magelight/Loreview/manifest.json", "Magelight/Loreview/views/viewer/index.html"} | {PACKED.get(n, "SKSE/Plugins/Loreview/" + n) for n in SHIPPED}, names
            mf = json.loads(z.read("Magelight/Loreview/manifest.json"))
            assert mf["network"] == "loopback" and mf["views"]["viewer"]["hotkeyPause"] is True
        assert AUTO_SAVE.match("Autosave2_A5DA4D24_0_44_Solitude_000007_20261127015759_1_1.ess") and AUTO_SAVE.match("Quicksave0_x.ess")
        assert not AUTO_SAVE.match("omega-c.ess") and not AUTO_SAVE.match("Save1_DB837310_0_42_Whiterun_000001_20261125231926_1_1.ess")
        assert MENU_SAVE.match("Save12_DB837310_0_42_Whiterun") and not MENU_SAVE.match("Saves-before-boss")
        try:
            read_ess(os.path.abspath(__file__))
            raise AssertionError("a non-save read as a save")
        except ValueError:
            pass
        for bad in ({"db": "../x.db"}, {"day": "../x"}):
            try:
                saves(SN, **bad)
                raise AssertionError(f"saves accepted {bad}")
            except ValueError:
                pass
        sv = all_saves(SN)
        assert all(x["player"] and 1 <= x["level"] < 1000 and 946684800 < x["time"] < 4102444800 for x in sv), "a save header read wrong"
        assert all(not AUTO_SAVE.match(x["file"]) for x in sv)
        assert len({(x["file"], x["time"]) for x in sv}) == len(sv), "a save listed twice (copied profiles)"
        tagged = [x for x in sv if x["db"]]
        assert all(DB_NAME.match(x["db"]) for x in tagged), "a cosave id read wrong"
        assert sum(os.path.isfile(os.path.join(SN, "data", x["db"])) for x in tagged) > len(tagged) // 2, "most tagged saves match no playthrough"
        live = saves(SN, "live")
        assert all(x["db"] == p[0]["db"] for x in live)
        assert cosave_db(os.path.abspath(__file__)) == ""
        assert all(save_file(SN, n) is None for n in ("../x.ess", r"..\x.ess", "C:x.ess", "a/b.ess", "x.txt", ""))
        pics = [save_pic(save_file(SN, x["file"])) for x in sv[-10:]]
        assert all(x is None or x[1:4] == b"PNG" for x in pics) and (not sv or any(pics)), "save pictures read wrong"
        # the routes end to end, on a free port: Host guard, and the CORS header only for the in-game page
        import http.client
        import threading
        srv = Server(("127.0.0.1", 0), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        game, site = "Mozilla/5.0 Ultralight/1.4.0", "Mozilla/5.0 Chrome/131"
        SEEN.update((game, site))  # no "In-game view connected" lines from the test

        def get(path, host="localhost", **h):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_port, timeout=10)
            c.request("GET", path, headers={"Host": host, **h})
            r = c.getresponse()
            out = r.status, r.getheader("Access-Control-Allow-Origin"), r.read()
            c.close()
            return out
        for route in ("/local/hotkey", "/config.yaml", "/local/modlists", "/local/timing?events=0.5&log=x&n=3"):
            assert get(route, "evil.example")[0] == 403, route  # DNS rebinding
            code, acao, body = get(route)
            assert code == 200 and acao is None, (route, code, acao)
            assert get(route, **{"Origin": "null", "User-Agent": game})[:2] == (200, "null"), route
            assert get(route, **{"Origin": "null", "User-Agent": site})[1] is None, route  # a website's sandboxed frame
        hk = json.loads(get("/local/hotkey")[2])
        assert "hotkey" in hk and hk["bat"] and os.path.isfile(hk["bat"]) and hk["bat"].endswith("loreview.bat"), hk
        # the two that serve files: by name only, nothing outside their folder
        ml = "ml=" + quote(live_ml())
        pic = next((x["image"] for x in shots if x["image"]), None)
        sav = next((x["file"] for x in sv if save_pic(save_file(SN, x["file"]))), None)
        for route, ok in ((f"/local/shot?{ml}&name=", pic), (f"/local/savepic?{ml}&file=", sav)):
            for bad in ("../serve.py", "..%5Cserve.py", "C:serve.py", "x.txt", "", "nope.png" if "shot" in route else "nope.ess"):
                assert get(route + bad)[0] == 404, (route, bad)
            assert get(route + "x", "evil.example")[0] == 403, route
            assert get(route.replace(ml, "ml=nope") + quote(ok or "x"))[0] == 404, route  # a modlist name it doesn't know
            if ok:
                code, acao, body = get(route + quote(ok), **{"Origin": "null", "User-Agent": game})
                assert code == 200 and acao == "null" and body[1:4] == b"PNG", (route, code, acao)
        # every other route: the same guards, real answers, and bad names refused
        db, day = quote(p[0]["db"]), conversation_days(SN)[0]["day"]
        for route in (f"/local/playthroughs?{ml}", f"/local/events?{ml}&db={db}", f"/local/requests?{ml}", f"/local/conversation-days?{ml}",
                      f"/local/conversation?{ml}&day={day}", *(f"/local/{k}?{ml}&db=live" for k in ("memories", "omnisight", "diary", "saves", "actors"))):
            assert get(route, "evil.example")[0] == 403, route
            assert get(route, **{"Origin": "null", "User-Agent": game})[:2] == (200, "null"), route
            assert get(route, **{"Origin": "null", "User-Agent": site})[1] is None, route
        for bad in ("/local/events?db=../x.db", "/local/events?db=", "/local/conversation?day=../x", "/local/memories?db=../x.db",
                    "/local/diary?day=..%5Cx", "/local/saves?db=C:x.db", "/local/actors?db=../x.db", "/local/playthroughs?ml=nope", "/local/events?ml=..%5Cx&db=live"):
            assert get(bad)[0] == 400, bad
        if not LAN:
            assert get("/sn/events?api=list")[0] == 404  # SkyrimNet's calls only with lan: yes, or for the in-game page
            assert get("/sn/events?api=list", **{"Origin": "null", "User-Agent": site})[0] == 404
        assert get("/sn/nope")[0] == 404  # and only the read-only ones it lists
        assert get("/sn/nope", **{"Origin": "null", "User-Agent": game})[0] == 404
        assert get("/sn/events?api=list", **{"Origin": "null", "User-Agent": game})[0] in (200, 502)  # 502: the game isn't running
        names = actors(SN, p[0]["db"])  # the DB `has` was read from
        assert ("uuid_mappings" not in has or names) and all(isinstance(i, int) and isinstance(n, str) and n for i, n in names), "uuid_mappings read wrong"
        try:  # the page itself in a headless browser, when Playwright is installed (for working on Loreview; never shipped)
            from playwright.sync_api import sync_playwright
        except ImportError:
            sync_playwright = None
            print("page: not checked in a browser (pip install playwright, then playwright install chromium)")
        if sync_playwright:
            who = names[0][1] if names else "Lydia"  # an older SkyrimNet's DB names nobody: any name still runs the filter
            with sync_playwright() as pw:
                try:
                    b = pw.chromium.launch(channel="msedge")
                except Exception:
                    b = pw.chromium.launch()
                try:
                    pg, errs = b.new_page(), []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.add_init_script("localStorage['snev.align'] = '1'")  # 🔄️ line-up on: its hour marks too
                    pg.goto(f"http://localhost:{srv.server_port}/")
                    pg.wait_for_function("document.querySelectorAll('main [data-i]').length > 0", timeout=30000)
                    pg.wait_for_timeout(2000)  # the context column loads after the chat
                    for name in (who, "dragon"):  # 👥 one NPC, present (names, greying, timeline bars); then a word, by its text
                        pg.evaluate("""name => {
                          document.querySelector("[data-toggle=present]").checked = true;
                          document.querySelector("[data-toggle=present]").dispatchEvent(new Event("change"));
                          const box = document.getElementById("npc"); box.value = name; box.dispatchEvent(new Event("input")); }""", name)
                        pg.wait_for_timeout(500)
                    drawn = pg.evaluate("document.querySelectorAll('main [data-i]').length")
                    # the live feed's ids are hex, the database's numbers: 👥 must take them for the same NPC
                    assert pg.evaluate("actorKey('5ABA8458A177CFFE') === actorKey(JSON.parse('6537683325282668542'))"), "live and database actor ids differ"
                finally:
                    b.close()
            assert not errs, errs
            print(f"page: {drawn} lines drawn in a headless browser, with line-up on and Present: {who}, no errors")
        srv.shutdown()
        print(f"saves: {len(sv)} you made in {len(save_dirs(SN))} folders, {len(tagged)} tagged by SkyrimNet, {len(live)} in the newest playthrough")
        print(f"omnisight: {len(shots)} screenshots in the 40 newest playthroughs, {sum(bool(x['image']) for x in shots)} with their own image on disk, {sum(bool(x['retaken']) for x in shots)} retaken later")
        print(f"ok: {len(p)} playthroughs, {len(r)} logged prompts, {sum(1 for x in r if x['response_payload'])} with responses")
        sys.exit(0)
    try:
        server = Server((LAN_IP if LAN_IP == "0.0.0.0" else "127.0.0.1", PORT), Handler)  # bind first, so the page is up when the browser asks
    except OSError as e:
        taken = e.errno is not None and e.errno in (errno.EADDRINUSE, getattr(errno, "WSAEADDRINUSE", errno.EADDRINUSE))
        print(paint(WARN, f"Port {PORT} is taken: Loreview is probably running already in another window. Use that one, or close it first."
                    if taken else f"Can't listen on port {PORT}: {e.strerror or e}"))
        sys.exit(1)
    servers, lan_failed = [server], None
    if LAN_IP and LAN_IP != "0.0.0.0":  # one address besides this PC's own: the in-game view and this PC's browser use 127.0.0.1
        try:
            servers.append(Server((LAN_IP, PORT), Handler))
        except OSError as e:
            lan_failed = f"{LAN_SAYS}, but {LAN_IP} can't be used ({e.strerror or e}): this PC only"  # the LAN row says it, once
            LAN_IP, LAN = None, False
    url = f"http://localhost:{PORT}/"
    if CONFIG and not os.path.isfile(CONFIG):  # first run: your own copy of the settings, where updates can't reach it
        import shutil
        os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
        shutil.copyfile(DEFAULT_CONFIG, CONFIG)
    if FANCY:
        if os.name == "nt":
            os.system("")  # turns on colour codes in an older console window
        print("\x1b]0;📜 Loreview\x07", end="")  # the window's title
    live = live_ml()
    rest = [n for n in MODLISTS if n != live]
    row = lambda k, v: print(f"  {paint(DIM, f'{k:<9}')}{v}")
    print(f"\n  {paint(GOLD, '📜 Loreview')}  {paint(DIM, f'v{page_version()} · for SkyrimNet')}\n  {paint(DIM, '─' * 46)}")
    row("Open", paint(LINK, url))
    row("Playing", (live or "nothing yet") + (paint(DIM, "   also " + ", ".join(rest)) if rest else ""))
    row("Settings", CONFIG or DEFAULT_CONFIG)
    if lan_failed:
        row("LAN", paint(WARN, lan_failed))
    elif LAN_IP == "0.0.0.0":
        row("LAN", f"{LAN_SAYS}: http://<this PC's IP>:{PORT}/ on any of its networks, Tailscale too")
    elif LAN_IP:
        row("LAN", f"{LAN_SAYS}: devices that reach it open " + paint(LINK, f"http://{LAN_IP}:{PORT}/"))
    elif LAN_SAYS == "tailscale":
        row("LAN", paint(WARN, "tailscale, but it isn't connected: this PC only (start loreview.bat again once it is)"))
    else:
        row("LAN", paint(DIM, "off: this PC only"))
    print()
    for s in servers[1:]:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    if "--no-browser" not in sys.argv:
        import webbrowser
        webbrowser.open(url)
    try:
        import msvcrt  # Windows: any key in this window stops it
    except ImportError:
        msvcrt = None
    if not (msvcrt and sys.stdin.isatty()):  # elsewhere, or started without a console: until it's stopped
        print("Ctrl+C or closing this window stops it.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        sys.exit(0)
    print(f"  {paint('32', '●')} Running. Keep this window open while you play: the page reads SkyrimNet's files through it.\n"
          f"  {paint(DIM, 'Press any key here to stop it (or close the window).')}\n", flush=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        msvcrt.getch()
    except KeyboardInterrupt:
        pass
    for s in servers:
        s.shutdown()
    print(f"  {paint(DIM, '○')} Stopped: the page shows only the live game until you start loreview.bat again.", flush=True)
