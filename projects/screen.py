"""Assemble the local screening page for our independent concept films.
Run from the root with --preview to use the review proxies in work/screen-preview.
Without --preview, read the finished local deliveries. No server, network or tracking.
"""

import json
import os
import re
import subprocess as sp
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "projects"
D = ROOT / "delivery"
sys.path.insert(0, str(ROOT / "work/webtest"))
from markdown_it import MarkdownIt

# Slug, feature, movie title, release basename, poster time, local review source, music, short line.
ORIGINALS = [
    (
        "airpods",
        "AirPods Pro 3",
        "After Hours",
        "AirPods-Pro-3",
        1814 / 60,
        "airpods/master-a.mp4",
        "Autofahren · Mauro Urbina",
        "A tap quiets the street. The music takes over.",
    ),
    (
        "figma",
        "Figma",
        "Open Court",
        "Figma-Smart-Animate",
        180 / 60,
        "figma/scratch/open-court-edit.mp4",
        "Minimal Emotion · Alejandro Magaña",
        "Smart animate sends a tennis ball through two posters and onto the court.",
    ),
    (
        "strava",
        "Strava",
        "Stelvio",
        "Strava-Flyover",
        2232 / 60,
        "strava/review/strava-v3g.mp4",
        "B.O.R.N · Eugenio Mininni",
        "Flyover follows the switchbacks of a ride up the Stelvio Pass.",
    ),
    (
        "notion",
        "Notion Calendar",
        "Windy!",
        "Notion-Calendar",
        1701 / 60,
        "notion/prev/v03.mp4",
        "Coffee or Tea · Michael Ramir C.",
        "An illustrator has a cover to draw and a kite to fly. Both at four.",
    ),
    (
        "ableton",
        "Ableton Live 13",
        "One Hit",
        "Ableton-Live-13",
        102 / 60,
        "ableton/cache/wave3.mp4",
        "Dub Techno Groove · Alejandro Magaña",
        "A seven-step rhythm meets a sixteen-step loop in a preview of Live 13’s Step Sequencer.",
    ),
    (
        "codex",
        "Codex",
        "Give It Time",
        "Codex-Persistent-1080p",
        30.5,
        None,
        "The Greatest Comeback · Michael Ramir C.",
        "One prompt, a stubborn lighting bug, and the moment the sun goes down.",
    ),
]

VFX = [
    ("lightroom", "Lightroom", "A Second of Light", "Lightroom-Masking", 1081/60,
     "lightroom/draft-a.mp4", "Escape Velocity · Scott Buckley",
     "Two exposures of the Matterhorn. One question about what to change in the sky."),
    ("lens", "Google Lens", "A Word in Tokyo", "Google-Lens", 1463/60,
     "lens/prev/tokyo-01.mp4", "Neon · Scott Buckley",
     "On a wet night in Tokyo, translating one word leads to a bowl of noodles."),
    ("shazam", "Shazam", "A Song Slips Away", "Shazam-Cold-Funk", 658/60,
     "shazam/cache/preview.mp4", "Cold Funk · Kevin MacLeod",
     "A song drifts past. One tap turns a few seconds of music into a record to keep."),
    ("framer", "Framer", "RIFT", "Framer-RIFT", 20.25,
     "framer/scratch/rift-e.mp4", "Resonance · Scott Buckley",
     "A journal goes live. Follow a single letter from the editor into a sandstone canyon."),
    ("stellarium", "Stellarium", "The Sky, on Your Time", "Stellarium-Time", 1835/60,
     "stellarium/review/whole2.mp4", "The Climb · Scott Buckley",
     "Return to Dallas on April 8, 2024. The moon is about to cover the sun."),
]

