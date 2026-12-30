# Balanced Brackets, Byte-Scan Stack With Pair Reduction

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/RealOverGrow/makefun-brackets-dec30/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/leaderboard)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/RealOverGrow/makefun-brackets-dec30/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)

One lowercase `true`/`false` verdict per input line: only `()[]{}` count,
every other character is ignored, brackets must close in reverse order on
the same line, and the empty line is balanced.

The solver filters non-bracket bytes with one `bytes.translate`, then either
reduces adjacent matched pairs at C speed (`bytes.replace`, newline barriers
kept) when a probe scan shows balanced-heavy input, or goes straight to a
bytearray expected-closer stack when early mismatches dominate. Long lines
get per-kind count and perfect-nest mirror checks before any Python loop.

## Run it

```sh
mkdir -p /tmp/in /tmp/out
printf 'a[b{c}d]e\n([)]\n\nno brackets\n' > /tmp/in/sample.in
INPUT_DIR=/tmp/in OUTPUT_DIR=/tmp/out python3 main.py
cat /tmp/out/entry.txt
```
