"""64-Maze Blitz: fastest exact shortest-path solver for grid mazes.

Reads a batch of mazes from MAKEFUN_INPUT_DIR (fallback /input) and writes
one answer line per maze to MAKEFUN_OUTPUT_DIR (fallback /output).
Algorithm: bidirectional breadth-first search, level synchronised, always
expanding the smaller frontier, over a flat grid padded with walls.
Standard library only; no stdin/stdout use.
"""

import os

WALL = 35  # ord('#')
INF = 1 << 30


def _shortest(grid, start, goal, width, size):
    """Fewest 4-direction steps from start to goal, or -1 if unreachable.

    grid is a bytes object, width cells wide, padded with '#' walls on every
    side so neighbour indices never leave the array. start/goal are flat
    indices into grid.
    """
    dist_s = [-1] * size
    dist_e = [-1] * size
    dist_s[start] = 0
    dist_e[goal] = 0
    front_s = [start]
    front_e = [goal]
    depth_s = 0
    depth_e = 0
    best = INF
    g = grid
    while front_s and front_e:
        if len(front_s) <= len(front_e):
            nxt_depth = depth_s + 1
            nxt = []
            add = nxt.append
            for cell in front_s:
                up = cell - width
                if dist_s[up] < 0 and g[up] != WALL:
                    dist_s[up] = nxt_depth
                    add(up)
                    d = dist_e[up]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
                down = cell + width
                if dist_s[down] < 0 and g[down] != WALL:
                    dist_s[down] = nxt_depth
                    add(down)
                    d = dist_e[down]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
                left = cell - 1
                if dist_s[left] < 0 and g[left] != WALL:
                    dist_s[left] = nxt_depth
                    add(left)
                    d = dist_e[left]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
                right = cell + 1
                if dist_s[right] < 0 and g[right] != WALL:
                    dist_s[right] = nxt_depth
                    add(right)
                    d = dist_e[right]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
            front_s = nxt
            depth_s = nxt_depth
        else:
            nxt_depth = depth_e + 1
            nxt = []
            add = nxt.append
            for cell in front_e:
                up = cell - width
                if dist_e[up] < 0 and g[up] != WALL:
                    dist_e[up] = nxt_depth
                    add(up)
                    d = dist_s[up]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
                down = cell + width
                if dist_e[down] < 0 and g[down] != WALL:
                    dist_e[down] = nxt_depth
                    add(down)
                    d = dist_s[down]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
                left = cell - 1
                if dist_e[left] < 0 and g[left] != WALL:
                    dist_e[left] = nxt_depth
                    add(left)
                    d = dist_s[left]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
                right = cell + 1
                if dist_e[right] < 0 and g[right] != WALL:
                    dist_e[right] = nxt_depth
                    add(right)
                    d = dist_s[right]
                    if d >= 0 and nxt_depth + d < best:
                        best = nxt_depth + d
            front_e = nxt
            depth_e = nxt_depth
        # Any path not found yet is at least depth_s + depth_e + 1 long.
        if depth_s + depth_e >= best - 1:
            break
    return -1 if best == INF else best


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as f:
        raw = f.read()
    toks = raw.split()
    pos = 0
    total = int(toks[pos])
    pos += 1
    answers = []
    for _ in range(total):
        rows_n = int(toks[pos])
        cols_n = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + rows_n]
        pos += rows_n
        # Defensive: a row shorter/longer than C is padded with walls or cut
        # to C characters, so a malformed row cannot corrupt the flat grid.
        rows = [r[:cols_n] if len(r) >= cols_n else r + b"#" * (cols_n - len(r))
                for r in rows]
        width = cols_n + 2
        pad = b"#" * width
        body = b"".join(b"#" + r + b"#" for r in rows)
        grid = pad + body + pad
        start = grid.find(b"S")
        goal = grid.find(b"E")
        if start < 0 or goal < 0:
            answers.append("-1")
            continue
        answers.append(str(_shortest(grid, start, goal, width, len(grid))))
    out_name = names[0][:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
