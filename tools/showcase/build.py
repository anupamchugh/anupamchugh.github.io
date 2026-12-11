#!/usr/bin/env python3
"""Builds the client showcase (static HTML, CSS, JS, WebP images, font) into public/showcase/.

Run from anywhere:  python3 -I tools/showcase/build.py            (writes public/showcase/)
                    python3 -I tools/showcase/build.py --out DIR   (writes DIR instead; used to diff against the published page)

Needs cwebp and sips. Inputs, all inside this repo:
  content/apps.json, public/app-icons/   the app list, store names and links, icons
  tools/showcase/src-assets/             origins.json (first commit and commit count) and the Glint captures
  tools/showcase/provenance.json         source and date of every image; the build stops if an image is missing from it
Images marked "frozen" in provenance.json came from files outside this repo; they are kept as published and copied
from public/showcase/img. Every other image is re-encoded from the file the list names, byte for byte the same each run.
"""
import argparse, html, json, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PUBLISHED = ROOT / "public" / "showcase"
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(PUBLISHED))
SITE = pathlib.Path(ap.parse_args().out).resolve()
BLOG = ROOT
GLINT_NEW = HERE / "src-assets" / "glint"
ORIGINS = json.load(open(HERE / "src-assets" / "origins.json"))
PROV = json.load(open(HERE / "provenance.json"))["images"]
BUILT = "25 October 2026"
CONTACT = "mailto:anupamchugh@gmail.com"
BLOG_HOME = "https://anupamchugh.github.io"
GITHUB = "https://github.com/anupamchugh"
NAME = "Anupam Chugh"

esc = html.escape

# ---------------------------------------------------------------- lit-glass colour per app (hand-picked from each icon)
COLORS = {
    "rifflet": "#f2b01e", "common-ground": "#6d2fd9", "playlist-hunter": "#19a7b0", "pinprint": "#b9733c",
    "pastport": "#1f6f7a", "feedloom": "#4a35d8", "flickpot": "#2f8f46", "flyleaf": "#12907c", "getnod": "#6b4bd6",
    "best-face-forward": "#1d7a9a", "breakline-surf": "#0a8fa8", "checkmate-academy": "#6a3fd1",
    "clocktower-table": "#3b3f8f", "docpolish": "#1b8cff", "lineage-mirror": "#4f8a6e", "roamproof": "#1f6f55",
    "swell-window": "#1f7fc4", "the-match-room": "#1a7a58", "trayce": "#2b4c7e",
}
REPO = {  # blog slug -> workspace repo whose history gives the first-commit plate (None = not located)
    "rifflet": "KeyMuse", "common-ground": "PlaceMatch", "playlist-hunter": "MySongs", "pastport": "Pastport",
    "flickpot": None, "flyleaf": "flyleaf", "clocktower-table": "ClocktowerTable", "checkmate-academy": "CheckmateAcademy",
    "feedloom": "Feedloom", "getnod": "nod", "best-face-forward": "FaceFrame", "breakline-surf": "SurfCoach",
    "docpolish": "DocPolish", "lineage-mirror": "LineageMirror", "pinprint": "Pinprint", "roamproof": "RoamProof",
    "swell-window": "Crossing", "the-match-room": "cupcompass-26",
}
DISPLAY = {"common-ground": "Orbits", "playlist-hunter": "EchoHunt"}
MODAL = (HERE / "contact-modal.html").read_text(encoding="utf8")


def lum(hexcolor):
    r, g, b = [int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def on_color(hexcolor):
    """Pick near-black or white text, whichever contrasts more with the glass."""
    l = lum(hexcolor)
    white, black = 1.05 / (l + 0.05), (l + 0.05) / (lum("#0c0d0f") + 0.05)
    return "#ffffff" if white >= black else "#0c0d0f"


def sentence(s):
    s = s.strip()
    s = re.sub(r"\bi\b", "I", s)
    for pat, rep in (("ios", "iOS"), ("macos", "macOS"), ("os", "OS"), ("ai", "AI"), ("ocr", "OCR"), ("rss", "RSS"),
                     ("github", "GitHub"), ("app store", "App Store"), ("bali", "Bali"), ("indonesia", "Indonesia")):
        s = re.sub(r"\b" + pat + r"\b", rep, s, flags=re.I if pat != "os" else 0)
    s = re.sub(r"(?<=[.!?] )([a-z])", lambda m: m.group(1).upper(), s)
    s = s[:1].upper() + s[1:]
    s = s.replace("An RSS", "An RSS")
    return s


def plate_for(slug, repo):
    v = ORIGINS.get(repo or "", {})
    if not v or not v.get("first"):
        return ""
    date = v["first"].split("|")[0]
    y, m, d = date.split("-")
    mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][int(m) - 1]
    return f"First commit {int(d)} {mon} {y} · {int(v['commits']):,} commits"


# ---------------------------------------------------------------- images
USED = set()


def check_provenance(name):
    e = PROV.get(name)
    if not e:
        sys.exit(f"{name} has no entry in provenance.json: add its source and date before it can be published")
    return e


def webp(name, max_h=1100, quality=82, square=None):
    """Return (name, width, height) for img/<name>. A frozen image is copied from the published folder; any other
    image is encoded from the in-repo file that provenance.json names."""
    e = check_provenance(name)
    out = SITE / "img" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    if e["frozen"]:
        keep = PUBLISHED / "img" / name
        if not keep.exists():
            sys.exit(f"{name} is frozen but {keep} is missing")
        if keep.resolve() != out.resolve():
            shutil.copyfile(keep, out)
    else:
        src = ROOT / e["source"]
        if not src.exists():
            sys.exit(f"{name}: source {e['source']} is missing")
        crop = e.get("crop")  # [x, y, width, height] taken from the source before it is resized
        if square:
            cmd = ["cwebp", "-quiet", "-q", str(quality), "-resize", str(square), str(square), str(src), "-o", str(out)]
        else:
            h = crop[3] if crop else int(re.search(r"pixelHeight: (\d+)", subprocess.run(["sips", "-g", "pixelHeight", str(src)], capture_output=True, text=True).stdout).group(1))
            cmd = (["cwebp", "-quiet", "-q", str(quality)] + (["-crop"] + [str(v) for v in crop] if crop else [])
                   + (["-resize", "0", str(max_h)] if h > max_h else []) + [str(src), "-o", str(out)])
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not out.exists():
            sys.exit(f"cwebp failed for {src}: {r.stderr[:200]}")
    dims = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(out)], capture_output=True, text=True).stdout
    w = int(re.search(r"pixelWidth: (\d+)", dims).group(1))
    hh = int(re.search(r"pixelHeight: (\d+)", dims).group(1))
    USED.add(name)
    return name, w, hh


def img(name_wh, alt, cls="", eager=False):
    name, w, h = name_wh
    load = "" if eager else ' loading="lazy"'
    return f'<img src="img/{name}" width="{w}" height="{h}" alt="{esc(alt)}"{load}>'


def phone(name_wh, alt, eager=False, width=None):
    style = f' style="--w:{width}px"' if width else ""
    return f'<div class="phone"{style}>{img(name_wh, alt, eager=eager)}</div>'


# ---------------------------------------------------------------- content
apps = json.load(open(BLOG / "content/apps.json"))
icons = {}
for a in apps:
    slug = a["slug"]
    icons[slug] = webp(f"icon-{slug}.webp", square=192, quality=88)

