#!/usr/bin/env python3
"""foley.py: real recorded sounds for a game, from Freesound. Needs python3, numpy and ffmpeg.

  foley.py search "marble rolling wood" [--max 20] [--n 8]     find recordings (CC0 and CC BY only)
  foley.py build sounds.json                                   fetch, cut, level; writes the sounds, SOURCES.md and CREDITS.txt
  foley.py look sounds.json                                    one picture of every sound, to check by eye
  foley.py reel sounds.json                                    one file with every sound in play order, for a human to hear

Key: a free Freesound API key (freesound.org/apiv2/apply) in $FREESOUND_API_KEY or ~/.freesound_api_key. It is never printed."""
import argparse, json, math, os, subprocess, sys, urllib.parse, urllib.request
import numpy as np
SR = 44100
def key():
    k = os.environ.get("FREESOUND_API_KEY") or (open(os.path.expanduser("~/.freesound_api_key")).read() if os.path.exists(os.path.expanduser("~/.freesound_api_key")) else "")
    if not k.strip(): sys.exit("No Freesound key. Get a free one at freesound.org/apiv2/apply, then put it in ~/.freesound_api_key")
    return k.strip()
def api(path, **q):
    r = urllib.request.Request(f"https://freesound.org/apiv2/{path}?" + urllib.parse.urlencode(q), headers={"Authorization": "Token " + key()})
    try: return json.load(urllib.request.urlopen(r, timeout=30))
    except urllib.error.HTTPError as e: sys.exit(f"Freesound said {e.code} for {path}" + (" (is the key right?)" if e.code == 401 else ""))
def licence(url):
    if "zero" in url: return "CC0"
    if "/by/" in url: return "CC BY " + url.rstrip("/").split("/")[-1]
    return None      # NonCommercial, Sampling+ and anything else: not for a game
def search(a):
    d = api("search/text/", query=a.query, filter=f'duration:[{a.min} TO {a.max}] license:("Creative Commons 0" OR "Attribution")', fields="id,name,duration,license,username,avg_rating,num_downloads", page_size=a.n)
    print(f'{d["count"]} found for "{a.query}"' + ("" if d["count"] else ". Fewer words, or name a different object that makes the same noise."))
    for r in d["results"]: print(f'{r["id"]:>8}  {r["duration"]:6.1f}s  {licence(r["license"]) or "NO":9}  {r["avg_rating"]:.1f}* {r["num_downloads"]:>6}  {r["name"][:52]}  by {r["username"]}')
def source(cfg, sid):
    p = os.path.join(cfg["src"], str(sid)); os.makedirs(cfg["src"], exist_ok=True)
    if not os.path.exists(p + ".json"):
        d = api(f"sounds/{sid}/", fields="id,name,username,license,url,previews,duration")
        if not licence(d["license"]): sys.exit(f'{sid} "{d["name"]}" is {d["license"]}: not usable in a game. Pick another.')
        urllib.request.urlretrieve(d["previews"]["preview-hq-ogg"], p + ".ogg"); json.dump(d, open(p + ".json", "w"), indent=1)
    return json.load(open(p + ".json")), decode(p + ".ogg")
