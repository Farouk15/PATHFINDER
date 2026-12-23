# PATHFINDER: A* Pathfinding Visualizer

## Run (Python 3, inside this folder)
    python -m pip install -r requirements.txt
    python main.py
    python -m unittest discover -s tests -t . -v

Files: `astar.py` (algorithm), `main.py` (grid and GUI), `tests/`.

## A*
f(n) = g(n) + h(n). g is the real cost so far, h is the Manhattan estimate
|r1-r2| + |c1-c2|, and A* always expands the lowest f.

With four moves of cost 1, Manhattan never overestimates (admissible) and
changes by at most 1 per move (consistent). So a closed node already has its
cheapest cost, and the returned path is optimal.

## Code defense
- `heapq`: a min-heap, so the lowest f is removed in O(log n).
- `g_score`: cheapest known cost to each discovered cell.
- `came_from`: each cell's parent; following it from Goal gives the path.
- `open_set` / `closed_set`: waiting to be expanded / already expanded.
- Outdated entries: heapq cannot edit an entry, so a better one is pushed and
  the old one is skipped once the node is closed.
- Neighbors: add the four `DIRECTIONS`; skip outside, wall and closed cells.
- Incremental execution: `_run` is a generator. `yield` pauses it and keeps its
  variables; `next()` resumes it for one operation.

## Complexity (V cells, E edges)
Time O((V + E) log V), which is O(V log V) on a grid since E <= 4V.
Space O(V). The GUI's redrawing is not part of these bounds.

## Comparison
- BFS: optimal for equal costs, O(V + E), but searches with no sense of direction.
- Dijkstra: A* with h = 0; handles unequal non-negative costs, usually expands more.

Limitations: no diagonals, equal costs only, fixed grid size in the GUI.