S = {
    "orbits1": webp("orbits-plan.webp"),
    "orbits2": webp("orbits-tools.webp"),
    "rifflet1": webp("rifflet-make-dark.webp"),
    "echo1": webp("echohunt-chat.webp"),
    "pin1": webp("pinprint-today.webp", max_h=1000),
    "pin2": webp("pinprint-map.webp", max_h=1000),
    "pin3": webp("pinprint-search.webp", max_h=1000),
    "doc_light": webp("docpolish-review-light.webp", max_h=1000),
    "doc_dark": webp("docpolish-review-dark.webp", max_h=1000),
    "brk_dance": webp("breakline-dance-tab.webp", max_h=1000),
    "brk_robot": webp("breakline-robot-dance.webp", max_h=1000),
    "brk1": webp("breakline-home.webp", max_h=1000),
    "brk2": webp("breakline-pose-overlay.webp", max_h=1000),
    "brk3": webp("breakline-result.webp", max_h=1000),
    "brk_next_reading": webp("breakline-next-reading.webp", max_h=1000),
    "brk_next_ball": webp("breakline-next-ball-path.webp", max_h=1000),
    "brk_next_robot": webp("breakline-next-robot.webp", max_h=1000),
    "wo_lens": webp("wearover-lens-mockup.webp", max_h=700),
    "wo4_canvas": webp("wearover4-core-canvas.webp", max_h=800),
    "wo4_mac": webp("wearover4-mac-studio.webp", max_h=800),
    "tn4_chart": webp("ticknote4-chart.webp"),
    "tn4_pulse": webp("ticknote4-pulse.webp"),
    "tn4_options": webp("ticknote4-options.webp"),
    "tn4_mac": webp("ticknote4-mac-studio.webp", max_h=900),
    "orb_agents": webp("orbits-agents-map.webp"),
    "pas1": webp("pastport-home.webp"),
    "pas2": webp("pastport-answer.webp"),
    "trayce1": webp("trayce-trip.webp"),
    "trayce2": webp("trayce-pack.webp"),
    "feed1": webp("feedloom-comic-library.webp"),
    "feed2": webp("feedloom-newsprint-library.webp"),
    "feed3": webp("feedloom-library.webp"),
    "tm1": webp("threadmark-board.webp"),
    "mq1": webp("maquette-tower-unit.webp"),
    "mq2": webp("maquette-send.webp"),
    "rp1": webp("preview-orbits-launch.webp"),
    "rp2": webp("preview-quorion-storyteller.webp"),
    "rp3": webp("preview-glint-portfolio.webp"),
}
G = [webp(f"glint-{i}.webp") for i in (1, 2, 3)]
G_WIDE = webp("glint-scorecard.webp", max_h=700)
GL_WELCOME = webp("glint-live-welcome.webp", max_h=1000)
GL_WATCH = webp("glint-live-watchlist.webp", max_h=1000)
GL_ASK = webp("glint-live-ask.webp", max_h=1000)
GL_ASK_ANSWER = webp("glint-ask-answer.webp", max_h=1000)
GL_LINE_UP = webp("glint-line-rising.webp", max_h=1000)
GL_LINE_DOWN = webp("glint-line-falling-dark.webp", max_h=1000)
GL_LINE_SCRUB = webp("glint-line-scrubbing.webp", max_h=1000)
GL_LINE_LIVE = webp("glint-live-line.webp", max_h=1000)
GL_CANDLES = webp("glint-candles-native.webp", max_h=1000)
MEAMI_LIGHT = webp("meami-ask-light.webp", max_h=1000)
MEAMI_DARK = webp("meami-ask-dark.webp", max_h=1000)
MORE_IMG = {k: webp(f"{k}.webp", max_h=1000) for k in ("lineage-mirror-pattern", "lineage-mirror-journal", "flickpot-table", "flickpot-how-to-play")}


def shots_from(prefix, rows, max_h=900):
    """Every screen worth showing, per app: (key, caption, alt text) -> {key: (image, alt, caption)}."""
    return {key: (webp(f"{prefix}-{key}.webp", max_h=max_h), alt, cap) for key, cap, alt in rows}


ORB = shots_from("orbits-g", [
    ("plan", "Plan", "Orbits Plan screen asking Where to? with starters for a day out, finding food, meeting someone and a date night"),
    ("saved", "Saved places", "Orbits Saved tab listing three saved places with a search box"),
    ("more", "A place, and more like it", "Orbits place screen for Orbit Taste Cafe with category, taste fields and a More like this list"),
    ("taste", "An answer from saved places", "Orbits answering which saved place is closest to one the person liked, with a row showing what it used"),
    ("tools-on", "Tools for this plan", "Orbits Tools for this plan sheet with saved places, maps search, route and weather all switched on"),
    ("tools-off", "Weather switched off", "Orbits Tools for this plan sheet with weather switched off"),
    ("refused", "It says what it cannot do", "Orbits replying that it could not complete a weather question because that tool is turned off"),
    ("history", "History", "Orbits History tab, empty until a place is approved"),
])
QUO = shots_from("quorion-g", [
    ("hub", "Choose your game", "The Quorion game hub listing a clocktower board, Night of the Ninja and Maskmen"),
    ("seat", "Seat the table", "Dealing screen with seven seats around a circle and a list of players waiting to look at their character"),
    ("reveal", "A private reveal", "A reveal screen for one player with a Hide it button and a hand-the-phone-back button"),
    ("night", "The first night, in order", "First night list with the current step highlighted and an instruction for the host"),
    ("mark", "A step that needs a choice", "First night step that asks the host to tap a seat on the table"),
    ("day", "Day: nominations", "Day 1 screen with an Add a nomination button"),
    ("vote", "Votes and the block", "A nomination with a vote counter and an on the block label"),
    ("night2", "Night two", "Night 2 step list with a Done, next button"),
])
XTH = shots_from("xthlete-g", [
    ("discover", "Discover", "Xthlete concept showing Discover with upcoming sample tournaments"),
    ("event", "An event", "Xthlete concept showing a sample tournament with schedule and entry fee"),
    ("rankings", "Rankings", "Xthlete concept showing sample singles rankings"),
    ("profile", "A player", "Xthlete concept showing a sample athlete profile with rank, matches and recent results"),
]) | shots_from("xthlete-g", [
    ("entry", "A demo entry", "Xthlete concept confirming a demo entry saved on this device, with no payment"),
    ("mine", "My events", "Xthlete concept's My events screen listing one saved demo entry"),
])
MN = shots_from("maskmen-g", [
    ("maskmen", "Maskmen", "Maskmen game table: one player against two bots, with a ring and a hand of cards"),
    ("ninja", "Night of the Ninja", "Night of the Ninja companion with four players listed and their honor"),
])

app_by_slug = {a["slug"]: a for a in apps}


def store_name_note(slug):
    """Where the page's short name and the App Store name differ, say what the store calls the app."""
    a = app_by_slug[slug]
    return f"On the App Store as {a['name']}." if slug in DISPLAY else ""


def fact_plate(slug, extra=""):
    a = app_by_slug[slug]
    plat = " + ".join(a.get("platforms", []))
    ver = a.get("version", "")
    ver = f"v{ver}" if ver and ver != "?" else ""
    parts = [p for p in (plat, ver, plate_for(slug, REPO.get(slug))) if p]
    if extra:
        parts.append(extra)
    return " · ".join(parts)


ARROW_UR = '<svg class="ic" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><path d="M4.5 11.5l7-7M6 4.5h5.5V10" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="square"/></svg>'
ARROW_R = '<svg class="ic" viewBox="0 0 24 24" width="30" height="30" aria-hidden="true" focusable="false"><path d="M3 12h17M14 5.5l6.5 6.5-6.5 6.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"/></svg>'


def store_link(slug, label=None):
    a = app_by_slug[slug]
    href = a["href"]
    if "apps.apple.com" in href:
        label = label or "View on the App Store"
    else:
        label = label or "Download from GitHub"
    return f'<a class="go" href="{esc(href)}" rel="noopener">{esc(label)}{ARROW_UR}</a>'


