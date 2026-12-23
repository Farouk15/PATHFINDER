import random
import unittest
from collections import deque
from astar import AStar, DIRECTIONS


def bfs_length(search):
    """Independent reference: BFS is optimal when every move costs 1."""
    queue, seen = deque([(search.start, 0)]), {search.start}
    while queue:
        node, distance = queue.popleft()
        if node == search.goal:
            return distance
        for dr, dc in DIRECTIONS:
            nxt = (node[0] + dr, node[1] + dc)
            if search.is_inside(nxt) and nxt not in search.walls and nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, distance + 1))
    return None


class TestAStar(unittest.TestCase):
    def check_path(self, search):
        path = search.solve()
        self.assertEqual((path[0], path[-1]), (search.start, search.goal))
        self.assertFalse(search.walls & set(path))
        for a, b in zip(path, path[1:]):
            self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
        self.assertEqual(len(path) - 1, bfs_length(search))

    def test_open_grid_multiple_routes(self):
        self.check_path(AStar(5, 8, [], (0, 0), (4, 7)))

    def test_obstacles(self):
        self.check_path(AStar(5, 5, [(1, 1), (1, 2), (1, 3), (3, 0), (3, 1)], (0, 2), (4, 0)))

    def test_unreachable(self):
        search = AStar(3, 3, [(0, 1), (1, 1), (2, 1)], (0, 0), (0, 2))
        self.assertEqual(search.solve(), [])
        self.assertFalse(search.found)

    def test_start_equals_goal(self):
        self.assertEqual(AStar(3, 3, [], (1, 1), (1, 1)).solve(), [(1, 1)])

    def test_invalid_positions(self):
        with self.assertRaises(ValueError):
            AStar(3, 3, [], (0, 0), (5, 5))

    def test_random_grids_repeated_and_optimal(self):
        rng = random.Random(1)
        for _ in range(200):
            rows, cols = rng.randint(2, 12), rng.randint(2, 12)
            walls = {(r, c) for r in range(rows) for c in range(cols) if rng.random() < 0.25}
            start, goal = (0, 0), (rows - 1, cols - 1)
            search = AStar(rows, cols, walls - {start, goal}, start, goal)
            if bfs_length(search) is None:
                self.assertEqual(search.solve(), [])
            else:
                self.check_path(search)

    def test_one_step_at_a_time(self):
        search = AStar(3, 3, [], (0, 0), (2, 2))
        next(search.steps)
        self.assertEqual((search.current, len(search.closed_set)), ((0, 0), 0))
        next(search.steps)
        self.assertEqual(search.closed_set, {(0, 0)})


if __name__ == "__main__":
    unittest.main()