AI = [
    ("gemini", "Gemini", "The Lineup", "Gemini-to-Sheets", 1725/60,
     "gemini/prev/lineup-B.mp4", "Origami · Scott Buckley",
     "Three acts on a concert poster dance into showtime order and land in Google Sheets."),
    ("writing", "Apple Intelligence", "Right to the Point", "Apple-Writing-Tools", 1084/60,
     "writing/review/mobile1.mp4", "Waiting TTTT · Loyalty Freak Music",
     "An invitation gets tangled in the details. Writing Tools pulls out the day, time and room."),
    ("mindmap", "NotebookLM", "Where’s the Yellow?", "NotebookLM-Mind-Maps", 2092/60,
     "mindmap/cache/preview.mp4", "Modern Jazz Samba · Kevin MacLeod",
     "Three notes and a mind map explain how a screen makes yellow from red and green light."),
    ("study", "ChatGPT", "Why Five?", "ChatGPT-Study-Mode", 86/60,
     "study/scratch/theorem-b-public.mp4", "Cipher · Kevin MacLeod",
     "A student asks about a triangle. Four copies and a little rearranging reveal the answer."),
    ("copilot", "GitHub Copilot", "Two Sides", "Copilot-Next-Edit", 2047/60,
     "copilot/draft-a.mp4", "Wallpaper · Kevin MacLeod",
     "Change six folds to twelve. Copilot suggests a matching edit in a working drawing program."),
]