def decode(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def encode(p, a): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-"] + (["-c:a", "libvorbis", "-q:a", "4"] if p.endswith(".ogg") else []) + [p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
def highpass(a, hz):
    if not hz: return a
    f = np.fft.rfftfreq(len(a) * 2, 1 / SR); return np.fft.irfft(np.fft.rfft(a, len(a) * 2) * np.sqrt(f ** 4 / (f ** 4 + hz ** 4)))[:len(a)]
def loudest(a):      # the loudest 50 ms, in dBFS: closer to how loud a short sound FEELS than its peak
    n = int(.05 * SR); return 10 * math.log10(max(1e-12, max(float(np.mean(a[i:i + n] ** 2)) for i in range(0, max(1, len(a) - n), n // 4))))
def events(a, thr=.2, gap=.08):      # where each separate noise in a recording starts
    w = int(.005 * SR); e = np.array([np.abs(a[j:j + w]).max() for j in range(0, len(a) - w, w)]); hot = e > e.max() * thr; out, quiet = [], 1e9
    for i, h in enumerate(hot):
        if h and quiet * .005 >= gap: out.append(i * w)
        quiet = 0 if h else quiet + 1
    return out
def one_shot(a, c):
    ev = events(a, c.get("threshold", .2)); i = c.get("event", 0)
    if i >= len(ev): sys.exit(f'{c["id"]} has {len(ev)} separate noises; event {i} does not exist')
    s = max(0, ev[i] - int(.004 * SR)); x = a[s:s + int(c["seconds"] * SR)].copy(); k = min(len(x), int(min(.6, c["seconds"] * .5) * SR)); x[-k:] *= np.linspace(1, 0, k) ** 1.6; x[:40] *= np.linspace(0, 1, 40); return x, len(ev)
def loop(a, c):      # the steadiest stretch, its end melted into its start so it can go round forever
    m, x = int(c["seconds"] * SR), int(.25 * SR); st = list(range(0, len(a) - m - x, SR // 10))
    if not st: sys.exit(f'{c["id"]} is too short for a {c["seconds"]} s loop')
    lv = [math.sqrt(float(np.mean(a[s:s + m] ** 2))) for s in st]; bump = lambda s: (lambda q: q.std() / (q.mean() + 1e-9))(np.array([math.sqrt(float(np.mean(a[s + j:s + j + 2205] ** 2))) for j in range(0, m, 2205)]))
    s = min((s for s, v in zip(st, lv) if v > max(lv) * .35), key=bump); q = a[s:s + m + x].copy(); t = np.linspace(0, math.pi / 2, x); q[:x] = q[:x] * np.sin(t) + q[m:m + x] * np.cos(t); return q[:m], bump(s)
def config(p):
    c = json.load(open(p)); base = os.path.dirname(os.path.abspath(p)); c["out"] = os.path.join(base, c.get("out", "sfx")); c["src"] = os.path.join(base, c.get("src", "sfx_src")); c.setdefault("sounds", {}); c.setdefault("loops", {}); return c
def build(a):
    c = config(a.config); os.makedirs(c["out"], exist_ok=True); rows, thanks = [], {}
    for n, s in list(c["sounds"].items()) + list(c["loops"].items()):
        d, x = source(c, s["id"]); x = highpass(x, s.get("highpass", 100)); lp = n in c["loops"]; x, extra = loop(x, s) if lp else one_shot(x, s); x = x * 10 ** ((s.get("db", -18) - loudest(x)) / 20); pk = float(np.abs(x).max()); x = x * min(1, .89 / pk); encode(os.path.join(c["out"], n + ".ogg"), x)
        got = loudest(x); note = ("  QUIETER THAN ASKED: a sharp click hits the ceiling first" if got < s.get("db", -18) - 1 else "") + (f"  uneven ({extra:.2f}): listen for the bump going round" if lp and extra > .3 else "")
        print(f'{n:14} {len(x) / SR:5.2f} s  loudest {got:6.1f} dB  peak {20 * math.log10(float(np.abs(x).max())):5.1f} dB' + ("" if lp else f"  (noise {s.get('event', 0) + 1} of {extra})") + note)
        L = licence(d["license"]); rows.append(f'| {n} | {s.get("use", "")} | {d["name"]} | {d["username"]} | {L} | {d["url"]} |'); thanks[d["id"]] = f'"{d["name"]}" by {d["username"]} ({L}, cut and levelled) {d["url"]}'
    open(os.path.join(c["out"], "SOURCES.md"), "w").write("# Sounds\n\nReal recordings from Freesound (HQ previews), cut and levelled.\n\n| file | what it is for | recording | by | licence | link |\n|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    by = [t for t in thanks.values() if "CC BY" in t]; cc0 = [t for t in thanks.values() if "CC BY" not in t]; open(os.path.join(c["out"], "CREDITS.txt"), "w").write("Sounds from Freesound.\n\nMust be credited (CC BY):\n" + ("\n".join(by) or "none") + "\n\nWith thanks (CC0):\n" + ("\n".join(cc0) or "none") + "\n"); print(f'{len(rows)} sounds in {c["out"]}. {len(by)} recordings must be credited: see CREDITS.txt')
def look(a):
    c = config(a.config); names = list(c["sounds"]) + list(c["loops"]); H, W = 128, 256; cols = 4; rows = math.ceil(len(names) / cols); im = np.zeros((rows * (H + 6), cols * (W + 6)), np.uint8)
    for i, n in enumerate(names):
        x = decode(os.path.join(c["out"], n + ".ogg")); x = np.pad(x, (0, max(0, 2048 - len(x)))); st = np.linspace(0, len(x) - 1024, W).astype(int); S = np.array([np.abs(np.fft.rfft(x[s:s + 1024] * np.hanning(1024))) for s in st]).T; b = np.geomspace(3, 500, H + 1).astype(int); G = np.array([S[lo:max(lo + 1, hi)].max(0) for lo, hi in zip(b, b[1:])])[::-1]; G = 20 * np.log10(G + 1e-6); G = np.clip((G - G.max() + 60) / 60, 0, 1); r, k = divmod(i, cols); im[r * (H + 6):r * (H + 6) + H, k * (W + 6):k * (W + 6) + W] = (G * 255).astype(np.uint8)
    p = os.path.join(c["out"], "look.png"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{im.shape[1]}x{im.shape[0]}", "-i", "-", "-frames:v", "1", p], input=im.tobytes(), check=True); print(p); [print(f"row {i // cols + 1}, column {i % cols + 1}: {n}") for i, n in enumerate(names)]
def reel(a):
    c = config(a.config); order = c.get("reel") or [[n, None] for n in list(c["sounds"]) + list(c["loops"])]; t, parts = .3, []
    for n, gap in order: x = decode(os.path.join(c["out"], n + ".ogg")); x = np.tile(x, 2) if n in c["loops"] else x; parts.append((t, x)); print(f"{t:5.1f} s  {n}"); t += gap if gap is not None else len(x) / SR + .35
    out = np.zeros(int((max(s + len(x) / SR for s, x in parts) + .3) * SR), np.float32)
    for s, x in parts: i = int(s * SR); out[i:i + len(x)] += x
    p = os.path.join(c["out"], "reel.mp3"); encode(p, out); print(p, f"{len(out) / SR:.1f} s, peak {np.abs(out).max():.2f}" + ("  CLIPS" if np.abs(out).max() > 1 else ""))
P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = P.add_subparsers(dest="cmd", required=True); q = sub.add_parser("search"); q.add_argument("query"); q.add_argument("--min", type=float, default=0); q.add_argument("--max", type=float, default=20); q.add_argument("--n", type=int, default=8); q.set_defaults(f=search)
for n, f in (("build", build), ("look", look), ("reel", reel)): q = sub.add_parser(n); q.add_argument("config"); q.set_defaults(f=f)
a = P.parse_args(); a.f(a)