CASES = [
    dict(slug="common-ground", flip=False, extra=store_name_note("common-ground") + " Screens are from a build in development, captured 22 October 2026.",
         body="Pick places, find where your tastes overlap, and plan trips, meetups and date nights with an assistant that runs on the phone.",
         shots=[(S["orbits1"], "Orbits plan screen asking Where to? with starters for a day out, finding food, meeting someone and a date night"),
                (S["orbits2"], "Orbits Tools for this plan sheet with saved places, Apple Maps search, routes and weather all switched on")],
         gallery=list(ORB.values()),
         gallery_note="Screens from the build in development, captured 22 October 2026 in dark mode. A fixture model stands in for the on-device model, so the answer wording is test wording."),
    dict(slug="rifflet", flip=True, extra="",
         body="Describe a tune in a few words, get a four-bar riff, then learn it with Listen, Watch and Play lessons.",
         shots=[(S["rifflet1"], "Rifflet's Make screen with a prompt box, quick idea chips, instrument tabs and a four-bar riff")]),
    dict(slug="playlist-hunter", flip=False, extra=store_name_note("playlist-hunter") + " The screen is from a demo build with a fixed sample catalog, as it says.",
         body="Ask in plain words, get songs ready to play, and save them as a playlist. It grew from the idea of a music agent you can ask instead of guessing why an algorithm picked a song.",
         shots=[(S["echo1"], "EchoHunt's chat suggesting four songs from a demo catalog, with a button to save them as a playlist")]),
    dict(slug="clocktower-table", flip=True, extra="Screens are from the 1.4 playtest build.",
         body="Seat the table, deal each character in private, step through the night in order, then keep the day's nominations and votes. The host runs the table instead of the paperwork.",
         shots=[QUO[k][:2] for k in ("seat", "reveal", "night")],
         gallery=list(QUO.values()),
         gallery_note="Playtest build 1.4, captured 23 October 2026. The hub also holds Night of the Ninja and Maskmen, which are still in development."),
    dict(slug="pinprint", flip=True, extra="The screens were captured on 25 October 2026 from the current source, on the iPhone Duo simulator, with the sample trip bundled in the app. The App Store version is 1.0.",
         body="Plan the day from your saved proof, see a private map built from screenshots and saves, and keep tickets and travel documents local.",
         shots=[(S["pin1"], "Pinprint's Today screen: saved, visited and logged counts, a prompt to log one place, and a travelogue note box"),
                (S["pin2"], "Pinprint's map of the sample Bali 2026 trip, with blue pins for saved places and counts of places, sources and logged"),
                (S["pin3"], "Pinprint's Search screen with an Ask your trip box, a note that the on-device model is available, and an Ask Places box")]),
    dict(slug="breakline-surf", flip=False, extra="The screens were captured on 28 October 2026 from the current source, on the iPhone Duo simulator, with a sample badminton smash. Body position is read on the device.",
         body="I started Breakline for my own surfing while recovering from a broken back. Pick a clip of your surf, skate, golf, tennis or badminton move and see your body position frame by frame, with the angles that matter and nothing uploaded.",
         shots=[(S["brk1"], "Breakline home screen: sport chips for surf, skate, golf and tennis, and buttons to choose surf photos or clips, find surf media or practise a land drill"),
                (S["brk2"], "Breakline pose overlay of a badminton smash at contact, with the elbow at 165 degrees and the front knee at 141 degrees"),
                (S["brk3"], "Breakline session card for the smash: elbow at contact 165 degrees, front knee 141 degrees, 0.70 seconds from load to contact, and a Share with coach button")]),
    dict(slug="pastport", flip=True, extra="The screens use a sample history, not anyone's real browsing.",
         body="Find pages, browsing threads, privacy clues and booking-like visits in your Safari history on Mac. The newer source adds grounded answers and a separate assistant with optional connected tools. On iPhone, the timeline uses photo activity and screenshots you add; iOS does not expose Safari history. The GitHub download is the released Mac app, which may not include every feature described here.",
         shots=[(S["pas1"], "Pastport on macOS showing what you have been into this week, a privacy check and booking pages"),
                (S["pas2"], "Pastport on macOS answering which sites were visited most, in dark mode")], wide=True),
    dict(slug="trayce", flip=False, wide=True, extra="",
         body="Trayce brings together the booking PDFs and screenshots you get from travel sites, airlines and WhatsApp, works out which copy is current and flags what changed. It plans your security trays from a photo of what you packed, with Vision finding the items and Apple Intelligence labelling them, all on the device. The screens use a sample trip; the camera, boarding barcode and LiDAR need a real iPhone.",
         shots=[(S["trayce1"], "Trayce Trip today: Bangalore to Delhi, with a warning that the date, departure and gate changed and the older copy is stale"),
                (S["trayce2"], "Trayce Pack check: a laptop, power bank and liquid found in a sample photo, each with its tray or cabin rule")],
         custom_name="Trayce", custom_description="Your trip, always the latest copy. Your trays, planned before the X-ray.",
         custom_plate="Open source on GitHub · iOS 27 MVP, running in the Simulator",
         custom_href="https://github.com/anupamchugh/trayce"),
    dict(slug="feedloom", flip=False, extra="All three screens are from the next version, which is not on the App Store yet.",
         body="Keep up with links and feeds in a reader with four looks: comic, newsprint, noir and default. A connection to Threadmark for following sources and research is an idea being explored, not a demonstrated integration.",
         shots=[(S["feed1"], "Feedloom's library in its comic skin, dark, with sample bookmarks"),
                (S["feed2"], "Feedloom's library in its newsprint skin, light, with sample bookmarks"),
                (S["feed3"], "Feedloom's library in the default skin, dark")]),
]

STUDIO = [
    dict(id="maquette", name="Maquette", plate=plate_for("", "Maquette") + " · in development",
         body="Photograph the scale model in a property sales office and get a 3D tower: tap a floor and the floors above lift away, tap a flat for its price and availability, then send the buyer a brochure and a site-visit slot.",
         shot=[(S["mq1"], "Maquette's sample Tower B with floor 13 lifted and flat B-1304's card: 3.5 BHK, 1,745 sq ft, available"),
               (S["mq2"], "Maquette's Send to buyer sheet with two weekend site-visit slots, the message and a one-page brochure")], color="#0b1220"),
    dict(id="maskmen", name="Maskmen and Night of the Ninja", plate="Inside the 1.4 hub · in development",
         body="Two card games in one place: play Maskmen against two bots on this device, or run Night of the Ninja as a companion for the physical cards.",
         shot=[MN["maskmen"][:2], MN["ninja"][:2]], color="#7a1627"),
    dict(id="threadmark", name="Threadmark", plate=plate_for("", "threadmark-swift") + " · in development",
         body="An evidence board that turns one question into sources you can check, with a status for every source.",
         shot=[(S["tm1"], "Threadmark evidence board on a sample question about native Swift agent dashboards")], color="#1f6f7a"),
]

HERO_ORDER = ["wearover", "common-ground"]


def lit_style(slug_or_hex, i=0):
    c = COLORS.get(slug_or_hex, slug_or_hex)
    return f'style="--c:{c};--on:{on_color(c)};--i:{min(i, 14)}"'


def head_html():
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{NAME} · iOS apps with on-device AI</title>
<meta name="description" content="{NAME} builds iOS and macOS apps. Explore real screens, App Store and GitHub links, and work in progress.">
<meta name="theme-color" content="#0c0d0f">
<link rel="icon" href="img/icon-common-ground.webp" type="image/webp">
<link rel="preload" href="fonts/Archivo-Variable.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="css/style.css">
<script>if(!matchMedia('(prefers-reduced-motion: reduce)').matches){{document.documentElement.classList.add('dim')}}</script>
</head>
<body>
<a class="skip" href="#work">Skip to the work</a>
<main class="frame">
"""


def hero_html():
    shots = {
        "wearover": (None, "Wearover before and after a festive Diwali shirt"),
        "common-ground": (S["orbits1"], "Orbits plan screen asking Where to?"),
        "rifflet": (S["rifflet1"], "Rifflet's Make screen in dark mode"),
        "pinprint": (S["pin1"], "Pinprint App Store screenshot: Plan the day from your saved proof"),
    }
    cells = []
    cells.append(f"""<header class="pane transom">
  <a class="mark" href="/">{NAME}</a>
  <nav aria-label="Sections"><a href="/">Home</a><a href="/resume/">Résumé</a><a href="#work">Work</a><a href="#apps">All apps</a><a href="#assistants">Assistants</a><a href="/agent-lab/">Agent Lab</a><a href="#studio">In the studio</a><a href="#how">How it is made</a></nav>
