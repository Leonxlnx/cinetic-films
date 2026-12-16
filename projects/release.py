"""Local conform and handoff for one approved film. No accounts or network.

Run from the root via queue_run.py. 'proof' decodes the final mux into a private
versioned working folder. Check the movie and strips, then 'accept' with its SHA.
The local delivery has the same relative layout, so the review links travel.
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import guard
from screen import ALL as FILMS, PRODUCT_IDS as V4_IDS, LAUNCH_IDS as V5_IDS, KINETIC_IDS, SOUND_IDS, ROOT, D, P

LAUNCH_IDS = V5_IDS | KINETIC_IDS | SOUND_IDS

PRODUCT_IDS = V4_IDS | LAUNCH_IDS

INDEX = {t[0]: t[3] + ".mp4" for t in FILMS}
WORK = ROOT / "work" / "conform"
CHECK = ROOT / "cinetic-studio" / "scripts" / "review.py"
SHOTS = {
    # Board frames and native coordinates worth examining after encoding.
    "study": (
        [25, 86, 257, 315, 443, 489, 608, 724, 831, 983, 1137, 1295, 1479, 1650, 1721, 1820, 1944, 2012, 2130, 2332, 2428, 2555],
        [(86, 1139, 388), (478, 980, 591), (787, 969, 535), (980, 827, 489),
         (1098, 944, 500), (1605, 1361, 579), (1660, 1356, 444), (1787, 966, 540),
         (1921, 960, 544), (2095, 1064, 446), (2339, 1470, 558), (2412, 442, 511)],
    ),
    "copilot": (
        [32, 85, 205, 308, 392, 448, 503, 642, 779, 863, 965, 1058, 1146, 1236, 1341, 1508, 1594, 1605, 1638, 1772, 1903, 2067, 2225, 2344, 2476, 2594],
        [(28, 838, 544), (429, 945, 625), (874, 887, 525), (939, 850, 507),
         (1082, 1031, 453), (1353, 1108, 570), (1565, 989, 552), (1603, 990, 564),
         (1684, 900, 617), (1903, 851, 158), (2326, 900, 534), (2477, 1069, 845)],
    ),
    "gemini": (
        [16, 93, 154, 252, 365, 479, 557, 642, 766, 869, 938, 1051, 1169, 1290, 1460, 1563, 1690, 1786, 1920, 2095, 2180, 2314, 2407, 2516, 2649],
        [(90, 1149, 456), (166, 1000, 546), (347, 1005, 571), (592, 1216, 342),
         (865, 1114, 556), (1061, 967, 543), (1524, 937, 571), (1591, 1247, 518),
         (1745, 1188, 510), (1879, 899, 576), (2152, 478, 497), (2399, 817, 656)],
    ),
    "writing": (
        [20, 86, 166, 247, 367, 482, 612, 716, 845, 945, 1026, 1084, 1164, 1260, 1359, 1431, 1590, 1714, 1840, 2015, 2144, 2211, 2310, 2417, 2531],
        [(83, 1288, 574), (209, 825, 609), (561, 251, 499), (866, 896, 573),
         (1101, 1169, 561), (1231, 1152, 533), (1260, 1456, 595), (1391, 1417, 575),
         (1673, 850, 530), (1800, 697, 575), (2208, 1166, 724), (2475, 980, 568)],
    ),
    "mindmap": (
        [32, 77, 146, 217, 282, 358, 469, 562, 674, 749, 858, 978, 1116, 1235, 1343, 1436, 1574, 1666, 1796, 1925, 2029, 2140, 2261, 2350, 2455, 2595, 2700],
        [(56, 917, 556), (157, 913, 552), (268, 986, 532), (587, 1045, 605),
         (740, 844, 504), (870, 786, 582), (1169, 1547, 534), (1247, 949, 550),
         (1398, 1426, 383), (1666, 903, 591), (1988, 973, 451), (2266, 924, 551),
         (2481, 819, 625)],
    ),
    "lightroom": (
        [32, 117, 230, 564, 722, 958, 1065, 1207, 1329, 1550, 1877, 2095, 2342, 2523],
        [(71, 943, 430), (541, 1101, 481), (1059, 904, 609), (1223, 1040, 753),
         (1348, 1070, 610), (1771, 902, 805), (2198, 548, 220), (2263, 866, 796)],
    ),
    "lens": (
        [31, 155, 282, 445, 619, 808, 925, 1048, 1285, 1352, 1464, 1612, 1786, 1994, 2250, 2403],
        [(29, 899, 582), (158, 985, 387), (468, 987, 506), (1047, 950, 535),
         (1352, 916, 771), (1460, 1330, 564), (1719, 1048, 543), (1935, 987, 487), (2369, 973, 461)],
    ),
    "framer": (
        [26, 155, 302, 470, 840, 953, 1085, 1216, 1367, 1510, 1671, 1874, 1948, 2130, 2320, 2454],
        [(68, 708, 455), (452, 991, 491), (859, 1356, 561), (1250, 839, 682),
         (1424, 983, 401), (1612, 956, 522), (1822, 1350, 476), (1950, 897, 810), (2287, 1260, 807)],
    ),
    "stellarium": (
        [12, 72, 140, 324, 473, 679, 929, 1049, 1256, 1461, 1586, 1702, 1798, 1880, 2078, 2331, 2437, 2544],
        [(12, 1388, 197), (231, 957, 476), (657, 998, 477), (1208, 988, 539),
         (1565, 1055, 526), (1809, 966, 522), (2226, 1058, 768), (2544, 357, 414)],
    ),
    "shazam": (
        [24, 184, 389, 501, 674, 759, 838, 946, 1147, 1282, 1557, 1696, 1878, 2016, 2185, 2430, 2580],
        [(39, 967, 390), (549, 940, 577), (738, 1047, 613), (890, 1128, 582),
         (1152, 977, 626), (1325, 688, 402), (1555, 1002, 577), (1852, 1103, 424), (2318, 1008, 590)],
    ),
    "airpods": (
        [1, 257, 429, 615, 992, 1916, 2342, 2404, 2462],
        [(430, 923, 466), (615, 1450, 464), (985, 955, 525), (1916, 1438, 700),
         (2216, 1166, 862), (2404, 963, 429)],
    ),
    "figma": (
        [18, 57, 111, 477, 826, 1063, 1200, 1473, 2029, 2445],
        [(58, 959, 948), (844, 1012, 400), (963, 1010, 707), (1350, 966, 539),
         (2036, 1224, 507), (2445, 791, 820), (2699, 788, 382)],
    ),
    "strava": (
        [14, 312, 706, 986, 1364, 1555, 1691, 1896, 2252, 2374],
        [(88, 810, 150), (985, 1031, 551), (1364, 955, 537), (1691, 960, 540),
         (1909, 969, 572), (2243, 1032, 914)],
    ),
    "notion": (
        [3, 570, 925, 1115, 1358, 1615, 1844, 2177, 2562, 2578, 2611],
        [(883, 843, 825), (1003, 897, 288), (1106, 1438, 939), (1467, 195, 540),
         (1701, 765, 537), (1792, 1185, 435), (2581, 1081, 599), (2611, 961, 410)],
    ),
    "ableton": (
        [15, 420, 562, 701, 1126, 1390, 1710, 2410, 2601, 2628, 2672],
        [(15, 933, 704), (570, 940, 545), (1390, 964, 235), (2619, 957, 462), (2628, 1190, 422)],
    ),
}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def cues(slug, override=None):
    rows = read(override or P / slug / "cues.json")
    if isinstance(rows, dict):
        rows = rows["cues"]
    result = []
    for row in rows:
        item = {
            "action": row.get("action") or row.get("role") or row.get("label"),
            "frame": row["frame"],
        }
        assert isinstance(item["action"], str) and item["action"].strip(), row
        assert type(item["frame"]) is int and item["frame"] >= 0, row
        if row.get("evidence") in ("weak", "ambiguous", "match"):
            item.update({k: row[k] for k in ("delay_ms", "correlation", "evidence")})
        result.append(item)
    return sorted(result, key=lambda x: x["frame"])


def check_name(s):
    if re.search(r"(?i)(?:(?<![a-z])[a-z]:[\\/]|/home/[^/\s]+/|/Users/[^/\s]+/|\\\\[\w.-]+\\)", s):
        raise ValueError("Check file for private paths before delivery.")


def film_notes(path, output):
    """Keep the original production notes. Describe the actual screening in the delivery copy."""
    data = path.read_text(encoding="utf-8-sig")
    for old, new in [
        ("This is a private independent study.", "This is an independent motion study."),
        ("is a private creative study", "is a creative study"),
        ("Independent concept film for private review.", "Independent concept film."),
        ("outside this private review.", "outside the scope of this study."),
        ("Keep this film private unless the rights holders authorize publication.",
         "The public screening is an independent design study. No authorization from Ableton has been obtained."),
        ("Any external release needs a separate rights review.",
         "Review rights separately before any distribution or campaign."),
    ]:
        data = data.replace(old, new)
    data = re.sub(r"\[([^\]]+)\]\(https://(?:www\.)?mixkit\.co/(?:terms|license)/[^)]*\)",
                  r"\1", data, flags=re.I)
    if re.search(r"(?i)(?:https?:)?//(?:[\w.-]+\.)?mixkit\.co(?:/|\b)", data):
        raise ValueError("Keep the recording credit without stock library links.")
    check_name(data)
    output.write_text(data, encoding="utf-8")
    return output


def product_plan(slug, planfile=None):
    """Keep the editor's decisions separate from technical measurements."""
    spec = read(planfile or ROOT / "work" / (slug + "-plan.json"))
    assert spec["slug"] == slug and spec["frames"] == 2700
    edit = spec["edit"]
    frames = [b["frame"] for b in edit]
    assert frames[0] == 0 and frames == sorted(set(frames)) and max(frames) < 2700
    checks = spec["details"]
    assert checks and all(0 <= f < 2700 and 0 <= x < 1920 and 0 <= y < 1080 for f,x,y in checks)
    assert len({tuple(c) for c in checks}) == len(checks)
    samples = spec["board"]
    assert samples == sorted(set(samples)) and samples[0] >= 0 and samples[-1] < 2700
    check_name(json.dumps(spec, ensure_ascii=False))
    return samples, checks, edit


