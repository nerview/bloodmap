# bloodmap

**See how a project fits together and trace what calls what.**

bloodmap maps files, types, functions, imports and calls in JavaScript, TypeScript, Python, Go and Rust.
It also reads Markdown documents and links them to the code they mention.
You can ask in plain words, let an AI assistant ask for you, or click through a map. It is written in
[Blood](https://github.com/anomalyco/blood), runs on your computer and sends nothing anywhere.

> **Early version.** Tested on Windows 11 x64.
> Blood itself is pre-alpha, so a newer Blood release may not build this code.

## Use it

Download `bloodmap.exe` from [Releases](https://github.com/nerview/bloodmap/releases/latest), or [build it](#build-it) yourself.
The program is not signed, so Windows may warn you the first time you run it.

```powershell
.\bloodmap.exe C:\path\to\project
```

This writes three files to `bloodmap-out` inside the project:

- `map.html`: the map. Open it in a browser; it works without internet.
- `REPORT.md`: the most connected parts, import loops and groups.
- `graph.json`: the full map as data, for other tools.

It reads `.js`, `.mjs`, `.cjs`, `.jsx`, `.ts`, `.mts`, `.cts`, `.tsx`, `.py`, `.go` and `.rs`,
and the documents `.md`, `.mdx` and `.markdown`.
It skips TypeScript declaration files, `node_modules`, Python virtual environments and hidden folders.
For Go, start at the folder containing `go.mod` so package imports can resolve.
For Rust, start at the crate root to include the modules under `src`.

## Ask questions

Run these inside the project, or add `--in FOLDER`. They read the code fresh each time, so the
answers are never out of date.

| Command | Answers |
|---|---|
| `bloodmap ask "how are failed tests reported?"` | Which parts fit this question? |
| `bloodmap find NAME` | Where is it? |
| `bloodmap callers NAME` | What calls it? |
| `bloodmap callees NAME` | What does it call? |
| `bloodmap affected NAME` | What could break if it changes? |
| `bloodmap path A B` | How does A lead to B? |
| `bloodmap explain NAME` | Everything about one thing |
| `bloodmap outline FILE` | What is in this file? |
| `bloodmap importers FILE` | Which files import it? |
| `bloodmap section HEADING` | What does the document say under this heading? |
| `bloodmap hubs` | What is the most connected? |
| `bloodmap cycles` | Which files import each other in a loop? |
| `bloodmap groups` | Which parts belong together? |

`NAME` can be `fail`, `Runner.fail`, `runner.js` or `runner.js:fail`.

`ask` compares the words of your question with names, comments and code, and lists the best matches with
their callers and calls. It doesn't use AI. It matches words, not meaning, so if you get nothing useful, try the words the
code would use. `--budget 2000` sets about how many tokens the answer may take.

## Connect an AI assistant

Run this inside your project:

```powershell
C:\path\to\bloodmap.exe setup
```

It writes `.mcp.json`, which tells Claude Code (and other assistants that read this file) how to start
bloodmap. If the file already exists, it is left alone and you are shown the lines to add. The assistant then
has 13 read-only tools, the same as the commands above. The file holds the full path to `bloodmap.exe` on your
computer, so check it before sharing the project.

## What Graphify has that bloodmap does not

bloodmap is not a full replacement for [Graphify](https://github.com/Graphify-Labs/graphify):

| | Graphify | bloodmap |
|---|---|---|
| JavaScript | Yes | Yes |
| TypeScript, Python, Go and Rust | Yes | Yes, with the limits below |
| Java, C, C#, Ruby, PHP and many more | Yes | No |
| Markdown documents | Yes | Yes |
| Other documents, PDFs, images, video | Yes | No |
| Meaning and naming added by an AI model | Yes | No |
| Clickable map, report, groups | Yes | Yes |
| Callers, paths, impact, import loops | Yes | Yes |
| Plain-language questions | Yes | Yes |
| Server for AI assistants | Yes | Yes |
| Setup for assistants | Many, with instructions for each | Only through `.mcp.json` |
| Project history, pull requests, watching for changes | Yes | No |

## Compared with Graphify

### Plain-language questions

We took 280 functions and classes from seven projects, used the first sentence of each one's own comment as the
question, and checked whether that function or class came back. All comments were removed from the copy both tools
read, and questions containing the name were left out. Both tools had a budget of 2,000 tokens.

| Project | Questions | Graphify: in the answer | bloodmap: in the answer | Graphify: in the first 5 | bloodmap: in the first 5 |
|---|---|---|---|---|---|
| rxjs | 40 | 40% | **75%** | 25% | **48%** |
| msw | 40 | 60% | **98%** | 35% | **78%** |
| eslint | 40 | 48% | **85%** | 35% | **60%** |
| asyncio | 40 | 45% | **82%** | 20% | **55%** |
| xml | 40 | 48% | **80%** | 25% | **55%** |
| http | 40 | 60% | **82%** | 50% | **58%** |
| pip | 40 | 52% | **92%** | 32% | **60%** |
| **All** | **280** | **50%** | **85%** | **32%** | **59%** |

`ask` was not tuned on these projects. With the comments left in, which is easier, bloodmap found all 125 of 125 questions
on five of them, and Graphify 70. This tests finding one function. It does not test broad questions,
or how well an AI assistant does with the answers, and Graphify's list also shows surrounding parts on purpose.

### Calls

Tested against Graphify 0.9.139 (with `--no-cluster` for these tables). "Calls to find" counts each
function once per calling file. "Confirmed" is the share of a tool's calls that the judge agreed with.

| Language | Calls to find | Graphify found | bloodmap found | Graphify confirmed | bloodmap confirmed |
|---|---|---|---|---|---|
| JavaScript, 12 projects | 11,881 | 72.4% | **93.3%** | 90.1% | **96.1%** |
| TypeScript, 5 projects | 5,986 | 69.9% | **86.9%** | 98.3% | **98.7%** |
| Python, 8 projects | 3,298 | 53.8% | **76.5%** | **95.3%** | 93.8% |

Go and Rust have not been compared this way yet.

<details><summary>Every project</summary>

| Project | Calls to find | Graphify found | bloodmap found |
|---|---|---|---|
| express 5.3.0 | 21 | **85.7%** | 76.2% |
| eslint 10.17.0 | 2,176 | 67.6% | **95.9%** |
| mocha 12.0.3 | 529 | 57.1% | **76.6%** |
| three 0.188.0 | 5,577 | 66.9% | **91.8%** |
| svelte 5.64.0 | 2,722 | 89.3% | **96.8%** |
| tar 7.5.9 | 260 | 67.3% | **93.5%** |
| node-gyp 12.2.0 | 89 | 83.1% | **96.6%** |
| glob 13.0.6 | 134 | 76.9% | **100.0%** |
| minimatch 10.2.2 | 102 | 78.4% | **96.1%** |
| semver 7.7.4 | 119 | 84.9% | **95.8%** |
| cacache 20.0.3 | 69 | 84.1% | **98.6%** |
| pacote 21.4.0 | 83 | 69.9% | **94.0%** |
| rxjs 7.8.2 | 1,075 | 58.8% | **80.4%** |
| puppeteer-core 22.15.0 | 1,752 | 64.4% | **82.0%** |
| grpc-js 1.14.4 | 1,140 | 78.7% | **89.9%** |
| msw 2.13.4 | 436 | 71.1% | **97.0%** |
| mongodb 6.20.0 | 1,583 | 76.8% | **92.0%** |
| asyncio (Python 3.14.3) | 890 | 46.3% | **69.6%** |
| logging (Python 3.14.3) | 428 | 55.4% | **81.5%** |
| importlib (Python 3.14.3) | 744 | 49.1% | **72.8%** |
| tomllib (Python 3.14.3) | 51 | 74.5% | **90.2%** |
| xml (Python 3.14.3) | 655 | 46.9% | **73.7%** |
| http (Python 3.14.3) | 109 | 76.1% | **87.2%** |
| Graphify 0.9.139 itself | 184 | **93.5%** | 92.9% |
| pip 25.3 | 237 | 67.9% | **91.6%** |

</details>

Time for a first run that makes everything (map, groups, picture and report). Median of 3, on a Ryzen 7 5800H with Windows 11:

| Project | Files | Graphify | bloodmap |
|---|---|---|---|
| express | 6 | 1.3 s | 0.02 s |
| eslint | 391 | 5.7 s | 0.09 s |
| three | 766 | 9.3 s | 0.15 s |
| puppeteer-core (TypeScript) | 165 | 4.4 s | 0.06 s |
| pip (Python) | 398 | 12.4 s | 0.20 s |

**Read these numbers with care:**

- Graphify does much more, as the table above shows.
- Graphify keeps a cache, so its later runs are faster than the first runs shown here. bloodmap has no cache.
- **JavaScript and TypeScript** were judged by TypeScript 6.0.3, which worked out separately what each call
  reaches. Calls it can't follow are not counted for either tool.
- **Python** was judged by running each project (its tests, or a normal command) and recording the calls
  that really happened. Only lines that ran are counted. A method and the ones it overrides count as the same
  answer, and lines that ran more than five different functions are left out.
- "Not confirmed" does not always mean wrong. We read samples of bloodmap's unconfirmed calls and most
  looked right in the source. We did not check Graphify's as closely. The clearest case is `tar`, where only
  54.4% of bloodmap's calls were confirmed, because it uses methods named by symbols, such as
  `this[SYMLINK]()`, which TypeScript didn't follow.
- No accuracy rule was tuned on these projects. The first Python run did crash on two of them, so the crash
  and a slowdown were fixed before the numbers above were measured.

**The answers were checked too**, on mocha, eslint, svelte and three. All 64 `callers` answers we sampled matched
the map, and the 53 we could compare with Graphify's own `callers` command. Shortest paths and import loops
matched the [networkx](https://networkx.org) library. Groups scored about as well as networkx's (0.71 to
0.86 against 0.71 to 0.86 for modularity, a standard measure of how well a map is split).

To repeat the comparison, see [bench/](bench/README.md).

## What it misses

- Functions passed around as values: callbacks and event handlers.
- Methods on objects whose type depends on a parameter without a type hint.
- Python names made while running, such as `getattr(x, name)()`, and what a list or dictionary holds.
- Packages in `node_modules`: they appear as names, not as code.
- TypeScript path aliases and code generated by build steps.
- Go interface dispatch, build tags and calls that depend on runtime types. Package imports point to a representative file. Resolved calls point to their definitions.
- Rust macro expansion, wildcard imports, inline module scopes and trait dispatch. A crate with both a library and a binary may have ambiguous names.

When a call could reach several functions, bloodmap records only one of them.

## Build it

You need [Blood](https://github.com/anomalyco/blood) 0.0.28 and what its
[Windows guide](https://github.com/anomalyco/blood/blob/dev/docs/windows-bootstrap.md) lists: LLVM and
Visual Studio Build Tools.

```powershell
blood test
blood build bloodmap.main --release -o bloodmap.exe
```

| File | What it does |
|---|---|
| `main.blood` | Command line and finding files |
| `syntax.blood`, `csrc/bridge.c` | Parsing with tree-sitter |
| `extract.blood` | Names, scopes, imports and calls in one file |
| `python.blood` | The same for Python |
| `systems.blood`, `systems-link.blood` | Go and Rust syntax, package and module resolution |
| `link.blood` | Connects files and works out what each call reaches |
| `net.blood` | Answers questions about a name |
| `ask.blood` | Answers questions in plain words |
| `docs.blood` | Markdown documents |
| `serve.blood` | Server and setup for AI assistants (MCP) |
| `groups.blood` | Finds groups and writes the report |
| `emit.blood`, `view.blood` | Write `graph.json` and `map.html` |
| `graph_tests.blood`, `ask-tests.blood`, `systems-tests.blood` | Tests |

## Credits

- [Graphify](https://github.com/Graphify-Labs/graphify) inspired this project and its output format.
  bloodmap is independent: it contains none of Graphify's code and is not affiliated with or endorsed by its makers.
- [tree-sitter](https://github.com/tree-sitter/tree-sitter) and its [bundled grammars](vendor/README.md) parse source files in C.
- Most of the code was written with Claude, Anthropic's AI model.

## Licence

[MIT](LICENSE). Bundled code keeps its own licences: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
