"""Plain-language questions: does the right function come up?

usage: python questions.py --bloodmap EXE --graphify EXE [--each N] [--seed N] FOLDER...

The first sentence of a function's own comment is the question and the function is the answer.
All comments are blanked in the copy both tools read, so neither can just find the sentence.
"""
import argparse, ast, io, json, os, random, re, shutil, subprocess, tempfile, tokenize
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def python_questions(root, copy):
    out = []
    for p in root.rglob("*.py"):
        if {"graphify-out", "bloodmap-out"} & set(p.parts): continue
        rel = p.relative_to(root).as_posix(); src = p.read_text("utf8", "replace").replace("\r\n", "\n")
        try: tree = ast.parse(src); toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
        except (SyntaxError, tokenize.TokenError, ValueError): continue
        lines = src.split("\n")
        for t in toks:
            if t.type == tokenize.COMMENT: lines[t.start[0] - 1] = lines[t.start[0] - 1][:t.start[1]]
        for n in ast.walk(tree):
            if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)): continue
            doc = ast.get_docstring(n)
            if not doc: continue
            d = n.body[0]
            if not isinstance(n, ast.Module): out.append({"q": doc, "name": n.name, "file": rel, "line": n.lineno})
            if d.lineno == getattr(n, "lineno", 0): continue
            lines[d.lineno - 1] = " " * d.col_offset + "0"
            for i in range(d.lineno, d.end_lineno): lines[i] = ""
        (copy / rel).parent.mkdir(parents=True, exist_ok=True); (copy / rel).write_text("\n".join(lines), "utf8")
    return out


def main():
    a = argparse.ArgumentParser(); a.add_argument("--bloodmap", required=True); a.add_argument("--graphify", required=True)
    a.add_argument("--each", type=int, default=40); a.add_argument("--seed", type=int, default=1); a.add_argument("--show", type=int, default=0)
    a.add_argument("--keep-comments", action="store_true", help="easier: the sentence itself stays in the code")
    a.add_argument("folders", nargs="+"); a = a.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="bloodmap-questions-")); (tmp / "home").mkdir()
    env = {**os.environ, "GRAPHIFY_NO_AUTO_REFRESH": "1", "HOME": str(tmp / "home"), "USERPROFILE": str(tmp / "home"), "PYTHONUTF8": "1"}
    exes = {"graphify": str(Path(a.graphify).resolve()), "bloodmap": str(Path(a.bloodmap).resolve())}
    run = lambda cmd, cwd: subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf8", errors="replace").stdout
    print("| Project | Questions | Graphify: in answer | bloodmap: in answer | Graphify: first 5 | bloodmap: first 5 |\n|---|---|---|---|---|---|")
    total = [0] * 5
    try:
        for f in map(Path, a.folders):
            f = f.resolve(); c = tmp / f.name
            if any(f.rglob("*.py")): qs = python_questions(f, c)
            else:
                subprocess.run(["node", str(HERE / "questions.cjs"), str(f), str(c), str(tmp / "q.json")], check=True)
                qs = json.loads((tmp / "q.json").read_text("utf8"))
            if a.keep_comments: shutil.rmtree(c); shutil.copytree(f, c, ignore=shutil.ignore_patterns("graphify-out", "bloodmap-out", "__pycache__"))
            good = []
            for q in qs:
                s = re.split(r"(?<=[.!?])\s|\n\s*\n", re.sub(r"[`*{}]", " ", q["q"]).strip())[0]; s = " ".join(s.split())
                # A question that already says the name proves nothing.
                if 5 <= len(s.split()) <= 25 and not re.search(r"\b" + re.escape(q["name"]) + r"\b", s, re.I) and "test" not in q["file"]: good.append({**q, "q": s})
            seen = [g["q"] for g in good]; good = [g for g in good if seen.count(g["q"]) == 1]
            random.Random(a.seed).shuffle(good); good = good[:a.each]
            run([exes["graphify"], "update", "."], c)
            def ask(q):
                g = re.findall(r"^NODE .*?\[src=(\S+) loc=L(\d+)", run([exes["graphify"], "query", q["q"], "--budget", "2000"], c), re.M)
                b = re.findall(r"^(\S+?):(\d+)  ", run([exes["bloodmap"], "ask", q["q"], "--budget", "2000"], c), re.M)
                return [next((i for i, (p, l) in enumerate(r) if p == q["file"] and int(l) == q["line"]), 999) for r in (g, b)]
            with ThreadPoolExecutor(6) as pool: ranks = list(pool.map(ask, good))
            r = [len(good), sum(x[0] < 999 for x in ranks), sum(x[1] < 999 for x in ranks), sum(x[0] < 5 for x in ranks), sum(x[1] < 5 for x in ranks)]
            total = [x + y for x, y in zip(total, r)]
            print("| " + " | ".join([f.name, str(r[0]), *(f"{100 * x / max(1, r[0]):.0f}%" for x in r[1:])]) + " |", flush=True)
            for q, x in list(zip(good, ranks))[:a.show]: print("  ", x, q["name"], q["file"], "|", q["q"][:110])
        print("| " + " | ".join(["**All**", str(total[0]), *(f"{100 * x / max(1, total[0]):.0f}%" for x in total[1:])]) + " |")
    finally: shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__": main()
