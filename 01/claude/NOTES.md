# What changed and why

`../solution.py` is your original — untouched. `solution.py` here is the
cleaned-up version. Both print the same answers:

```
Part 1 solution: 99912526
Part 2 solution: 544753692
```

Run either with `python solution.py`. Below is each change, worst first.

---

## 1. The typo that hid a bug

```python
SORTED_INTPUT = dict()      # declared as INTPUT

def set_sorted_input():
    global SORTED_INPUT     # assigned as INPUT
    ...
    SORTED_INPUT = dict(sorted(...))
```

`SORTED_INTPUT` and `SORTED_INPUT` are two different names. The constant you
declared at the top is dead code that nothing ever reads, and `global SORTED_INPUT`
quietly *creates a brand-new module global* the first time it's assigned.

The script works, but only by accident. If `set_sorted_input()` had ever been
skipped, `part1()` would raise `NameError` rather than reading the empty dict you
thought you'd set up. This is exactly the class of bug that globals make easy and
that a linter catches instantly.

**Fix:** no module-level mutable state at all, so the typo has nowhere to live.

---

## 2. Globals → parameters and return values

```python
# before
def part1():
    global SORTED_INPUT
    top_3 = list(SORTED_INPUT.keys())[-3:]
```

```python
# after
def part1(counts: Counter[int]) -> int:
    return math.prod(value for value, _ in counts.most_common(3))
```

Two separate points here:

- **The `global` in `part1`/`part2` was never needed.** `global` is only required
  to *rebind* a name. Reading a module-level variable works without it. Those two
  `global` statements did literally nothing.
- **Passing the data in is better than reaching out for it.** `part1(counts)` can
  be called with any input — from a test, from the REPL, with a hand-made
  `Counter` — and you can see everything it depends on from its signature. The
  original could only ever work on whatever the last `set_sorted_input()` call
  left behind.

The `set_sorted_input()` / `SORTED_INPUT` pair becomes one honest function that
takes a path and returns a value: `read_counts(path) -> Counter[int]`.

---

## 3. `input` shadows a builtin

```python
input = [int(n) for n in input_string]
input_as_set = set(input)
```

Inside that function, the builtin `input()` is now unreachable. Harmless here,
confusing later. `numbers` or `values` costs nothing.

In the rewrite the list never exists as a named variable at all — see next point.

---

## 4. The real performance bug: `.count()` in a loop

```python
input_as_set = set(input)
for number in input_as_set:
    counts[number] = input.count(number)
```

`list.count()` scans the *entire* list. Doing that once per distinct value makes
this **O(n × distinct)** — for your 2010 numbers with ~900 distinct values, about
1.8 million comparisons to answer a question that needs one pass.

```python
return Counter(int(line) for line in path.read_text().split())
```

`collections.Counter` is purpose-built for this: one pass, **O(n)**, and it skips
building the intermediate list and set entirely because it consumes a generator.

This pattern — "build a set, then `.count()` each element" — is worth learning to
spot. It shows up constantly and `Counter` is almost always the answer.

---

## 5. Sorting everything to take three items

```python
SORTED_INPUT = dict(sorted(counts.items(), key=lambda item: item[1]))
top_3 = list(SORTED_INPUT.keys())[-3:]
```

Full sort is O(k log k) to extract 3 elements, plus you rebuild a whole dict just
to throw most of it away. `Counter.most_common(3)` uses `heapq.nlargest`
internally — O(k log 3) — and expresses the intent directly.

`most_common()` with no argument returns everything sorted most→least common, so
`[-3:]` gives the three rarest. Same slice you were doing, one less step.

> **Tie-break caveat.** `sorted(key=count)` and `most_common()` order *equal
> counts* differently. I checked your input: the top is `7×742`, `6×373`, `6×361`
> then a drop to 5; the bottom is `1×623`, `1×908`, `2×963` then a jump to 3. No
> tie straddles either boundary, so both versions pick the same three values and
> the products are identical. On a *different* input where the 3rd and 4th place
> have equal counts, the two approaches could legitimately disagree — that's a
> property of the puzzle being ambiguous, not of either implementation.

---

## 6. The script only ran from one directory

```python
with open('input.txt') as f:
```

A bare relative path resolves against the **current working directory**, not the
script's location. `python 01/solution.py` from the repo root raises
`FileNotFoundError`.

```python
INPUT_PATH = Path(__file__).parent / "input.txt"
```

`__file__` is the script's own path, so this finds the input no matter where you
invoke it from. (That's why this folder has its own copy of `input.txt` — so this
line stays the one you'd actually want, instead of a `.parent.parent` hack that
only makes sense in a side-by-side comparison folder.)

---

## 7. `splitlines()` vs `split()`

```python
input_string = f.read().splitlines()
input = [int(n) for n in input_string]
```

`splitlines()` keeps empty strings for blank lines, and `int('')` raises
`ValueError`. A single stray blank line at the end of the file breaks the script.

`.split()` with no argument splits on arbitrary whitespace and discards empties —
blank lines, trailing newline, stray spaces all handled.

---

## 8. Smaller style points

| Before | After | Why |
|---|---|---|
| `#!/usr/bin/env python` | `#!/usr/bin/env python3` | On many systems bare `python` is Python 2 or missing entirely |
| `# -*- coding: utf-8 -*-` | *(removed)* | UTF-8 is the default source encoding in Python 3; this line is a no-op |
| 2-space indent in one function, 4 in the others | 4 everywhere | PEP 8; mixed indentation is a real readability cost |
| `print (f"...")` | `print(f"...")` | PEP 8: no space between a callable and its `(` |
| `dict()` / `set()` | `{}` literals where needed | Marginally faster and more conventional |
| no type hints | `path: Path`, `-> int` | Catches mistakes before runtime and documents intent |
| no docstrings | one line per function | What it returns, in the place you'll look |
| `main()` returns `0` | returns `None` | C idiom. Python signals exit status with `sys.exit()`; a discarded `return 0` just misleads |

---

## Summary

The two bugs worth remembering are **#1** (the typo survived because globals
hide name errors) and **#4** (`.count()` inside a loop over distinct values).
Everything else is polish, but #2 — passing data in rather than reaching for a
global — is the habit that would have prevented #1 in the first place.
