# machin-grep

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