</header>""")
    cells.append(f"""<section class="wall hero" id="top" aria-labelledby="h1">
  <div class="pane p-head">
    <h1 id="h1">I build iOS apps with <span class="nb">on-device</span> AI, and I ship them.</h1>
    <p class="lede">Apps from music to travel to chess. Here is the work: real screens, App Store and GitHub links, and what is still in the studio. <a href="#wearover-demo">Explore Wearover, now on the App Store: change what you wear in your own photo.</a></p>
  </div>
  <a class="pane note cobalt p-cta" href="{CONTACT}" rel="noopener"><span>Get in touch</span><span class="arrow">{ARROW_R}</span></a>""")
    for k, slug in enumerate(HERO_ORDER):
        nw, alt = shots[slug]
        name = "Wearover, on the App Store" if slug == "wearover" else DISPLAY.get(slug, app_by_slug[slug]["name"])
        cells.append(f"""  <a class="pane lit p-shot s{k + 1}" {lit_style("#121316" if slug == "wearover" else slug, k)} href="#{'wearover-demo' if slug == 'wearover' else slug}" aria-label="{esc(name)}: see the case">
    {'<div class="phone"><img src="media/diwali-before-after.jpg" width="720" height="1280" alt="Wearover before and after a festive Diwali shirt"></div>' if slug == 'wearover' else phone(nw, alt, eager=(k == 0))}
    {'<span style="position:absolute;bottom:12px;left:12px;background:#121316;color:white;padding:6px 10px;border-radius:6px">Wearover · on the App Store</span>' if slug == "wearover" else ""}
  </a>""")
    cells.append(f"""  <div class="pane p-note"><p>{esc('The app shelf links to App Store listings and a Mac release on GitHub. Screens from development builds are labelled.')}</p></div>""")
    strip = ["playlist-hunter", "feedloom"]
    for k, slug in enumerate(strip):
        a = app_by_slug[slug]
        nm = DISPLAY.get(slug, a["name"])
        cells.append(f"""  <a class="pane lit p-icon i{k + 1}" {lit_style(slug, k + 3)} href="{esc(a['href'])}" rel="noopener" aria-label="{esc(nm)} on the App Store">
    {img(icons[slug], nm + " app icon")}<span>{esc(nm)}</span>
  </a>""")
    cells.append("</section>")
    cells.append('''<section class="wall demo wearover-story" id="wearover-demo" aria-label="Wearover demonstration"><div class="pane p-text"><div class="demo-words"><p class="wearover-kicker">WEAROVER · ON THE APP STORE</p><h2>One photo.<br>A different look.</h2><p>Wearover begins with a photo you already have. Ask for a new look, see the redraw, and keep the one you like.</p><p>The chair study follows the same question on Mac. What did the app understand, and what changed in the image? <a href="/posts/i-want-to-point-at-the-chair/">Read the Agent Journal</a>.</p><ol class="wearover-steps"><li><strong>Choose</strong> a photo</li><li><strong>Imagine</strong> a look</li><li><strong>Keep</strong> your favourite</li></ol><p class="wearover-kicker">COMING NEXT · 3.0.12 IN APP REVIEW</p><p><strong>Lens.</strong> Wearover 3.0.12 is waiting for App Review on iPhone, Mac and Apple Vision Pro. It brings a lens row: Capture, Adjust, Result and Draw. Image Playground runs only after you confirm a redraw. Not released yet.</p><p><a href="https://apps.apple.com/us/app/wearover-restyle-your-outfit/id6766553501">See Wearover on the App Store</a> · <a href="media/wearover-diwali-demo.mp4">Watch the full recording</a> · <a href="/wearover-demo/previews.html">Wearover 4 previews</a></p></div><div class="wearover-visual"><figure><img src="media/wearover-kurta-candidate.webp" alt="Wearover candidate build showing a street photo beside a cream kurta redraw"><figcaption>iPhone capture from the 3.0.8 candidate. Source photo: <a href="https://www.pexels.com/photo/elderly-man-standing-on-the-street-8126956/">RDNE Stock project / Pexels</a>. Release status of this capture has not been verified.</figcaption></figure><div><video controls preload="metadata" playsinline poster="media/diwali-redraw.jpg" src="media/wearover-diwali-short.mp4">Your browser cannot play this video.</video><p>An earlier Diwali recording: watch the request become a look.</p></div><figure class="wearover-lens">''' + img(S["wo_lens"], "Design mockup of the Wearover Lens release: Capture, Adjust, Result and Draw screens") + '''<figcaption>Design mockup of the Lens release, not an app screen. The sample photo is replaced with a plain backdrop.</figcaption></figure><figure class="wearover-lens">''' + img(S["wo4_canvas"], "Wearover 4.0 design mockup: a full-bleed photo canvas where tapping a region adds an @mention to the chat composer, with a 3 by 3 grid") + '''<figcaption>Wearover 4.0 design mockup, not an app screen: tap a part of the photo to @mention it.</figcaption></figure><figure class="wearover-lens">''' + img(S["wo4_mac"], "Wearover 4.0 design mockup: a design studio and a three-pane Mac studio") + '''<figcaption>Wearover 4.0 design mockup: design studio and Mac studio. <a href="/wearover-demo/previews.html">See every Wearover 4 preview and live capture →</a></figcaption></figure><figure><img src="media/wearover-sage-chair-study.webp" alt="A sage-green office chair generated on Mac from a reference photo"><figcaption>Earlier Mac Image Playground study. <a href="https://commons.wikimedia.org/wiki/File:Eurochair_S_20241016_6.jpg">Original chair photo by GirsMontani, CC0</a>.</figcaption></figure></div></div></section>''')
    cells.append('''<section class="wall demo" id="traceshot-demo" aria-label="Traceshot demonstration"><div class="pane p-text"><div class="demo-words"><h2>Traceshot: watch a trace</h2><p>A replay built from public HN and GitHub data. The Hacker News story <a href="https://news.ycombinator.com/item?id=47441546" rel="noopener">Show HN: Three new Kitten TTS models</a> goes in, and its GitHub repository, demo page and the repositories linked in its comments come out as a web. Each strand shows how sure Traceshot is: both sides state it (Observed), one side declares it (Linked), or only a name matches (Needs verification).</p><p>iPhone simulator recording, 12 Nov 2026. The trace was built by a script from public pages rather than a live run, and Traceshot has not been run on a real iPhone yet. <a href="media/traceshot-kitten-hn-trace.mp4">Download the recording</a> (1.1 MB)</p></div><div class="demo-media"><video controls muted preload="metadata" playsinline poster="media/traceshot-poster.jpg" src="media/traceshot-kitten-hn-trace.mp4">Your browser cannot play this video.</video></div></div></section>''')
    cells.append(ticknote4_html())
    cells.append(orbits_agents_html())
    return "\n".join(cells)



def ticknote4_html():
    """Ticknote 4.0: tagged candles (@mention) design, four Xcode renders and the mockup clip."""
    shots = [
        (S["tn4_chart"], "Ticknote 4.0 chart: candles with a dashed EMA 20 line, a cyan @EMA20.cross tag and a lime @RELIANCE.1340CE tag, a watch rule card and a Confirm and Arm button, sample data", "Tap a candle, it becomes a tag."),
        (S["tn4_pulse"], "Ticknote 4.0 Pulse: a 3 by 3 grid of nine names with sparklines and call and put prices, sample data", "3×3 Pulse grid."),
        (S["tn4_options"], "Ticknote 4.0 option rail: in, at and out of the money strike cards with a straddle detail card, sample data", "Option pair rail."),
    ]
    figs = "".join(f'<figure>{img(nw, alt)}<figcaption>{esc(cap)}</figcaption></figure>' for nw, alt, cap in shots)
    return f"""<section class="wall demo" id="ticknote-4" aria-label="Ticknote 4.0 design"><div class="pane frost p-text"><div class="demo-words"><p class="wearover-kicker">TICKNOTE 4.0 · IN THE STUDIO</p><h2>Point at a candle.<br>Ask about it.</h2><p>Ticknote 4.0 puts the chart first. Tap a spot on the candles and it becomes a named tag: cyan for an indicator (<code>@EMA20.cross</code>), lime for a name or a strike (<code>@RELIANCE.1340CE</code>). The tags drop into the Ask bar, which drafts a watch rule. Nothing is armed until you press Confirm, and orders stay locked.</p><p>The phones and the Mac studio are Xcode previews with sample numbers, rendered 8 December 2026 from the SwiftUI views on Ticknote's main branch. The clip is the design mockup the views were built from. Not released.</p></div><div class="demo-media multi"><video controls muted loop preload="metadata" playsinline poster="media/ticknote4-mockup-poster.jpg" src="media/ticknote4-mockup.mp4">Your browser cannot play this video.</video>{figs}</div><figure class="wearover-lens">{img(S["tn4_mac"], "Ticknote 4.0 Mac studio: a nine-name pulse board and saved scans on the left, a candle chart with a scrubber in the middle, and a chat with RRS and ATR sliders on the right, sample data")}<figcaption>Ticknote 4.0 Mac studio, Xcode preview with sample data.</figcaption></figure></div></section>"""


