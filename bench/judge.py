"""Independent judge for Python: run the project and write down which calls really happen.

usage: python judge.py FOLDER OUT.json REAL SECONDS MODULE [ARGS...]

FOLDER is the copy both tools read; REAL is where the same files run from (often the same folder).
MODULE is run like `python -m MODULE ARGS`. Needs Python 3.13 or newer.
"""
import ast, functools, json, os, runpy, sys, threading, types
from pathlib import Path

root, out, real, seconds, module, *args = sys.argv[1:]
root, real, out = Path(root).resolve(), Path(real).resolve(), Path(out).resolve()
files = {p.relative_to(root).as_posix() for p in root.rglob("*.py") if not {"graphify-out", "bloodmap-out"} & set(p.parts)}
full = {os.path.normcase(str(real / f)): f for f in files}
sites, starts, same, owner = {}, {}, {}, {}
MANY = 5  # a line that runs more different functions than this can call anything, so it is not scored
for f in files:
    try: tree = ast.parse((root / f).read_bytes())
    except (SyntaxError, ValueError): continue
    lines = (root / f).read_text("utf8", "replace").split("\n")
    for n in ast.walk(tree):
        if isinstance(n, ast.Call): sites[f, n.end_lineno, n.end_col_offset] = n.lineno, n.func.end_lineno
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for d in n.decorator_list: sites.setdefault((f, d.end_lineno, d.end_col_offset), (d.lineno, d.end_lineno))
            first = min([n.lineno, *(d.lineno for d in n.decorator_list)])
            starts[f, first] = n.lineno
            if first != n.lineno: same[f"{f}:{first}"] = n.lineno
        if isinstance(n, ast.ClassDef):
            # A constructor counts as its class.
            for m in n.body:
                if isinstance(m, ast.FunctionDef) and m.name == "__init__": owner[f, m.lineno] = f, n.lineno
        if isinstance(n, ast.Lambda): starts.setdefault((f, n.lineno), n.lineno)

names = {}
def rel(path):
    if path not in names: names[path] = full.get(os.path.normcase(os.path.abspath(path))) if path and path[0] != "<" else None
    return names[path]


def wrapped(f):
    """The function inside a wrapper. Mock objects claim to have every attribute, so look directly."""
    try: return object.__getattribute__(f, "__dict__").get("__wrapped__")
    except AttributeError: return getattr(f, "__wrapped__", None) if type(f).__module__ == "functools" else None


def function(f):
    """Where a function is written, looking through wrappers."""
    for _ in range(9):
        if isinstance(f, (staticmethod, classmethod, types.MethodType)): f = f.__func__
        elif isinstance(f, functools.partial): f = f.func
        elif not isinstance(f, type) and wrapped(f) is not None: f = wrapped(f)
        else: break
    # Generator expressions and the hidden calls of `with` are not calls anyone wrote.
    if isinstance(f, types.FunctionType) and f.__name__ not in ("<genexpr>", "__enter__", "__exit__", "__aenter__", "__aexit__"):
        at = rel(f.__code__.co_filename)
        if at: return at, starts.get((at, f.__code__.co_firstlineno), f.__code__.co_firstlineno)


def place(c):
    m = sys.modules.get(c.__module__)
    at = rel(getattr(m, "__file__", None) or "")
    n = c.__dict__.get("__firstlineno__")
    if at and n: return at, starts.get((at, n), n)


def targets(c, first):
    """The place a call goes to, and every place that is as good an answer."""
    if isinstance(c, type):
        own = place(c)
        return own, [own, *(place(b) for b in c.__mro__ if "__init__" in vars(b))]
    if isinstance(c, types.MethodType): c, first = c.__func__, c.__self__
    if not isinstance(c, (types.FunctionType, types.BuiltinFunctionType, functools.partial)) and wrapped(c) is None:
        call = getattr(type(c), "__call__", None)
        if not isinstance(call, types.FunctionType): return None, []
        c, first = call, c
    own = function(c)
    if not own: return None, []
    same_name = [own]
    if first is not sys.monitoring.MISSING:
        for b in (first if isinstance(first, type) else type(first)).__mro__:
            if own[0] and getattr(c, "__name__", None) in vars(b): same_name.append(function(vars(b)[c.__name__]))
    return own, same_name if own in same_name[1:] else [own]


calls, ran, seen, keep, where = {}, set(), set(), [], {}
def on_call(code, offset, c, first):
    f = rel(code.co_filename)
    if not f: return sys.monitoring.DISABLE
    try:
        if (code, offset) not in where:
            line, end, _, col = list(code.co_positions())[offset // 2]
            where[code, offset] = sites.get((f, end, col))
        at = where[code, offset]
        if not at: return sys.monitoring.DISABLE
        key = code, offset, id(c), id(type(first))
        if key in seen: return
        seen.add(key); keep.append(c)
        for n in range(at[0], at[1] + 1): ran.add((f, n))
        own, ok = targets(c, first)
        if own: calls.setdefault((f, *at, *own), set()).update(t for t in ok if t)
    except Exception: pass


def finish():
    mon.set_events(5, 0)
    fix = lambda t: owner.get(t, t)
    joined = {}
    for (f, a, b, *own), ok in list(calls.items()):
        joined.setdefault((f, a, b), {}).setdefault(fix(tuple(own)), set()).update(map(fix, ok))
    busy = {k for k, found in joined.items() if len(found) > MANY and not set.intersection(*found.values())}
    for f, a, b in busy: ran.difference_update((f, n) for n in range(a, b + 1))
    rows = [{"file": f, "line": a, "end": b, "dfile": d, "dline": n, "ok": sorted(ok)} 
            for (f, a, b), found in joined.items() if (f, a, b) not in busy for (d, n), ok in found.items()]
    out.write_text(json.dumps({"files": sorted(files), "calls": rows, "ran": sorted(ran), "same": same}), "utf8")
    os._exit(0)


mon = sys.monitoring
mon.use_tool_id(5, "judge")
mon.register_callback(5, mon.events.CALL, on_call)
mon.set_events(5, mon.events.CALL)
timer = threading.Timer(float(seconds), finish); timer.daemon = True; timer.start()
sys.argv = [module, *args]
sys.path[0] = str(real)
try: runpy.run_module(module, run_name="__main__", alter_sys=True)
except BaseException as e: print("ended:", type(e).__name__, e, file=sys.stderr)
finish()
