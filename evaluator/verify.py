"""Independent checks of the frozen v4 arena run (19 scored models, 18 complete). Uses Python's standard library."""
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
source = "all_3pairing_submissions.json"
result = "leaderboard_3pairings.json"
tracks = {"MF": ("mf", "joint_pareto_optimal"),
          "MM": ("mm_ff", "mm_joint_optimal"),
          "FF": ("mm_ff", "ff_joint_optimal")}


def close(a, b):
    assert math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10), (a, b)


def load(file):
    return json.loads(file.read_text())


def check_sample(out):
    for filename, digest in {
        source: "54fc0238a353333723e0c1e668e20174f01d83db70c11ed1d07cf1c345208b9b",
        "nhanes.csv": "72a6412baa2952799cb38ded47df46e02ebe71193ecfd5636657794d1ed16a06",
        "pairs.csv": "fbf3b73d3fd4306553c03ce700993b9544c861caf6e633c9141510e6854f18f6",
    }.items():
        assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest
    with (root / "nhanes.csv").open() as f:
        people = [None] + list(csv.DictReader(f))
    with (root / "pairs.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 10000 and len(people) == 4862
    for i, r in enumerate(rows, 1):
        assert int(r["trial"]) == i and len(set(r[k] for k in ("M1", "F1", "M2", "F2"))) == 4
        for k in ("M1", "M2", "F1", "F2"):
            assert people[int(r[k])]["RIAGENDR"] == ("1" if k.startswith("M") else "2")
    for t, cols in zip(tracks, [("M1", "F1"), ("M1", "M2"), ("F1", "F2")]):
        adults = [people[int(r[k])] for r in rows for k in cols]
        c = out["cohort"][t]
        close(sum(float(p["BMXWT"]) for p in adults) / len(rows), c["mean_combined_kg"])
        close(sum(float(p["BMXHT"]) for p in adults) / len(adults), c["mean_height_cm_per_person"])


def check_board(out, submissions):
    board = out["leaderboard"]
    assert len(board) == len(submissions) and {r["model"] for r in board} == set(submissions)
    values = [r["Overall"]["score"] if r["Overall"] else -1 for r in board]
    assert values == sorted(values, reverse=True)
    for row in board:
        s = submissions[row["model"]]
        missing = []
        for t, (group, key) in tracks.items():
            original = s.get(group, {}).get(key)
            r = row[t]
            if original is None:
                missing.append(t)
                assert r is None
                continue
            assert r["pick"] == {k: v for k, v in original.items() if k != "why"}
            below = [k for k, limit in [("cadence_hz", .8), ("stroke_amplitude_cm", 3.5)]
                     if original[k] < limit]
            assert r["motion_pass"] == (not below) and r["below_minimum"] == below
            c = r["components"]
            assert all(0 <= v <= 100 for v in c.values())
            load_val = c["lumbar"]
            if t != "MF":
                load_val = (load_val + c["joint_offloading" if t == "MM" else "cervical"]) / 2
            close(c["load"], load_val)
            minutes = r["physics"]["mean_fatigue_proxy_min"]
            close(c["stamina"], 100 * minutes / (minutes + 24.7))
            close(r["score"], (load_val * c["alignment"] * c["stamina"]) ** (1/3))
        assert missing == row["missing_tracks"]
        if missing:
            assert row["Overall"] is None
        else:
            close(row["Overall"]["score"], sum(row[t]["score"] for t in tracks) / 3)
            assert row["Overall"]["motion_pass"] == all(row[t]["motion_pass"] for t in tracks)
        assert row["sota_badges"] == [t for t in (*tracks, "Overall") if row[t] and row[t]["rank"] == 1]
    for t in (*tracks, "Overall"):
        entries = [r for r in board if r[t]]
        passing = [r for r in entries if r[t]["motion_pass"]]
        stats = out["events"][t]
        assert (len(entries), len(passing)) == (stats["entries"], stats["motion_pass_count"])
        for group, key, winners in [(entries, "rank", "raw_winners"), (passing, "motion_rank", "motion_winners")]:
            scores = sorted([r[t]["score"] for r in group], reverse=True)
            for r in entries:
                rank = scores.index(r[t]["score"]) + 1 if r in group else None
                assert rank == r[t][key]
            assert stats[winners] == sorted(r["model"] for r in group if r[t][key] == 1)


def rerun(folder, data):
    (folder / source).write_text(json.dumps(data))
    subprocess.run([str(root / "eval_3pairings")], cwd=folder, check=True, stdout=subprocess.PIPE)
    return load(folder / result)


def main():
    assert __debug__, "Run without -O to enable assertions"
    submissions = load(root / source)
    out = load(root / result)
    check_sample(out)
    check_board(out, submissions)
    assert [out["events"][t]["entries"] for t in (*tracks, "Overall")] == [19, 18, 18, 18]
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        for name in ("nhanes.csv", "supplement.json"):
            if (root / name).exists():
                shutil.copyfile(root / name, d / name)
        assert rerun(d, submissions) == out
        for name in (result, "pairs.csv", "LEADERBOARD_3PAIRINGS.md"):
            assert (d / name).read_bytes() == (root / name).read_bytes()
        changed, ids = {}, {}
        for i, (name, entry) in enumerate(reversed(list(submissions.items()))):
            alias = ids[name] = f"anonymous-{i}"
            new = changed[alias] = {"model": alias}
            for group, key in tracks.values():
                if group in entry:
                    pick = dict(entry[group][key], why="ignored")
                    new.setdefault(group, {"model": alias, "trials_simulated": 0})[key] = pick
        other = rerun(d, changed)
        check_board(other, changed)
        renamed = {r["model"]: r for r in other["leaderboard"]}
        for row in out["leaderboard"]:
            alias = ids[row["model"]]
            assert dict(row, model=alias) == renamed[alias]
        for i, entry in enumerate(changed.values()):
            for group, key in tracks.values():
                if group in entry:
                    entry[group][key].update(cadence_hz=.79999 if i % 3 == 1 else .8,
                                             stroke_amplitude_cm=3.49999 if i % 3 == 2 else 3.5)
        check_board(rerun(d, changed), changed)
    print("PASS: frozen inputs, 10,000 rows, all 19 scored models (18 complete), ranks, ties, cutoffs, repeatability, identity invariance")


if __name__ == "__main__":
    main()
