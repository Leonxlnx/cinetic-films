"""Verify the standalone poster artwork and four-bar pattern for the screening copy."""

import hashlib
import json
import re
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "projects"
D = ROOT / "delivery"
EXTRAS = D / "Extras"
sys.path.insert(0, str(ROOT / "work" / "midi-audit"))
import mido


def publish_locally(data, path):
    key = hashlib.sha256(data).hexdigest()
    if path.exists():
        if path.read_bytes() == data:
            print("Already verified", path.name, key)
            return
        raise FileExistsError(f"Changed output at {path}, review before refreshing.")
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    Path(f.name).rename(path)
    assert path.read_bytes() == data
    print("Verified", path.name, key)


def artwork():
    source = P / "figma" / "posters"
    check = json.loads((source / "import.json").read_text(encoding="utf-8-sig"))
    assert [row["poster"] for row in check["frames"]] == ["Serve", "Ace"]
    files = {}
    for row in check["frames"]:
        name = row["poster"] + ".svg"
        blob = (source / name).read_bytes()
        assert hashlib.sha256(blob).hexdigest() == row["sha256"]
        assert row["leaked_pixels"] == 0 and row["outline_IoU"] > 0.99
        root = ET.fromstring(blob)
        assert root.get("viewBox") == "0 0 1920 1080"
        ids = []
        embedded = 0
        for el in root.iter():
            if el != root and el.get("id"):
                ids.append(el.get("id"))
            assert el.tag.split("}")[-1].lower() not in ("script", "foreignobject", "iframe", "a")
            for key, val in el.attrib.items():
                assert not key.lower().startswith("on")
                if key.endswith("href"):
                    assert val.startswith(("#", "data:image/png;base64,"))
                    embedded += int(val.startswith("data:image/png;base64,"))
                assert not re.search(
                    r"url\(\s*['" + '"' + r"]?(?:https?:|file:|/)", val, re.IGNORECASE
                )
        assert embedded >= 1 and ids == check["layer_order"]
        assert {"Ball", "Headline", "Court"}.issubset(set(ids))
        files[name] = blob
        print(name, len(ids), "named elements,", embedded, "embedded PNGs")
    for name in ("README.md", "import.json"):
        files[name] = (source / name).read_bytes()
    with tempfile.TemporaryDirectory(dir=ROOT / "work") as tmp:
        path = Path(tmp) / "Open-Court.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in files.items():
                entry = zipfile.ZipInfo("Open-Court/" + name, date_time=(2026, 12, 12, 0, 0, 0))
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=5)
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None
            assert {Path(f).name: archive.read(f) for f in archive.namelist()} == files
        publish_locally(path.read_bytes(), EXTRAS / path.name)


def pattern():
    src = P / "ableton" / "One-hit.mid"
    file = mido.MidiFile(src)
    assert file.type == 0 and len(file.tracks) == 1 and file.ticks_per_beat == 960
    assert abs(file.length - 16 * 60 / 123) < 0.00001
    tick = 0
    active = {}
    notes = Counter()
    for evt in file.tracks[0]:
        tick += evt.time
        if evt.type == "note_on" and evt.velocity > 0:
            assert evt.note not in active and evt.channel == 9
            active[evt.note] = tick
            notes[tick, evt.note, evt.velocity] += 1
        elif evt.type == "note_off" or evt.type == "note_on":
            assert evt.channel == 9 and active.pop(evt.note) < tick
        elif evt.type == "set_tempo":
            assert abs(mido.tempo2bpm(evt.tempo) - 123) < 0.001
        else:
            assert evt.type in {"track_name", "time_signature", "end_of_track"}
    assert not active and tick == 16 * 960
    target = Counter()
    for step in range(64):
        if step % 16 in (0, 4, 8, 11):
            target[step * 240, 36, 112] += 1
        if step % 7 in (0, 3):
            target[step * 240, 37, 103] += 1
        if step % 4 == 2:
            target[step * 240, 42, 99] += 1
        if step % 16 == 4:
            target[step * 240, 38, 46] += 1
        if step % 16 == 12:
            for k in range(4):
                target[step * 240 + k * 60, 38, 111] += 1
    assert notes == target, notes - target
    print(
        sum(notes.values()),
        "notes, four bars, side stick length 7, snare roll, velocity change, 123 BPM",
    )
    publish_locally(src.read_bytes(), EXTRAS / "One-Hit.mid")


def codex():
    for kind in ("cues", "recordings"):
        data = (ROOT / "film" / (kind + ".json")).read_bytes()
        json.loads(data)
        publish_locally(data, D / "Credits" / ("codex-" + kind + ".json"))


if __name__ == "__main__":
    pattern()
    artwork()
    codex()
