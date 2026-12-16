"""Explore the collection without importing a renderer or requesting any files."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import warnings

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "catalog/films.json"


def resolve(name: str) -> Path:
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Outside the collection: {name}")
    return path


def read(name: str):
    return json.loads(resolve(name).read_text(encoding="utf-8-sig"))


def timecode(frame: int, fps: int) -> str:
    seconds, frames = divmod(frame, fps)
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes:02}:{seconds:02}:{frames:02}"


def list_films(films) -> None:
    print("ID             Work                         Film")
    for item in films:
        print(f"{item['slug']:14} {item['product']:28} {item['title']}")


def details(item) -> None:
    print(f"{item['product']}  /  {item['title']}")
    print(item["description"])
    print(f"{item['frames']} frames at {item['fps']} fps  ·  {item['cues']} cues")
    print(f"Music       {item['music']}")
    print(f"Movie       {item['video']}")
    for kind in ("production", "picture", "sound"):
        print(f"{kind.title():12}{item['project']}/{item[kind]}")
    print(f"Credits     {item['project']}/credits.md")
    print(f"Timeline    {item['timeline']}")


def timeline(item, around: int | None, radius: int) -> None:
    events = read(item["timeline"])
    if around is not None and not 0 <= around < item["frames"]:
        raise ValueError(f"Choose a frame from 0 to {item['frames'] - 1}")
    if radius < 0:
        raise ValueError("Radius must be non-negative")
    print(" Frame   MM:SS:FF    Event")
    for cue in events:
        frame = cue["frame"]
        if around is None or abs(frame - around) <= radius:
            print(f"{frame:6}   {timecode(frame, item['fps'])}    {cue['action']}")


def verify(films, videos: bool) -> None:
    for field in ("slug", "project", "video", "timeline"):
        if len(set(f[field].casefold() for f in films)) != len(films):
            raise ValueError(f"Duplicate {field} in {CATALOG}")
    errors = []
    total = frames = scripts = 0
    for item in films:
        project = item["project"]
        for filename in ["README.md", "credits.md", "cues.json", item["production"],
                         item["picture"], item["sound"]]:
            if not resolve(f"{project}/{filename}").is_file():
                errors.append(f"Missing {project}/{filename}")
        frames += item["frames"]
        events = read(item["timeline"])
        if not events or len(events) != item["cues"]:
            errors.append(f"Incorrect number of cues in {item['timeline']}")
        total += len(events)
        last = 0
        for index, event in enumerate(events):
            frame = event.get("frame")
            if (type(frame) is not int or not last <= frame < item["frames"]
                    or not str(event.get("action", "")).strip()):
                errors.append(f"Invalid event {index} in {item['timeline']}")
                break
            last = frame
        if videos:
            path = resolve(item["video"])
            if not path.is_file() or path.stat().st_size != item["bytes"]:
                errors.append(f"Missing or incomplete movie: {path.name}")
                continue
            with path.open("rb") as stream:
                checksum = hashlib.file_digest(stream, "sha256").hexdigest()
            if checksum != item["sha256"]:
                errors.append(f"Unexpected SHA-256 for {path.name}")
    # Restrict validation to the checked-in source list. Never import project code.
    files = read("catalog/source.json")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for name in files:
            try:
                path = resolve(name)
                raw = path.read_bytes()
                if path.suffix == ".py":
                    compile(raw, name, "exec", dont_inherit=True)
                    scripts += 1
                elif path.suffix == ".json":
                    json.loads(raw)
            except (OSError, SyntaxError, ValueError, UnicodeError) as problem:
                errors.append(f"{name}  {problem}")
    if errors:
        raise ValueError("\n".join(errors))
    print(f"{len(films)} projects  ·  {frames:,} frames  ·  {total:,} cues")
    print(f"{len(files):,} source files  ·  {scripts:,} Python files compiled")
    if videos:
        print(f"{len(films)} local films match the published SHA-256 digests.")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    films = read(CATALOG)
    by_slug = {film["slug"]: film for film in films}
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("list", help="List film IDs and titles")
    for name in ("info", "cues"):
        cmd = commands.add_parser(name, help="Find a film" if name == "info" else "Read a timeline")
        cmd.add_argument("slug", choices=by_slug, metavar="ID", help="Film ID from the list")
        if name == "cues":
            cmd.add_argument("--frame", type=int, help="Center the view on this frame")
            cmd.add_argument("--radius", type=int, default=60, help="Frames on each side")
    cmd = commands.add_parser("verify", help="Check all sources and timelines offline")
    cmd.add_argument("--videos", action="store_true", help="Also read and hash all root MP4s")
    args = parser.parse_args(argv)
    try:
        if args.command == "verify":
            verify(films, args.videos)
        elif args.command == "info":
            details(by_slug[args.slug])
        elif args.command == "cues":
            timeline(by_slug[args.slug], args.frame, args.radius)
        else:
            list_films(films)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