def orbits_agents_html():
    """Orbits: agents travelling real routes on a glowing map (Debug prototype)."""
    vid = PUBLISHED / "media" / "orbits-agents-race.mp4"
    media = (f'<video controls muted loop preload="metadata" playsinline poster="media/orbits-agents-race-poster.jpg" src="media/orbits-agents-race.mp4">Your browser cannot play this video.</video>'
             if vid.exists() else "")
    return f"""<section class="wall demo" id="orbits-agents" aria-label="Orbits agents on the map"><div class="pane frost p-text"><div class="demo-words"><p class="wearover-kicker">ORBITS · IN THE STUDIO</p><h2>Friends on the map,<br>racing to the same place.</h2><p>Each person in a plan becomes an agent that travels a real Apple Maps route: walking, by cab with a traffic factor, or by metro with walks at each end. Routes glow in each person's colour, a glass leaderboard ranks who arrives first, and the leader gets a crown.</p><p>A Debug-only prototype on Orbits' main branch, iPhone simulator, December 2026. The people are made up and the clock runs at 40× real time. Not in a release build.</p></div><div class="demo-media multi">{media}<figure>{img(S["orb_agents"], "Orbits agents on the map: a dark map of Delhi with a cyan walking route for Asha and a glowing amber cab route for Ravi, both heading to Khan Market, with a simulated clock at 40 times real time")}<figcaption>Asha walks, Ravi takes a cab. Simulated clock.</figcaption></figure></div></div></section>"""

def case_html(c, idx):
    slug = c["slug"]
    a = app_by_slug.get(slug)
    nm = c.get("custom_name", DISPLAY.get(slug, a["name"] if a else slug))
    desc = c.get("custom_description") or ("Private Safari history search on Mac, with a newer timeline and assistant in development." if slug == "pastport" else (sentence(a["description"]) if slug != "common-ground" else "Plan your own trips and meetups."))
    shots = c["shots"]
    n = len(shots)
    layout = "stack" if (n >= 3 or c.get("wide")) else "side"
    text = f"""<div class="pane p-text">
    <div class="t-a">
      <h3 id="{slug}-h">{esc(nm)}</h3>
      <p class="plate">{esc(c.get('custom_plate') or ('Mac release on GitHub · newer iPhone and Mac work in development' if slug == 'pastport' else fact_plate(slug)))}</p>
    </div>
    <div class="t-b">
      <p class="blurb">{esc(desc)}</p>
      <p>{esc(c['body'])}{(' ' + esc(c['extra'])) if c['extra'] else ''}</p>
      {f'<a class="go" href="{esc(c["custom_href"])}" rel="noopener">Read the code and watch the demo{ARROW_UR}</a>' if c.get('custom_href') else store_link(slug)}
    </div>
  </div>"""
    screens = []
    for k, (nw, alt) in enumerate(shots):
        frame = phone(nw, alt)
        if c.get("wide") and slug != "trayce":
            frame = frame.replace('class="phone"', 'class="phone win"')
        screens.append(f"""<figure class="pane lit p-screen" {lit_style(slug, idx + k)}>
    {frame}
  </figure>""")
    cls = f"wall case {layout} n{n}" + (" flip" if (c["flip"] and layout == "side") else "") + (" wide" if c.get("wide") else "")
    inner = "\n  ".join([text] + screens) if not (c["flip"] and layout == "side") else "\n  ".join(screens + [text])
    return f"""<section class="{cls}" id="{slug}" aria-labelledby="{slug}-h">
  {inner}
</section>""" + gallery_html(c, idx, nm)


def gallery_html(c, idx, nm):
    """Every captured screen of an app, in a lit pane of its own colour. Open by default; the visitor can fold it."""
    rows = c.get("gallery")
    if not rows:
        return ""
    figs = "\n    ".join(
        f'<figure>{phone(nw, alt, width=220)}<figcaption>{esc(cap)}</figcaption></figure>' for nw, alt, cap in rows
    )
    return f"""
<section class="wall galleries" aria-label="{esc(nm)}: all screens">
  <details class="pane lit p-gallery" {lit_style(c['slug'], idx)} open>
    <summary>All {len(rows)} screens</summary>
    <div class="shots">
    {figs}
    </div>
    <p class="plate">{esc(c['gallery_note'])}</p>
  </details>
</section>"""