PRODUCTS = [
    ("firefox", "Firefox", "Name This Jelly", "Firefox", 23/60,
     "firefox/final.mp4", "Garage Baker · 1000 Handz",
     "A camera at 3,700 metres spots a glowing jellyfish. Keep it in view while you look for a name."),
    ("air", "MacBook Air", "Take Flight", "MacBook-Air-M5", 94/60,
     "air/final.mp4", "Too Fly · Ketsa",
     "One blue butterfly becomes a trio. Follow the clip from the first keystroke to the last edit in Final Cut Pro."),
    ("spotify", "Spotify", "Night Swim", "Spotify", 422/60,
     "spotify/final.mp4", "Pool + Arena · KV",
     "Two songs, one beat per minute apart. A four-bar mix takes us from sunset by the pool to a stadium at night."),
    ("photos", "Google Photos", "First Light", "Google-Photos", 1900/60,
     "photos/final.mp4", "So Good · LiQWYD",
     "A search for balloons brings back a morning in Cappadocia. The flight becomes a short film to share."),
    ("blender", "Blender", "Aperture", "Blender", 687/60,
     "blender/final.mp4", "Monolithic · Nihilore",
     "The default cube becomes a pocket camera. Watch the blades of the aperture close for the first shot."),
]
PRODUCT_IDS = frozenset(f[0] for f in PRODUCTS)
LAUNCHES = [
    ("procreate", "Nibsail", "Windward", "Nibsail-Windward", 2008/60,
     "procreate/final.mp4", "Last Energy For The Day · Loyalty Freak Music",
     "A wind brush fills a tiny sail. Follow a puffin and a single stroke of ink out to sea."),
    ("zero", "v0", "Can a Website Bloom?", "v0-Anthesis", 2038/60,
     "zero/final.mp4", "Horizons · Beat Mekanik",
     "A few words of code turn into veins on a lotus petal. Take the bud to full bloom on a site built in v0."),
    ("logic", "Piplet", "Bell Street", "Piplet-Bell-Street", 1956/60,
     "logic/final.mp4", "This Time is Precious · Nihilore",
     "A bike bell rings twice. Sample one strike, play a chord and take the beat for a ride."),
    ("resolve", "Claude", "How High?", "Claude-How-High", 58/60,
     "resolve/final.mp4", "Trailer · Alexander Nakarada",
     "How high did Kīlauea’s lava fly? Explore a year of fountain heights with Claude and measure one against the Eiffel Tower."),
    ("raycast", "Wefto", "Sunday Fetch", "Wefto-Sunday-Fetch", 2218/60,
     "raycast/final.mp4", "Make Funk · HoliznaCC0",
     "Miso chases a full stop across an illustration. Pin the paws and repeat the knit as the canvas changes shape."),
    ("perplexity", "Perplexity", "Before It Pops", "Perplexity-Before-It-Pops", 92/60,
     "perplexity/final.mp4", "Future Bass - Stellar Echo · AurosonMusic",
     "A patch of colour disappears from a soap bubble. Follow the evidence to two paths of light, a film of water and one last pop."),
    ("nothing", "Kiprill", "A Print That Moves", "Kiprill", 2286/60,
     "nothing/final.mp4", "Baryon · Grumplefunk",
     "Catch twelve instants of a kingfisher’s flight in one print. Tilt the paper to play them back."),
    ("linear", "Codex", "Next Stop, Harbor", "Codex-Next-Stop-Harbor", 1994/60,
     "linear/final.mp4", "Clockwork + The Shadow Weeps · Soularflair",
     "A transit map is missing a stop. A single annotation leads to a code change, a route check and the first train into Harbor."),
]
LAUNCH_IDS = frozenset(f[0] for f in LAUNCHES)
ORIGINAL_LAUNCH_IDS = frozenset(["nothing", "raycast", "procreate", "logic"])
KINETIC = [
    ("descript", "Descript", "Word by Word", "Descript-Word-by-Word", 1234/60,
     "descript/final.mp4", "Funk Trunk · Ketsa (Ketsa.uk)",
     "Turn a count-in into a countdown. Each word you move in the transcript takes its sound and its shot with it."),
    ("affinity", "Affinity", "More River, Please", "Affinity-Meander", 1125/60,
     "affinity/final.mp4", "Between Moments · HoliznaCC0",
     "One last change before the magazine goes to print. How much of the page can you redraw with one point on a riverbank?"),
    ("cursor", "Cursor", "Make It Jump", "Cursor-Make-It-Jump", 2056/60,
     "cursor/final.mp4", "All Out · Grumplefunk",
     "A line of plain English starts a jump. Change its height in code and paint the landing in the June 2026 editor."),
    ("sylloom", "Sylloom", "Play It Again", "Sylloom-Play-It-Again", 887/60,
     "sylloom/final.mp4", "Designed · KV",
     "A lyric finds its beat, syllable by syllable. Watch the words keep the rhythm even with the sound off."),
    ("deepl", "DeepL Pro", "Which You?", "DeepL-Which-You", 2370/60,
     "deepl/final.mp4", "Skyscraper Samba · Scott Buckley (www.scottbuckley.com.au)",
     "How do you say ‘you’ in German? Translate a question for a client, then ask an old friend."),
    ("rive", "Rive", "Press Play", "Rive-Press-Play", 958/60,
     "rive/final.mp4", "Coming Home · Nihilore",
     "A play button learns how to react to your hand and to the music it starts."),
    ("slack", "Slack huddles", "Before Noon", "Slack-Huddles-Before-Noon", 1148/60,
     "slack/final.mp4", "Boulevard · JMHBM (Beat Mekanik)",
     "The magazine needs a cover by noon. A pencil stroke settles the choice on the call. How will the editor who missed it know?"),
    ("cast", "Raycast", "Three Letters", "Raycast-Three-Letters", 976/60,
     "cast/final.mp4", "Master Key · 1000 Handz (1000Handz.com)",
     "Two gigs, two venues. How much of the second invitation can you write with three keystrokes on a Mac?"),
    ("huekin", "Huekin", "Save the Date", "Huekin-Save-the-Date", 1095/60,
     "huekin/final.mp4", "Roller Fever · Loyalty Freak Music",
     "A date disappears into a beautiful pink. Keep it legible across a ticket, a sign and a site as the colour changes."),
    ("cycles", "Linear", "Three Reports", "Linear-Three-Reports", 2079/60,
     "cycles/final.mp4", "Ae/Synch.v6 · techtheist",
     "Three blank PDFs point to the same bug. Follow one fix all the way back to three customers."),
]
KINETIC_IDS = frozenset(f[0] for f in KINETIC)
FICTIONAL = frozenset(("huekin", "sylloom"))
assert len(KINETIC_IDS) == 10 and FICTIONAL < KINETIC_IDS
SOUND = [
    ("askgrok", "Grok Bot", "The Guest List", "Grok-Bot", 164/60,
     "askgrok/preview.mp4", "Black Light · Nihilore",
     "Ask Grok Bot to invite the waitlist to Demo Day. Three bots get 1,200 invitations ready for your approval."),
    ("codexapp", "Codex", "Point to It", "Codex-Point-to-It", 45/60,
     "codexapp/preview.mp4", "Semantic Satiation · Nihilore",
     "Watch a comment in the Codex app turn into a live hover effect. One more prompt makes it work on touchscreens."),
    ("claudecode", "Claude Code", "Play It Again", "Claude-Code-Play-It-Again", 709/60,
     "claudecode/preview.mp4", "Miami Spice · Grumplefunk",
     "Missed that beat? Ask Claude Code for a playhead you can drag. Pull it back and hear it again."),
]
SOUND_IDS = frozenset(f[0] for f in SOUND)
assert len(SOUND_IDS) == 3
# Older public release programs import FILMS as the verified V snapshot.
COLLECTIONS = {"Launch": LAUNCHES, "Products": PRODUCTS, "AI tools": AI, "VFX": VFX, "Originals": ORIGINALS}
FILMS = [row for rows in COLLECTIONS.values() for row in rows]
PREVIOUS = KINETIC + FILMS
ALL = SOUND + PREVIOUS
COLLECTIONS = {"AI & sound": SOUND, "Motion": KINETIC, **COLLECTIONS}
SECTIONS = {row[0]: name for name, rows in COLLECTIONS.items() for row in rows}
EXTRAS = {
    "codexapp": ("Aster.html", "Try the symbol"),
    "claudecode": ("Miami-Spice.html", "Try the waveform"),
    "affinity": ("Meander.pdf", "Print spread"),
    "procreate": ("Windward.html", "Draw a flight path"),
    "zero": ("Anthesis.html", "Open the lotus"),
    "logic": ("Bell-Street.html", "Play the bell"),
    "resolve": ("How-High.html", "Explore the data"),
    "raycast": ("Sunday-Fetch.html", "Try four layouts"),
    "perplexity": ("Soap-Film.html", "Change the film"),
    "nothing": ("Kiprill.html", "Tilt the print"),
    "linear": ("Harbor.html", "Run both routes"),
    "blender": ("Aperture.blend", "Blender scene"),
    "figma": ("Open-Court.zip", "SVG artwork"),
    "ableton": ("One-Hit.mid", "MIDI pattern"),
    "copilot": ("Two-Sides.zip", "Drawing program"),
    "gemini": ("Lineup.csv", "Concert lineup"),
}
assert len(ALL) == len(SECTIONS) == len({row[3] for row in ALL}) == 42


