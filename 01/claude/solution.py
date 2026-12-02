#!/usr/bin/env python3
"""Advent of Code 2026, day 01.

Counts how often each number occurs in the puzzle input, then multiplies the
three most common values (part 1) and the three least common values (part 2).
"""

import math
from collections import Counter
from pathlib import Path

INPUT_PATH = Path(__file__).parent / "input.txt"


def read_counts(path: Path) -> Counter[int]:
    """Return how often each number occurs in the input file."""
    return Counter(int(line) for line in path.read_text().split())


def part1(counts: Counter[int]) -> int:
    """Product of the three most frequently occurring numbers."""
    return math.prod(value for value, _ in counts.most_common(3))


def part2(counts: Counter[int]) -> int:
    """Product of the three least frequently occurring numbers."""
    return math.prod(value for value, _ in counts.most_common()[-3:])


def main() -> None:
    counts = read_counts(INPUT_PATH)
    print(f"Part 1 solution: {part1(counts)}")
    print(f"Part 2 solution: {part2(counts)}")


if __name__ == "__main__":
    main()
