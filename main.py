import os
import sys


def solve(data):
    lines = [ln.rstrip(b"\r") for ln in data.split(b"\n")]
    # Drop blank lines at the edges only.
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return -1
    # Optional "R C" header.
    first = lines[0].split()
    if len(first) == 2 and first[0].isdigit() and first[1].isdigit() and len(lines) > 1:
        rows = int(first[0])
        lines = lines[1:1 + rows] if rows else lines[1:]
    # Normalise: strip spaces/tabs between cells if present.
    grid = []
    for ln in lines:
        if b" " in ln or b"\t" in ln:
            ln = ln.replace(b" ", b"").replace(b"\t", b"")
        if ln:
            grid.append(ln)
    if not grid:
        return -1
    width = max(len(r) for r in grid)
    height = len(grid)
    start = end = -1
    flat = bytearray()
    for y, row in enumerate(grid):
        if len(row) < width:
            row = row + b"#" * (width - len(row))
        flat += row
        s = row.find(b"S")
        if s >= 0:
            start = y * width + s
        e = row.find(b"E")
        if e >= 0:
            end = y * width + e
    if start < 0 or end < 0:
        return -1
    if start == end:
        return 0
    # Walls: '#', '1', 'X', 'x'. Everything else is open.
    wall = bytearray(256)
    for ch in b"#1Xx":
        wall[ch] = 1
    total = width * height
    # Bidirectional BFS, level by level.
    dist_f = [-1] * total
    dist_b = [-1] * total
    dist_f[start] = 0
    dist_b[end] = 0
    front_f = [start]
    front_b = [end]
    depth_f = depth_b = 0
    best = None
    w = width
    last_row_start = total - w
    while front_f and front_b and (best is None or depth_f + depth_b + 1 < best):
        # Expand the smaller frontier.
        if len(front_f) <= len(front_b):
            nxt = []
            append = nxt.append
            for cell in front_f:
                d = dist_f[cell] + 1
                x = cell % w
                if x:
                    nb = cell - 1
                    if dist_f[nb] < 0 and not wall[flat[nb]]:
                        if dist_b[nb] >= 0 and (best is None or d + dist_b[nb] < best):
                            best = d + dist_b[nb]
                        dist_f[nb] = d
                        append(nb)
                if x + 1 < w:
                    nb = cell + 1
                    if dist_f[nb] < 0 and not wall[flat[nb]]:
                        if dist_b[nb] >= 0 and (best is None or d + dist_b[nb] < best):
                            best = d + dist_b[nb]
                        dist_f[nb] = d
                        append(nb)
                if cell >= w:
                    nb = cell - w
                    if dist_f[nb] < 0 and not wall[flat[nb]]:
                        if dist_b[nb] >= 0 and (best is None or d + dist_b[nb] < best):
                            best = d + dist_b[nb]
                        dist_f[nb] = d
                        append(nb)
                if cell < last_row_start:
                    nb = cell + w
                    if dist_f[nb] < 0 and not wall[flat[nb]]:
                        if dist_b[nb] >= 0 and (best is None or d + dist_b[nb] < best):
                            best = d + dist_b[nb]
                        dist_f[nb] = d
                        append(nb)
            front_f = nxt
            depth_f += 1
        else:
            nxt = []
            append = nxt.append
            for cell in front_b:
                d = dist_b[cell] + 1
                x = cell % w
                if x:
                    nb = cell - 1
                    if dist_b[nb] < 0 and not wall[flat[nb]]:
                        if dist_f[nb] >= 0 and (best is None or d + dist_f[nb] < best):
                            best = d + dist_f[nb]
                        dist_b[nb] = d
                        append(nb)
                if x + 1 < w:
                    nb = cell + 1
                    if dist_b[nb] < 0 and not wall[flat[nb]]:
                        if dist_f[nb] >= 0 and (best is None or d + dist_f[nb] < best):
                            best = d + dist_f[nb]
                        dist_b[nb] = d
                        append(nb)
                if cell >= w:
                    nb = cell - w
                    if dist_b[nb] < 0 and not wall[flat[nb]]:
                        if dist_f[nb] >= 0 and (best is None or d + dist_f[nb] < best):
                            best = d + dist_f[nb]
                        dist_b[nb] = d
                        append(nb)
                if cell < last_row_start:
                    nb = cell + w
                    if dist_b[nb] < 0 and not wall[flat[nb]]:
                        if dist_f[nb] >= 0 and (best is None or d + dist_f[nb] < best):
                            best = d + dist_f[nb]
                        dist_b[nb] = d
                        append(nb)
            front_b = nxt
            depth_b += 1
    return best if best is not None else -1


def solve_all(data):
    # One file holds several mazes separated by exactly one empty line;
    # write one answer line per maze, in file order.
    blocks = []
    cur = []
    for ln in data.split(b"\n"):
        if ln.strip(b"\r"):
            cur.append(ln)
        elif cur:
            blocks.append(b"\n".join(cur))
            cur = []
    if cur:
        blocks.append(b"\n".join(cur))
    if not blocks:
        return "-1\n"
    return "".join(str(solve(b)) + "\n" for b in blocks)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                ans = solve_all(fh.read())
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "wb") as fh:
                fh.write(ans.encode())
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_all(data))


if __name__ == "__main__":
    main()
