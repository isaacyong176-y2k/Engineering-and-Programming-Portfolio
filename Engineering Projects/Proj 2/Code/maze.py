from microbit import *

SIZE = 5
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))  # right, left, down, up

# Headings: 0 = up, 1 = right, 2 = down, 3 = left
HEADING_VECTORS = ((0, -1), (1, 0), (0, 1), (-1, 0))

SEARCH_DELAY = 150   # ms per step while searching (lower = faster)
PATH_DELAY = 250     # ms per cell when replaying the final route

# LED brightness levels
WALL = 2
ENDPOINT = 5   # S and X
TRAIL = 6      # route currently being explored
HEAD = 9       # cell being explored right now


# ---------- Grid ----------
def make_grid(s):
    """Turn the 25-character string into a 5x5 list of lists."""
    s = s.strip().upper()
    grid = []
    for row in range(SIZE):
        grid.append(list(s[row * SIZE:(row + 1) * SIZE]))
    return grid


def base_level(cell):
    """Resting brightness for a cell type."""
    if cell == "1":
        return WALL
    if cell == "S" or cell == "X":
        return ENDPOINT
    return 0


def show_grid(grid):
    """Draw the maze on the LEDs."""
    display.clear()
    for y in range(SIZE):
        for x in range(SIZE):
            display.set_pixel(x, y, base_level(grid[y][x]))


# ---------- Pathfinding ----------
def find_start(grid):
    for y in range(SIZE):
        for x in range(SIZE):
            if grid[y][x] == "S":
                return x, y
    return None, None


def _search(grid, x, y, steps, visited, best, path):
    # Give up on this branch if it can't beat the best path
    if best[0] is not None and steps >= best[0]:
        return

    path.append((x, y))
    display.set_pixel(x, y, HEAD)
    sleep(SEARCH_DELAY)

    if grid[y][x] == "X":
        best[0] = steps
        best[1] = list(path)   # save a copy of the route
        display.set_pixel(x, y, base_level("X"))
        path.pop()
        return

    visited[y][x] = True
    display.set_pixel(x, y, TRAIL)

    for dx, dy in DIRS:
        nx = x + dx
        ny = y + dy
        if 0 <= nx < SIZE and 0 <= ny < SIZE:
            if grid[ny][nx] != "1" and not visited[ny][nx]:
                _search(grid, nx, ny, steps + 1, visited, best, path)

    # Backtrack
    visited[y][x] = False
    display.set_pixel(x, y, base_level(grid[y][x]))
    sleep(SEARCH_DELAY // 2)
    path.pop()


def find_shortest_path(grid):
    """Returns (steps, path). path is a list of (x, y) cells from S to X.
    Returns (None, None) if there is no S or no route."""
    sx, sy = find_start(grid)
    if sx is None:
        return None, None
    visited = [[False] * SIZE for _ in range(SIZE)]
    best = [None, None]   # [step count, list of (x, y) cells]
    _search(grid, sx, sy, 0, visited, best, [])
    return best[0], best[1]


def show_path(grid, path):
    """Redraw the maze, then light up the route one cell at a time."""
    show_grid(grid)
    for x, y in path:
        display.set_pixel(x, y, HEAD)
        sleep(PATH_DELAY)


# ---------- Heading helpers ----------
def heading_between(a, b):
    """Heading needed to go from cell a to the adjacent cell b."""
    return HEADING_VECTORS.index((b[0] - a[0], b[1] - a[1]))


def turns_for(heading, wanted):
    """Turn string ('', 'R', 'RR' or 'L') to go from one heading to another."""
    diff = (wanted - heading) % 4
    if diff == 1:
        return "R"
    if diff == 2:
        return "RR"
    if diff == 3:
        return "L"
    return ""


def open_cells_ahead(grid, x, y, heading):
    """How many open cells lie straight ahead before a wall or the edge."""
    dx, dy = HEADING_VECTORS[heading]
    n = 0
    x += dx
    y += dy
    while 0 <= x < SIZE and 0 <= y < SIZE and grid[y][x] != "1":
        n += 1
        x += dx
        y += dy
    return n


# ---------- Grid editing (for re-planning) ----------
def block_cell(grid, cell):
    """Turn an open cell into a wall."""
    x, y = cell
    grid[y][x] = "1"


def move_start(grid, cell):
    """Make `cell` the new S. The old S becomes an open cell."""
    sx, sy = find_start(grid)
    if sx is not None:
        grid[sy][sx] = "0"
    x, y = cell
    grid[y][x] = "S"