# Comparing bloodmap with Graphify

You need Python 3, Node.js, a built `bloodmap.exe`, and Graphify in its own environment:

```powershell
python -m venv graphify-env
graphify-env\Scripts\python -m pip install graphifyy==0.9.139
npm install --no-save typescript@6.0.3
```

Then give it one or more project folders. `--runs 3` also times each tool.

```powershell
python bench\compare.py --bloodmap bloodmap.exe --graphify graphify-env\Scripts\graphify.exe --runs 3 C:\path\to\project
```

- `judge.cjs` asks TypeScript which function each call reaches. To use another copy of TypeScript, set
  `TYPESCRIPT` to the path of its `typescript.js`.
- `judge.py` is the judge for Python. It runs the project and records the calls that really happen, so only use
  it on code you trust. It needs Python 3.13 or newer. Run it first; it writes `FOLDER.judge.json`, which `compare.py` picks up:

  ```powershell
  python bench\judge.py C:\path\to\project C:\path\to\project.judge.json C:\path\to\project 60 unittest
  ```

- `compare.py` copies each project, runs both tools on the copy and scores them against the judge.

The published TypeScript results use the `src` folder of each npm package, and the Python results use
CPython's own library with its tests, `pip inspect`, and `graphify update` on a copy of the `email` package.
The published JavaScript results use the npm packages at the versions listed. For express, eslint and mocha we used the
`lib` folder, and for three and svelte the `src` folder. For the others we
used the copies that come bundled with npm, inside its own `node_modules` folder.

## Plain-language questions

```powershell
python bench\questions.py --bloodmap bloodmap.exe --graphify graphify-env\Scripts\graphify.exe C:\path\to\project
```

It uses the first sentence of each function's comment as a question and checks which tool brings that function back.
`--keep-comments` leaves the comments in the code. `questions.cjs` prepares JavaScript and TypeScript.