def rel(p, base):
    return quote(Path(os.path.relpath(p, base)).as_posix(), safe="/")


def clipinfo(path):
    probe = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,duration",
            "-of",
            "json",
            str(path),
        ]
    )
    streams = json.loads(probe)["streams"]
    v = next(x for x in streams if x["codec_type"] == "video")
    fps = tuple(map(int, v["avg_frame_rate"].split("/")))
    v["fps"] = fps[0] / fps[1]
    assert any(x["codec_type"] == "audio" for x in streams), path
    return v


def build(preview=False, workprints=None):
    assert preview or not workprints
    workprints = workprints or {}
    assert set(workprints) <= (PRODUCT_IDS | LAUNCH_IDS | KINETIC_IDS | SOUND_IDS)
    preview_dir = "cut-review" if workprints else "screen-preview"
    base = (ROOT / "work" / preview_dir) if preview else D
    covers = base / "Stills"
    covers.mkdir(parents=True, exist_ok=True)
    records = []
    for slug, name, title, filename, t, draft, music, synopsis in ALL:
        clip = D / (filename + ".mp4")
        rough = workprints.get(slug)
        if rough:
            clip = (P / slug / rough).resolve(strict=True)
            assert clip.is_relative_to(P / slug) and clip.suffix == ".mp4" and clip.is_file()
        if workprints and not rough and not clip.is_file():
            continue
        if not clip.is_file():
            if preview and draft and (P / draft).is_file():
                clip = P / draft
            elif "--available" in sys.argv and slug not in {r[0] for r in ORIGINALS}:
                continue
            else:
                raise FileNotFoundError(clip)
        info = clipinfo(clip)
        if rough:
            assert info["fps"] == 60 and int(info["nb_frames"]) == 2700
        if not preview:
            assert info["fps"] == 60 and info["width"] == 1920 and info["height"] == 1080
            assert int(info["nb_frames"]) >= 2400
            if slug in PRODUCT_IDS | LAUNCH_IDS | KINETIC_IDS | SOUND_IDS:
                assert int(info["nb_frames"]) == 2700 and float(info["duration"]) == 45, clip
        assert 0 <= t < float(info["duration"]), (slug, t)
        pic = covers / (slug + ".jpg")
        if (
            not pic.is_file()
            or rough
            or pic.stat().st_mtime < clip.stat().st_mtime
            or "--refresh" in sys.argv
        ):
            sp.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-threads",
                    "2",
                    "-ss",
                    str(max(0, (round(t * 60) - 0.24) / 60)),
                    "-i",
                    str(clip),
                    "-filter_threads",
                    "1",
                    "-vf",
                    "scale=1440:810:flags=lanczos",
                    "-q:v",
                    "2",
                    "-frames:v",
                    "1",
                    "-update",
                    "1",
                    "-y",
                    str(pic),
                ],
                check=True,
            )
        length = float(info["duration"])
        source = (
            D / "Credits.md"
            if slug == "codex"
            else (P / slug / "credits.md" if preview and clip.parent != D else D / "Credits" / (slug + ".md"))
        )
        if rough and not source.is_file():
            text = f"# {title}\n\nWork in progress for local direction review.\n\nMusic by {music.split(' · ')[-1]}."
        else:
            text = source.read_text(encoding="utf-8-sig")
        md = MarkdownIt("commonmark", {"html": False}).enable("table")
        html = md.render(text)

        def local(m, base_dir=source.parent):
            where = m[1].replace("http://creativecommons.org/", "https://creativecommons.org/")
            if re.match(r"^https?://(?:[\w.-]+\.)?mixkit\.co/",where,re.I):
                return ""
            if re.match("^https?://", where):
                return 'href="' + where + '" target="_blank" rel="noopener noreferrer"'
            f = (base_dir / where).resolve()
            if f.is_file() and f.is_relative_to(ROOT):
                return 'href="' + rel(f, base) + '"'
            return ""

        html = re.sub(r'href="([^"]*)"', local, html)
        record = {
            "id": slug,
            "collection": SECTIONS[slug],
            "name": name,
            "title": title + (" · Workprint" if rough else ""),
            "seconds": length,
            "mp4": rel(clip, base),
            "music": music,
            "about": synopsis,
            "still": rel(pic, base),
            "stillFrame": round(t * info["fps"]),
            "w": info["width"],
            "h": info["height"],
            "fps": info["fps"],
            "credits": html,
        }
        if slug in LAUNCH_IDS | KINETIC_IDS:
            record["identity"] = "Fictional product" if slug in ORIGINAL_LAUNCH_IDS | FICTIONAL else "Independent concept"
            process = D / "Studio" / ("Script.html" if slug in KINETIC_IDS else "Entwurf.html")
            comparison = D / "Studio" / "Vergleich.html"
            editions = D / "Studio" / "Fassungen.html"
            if slug in KINETIC_IDS and editions.is_file() and (editions.parent / "Erstschnitt" / (filename + "-A.mp4")).is_file():
                record["editions"] = rel(editions, base) + "#" + slug
            if comparison.is_file():
                record["comparison"] = rel(comparison, base) + "#" + slug
            if process.is_file():
                record["process"] = rel(process, base) + "#" + slug
                record["processLabel"] = "Script rehearsal" if slug in KINETIC_IDS else "Design studies"
        if slug in SOUND_IDS:
            record["identity"] = "Independent concept"
            process = D / "Studio" / "Sound.html"
            if process.is_file():
                record.update(process=rel(process, base) + "#" + slug, processLabel="Sound design")
        if slug == "codex":
            record["uhd"] = rel(D / "Codex-Persistent-4K.mp4", base)
        if slug in EXTRAS:
            extra, label = EXTRAS[slug]
            extra = D / "Extras" / extra
            if extra.is_file():
                record.update(extra=rel(extra, base), extraLabel=label)
        review = (D if clip.parent == D else base) / "Review" / slug / "index.html"
        if review.is_file():
            record["review"] = rel(review, base)
        cover = D / "Poster.jpg" if slug == "codex" else D / "Posters" / (slug + ".jpg")
        if cover.is_file() and not rough:
            record["poster"] = rel(cover, base)
        records.append(record)
    data = json.dumps(records, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    out = base / "Watch.html"
    template = (P / "watch.html").read_text(encoding="utf-8")
    assert template.count("/*FILMS*/") == 1
    out.write_text(
        template.replace("/*FILMS*/", data).replace(
            "CINETIC_PACK", rel(D / "cinetic-studio.zip", base)
        ).replace("CINETIC_REFERENCES", rel(D / "Studio" / "Referenzen.html", base)),
        encoding="utf8",
    )
    print(out, len(records), "films", round(sum(x["seconds"] for x in records), 3), "seconds")


if __name__ == "__main__":
    build("--preview" in sys.argv)
