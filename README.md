<p align="center">
  <img src="docs/images/banner.png" alt="bloodmap: ask your code how it fits together" width="860">
</p>

<p align="center">
  <b>Find what calls what, and what breaks if you change it.</b><br>
  Ask in plain words, click through a map, or let your AI assistant ask. Nothing leaves your computer.
</p>

<p align="center">
  <a href="https://github.com/nerview/bloodmap/releases/latest"><img src="https://img.shields.io/github/v/release/nerview/bloodmap?label=download&color=c9252d" alt="Download the latest version"></a>
  <img src="https://img.shields.io/badge/Windows%2011-x64-555" alt="Windows 11 x64">
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/written%20in-Blood-c9252d" alt="Written in Blood"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-555" alt="MIT licence"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="#use-it-with-your-ai-assistant">AI assistants</a> &nbsp;·&nbsp;
  <a href="#how-it-compares-with-graphify">Comparison</a> &nbsp;·&nbsp;
  <a href="docs/guide.md">Full guide</a>
</p>

<p align="center">
  <img src="docs/images/demo.svg" alt="A terminal asks how failed tests are retried in mocha and gets the functions, files and lines, then lists what could break if one function changes" width="800">
</p>
<p align="center"><sub>Real answers from <a href="https://github.com/mochajs/mocha">mocha</a>, shortened to fit.</sub></p>

- **Fast.** Maps 766 files in 0.15 seconds. One program, nothing else to install.
- **Never out of date.** It reads your code again for every question.
- **Private.** No account, no AI model, no internet.
- **Five languages.** JavaScript, TypeScript, Python, Go and Rust, plus Markdown documents.

## Quick start

**1. Download it** (or get it from [Releases](https://github.com/nerview/bloodmap/releases/latest)):

```powershell
irm https://github.com/nerview/bloodmap/releases/latest/download/bloodmap.exe -OutFile bloodmap.exe
```

**2. Map a project**, then open `bloodmap-out\map.html` inside it:

```powershell
.\bloodmap.exe C:\path\to\project
```

**3. Ask something:**

```powershell
.\bloodmap.exe ask "how does login work?" --in C:\path\to\project
```

> [!NOTE]
> This is an early version, tested only on Windows 11. The program is not signed, so Windows may warn you the first time.

## See the whole project

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/map-dark.png">
  <img src="docs/images/map-light.png" alt="The map of mocha with runner.js selected: its connections light up and a side panel lists the 20 files that import it" width="800">
</picture>

Each dot is a file, and colours show files that belong together. Click one to see what it uses and what uses it.
The map is a single web page that works offline, so you can send it to a teammate.

## What you can ask

| You want to know | Run |
|---|---|
| Where is the code that does this? | `bloodmap ask "how are failed tests reported?"` |
| What calls this function? | `bloodmap callers saveUser` |
| What could break if I change it? | `bloodmap affected saveUser` |
| How does this lead to that? | `bloodmap path login saveUser` |
| What matters most in this project? | `bloodmap hubs` |

There are 13 commands in all. See the [guide](docs/guide.md#ask-questions).

## Use it with your AI assistant

Run this once inside your project:

```powershell
C:\path\to\bloodmap.exe setup
```

It adds bloodmap to `.mcp.json`, which Claude Code and some other assistants read. Your assistant can then look up callers and
impact directly instead of searching files one by one. [More about setup](docs/guide.md#connect-an-ai-assistant)

## How it compares with Graphify

[Graphify](https://github.com/Graphify-Labs/graphify) inspired bloodmap. We ran both on the same projects, none of them used for tuning.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/accuracy-dark.svg">
  <img src="docs/images/accuracy-light.svg" alt="Share found. Plain questions: bloodmap 85%, Graphify 50%. JavaScript calls: 93.3% and 72.4%. TypeScript calls: 86.9% and 69.9%. Python calls: 76.5% and 53.8%" width="800">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/speed-dark.svg">
  <img src="docs/images/speed-light.svg" alt="Time for a first map. eslint: bloodmap 0.09 s, Graphify 5.7 s. three: 0.15 s and 9.3 s. pip: 0.20 s and 12.4 s" width="800">
</picture>

**Where Graphify is ahead:** it does much more, including PDFs, images and video, about 40 languages, project history,
pull requests and setup for many assistants. Its cache makes later runs faster than the first runs shown here. On Python, slightly more of its calls were
confirmed (95.3% against 93.8%). Go and Rust have not been compared.

[How we tested, and every project's result](docs/comparison.md) · [Run the tests yourself](bench/README.md)

## What it misses

It can't follow everything: callbacks passed around as values, objects whose type depends on an unknown parameter, and names
made while the program runs. When a call could reach several functions, it records one. [The full list](docs/guide.md#what-it-misses)

## Build it yourself

You need [Blood](https://github.com/anomalyco/blood) 0.0.28 and what its
[Windows guide](https://github.com/anomalyco/blood/blob/dev/docs/windows-bootstrap.md) lists: LLVM and Visual Studio Build Tools.
Blood is pre-alpha, so a newer release may not build this code.

```powershell
blood test
blood build bloodmap.main --release -o bloodmap.exe
```

<details><summary>What each file does</summary>

| File | What it does |
|---|---|
| `src/main.blood` | Command line and finding files |
| `src/syntax.blood`, `csrc/bridge.c` | Parsing with tree-sitter |
| `src/extract.blood` | Names, scopes, imports and calls in one file |
| `src/python.blood` | The same for Python |
| `src/systems.blood`, `src/systems-link.blood` | Go and Rust syntax, package and module resolution |
| `src/link.blood` | Connects files and works out what each call reaches |
| `src/net.blood` | Answers questions about a name |
| `src/ask.blood` | Answers questions in plain words |
| `src/docs.blood` | Markdown documents |
| `src/serve.blood` | Server and setup for AI assistants (MCP) |
| `src/groups.blood` | Finds groups and writes the report |
| `src/emit.blood`, `src/view.blood` | Write `graph.json` and `map.html` |
| `src/graph_tests.blood`, `src/ask-tests.blood`, `src/systems-tests.blood` | Tests |

</details>

## Help make it better

Found a wrong or missing answer? [Tell us](https://github.com/nerview/bloodmap/issues/new/choose) with a few lines of code that show it.
Want to change the code? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

- [Graphify](https://github.com/Graphify-Labs/graphify) inspired this project and its output format.
  bloodmap is independent: it contains none of Graphify's code and is not affiliated with or endorsed by its makers.
- [tree-sitter](https://github.com/tree-sitter/tree-sitter) and its [bundled grammars](vendor/README.md) parse source files in C.
- Most of the code was written with Claude, Anthropic's AI model.

## Licence

[MIT](LICENSE). Bundled code keeps its own licences: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
