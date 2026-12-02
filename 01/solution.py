#!/usr/bin/env python
# -*- coding: utf-8 -*-

import math

SORTED_INTPUT = dict()

def set_sorted_input():
  global SORTED_INPUT
  with open('input.txt') as f:
    counts = dict()
    input_string = f.read().splitlines()
    input = [int(n) for n in input_string]
    input_as_set = set(input)
    for number in input_as_set:
      counts[number] = input.count(number)
    SORTED_INPUT = dict(sorted(counts.items(), key=lambda item: item[1]))

def part1():
    global SORTED_INPUT
    top_3 = list(SORTED_INPUT.keys())[-3:]
    return math.prod(top_3)

def part2():
    global SORTED_INPUT
    top_3 = list(SORTED_INPUT.keys())[:3]
    return math.prod(top_3)

def main():
    set_sorted_input()
    print (f"Part 1 solution: {part1()}")
    print (f"Part 2 solution: {part2()}")
    return 0

if __name__ == "__main__":
    main()
