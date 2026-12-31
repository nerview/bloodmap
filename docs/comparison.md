# bloodmap and Graphify, compared

[Back to the front page](../README.md)

## Plain-language questions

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

## Calls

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

- Graphify does much more, as the [front page](../README.md#how-it-compares-with-graphify) shows.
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

To repeat the comparison, see [bench/](../bench/README.md).
