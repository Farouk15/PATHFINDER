"""A* search on a 4-connected grid. This file has no GUI code."""
import heapq

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right


def manhattan(node, goal):
    """h(n): fewest possible moves to the goal if there were no walls."""
    return abs(node[0] - goal[0]) + abs(node[1] - goal[1])


class AStar:
    """Holds the search state. Each next() on self.steps does ONE operation."""

    def __init__(self, rows, cols, walls, start, goal):
        self.rows, self.cols, self.walls, self.start, self.goal = rows, cols, set(walls), start, goal
        if any(not self.is_inside(n) or n in self.walls for n in (start, goal)):
            raise ValueError("Start and Goal must be free cells inside the grid")
        self.g_score, self.came_from = {start: 0}, {}     # cheapest cost from start; child -> parent
        self.open_set, self.closed_set = {start}, set()   # discovered / expanded (cost is final)
        h = manhattan(start, goal)
        self.queue = [(h, h, 0, start)]  # (f, h, order, node): lowest f first, ties prefer lowest h
        self.order, self.current, self.neighbor, self.path = 0, None, None, []
        self.done = self.found = False
        self.steps = self._run()

    def is_inside(self, node):
        return 0 <= node[0] < self.rows and 0 <= node[1] < self.cols

    def _run(self):
        """Generator: each yield is one step, as (pseudocode_line, explanation)."""
        while self.queue:
            node = heapq.heappop(self.queue)[3]
            if node in self.closed_set:
                continue  # outdated entry: a cheaper copy was already expanded
            self.current, self.neighbor = node, None
            yield 1, "Selecting the node with the lowest f(n)."
            if node == self.goal:
                yield 2, "Goal reached. Reconstructing the shortest path."
                self.path = [node]
                while node != self.start:  # follow parents back to the start
                    node = self.came_from[node]
                    self.path.insert(0, node)
                    yield 8, "Reconstructing the path through came_from."
                self.done = self.found = True
                yield 8, "Shortest path complete."
                return
            self.open_set.remove(node)
            self.closed_set.add(node)
            yield 3, "Moving the current node to the Closed Set."
            for nb in filter(self.is_inside, [(node[0] + dr, node[1] + dc) for dr, dc in DIRECTIONS]):
                self.neighbor = nb
                if nb in self.walls or nb in self.closed_set:
                    yield 4, f"Neighbor is {'a wall' if nb in self.walls else 'already closed'}: ignore it."
                    continue
                g = self.g_score[node] + 1
                yield 5, f"Calculating tentative g = {g}."
                if g >= self.g_score.get(nb, float("inf")):
                    yield 5, "Not a better route: keep the old one."
                    continue
                improved, h = nb in self.g_score, manhattan(nb, self.goal)
                self.came_from[nb], self.g_score[nb], self.order = node, g, self.order + 1
                heapq.heappush(self.queue, (g + h, h, self.order, nb))
                self.open_set.add(nb)
                yield (6, "Updating a better path to this neighbor.") if improved else (7, "Adding neighbor to the Open Set.")
        self.current = self.neighbor = None
        self.done = True
        yield 8, "The Open Set is empty: no path exists."

    def solve(self):
        """Run to the end without animation (used by tests)."""
        list(self.steps)
        return self.path
