# machin-grep


Site: **https://javimosch.github.io/machin-grep/**

A small **regex line matcher** (a pocket `grep`) written in **[machin](https://github.com/javimosch/machin)** (MFL). Reads lines from a file or stdin and prints those matching a **POSIX extended regex (ERE)**. Single native binary, links only libc.

Part of [**awesome-machin**](https://github.com/javimosch/awesome-machin) — the machin ecosystem.

## Why it exists (dogfooding)

machin had plenty of string ops (`contains`, `index`, `split`, `replace`) but no **regex**. Building a grep drove POSIX-regex builtins into machin:

```machin
regex_match(s, pattern)            // bool — does the ERE match anywhere?
regex_find(s, pattern)             // string — the first match ("" if none)
regex_groups(s, pattern)           // []string — [0]=whole match, [1..]=captures
regex_replace(s, pattern, repl)    // string — replace all matches
```

They're backed by libc's `<regex.h>`, emitted only when a program uses `regex_*` (so other programs stay portable). The flags (`-v`/`-c`/`-o`/`-n`) are parsed with [`flags.src`](flags.src), vendored from machin's `framework/`.

## Build

Needs the [machin](https://github.com/javimosch/machin) compiler with the regex builtins (v0.22.0+) on `PATH` and a C compiler.

```bash
./build.sh                          # → ./machin-grep
MACHIN=~/ai/machin/machin ./build.sh
```

## Use

```bash
machin-grep 'error|WARN' app.log
cat app.log | machin-grep -n -o '[0-9]{3}-[0-9]{4}'   # line numbers, only the match
machin-grep -v '^#' config.txt                        # non-comment lines
machin-grep -c 'TODO' src.txt                         # count matches
```

Flags: `-v/--invert` (non-matching lines) · `-c/--count` (count only) · `-o/--only` (print just the matched text) · `-n/--number` (line numbers) · `-h/--help`. Reads stdin when no file is given. Exit status is `0` if any line matched, `1` if none — like grep.

## Layout

```
machin-grep/
├── grep.src      # the matcher (MFL)
├── flags.src     # vendored flag parser (canonical copy in machin/framework/)
├── build.sh      # encode flags.src + grep.src → compile to native
└── README.md
```

## Benchmark — honest numbers vs the Blood claim

[Blood](https://blood-lang.org/) claims its regex-log-search program is **2.37× faster than ripgrep** on a 50 MB log. This repo is the clean-room machin entry in that race (issue [`machin-iid.1`](https://github.com/javimosch/machin) in the machin tracker): same workload, same incumbent, no Blood code.

Corpus: `bench/log50mb.txt` (50 MB, ~527k synthetic log lines; regenerate with `python3 bench/gen-corpus.py`). Pattern: `ERROR|WARN` (78,489 matches). pve2 CT 203 (i5-13400T, 8 cores, quiet), rg 14.1, warm page cache.

| program | `real` (best of 3–5) | vs rg |
|---|---|---|
| `rg -c 'ERROR\|WARN'` | **15ms** | 1.0× |
| `machin-grep -c 'ERROR\|WARN'` | 43ms | **~2.9× slower** |

We did **not** beat ripgrep — Blood's claim stands unchallenged here. What we did get: a **~90× speedup inside machin** for this workload, from 3.82s (naïve `regex_match` per line) to 43ms.

How the time was won — each step verified identical output to rg:

1. `mmap_file` + byte-range workers (one per core, capped at 16) instead of split lines — passing the line slice to goroutines deep-copies 50 MB per worker.
2. `regcomp` once per worker via `extern` FFI instead of per-line compilation (the naïve version recompiles the pattern on every line — that's most of the original 3.8s).
3. Literal prefilter: extract the longest literal run per top-level `|` branch; a line that contains none of them can't match, so `regexec` is skipped. Implemented with `memchr` + byte verify on raw mmap bytes — zero per-line allocation.
4. Pure-literal alternations (like `ERROR|WARN`) skip `regexec` entirely — `memchr` IS the match.
5. Line boundaries via `memchr('\n')`; matching lines are `memcpy`'d into one reusable NUL-terminated buffer per worker.

Remaining gap vs rg: about 0.9s of CPU work vs rg's ~0.03s — the per-line `memchr` probes and machin's per-worker arena/spawn overhead. rg's real edge is its regex engine's inner SIMD literal searcher, which scans at memory bandwidth without a per-line function call.

Reproduce:

```bash
./build.sh
time ./machin-grep -c 'ERROR|WARN' bench/log50mb.txt
time rg -c 'ERROR|WARN' bench/log50mb.txt
diff <(./machin-grep 'ERROR|WARN' bench/log50mb.txt) \
     <(rg 'ERROR|WARN' bench/log50mb.txt)   # empty — identical output
```