def work_html():
    out = ['<h2 class="sr-only" id="work">Selected work</h2>']
    for i, c in enumerate(CASES):
        out.append(case_html(c, i))
        if c["slug"] == "breakline-surf":
            out.append(f'''<section class="wall breakline-extra" id="breakline-next" aria-label="Breakline 1.11, coming next"><div class="pane breakline-extra-inner"><div><p class="breakline-label">BREAKLINE · COMING NEXT · 1.11 IN APP REVIEW</p><h2>A reading in seconds.</h2><p>Breakline 1.10 is on the App Store. Version 1.11 is waiting for App Review, and the moments below are still in progress, not released.</p><ol class="next-list"><li><strong>A measured reading from the demo</strong><span>Tap Try the demo and the contact frame comes back measured in about 3.6 seconds.</span></li><li><strong>Share the robot replay as a video</strong><span>Send the replay without giving Breakline access to Photos.</span></li><li><strong>A ball path you can trust</strong><span>The path is drawn only when the detector confirms the ball.</span></li></ol><p class="breakline-note">iPhone simulator captures, 3 December 2026, from the 1.11 development branch with the built-in demo. The figures are drawn samples, not a real person.</p></div><div class="breakline-shots"><figure>{phone(S["brk_next_reading"], "Breakline cover drive demo at contact: elbow 141 degrees, front knee 156 degrees, with the ball path")}<figcaption>Measured at contact</figcaption></figure><figure>{phone(S["brk_next_ball"], "Breakline cover drive demo at follow-through, with the ball path drawn where the detector confirmed the ball")}<figcaption>Confirmed ball path</figcaption></figure><figure>{phone(S["brk_next_robot"], "Breakline robot replay of a drawn surf pop-up, with a share button")}<figcaption>Robot replay, shareable</figcaption></figure></div></div></section>''')
            out.append(f'''<section class="wall breakline-extra" id="breakline-meals" aria-label="Breakline movement and meals"><div class="pane breakline-extra-inner"><div><p class="breakline-label">BREAKLINE · DEVELOPMENT WORK</p><h2>From movement to meals.</h2><p>Breakline began with surfing. The work grew to include gym sessions, dance and a meal companion built around a trainer’s plan.</p><p class="breakline-note">Dance screens from project documentation available by 10 November 2026. They are development captures; current store availability is not verified.</p><div class="breakline-shots"><figure>{phone(S["brk_dance"], "Breakline Dance screen with options to choose a video or try a demo") }<figcaption>Start with a dance clip</figcaption></figure><figure>{phone(S["brk_robot"], "Breakline robot replay of a sample dance movement") }<figcaption>Replay a movement</figcaption></figure></div></div><div class="meal-story"><p class="breakline-label">THE MEALS EXPLORATION</p><h3>A plan, a plate, a list.</h3><p>The meal assistant work explores reading a trainer’s plan, checking a photographed plate against planned foods, and helping edit a shopping list. The app’s tools and model work are in development; the diagram below is an illustration, not an app screen.</p><ol><li><strong>Plan</strong><span>Turn a trainer’s plan into meal slots.</span></li><li><strong>Plate</strong><span>Compare a photo with planned foods.</span></li><li><strong>Shopping list</strong><span>Review and edit the week’s ingredients.</span></li></ol><div class="meal-demo" id="meal-demo"><p class="breakline-label">INTERACTIVE WALKTHROUGH · SAMPLE DATA</p><h3>Try a week in the kitchen.</h3><p>This is a scripted illustration of the agent workflow. It uses invented data, no model and no connection to Swiggy.</p><div class="demo-buttons" role="group" aria-label="Meal walkthrough steps"><button type="button" data-meal-step="0" aria-pressed="true">1. Plan</button><button type="button" data-meal-step="1" aria-pressed="false">2. Plate</button><button type="button" data-meal-step="2" aria-pressed="false">3. List</button><button type="button" data-meal-step="3" aria-pressed="false">4. Handoff</button></div><div class="demo-result" aria-live="polite"><strong id="meal-demo-title">Plan reader</strong><p id="meal-demo-copy">Sample plan: lunch has rice, tofu and vegetables. The assistant organizes it into a meal slot for review.</p></div><noscript><p>Steps: review a sample plan, compare a plate, edit a list, then review a simulated Swiggy handoff.</p></noscript></div><p class="meal-integration"><strong>Swiggy Instamart · development integration</strong><br>Read-only account, product and cart calls were exercised during development. An experimental handoff lets the person choose items; review and payment are in Swiggy. Production approval and end-to-end ordering are not verified.</p></div></div></section>''')
    out.append(f'''<section class="wall breakline-extra" id="docpolish-preview" aria-label="DocPolish review preview"><div class="pane breakline-extra-inner"><div><p class="breakline-label">DOCPOLISH · PREVIEW</p><h2>A change you can review.</h2><p>DocPolish explores a document workflow where a proposed edit stays visible for you to apply, edit or skip. Once applied to the working copy, it can be undone.</p><p class="breakline-note">Xcode previews rendered 26 November 2026 with invented text. They show two states of the review card, not a complete PDF editing session. Availability in the App Store build is not verified.</p><p><a href="https://apps.apple.com/us/app/docpolish/id6774345224">DocPolish on the App Store</a></p></div><div class="doc-preview-shots"><figure>{img(S["doc_light"], "DocPolish sample PDF change cards in light appearance") }<figcaption>Light appearance</figcaption></figure><figure>{img(S["doc_dark"], "DocPolish sample PDF change cards in dark appearance") }<figcaption>Dark appearance</figcaption></figure></div></div></section>''')
    return "\n".join(out)


def app_desc(slug):
    a = app_by_slug[slug]
    if slug == "common-ground":
        return f"Plan your own trips and meetups. {store_name_note(slug)}"
    return sentence(a["description"])


def more_html():
    """Two live apps without a full case: current screens, captured from source, beside their store links."""
    rows = [
        ("lineage-mirror", "Screens: the Mirror and Journal tabs, from the current source on the iPhone Duo simulator, 25 October 2026. The app says it is for reflection and is not DNA proof.",
         [("lineage-mirror-pattern", "Lineage Mirror's Mirror tab: a headline, a note that it is reflection only and not DNA proof, and a Your Pattern card with two family lines and trait chips", "Mirror"),
          ("lineage-mirror-journal", "Lineage Mirror's Journal tab with three reflection prompts and a journal box asking what was inherited that is worth keeping", "Journal")]),
        ("flickpot", "Screens: the table and the first-run How to Play, from the current source on the iPhone Duo simulator, 25 October 2026. The coins carry market tickers.",
         [("flickpot-table", "Flickpot's table: eleven coins carrying market tickers on a green felt board, with Tiny, Big and All risk buttons above it", "The table"),
          ("flickpot-how-to-play", "Flickpot's How to Play, step 1, Flick a Coin, with a drawing of a coin and a pocket on the table", "How to Play")]),
    ]
    out = []
    for i, (slug, note, shots) in enumerate(rows):
        a = app_by_slug[slug]
        figs = "".join(
            f'<figure>{phone(MORE_IMG[k], alt, width=210)}<figcaption>{esc(cap)}</figcaption></figure>' for k, alt, cap in shots
        )
        out.append(f"""<article class="pane lit p-more" {lit_style(slug, i)}>
    <div class="m-copy">
      <h3>{esc(a['name'])}</h3>
      <p class="plate">{esc('Mac release on GitHub · newer iPhone and Mac work in development' if slug == 'pastport' else fact_plate(slug))}</p>
      <p class="blurb">{esc(sentence(a['description']))}</p>
      <p>{esc(note)}</p>
      {store_link(slug)}
    </div>
    <div class="shots">{figs}</div>
  </article>""")
    return f"""<section class="wall more" aria-labelledby="more-h">
  <div class="pane p-title"><h2 id="more-h">Two more, up close</h2><p>Two of the other live apps, with current screens.</p></div>
  {chr(10).join('  ' + x for x in out)}
</section>"""


def apps_html():
    spans = [4, 4, 4, 6, 3, 3, 3, 3, 6, 4, 4, 4, 6, 6, 3, 3, 3, 3]  # eighteen panes, every row sums to twelve
    cells = []
    for i, a in enumerate(apps):
        slug = a["slug"]
        nm = DISPLAY.get(slug, a["name"])
        sp = spans[i % len(spans)]
        cells.append(f"""<a class="pane lit p-app" {lit_style(slug, i)} style-span="{sp}" href="{esc(a['href'])}" rel="noopener" data-span="{sp}">
    {img(icons[slug], nm + " app icon")}
    <span class="nm">{esc(nm)}</span>
    <span class="ds">{esc(app_desc(slug))}</span>
  </a>""".replace(' style-span="%d"' % sp, ""))
    return f"""<section class="wall apps" id="apps" aria-labelledby="apps-h">
  <div class="pane p-title"><h2 id="apps-h">The app shelf</h2><p>Each pane links to the app on the App Store, or to the download for the Mac app.</p></div>
  {chr(10).join('  ' + c for c in cells)}
</section>"""