def conform(slug, custom, override, source, planfile=None):
    src = source or P / slug / "final.mp4"
    proof = cues(slug, override)
    product = slug in PRODUCT_IDS
    if product:
        study, points, edit = product_plan(slug, planfile)
    else:
        study, points = SHOTS[slug]
        edit = None
    if custom:
        points = custom
    h = digest(src)
    fingerprint = hashlib.sha256(
        json.dumps(
            [proof, study, points, digest(CHECK), digest(CHECK.parents[1] / "assets/review.html")]
            + ([edit] if product else []) + (["--launch"] if slug in LAUNCH_IDS else [])
        ).encode()
    ).hexdigest()[:10]
    base = WORK / slug / (h[:12] + "-" + fingerprint)
    base.mkdir(parents=True, exist_ok=True)
    target = base / INDEX[slug]
    if target.exists():
        assert digest(target) == h, target
    else:
        shutil.copyfile(src, target)
        assert digest(target) == h
    rows = base / "Credits" / (slug + "-timeline.json")
    dump(rows, proof)
    check_name(rows.read_text(encoding="utf-8"))
    rev = base / "Review" / slug
    cmd = [
        sys.executable,
        str(CHECK),
        str(target),
        "--fps",
        "60",
        "--size",
        "1920x1080",
        "--web",
        "--strict-cadence",
        "--minimum",
        "45" if product else "40",
        "--max-peak",
        "-1",
        "--auto",
        "--html",
        "--width",
        "256",
        "--cues",
        str(rows),
        "--out",
        str(rev),
        "--frame",
        *map(str, study),
    ]
    if product:
        plan = base / "Credits" / (slug + "-edit.json")
        dump(plan, edit)
        cmd += ["--edit", str(plan)]
        if slug in LAUNCH_IDS:
            cmd += ["--launch", "--seconds", "45"]
    for x in points:
        cmd.extend(["--detail", *map(str, x)])
    sp.run(cmd, check=True)
    r = read(rev / "report.json")
    assert not r["errors"] and r["file"] == target.name and r["frames"] >= 2400
    assert len(proof) == len(r["contacts"])
    if product:
        assert r["frames"] == 2700 and abs(r["seconds"] - 45) < .001
        assert len(r["edit"]["beats"]) == len(edit)
        assert [f for s in r["sheets"] if s["file"].startswith("edit-")
                for f in s["frames_in_reading_order"]] == [b["sample"] for b in r["edit"]["beats"]]
    assert "../../" + target.name in (rev / "index.html").read_text(encoding="utf8")
    measured = {
        "slug": slug,
        "file": target.name,
        "sha256": h,
        "bytes": target.stat().st_size,
        "frames": r["frames"],
        "seconds": round(r["seconds"], 6),
        "fps": r["fps"],
        "size": r["dimensions"],
        "signal": r["signal"],
        "mix": r["audio"],
        "cues": len(proof),
        "review": (rev / "index.html").relative_to(base).as_posix(),
    }
    if product:
        measured["edit"] = {k:v for k,v in r["edit"].items() if k != "beats"}
        measured["beats"] = len(edit)
    dump(base / "proof.json", measured)
    print("Ready to inspect", base)
    print("SHA-256", h, flush=True)


