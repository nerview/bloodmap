"""Compare bloodmap with Graphify on JavaScript, TypeScript and Python projects, using an independent judge.

Python folders need FOLDER.judge.json next to them, made by judge.py.

usage: python bench/compare.py --bloodmap bloodmap.exe --graphify PATH [--runs N] FOLDER...

Each folder is copied to a temporary place first. Folders named dist/build/out are renamed in
the copy, because Graphify skips them and both tools must read the same files. Minified files
are not scored: everything is on one line, so a line number proves nothing. Graphify runs with
a temporary home folder, so it cannot update skills installed on this computer.
"""
import argparse, json, os, shutil, statistics, subprocess, tempfile, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENAME = {"dist", "build", "out"}


def prepare(src, dst, rename):
    skip = shutil.ignore_patterns("node_modules", ".git", "graphify-out", "bloodmap-out", "codegraph-out", "*.min.js")
    shutil.copytree(src, dst, ignore=skip)
    if not rename: return
    for d in sorted((p for p in dst.rglob("*") if p.is_dir() and p.name in RENAME), reverse=True):
        d.rename(d.with_name(d.name + "_code"))


def edges(graph, files):
    """Call edges as (file, lines, target file, target line). A constructor counts as its class."""
    nodes = {n["id"]: n for n in graph["nodes"]}
    links = graph["links"]
    owner = {e["target"]: e["source"] for e in links
             if e["relation"] == "method" and nodes[e["target"]]["label"].strip(".()") in ("constructor", "__init__")}
    line = lambda s: int(s[1:])
    out = []
    for e in links:
        s, t = nodes[e["source"]], nodes[owner.get(e["target"], e["target"])]
        if e["relation"] == "calls" and s.get("source_file") in files and t.get("source_file") in files:
            lines = {line(x["source_location"]) for x in [e, *e.get("also_seen", [])] if x.get("source_location")}
            out.append((s["source_file"], lines, t["source_file"], line(t["source_location"])))
    return out


def score(graph, judged):
    files = set(judged["files"])
    site, want = defaultdict(lambda: defaultdict(set)), set()
    for c in judged["calls"]:
        call = c["file"], c["dfile"], c["dline"]
        want.add(call)
        # `ok`: a method and the ones it overrides are the same answer when only running the code can tell.
        for t in c.get("ok", [call[1:]]):
            for n in range(c["line"], c["end"] + 1):
                site[c["file"], n][tuple(t)].add(call)
    same = judged.get("same", {})
    all_edges = [(f, at, t, same.get(f"{t}:{n}", n)) for f, at, t, n in edges(graph, files)]
    if "ran" in judged:
        # Python is judged by running it: a line that never ran proves nothing.
        ran = {tuple(r) for r in judged["ran"]}
        all_edges = [e for e in all_edges if any((e[0], n) in ran for n in e[1])]
    hits = [set().union(*(site[e[0], n].get((e[2], e[3]), ()) for n in e[1])) for e in all_edges]
    return len(all_edges), sum(1 for h in hits if h), len(set().union(*hits)), len(want)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--bloodmap", required=True)
    a.add_argument("--graphify", required=True)
    a.add_argument("--runs", type=int, default=0, help="also time each tool this many times")
    a.add_argument("folders", nargs="+")
    a = a.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="bloodmap-bench-"))
    env = {**os.environ, "GRAPHIFY_NO_AUTO_REFRESH": "1", "HOME": str(tmp / "home"), "USERPROFILE": str(tmp / "home")}
    (tmp / "home").mkdir()
    cv, gf = str(Path(a.bloodmap).resolve()), str(Path(a.graphify).resolve())
    tools = {"graphify": ([gf, "update", ".", "--no-cluster"], "graphify-out"), "bloodmap": ([cv, "."], "bloodmap-out")}
    call = lambda cmd, cwd: subprocess.run(cmd, cwd=cwd, env=env, check=True, capture_output=True)

    def accuracy(folder):
        p = tmp / Path(folder).resolve().name
        ready = Path(str(folder).rstrip("/\\") + ".judge.json")
        prepare(folder, p, not ready.exists())
        if not ready.exists():
            subprocess.run(["node", str(HERE / "judge.cjs"), str(p), str(p) + ".json"], check=True, capture_output=True)
            ready = Path(str(p) + ".json")
        judged = json.loads(ready.read_text("utf8"))
        # Python folders cannot be renamed without breaking imports, so files in them are not scored.
        judged["files"] = [f for f in judged["files"] if not RENAME & set(f.split("/")[:-1])]
        kept = set(judged["files"])
        judged["calls"] = [c for c in judged["calls"] if c["file"] in kept and c["dfile"] in kept]
        res = {}
        for name, (cmd, out) in tools.items():
            call(cmd, p)
            res[name] = score(json.loads((p / out / "graph.json").read_text("utf8")), judged)
        return p, len(judged["files"]), res

    try:
        with ThreadPoolExecutor(3) as pool:
            rows = list(pool.map(accuracy, a.folders))
        total = defaultdict(lambda: [0] * 4)
        print("| Project | Files | Calls to find | Graphify found | bloodmap found | Graphify confirmed | bloodmap confirmed |")
        print("|---|---|---|---|---|---|---|")
        pct = lambda x, y: f"{100 * x / max(1, y):.1f}%"
        def row(name, n, r):
            g, c = r["graphify"], r["bloodmap"]
            print(f"| {name} | {n} | {c[3]} | {pct(g[2], g[3])} | {pct(c[2], c[3])} | {pct(g[1], g[0])} | {pct(c[1], c[0])} |")
        for p, n, r in rows:
            row(p.name, n, r)
            for t in r: total[t] = [x + y for x, y in zip(total[t], r[t])]
        row("**All**", sum(n for _, n, _ in rows), total)
        for p, _, _ in rows if a.runs else []:
            # Timed with everything on: map, groups, picture and report.
            for name, (cmd, out) in tools.items():
                cmd = [c for c in cmd if c != "--no-cluster"]
                times = []
                for _ in range(a.runs):
                    shutil.rmtree(p / out, ignore_errors=True)
                    t = time.perf_counter(); call(cmd, p); times.append(time.perf_counter() - t)
                print(f"{p.name}: {name} median {statistics.median(times) * 1000:.0f} ms over {a.runs} first runs")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