def assistants_html():
    ph = "".join(phone(ORB[k][0], ORB[k][1], width=170) for k in ("tools-on", "tools-off", "refused"))
    return f"""<section class="wall assist" id="assistants" aria-labelledby="assist-h">
  <div class="pane p-title"><h2 id="assist-h">Assistants that run on the phone</h2><p>Three of my apps and one client app have one. Each can only use the few tools it is given, and the limits are part of the screen.</p></div>
  <article class="pane frost p-assist a-orbits">
    <div class="a-copy">
      <h3>Orbits</h3>
      <p>The planner has four tools: your saved places, Apple Maps search, routes and weather. Each has a switch. Turn weather off and Orbits says it cannot answer instead of guessing.</p>
      <p class="plate">Build in development, 22 October 2026 · fixture model standing in for the on-device one</p>
    </div>
    <div class="shots">{ph}</div>
  </article>
  <article class="pane frost p-assist a-quorion">
    <div class="a-copy">
      <h3>{esc(app_by_slug["clocktower-table"]["name"])}</h3>
      <p>The host's assistant can call exactly three tools, and nothing else. The model proposes and the rules decide: a suggestion that names a dead seat or an unknown one is thrown out and the plain rule is used instead.</p>
      <p class="plate">In development · covered by unit tests, no screens of it yet</p>
    </div>
    <ol class="a-tools">
      <li><strong>Role counts</strong> Checks that the mix of characters fits the number of players.</li>
      <li><strong>Night order</strong> Works out who wakes, and when, for the first night or any later one.</li>
      <li><strong>Bluff sets</strong> Builds three sets of three characters to bluff with, and refuses when fewer than three qualify.</li>
    </ol>
  </article>
  <article class="pane frost p-assist a-glint">
    <img class="bgblur" src="img/{GL_ASK_ANSWER[0]}" alt="" aria-hidden="true">
    <div class="a-copy">
      <h3>Glint</h3>
      <p>In this captured development build, Ask Glint reads a day of price and volume for a question about BTCUSDT and lists its sources. The captured assistant had no order tools.</p>
      <p class="plate">In development · the answer is from a build that is not merged yet, captured 25 October 2026 on the iPhone Duo simulator, signed out, on the on-device model and live public Binance prices</p>
    </div>
    <div class="shots">
      <div>{phone(GL_ASK, "Ask Glint on the phone: a ticker strip of live BTC and ETH prices, the line that it never places orders, and suggested questions", width=230)}<p>Before you ask. Captured 24 October.</p></div>
      <div>{phone(GL_ASK_ANSWER, "Ask Glint answering why BTCUSDT is moving: the day's change and range, the biggest hourly bar and its volume, with a Sources list under the answer", width=230)}<p>An answer, with its sources. 25 October.</p></div>
    </div>
  </article>
  <article class="pane frost p-assist a-meami" id="meami-stays">
    <img class="bgblur" src="img/{MEAMI_LIGHT[0]}" alt="" aria-hidden="true">
    <div class="a-copy">
      <h3>MeAmi Stays: Ask</h3>
      <p>Ask about a home and your dates in plain words. The answer comes only from MeAmi Stays' public MCP server and its four tools: list_stays, check_availability, quote_stay and start_booking. The on-device model calls them. When it cannot answer, guided rules do, and the answer is labelled "Quick match, no AI".</p>
      <p>An answer with a price, a date or a number of nights the tools never returned is refused. Book asks first, with a plain "Not now", then opens meamistays.com. Nothing is booked or paid in the app.</p>
      <p class="plate">Client work for <a href="https://meamistays.com" rel="noopener">meamistays.com</a> · not released · captured 10 November 2026 on the iPhone simulator, against the live public MCP. In both screens the on-device model answered and the answer passed the check, so it is labelled "On-device AI, checked against the site". The model words it differently each time. Whether it answers on a real phone is not tested yet.</p>
    </div>
    <div class="shots">
      <div>{phone(MEAMI_LIGHT, "MeAmi Stays Ask, light: the question Is Rock House free this weekend, steps for looking up the homes and getting the booking link, the answer that Rock House is free for 13 to 15 Nov at 15,120 rupees for two guests, a card with 2 nights at 7,200 rupees, 720 rupees GST and the total, an On-device AI, checked against the site label, and Book this stay and Next weekend buttons", width=230)}<p>"Is Rock House free this weekend?" Light.</p></div>
      <div>{phone(MEAMI_DARK, "The same MeAmi Stays answer in dark mode: Rock House free Fri 13 to Sun 15 Nov, 15,120 rupees for two guests including 720 rupees GST, with Book this stay and Next weekend buttons", width=230)}<p>The same answer, dark.</p></div>
    </div>
  </article>
</section>"""


def chart_html():
    """Glint's price line chart sheet (four screens) and the native candle chart (one render)."""
    shots = [
        (GL_LINE_UP, "Glint's chart sheet as a price line, with a green line for a rising period, range buttons 1M, 3M, 1Y and All, and a note that the data is a sample and not a live price", "Rising, light. Sample data."),
        (GL_LINE_DOWN, "Glint's chart sheet in dark mode with a red price line for a falling month, and a note that the data is a sample and not a live price", "Falling, dark. Sample data."),
        (GL_LINE_SCRUB, "Glint's price line while scrubbing: a vertical cursor and a dot on the line, with the price and the date and time under the finger shown above the chart", "Scrubbing. Sample data."),
        (GL_LINE_LIVE, "Glint's chart sheet on a live public Binance price for BTCUSDT, with a Line and Candles switch, a green price line and range buttons", "Live: public Binance prices, signed out."),
    ]
    figs = "\n  ".join(
        f'<figure class="pane frost p-screen"><img class="bgblur" src="img/{nw[0]}" alt="" aria-hidden="true">{phone(nw, alt, width=250)}<figcaption>{esc(cap)}</figcaption></figure>'
        for nw, alt, cap in shots
    )
    return f"""<details class="fold" open>
  <summary class="pane frost"><span class="fold-t">The chart sheet and native candles<span class="plate">Glint · five screens · in development</span></span></summary>
  <div class="fold-body">
<section class="wall studio glint chart stack n4" aria-labelledby="chart-h">
  <div class="pane frost p-text">
    <div class="t-a">
      <h3 id="chart-h">The chart sheet</h3>
      <p class="plate">Development capture · 24 October 2026</p>
    </div>
    <div class="t-b">
      <p>Open a name in Glint and its chart starts as one price line. Pick 1M, 3M, 1Y or All, and the line is green or red by how the period went. Touch and drag along it to read the price and the time under your finger. Candles stay one tap away. Three of the four screens are Xcode previews with a fixed sample walk, and the picture says so. The fourth is the running app on live public Binance prices.</p>
    </div>
  </div>
  {figs}
</section>
<section class="wall studio glint candles" aria-labelledby="candles-h">
  <figure class="pane frost p-screen"><img class="bgblur" src="img/{GL_CANDLES[0]}" alt="" aria-hidden="true">{phone(GL_CANDLES, "Glint's native candle chart in dark mode, with candles, two moving-average lines, a stop level, volume bars and a note that the data is a sample and not a live price", width=270)}<figcaption>Native candles. Sample data.</figcaption></figure>
  <div class="pane frost p-text">
    <h3 id="candles-h">Native candles</h3>
    <p>The candle chart, drawn natively instead of in a web view: candles, two moving averages, volume and a stop level, over the same chart frame as the price line. It is the next step after the price line.</p>
    <p class="plate">An Xcode preview with sample data, 24 October 2026. The work is on a branch that is not merged yet, so it is in no build.</p>
  </div>
</section>
  </div>
</details>"""