def accept(slug, stamp):
    """Promote a reviewed hash. Never accept an unreviewed picture or an unrelated destination."""
    assert re.fullmatch("[a-f0-9]{12}-[a-f0-9]{10}", stamp), stamp
    base = WORK / slug / stamp
    info = read(base / "proof.json")
    target = base / INDEX[slug]
    h = info["sha256"]
    assert info["slug"] == slug and h.startswith(stamp[:12])
    assert digest(target) == digest(P / slug / "final.mp4") == h, (
        "The master has changed, conform again."
    )
    assert not read(base / "Review" / slug / "report.json")["errors"]
    poster = P / slug / "poster.jpg"
    credit = P / slug / "credits.md"
    check_name(credit.read_text(encoding="utf-8-sig"))
    assert poster.stat().st_size > 5000 and credit.stat().st_size > 400
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        packed = Path(tmp)
        assets = {
            Path(INDEX[slug]): target,
            Path("Posters") / (slug + ".jpg"): poster,
            Path("Credits") / (slug + ".md"): film_notes(credit, packed / "film-notes.md"),
        }
        for folder in (base / "Review" / slug, base / "Credits"):
            for f in folder.rglob("*"):
                if f.is_file():
                    assets[f.relative_to(base)] = f
        ledger = WORK / slug / "accepted.json"
        old = read(ledger)["files"] if ledger.exists() else {}
        new = {}
        for rel, src in assets.items():
            dest = D / rel
            assert dest.resolve().is_relative_to(D.resolve()) and not dest.is_symlink()
            key = rel.as_posix()
            new[key] = digest(src)
            if dest.exists():
                before = digest(dest)
                if new[key] == before:
                    continue
                if before != old.get(key):
                    raise FileExistsError(f"Local change detected at {dest}")
                backup = WORK / slug / "earlier" / before[:12] / rel
                backup.parent.mkdir(parents=True, exist_ok=True)
                if not backup.exists():
                    shutil.copyfile(dest, backup)
                assert digest(backup) == before
            copy = packed / rel
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, copy)
            assert digest(copy) == new[key]
        for rel in assets:
            if (packed / rel).is_file():
                dest = D / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                (packed / rel).replace(dest)
        assert all(digest(D / rel) == sha for rel, sha in new.items())
        dump(ledger, {"proof": stamp, "summary": info, "files": new})
        print("Delivered locally", D / target.name, h)


if __name__ == "__main__":
    guard.gentle()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["proof", "accept"])
    parser.add_argument("slug", choices=sorted(set(SHOTS) | PRODUCT_IDS))
    parser.add_argument("--detail", nargs=3, type=int, action="append")
    parser.add_argument("--cues", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--stamp")
    a = parser.parse_args()
    if a.action == "proof":
        guard.budget(D)
        conform(a.slug, a.detail, a.cues, a.source)
    else:
        if not a.stamp:
            parser.error("Pass the reviewed proof folder name.")
        accept(a.slug, a.stamp)
