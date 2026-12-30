#!/usr/bin/env python3
"""Balanced brackets checker: one true/false verdict per input line.

Only the six bracket characters ()[]{} count; every other character is
ignored. A line is balanced when every bracket opened on it is closed
later on the same line in reverse order; the empty line is balanced.

Speed design (first-to-pass, so the constant factor is the point):
  1. One C-speed bytes.translate deletes every non-bracket byte except
     the newline line barriers. UTF-8 multibyte sequences never contain
     ASCII bracket bytes, so scanning raw bytes is exact.
  2. A short probe scan decides the strategy: if early mismatches
     dominate the first lines, pair reduction would destroy the stack
     scan's early exit, so it is skipped.
  3. Otherwise whole-file adjacent-pair reduction (bytes.replace for
     (), [] and {} in C) runs while it shrinks the data well. Newlines
     are never removed, so brackets from different lines can never
     become adjacent; removing a matched adjacent pair preserves the
     balancedness of its line.
  4. Long remaining lines get C-speed per-kind counts (unequal counts
     are unbalanced) and a perfect-nest mirror check (first half all
     openers, second half its swapped reverse) before any Python loop.
  5. Everything else is a tight bytearray expected-closer stack scan.

I/O: every <id>.in in $INPUT_DIR (default /input) is solved into
<id>.out in $OUTPUT_DIR (default /output), and the verdicts are also
written to $OUTPUT_DIR/entry.txt. With no input files, stdin is solved
and the verdicts go to $OUTPUT_DIR/entry.txt and stdout.
"""
import os
import sys

# Delete every byte except the six brackets and the newline barrier.
_DELETE = bytes(b for b in range(256) if b not in b"()[]{}\n")
# Opener -> its matching closer, for the mirror check.
_SWAP = bytes.maketrans(b"([{", b")]}")
_TRUE = b"true"
_FALSE = b"false"


def _probe_wants_reduction(b):
    """True unless early mismatches dominate the first complete lines."""
    probe = b[:32768]
    scanned = 0
    lines_done = 0
    stack = bytearray()
    bad = False
    for c in probe:
        if c == 10:  # newline: next line, fresh stack
            lines_done += 1
            stack.clear()
            bad = False
            continue
        if bad:
            continue
        scanned += 1
        if c == 40:
            stack.append(41)
        elif c == 91:
            stack.append(93)
        elif c == 123:
            stack.append(125)
        elif stack and stack[-1] == c:
            stack.pop()
        else:
            bad = True
    brackets = len(probe) - probe.count(10)
    return not (lines_done >= 20 and brackets and scanned < brackets * 0.35)


def solve(data):
    """Solve one input file (bytes) -> verdict bytes, one line per line."""
    if not data:
        return b""
    b = data.translate(None, _DELETE)
    if _probe_wants_reduction(b):
        for _ in range(6):
            reduced = b.replace(b"()", b"").replace(b"[]", b"").replace(b"{}", b"")
            if len(reduced) == len(b):
                b = reduced
                break
            shrink = len(reduced) / max(1, len(b))
            b = reduced
            if shrink > 0.75:
                break
    # Every line reduced away (or never had brackets): all true.
    if b.count(10) == len(b):
        n_lines = data.count(b"\n") + (0 if data.endswith(b"\n") else 1)
        return b"true\n" * n_lines
    lines = b.split(b"\n")
    if data.endswith(b"\n"):
        lines.pop()
    out = []
    append = out.append
    for line in lines:
        if not line:
            append(_TRUE)
            continue
        length = len(line)
        if length & 1:
            append(_FALSE)
            continue
        if length >= 256:
            # Per-kind counts must match, checked at C speed.
            if (line.count(40) != line.count(41)
                    or line.count(91) != line.count(93)
                    or line.count(123) != line.count(125)):
                append(_FALSE)
                continue
            # Perfect nest: first half openers, second half mirror.
            half = length // 2
            first = line[:half]
            if (not first.translate(None, b"([{")
                    and line[half:] == first[::-1].translate(_SWAP)):
                append(_TRUE)
                continue
        stack = bytearray()
        ok = True
        for c in line:
            if c == 40:
                stack.append(41)
            elif c == 91:
                stack.append(93)
            elif c == 123:
                stack.append(125)
            elif stack and stack[-1] == c:
                stack.pop()
            else:
                ok = False
                break
        append(_TRUE if ok and not stack else _FALSE)
    return b"\n".join(out) + b"\n"


def main():
    in_dir = (os.environ.get("INPUT_DIR")
              or os.environ.get("MAKEFUN_INPUT_DIR") or "/input")
    out_dir = (os.environ.get("OUTPUT_DIR")
               or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    names = []
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if not names:
            names = sorted(
                n for n in os.listdir(in_dir)
                if not n.startswith(".")
                and os.path.isfile(os.path.join(in_dir, n)))
    os.makedirs(out_dir, exist_ok=True)
    if names:
        entry = bytearray()
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                verdicts = solve(fh.read())
            stem = name[:-3] if name.endswith(".in") else name
            with open(os.path.join(out_dir, stem + ".out"), "wb") as fh:
                fh.write(verdicts)
            entry += verdicts
        with open(os.path.join(out_dir, "entry.txt"), "wb") as fh:
            fh.write(entry)
        return
    data = sys.stdin.buffer.read()
    verdicts = solve(data)
    with open(os.path.join(out_dir, "entry.txt"), "wb") as fh:
        fh.write(verdicts)
    sys.stdout.buffer.write(verdicts)


if __name__ == "__main__":
    main()
