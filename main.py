#!/usr/bin/env python3
"""Fastest correct solver for the make.fun maze shortest path contest.

The program reads every maze of /input/<id>.in and writes the fewest moves from
S to E for each maze, one answer line per maze, to /output/<id>.out.

The search runs from S and from E at the same time, one level at a time, and
always expands the smaller frontier. The grid is padded with a wall border so a
neighbour lookup needs no bounds test, and the padded grid doubles as the
distance table: 0 is open and unseen, 1 is wall, positive values are distances
from S plus two, negative values are distances from E plus two.
"""

import os
import sys

START_BYTE = 83
EXIT_BYTE = 69
CELL_TRANSLATION = bytes.maketrans(b"#.SE", b"\x01\x00\x00\x00")
NO_MEETING = 1 << 30
FIRST_LEVEL = 2


def expand_start_level(frontier, distance, level, stride):
    """Expand one level of the search from S and return its frontier and meeting total."""
    next_frontier = []
    push = next_frontier.append
    meeting = NO_MEETING
    for cell in frontier:
        neighbour = cell - 1
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = level
            push(neighbour)
        elif value < 0:
            total = level - value - 4
            if total < meeting:
                meeting = total
        neighbour = cell + 1
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = level
            push(neighbour)
        elif value < 0:
            total = level - value - 4
            if total < meeting:
                meeting = total
        neighbour = cell - stride
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = level
            push(neighbour)
        elif value < 0:
            total = level - value - 4
            if total < meeting:
                meeting = total
        neighbour = cell + stride
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = level
            push(neighbour)
        elif value < 0:
            total = level - value - 4
            if total < meeting:
                meeting = total
    return next_frontier, meeting


def expand_exit_level(frontier, distance, level, stride):
    """Expand one level of the search from E and return its frontier and meeting total."""
    next_frontier = []
    push = next_frontier.append
    meeting = NO_MEETING
    stored = -level
    for cell in frontier:
        neighbour = cell - 1
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = stored
            push(neighbour)
        elif value > 1:
            total = level + value - 4
            if total < meeting:
                meeting = total
        neighbour = cell + 1
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = stored
            push(neighbour)
        elif value > 1:
            total = level + value - 4
            if total < meeting:
                meeting = total
        neighbour = cell - stride
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = stored
            push(neighbour)
        elif value > 1:
            total = level + value - 4
            if total < meeting:
                meeting = total
        neighbour = cell + stride
        value = distance[neighbour]
        if value == 0:
            distance[neighbour] = stored
            push(neighbour)
        elif value > 1:
            total = level + value - 4
            if total < meeting:
                meeting = total
    return next_frontier, meeting


def solve_maze(chunk):
    """Return the fewest moves from S to E in one maze, or -1 when E is unreachable."""
    lines = chunk.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    row_count = len(lines)
    column_count = len(lines[0])

    start_row = start_column = exit_row = exit_column = -1
    for row_index, line in enumerate(lines):
        position = line.find(START_BYTE)
        if position >= 0:
            start_row = row_index
            start_column = position
        position = line.find(EXIT_BYTE)
        if position >= 0:
            exit_row = row_index
            exit_column = position

    straight = abs(start_row - exit_row) + abs(start_column - exit_column)
    if straight == 1:
        return 1
    if chunk.find(b"#") < 0:
        return straight
    if start_row == exit_row:
        low, high = (start_column, exit_column) if start_column < exit_column else (exit_column, start_column)
        if b"#" not in lines[start_row][low:high + 1]:
            return straight
    elif start_column == exit_column:
        low, high = (start_row, exit_row) if start_row < exit_row else (exit_row, start_row)
        if b"#" not in b"".join(lines[low:high + 1]):
            return straight

    stride = column_count + 2
    padded = bytearray(b"\x01" * (stride * (row_count + 2)))
    offset = stride + 1
    for line in lines:
        padded[offset:offset + column_count] = line.translate(CELL_TRANSLATION)
        offset += stride

    distance = list(padded)
    del padded
    start = (start_row + 1) * stride + start_column + 1
    exit_cell = (exit_row + 1) * stride + exit_column + 1
    distance[start] = FIRST_LEVEL
    distance[exit_cell] = -FIRST_LEVEL

    frontier_start = [start]
    frontier_exit = [exit_cell]
    level_start = FIRST_LEVEL
    level_exit = FIRST_LEVEL
    while frontier_start and frontier_exit:
        if len(frontier_start) <= len(frontier_exit):
            level_start += 1
            frontier_start, meeting = expand_start_level(frontier_start, distance, level_start, stride)
        else:
            level_exit += 1
            frontier_exit, meeting = expand_exit_level(frontier_exit, distance, level_exit, stride)
        if meeting != NO_MEETING:
            return meeting
    return -1


def solve_all(data):
    """Answer every maze of the input file, in file order."""
    if b"\r" in data:
        data = data.replace(b"\r", b"")
    answers = []
    for chunk in data.split(b"\n\n"):
        if chunk:
            answers.append(solve_maze(chunk))
    return answers


def locate_directories():
    """Use the contest directories, falling back to local folders for testing."""
    if os.path.isdir("/input"):
        return "/input", "/output"
    return "input", "output"


def main():
    input_directory, output_directory = locate_directories()
    names = sorted(name for name in os.listdir(input_directory) if name.endswith(".in"))
    if not names:
        sys.exit("no .in file found in " + input_directory)
    input_name = names[0]
    with open(os.path.join(input_directory, input_name), "rb") as input_file:
        data = input_file.read()
    answers = solve_all(data)
    os.makedirs(output_directory, exist_ok=True)
    output_path = os.path.join(output_directory, input_name[:-3] + ".out")
    with open(output_path, "w", encoding="ascii", newline="\n") as output_file:
        output_file.write("\n".join(str(answer) for answer in answers) + "\n")


if __name__ == "__main__":
    main()