def studio_html():
    g = G
    gl = f"""<section class="wall studio glint stack n3" id="studio" aria-labelledby="studio-h">
  <div class="pane frost p-text">
    <div class="t-a">
      <h2 id="studio-h">In the studio</h2>
      <p class="blurb">Work that is not out yet. Frosted glass means in development.</p>
    </div>
    <div class="t-b">
    <h3>Glint</h3>
    <p>A native Swift market desk with live watchlists, sector heatmaps, a portfolio view, a chart sheet and a Live Activity that frames the trading day like a cricket innings. Orders stay locked. The three phones and the Lock Screen card below are Xcode previews with sample numbers.</p>
    <p class="plate">{esc(plate_for('', 'glint-swift'))} · in development</p>
    </div>
  </div>
  <figure class="pane frost p-screen"><img class="bgblur" src="img/{g[0][0]}" alt="" aria-hidden="true">{phone(g[0], "Glint's market overview card with a sample NIFTY 50 chart, labelled illustrative and not a live quote")}</figure>
  <figure class="pane frost p-screen"><img class="bgblur" src="img/{g[1][0]}" alt="" aria-hidden="true">{phone(g[1], "Glint's sector heatmap for India with sample sector moves in green and red tiles")}</figure>
  <figure class="pane frost p-screen"><img class="bgblur" src="img/{g[2][0]}" alt="" aria-hidden="true">{phone(g[2], "Glint's portfolio screen with sample positions and a note that profit and loss is missing for some")}</figure>
  <figure class="pane frost p-wide"><img class="bgblur" src="img/{G_WIDE[0]}" alt="" aria-hidden="true">{img(G_WIDE, "Glint's Lock Screen Live Activity: a NIFTY day scorecard showing plus 56 points, 4.0 overs and a closed timer")}<figcaption>The Lock Screen Live Activity: the NIFTY day as a scorecard.</figcaption></figure>
</section>
{chart_html()}
<section class="wall studio glint live" aria-labelledby="live-h">
  <figure class="pane frost p-live"><img class="bgblur" src="img/{GL_WATCH[0]}" alt="" aria-hidden="true">
    <figcaption id="live-h"><strong>Development capture.</strong> Signed out, using public Binance prices on the iPhone Duo simulator, 24 October 2026.</figcaption>
    <div class="shots">
      <div>{phone(GL_WELCOME, "Glint's welcome screen in the latest build")}<p>Welcome</p></div>
      <div>{phone(GL_WATCH, "Glint's watchlist with live public Binance prices for BTC, ETH and a gold contract, and a Sign in banner")}<p>Watchlist, live prices</p></div>
    </div>
  </figure>
  <div class="pane frost p-truth">
    <h3>What is real here</h3>
    <dl>
      <div><dt>Live</dt><dd>Prices for BTC, ETH and gold come straight from Binance's public stream.</dd></div>
      <div><dt>Sample</dt><dd>Positions, profit and loss, the NIFTY chart, the sector heatmap and the Live Activity are Xcode previews with made-up numbers.</dd></div>
      <div><dt>Paper only</dt><dd>Trade tickets in this captured build are simulated; orders are locked.</dd></div>
      <div><dt>Never shown</dt><dd>Any real account, balance or position.</dd></div>
    </dl>
  </div>
</section>"""
    xth = XTH
    xcells = "\n  ".join(
        f'<figure class="pane frost p-screen"><img class="bgblur" src="img/{nw[0]}" alt="" aria-hidden="true">{phone(nw, alt, width=190)}<figcaption>{esc(cap)}</figcaption></figure>'
        for nw, alt, cap in [xth[k] for k in ("discover", "event", "entry", "mine", "rankings", "profile")]
    )
    xt = f"""<section class="wall studio xth stack" aria-labelledby="xth-h">
  <div class="pane frost p-text">
    <div class="t-a">
      <h3 id="xth-h">Xthlete</h3>
      <p class="plate">Concept · first commit 5 Oct 2026 · sample data</p>
    </div>
    <div class="t-b">
      <p>A native SwiftUI concept for tournament discovery, entries, player profiles and rankings. Its navy, white and blue and its court photo come from the public Xthlete site. Every event, price, athlete and ranking is made up, and an entry only saves a note on the phone: nothing is sent and nothing is charged.</p>
    </div>
  </div>
  {xcells}
</section>"""
    smalls = []
    for s in STUDIO:
        shot = s["shot"]
        bgs = f'<img class="bgblur" src="img/{shot[0][0][0]}" alt="" aria-hidden="true">'
        ph = "".join(phone(nw, alt, width=170) for nw, alt in shot)
        smalls.append(f"""<article id="{esc(s['id'])}" class="pane frost p-small">{bgs}
    <h3>{esc(s['name'])}</h3>
    <p>{esc(s['body'])}</p>
    <p class="plate">{esc(s['plate'])}</p>
    <div class="mini">{ph}</div>
  </article>""")
    return gl + "\n" + xt + f"""
<section class="wall studio small" aria-label="More work in development">
  {chr(10).join('  ' + x for x in smalls)}
  <article class="pane frost p-small">
    <h3>Spotter</h3>
    <p>A fitness app that began with an idea for my gym trainer and his bigger plans. It explores on-device movement analysis and coaching.</p>
    <p class="plate">In development</p>
  </article>
</section>"""


def how_html():
    return f"""<section class="wall how" id="how" aria-labelledby="how-h">
  <div class="pane p-text">
    <h2 id="how-h">How it is made</h2>
    <p>New flows start as a clickable prototype, and screens get rendered in Xcode before they ship. These three are Xcode previews, taken on 24 October 2026 with sample data.</p>
  </div>
  <figure class="pane p-render">{phone(S['rp1'], "Xcode preview of the Orbits launch screen, Make something happen")}<figcaption>Orbits, launch screen</figcaption></figure>
  <figure class="pane p-render">{phone(S['rp2'], f"Xcode preview of {app_by_slug['clocktower-table']['name']}'s storyteller comic play screen in dark mode")}<figcaption>{esc(app_by_slug['clocktower-table']['name'])}, dark mode</figcaption></figure>
  <figure class="pane p-render">{phone(S['rp3'], "Xcode preview of Glint's portfolio screen with sample positions")}<figcaption>Glint, sample positions</figcaption></figure>
  <div class="pane p-text steps">
    <p><strong>Prototype first.</strong> A new flow is drawn as a page I can click through before I write Swift.</p>
    <p><strong>Render before it ships.</strong> Xcode previews show dark mode and large text before a build goes out.</p>
    <p><strong>Keep it on the device.</strong> Many of these apps do their thinking on the phone.</p>
  </div>
</section>"""


def close_html():
    return f"""<section class="wall close" aria-labelledby="close-h">
  <div class="pane note oxblood p-big">
    <h2 id="close-h">Have an app that should exist?</h2>
    <p>Tell me what it should do and who it is for.</p>
  </div>
  <a class="pane note cobalt p-go" href="{CONTACT}" rel="noopener"><span>Get in touch</span><span class="arrow">{ARROW_R}</span></a>
  <div class="pane p-links"><a href="{BLOG_HOME}" rel="noopener">Blog</a><a href="{GITHUB}" rel="noopener">GitHub</a></div>
</section>
<footer class="pane foot"><p>{NAME}. App list, links and descriptions come from the blog. Page built {BUILT}.</p></footer>
</main>
<a class="dock" href="{CONTACT}">Get in touch</a>
{MODAL}<script src="js/main.js"></script>
</body>
</html>
"""


def build():
    for sub in ("css", "js", "fonts"):
        (SITE / sub).mkdir(parents=True, exist_ok=True)
    for name in ("Archivo-Variable.ttf", "OFL-Archivo.txt"):
        keep = PUBLISHED / "fonts" / name
        if not keep.exists():
            sys.exit(f"{keep} is missing")
        if keep.resolve() != (SITE / "fonts" / name).resolve():
            shutil.copyfile(keep, SITE / "fonts" / name)
    shutil.copy(HERE / "style.css", SITE / "css/style.css")
    shutil.copy(HERE / "main.js", SITE / "js/main.js")
    page = head_html() + hero_html() + "\n" + work_html() + "\n" + more_html() + "\n" + apps_html() + "\n" + assistants_html() + "\n" + studio_html() + "\n" + how_html() + "\n" + close_html()
    (SITE / "index.html").write_text(page, encoding="utf8")
    used = set(re.findall(r"img/([\w.-]+\.webp)", page))
    if used != USED:
        sys.exit(f"images made but not on the page: {sorted(USED - used)}; on the page but not made: {sorted(used - USED)}")
    if set(PROV) != USED:
        sys.exit(f"provenance.json entries with no image on the page: {sorted(set(PROV) - USED)}")
    for f in (SITE / "img").iterdir():
        if f.name not in used:
            f.unlink()
            print("pruned", f.name)
    print("built", len(page), "bytes;", len(USED), "images,", sum(1 for e in PROV.values() if e["frozen"]), "kept as published")


if __name__ == "__main__":
    build()
