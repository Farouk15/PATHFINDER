"""PATHFINDER: Pygame interface for the A* search in astar.py."""
import random
import time
import pygame
from astar import AStar, manhattan

ROWS, COLS, CELL = 22, 30, 27
GRID = pygame.Rect(20, 90, COLS * CELL, ROWS * CELL)
BG, HEADER, CARD = (11, 16, 32), (17, 26, 46), (23, 34, 56)
BLUE, CYAN, PURPLE = (59, 130, 246), (34, 211, 238), (167, 139, 250)
GREEN, RED, YELLOW = (34, 197, 94), (239, 68, 68), (250, 204, 21)
WALL, EMPTY = (82, 90, 108), (19, 27, 46)
TEXT, MUTED = (235, 240, 250), (140, 155, 180)
PSEUDOCODE = [
    "while open set is not empty:",
    "  current = node with lowest f",
    "  if current == goal: rebuild path",
    "  move current to closed set",
    "  skip wall / closed neighbors",
    "  tentative_g = g[current] + 1",
    "  if better: update parent and g",
    "  f = g + h, push to open set",
    "follow came_from  (or: no path)",
]
BUTTONS = ["Start", "Pause", "Step", "Reset Search", "Clear Grid", "Random Maze"]


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("PATHFINDER")
        self.screen = pygame.display.set_mode((1280, 800), pygame.SCALED | pygame.RESIZABLE)
        self.fonts = {size: pygame.font.SysFont("segoeui,arial", size) for size in (15, 18, 22, 32)}
        self.walls = set()
        self.start, self.goal = (11, 4), (11, 25)
        self.speed = 30          # algorithm steps per second
        self.drag = None         # "start", "goal", "wall", "erase" or "speed"
        self.maze_type = 0
        self.colors = {(r, c): EMPTY for r in range(ROWS) for c in range(COLS)}
        self.buttons = {name: pygame.Rect(20 + i * 136, 700, 128, 40) for i, name in enumerate(BUTTONS)}
        self.slider = pygame.Rect(190, 767, 600, 6)
        self.reset_search()

    # ---------- search control ----------
    def reset_search(self):
        self.search = None
        self.running = False
        self.line, self.message = -1, "Draw walls, drag Start or Goal, then press Start."
        self.step_count, self.compute_time, self.total_time, self.budget = 0, 0.0, 0.0, 0.0

    def step(self):
        if self.search is None:
            self.search = AStar(ROWS, COLS, self.walls, self.start, self.goal)
        if self.search.done:
            self.running = False
            return
        began = time.perf_counter()
        self.line, self.message = next(self.search.steps)
        self.compute_time += time.perf_counter() - began  # algorithm work only
        self.step_count += 1
        if self.search.done:
            self.running = False

    def status(self):
        if self.search is None:
            return "Ready"
        if self.search.done:
            return "Completed" if self.search.found else "No Path Found"
        return "Running" if self.running else "Paused"

    def click_button(self, name):
        if name == "Start":      # also works as Resume
            if self.search and self.search.done:
                self.reset_search()
            self.running = True
        elif name == "Pause":
            self.running = False
        elif name == "Step":
            self.running = False
            self.step()
        else:
            self.reset_search()
            if name == "Clear Grid":
                self.walls.clear()
                self.start, self.goal = (11, 4), (11, 25)
            elif name == "Random Maze":
                self.make_maze()

    def make_maze(self):
        """Alternate between scattered blocks and vertical barriers with gaps."""
        cells = list(self.colors)
        if self.maze_type == 0:
            self.walls = {cell for cell in cells if random.random() < 0.28}
        else:
            self.walls = {(r, c) for r, c in cells if c % 4 == 2}
            for col in range(2, COLS, 4):
                gap = random.randrange(ROWS - 2)
                self.walls -= {(gap, col), (gap + 1, col)}
        self.walls -= {self.start, self.goal}
        self.maze_type = 1 - self.maze_type

    # ---------- mouse ----------
    def cell_at(self, pos):
        if not GRID.collidepoint(pos):
            return None
        return ((pos[1] - GRID.y) // CELL, (pos[0] - GRID.x) // CELL)

    def mouse_down(self, pos):
        for name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                self.click_button(name)
                return
        if self.slider.inflate(20, 24).collidepoint(pos):
            self.drag = "speed"
            self.mouse_drag(pos)
            return
        cell = self.cell_at(pos)
        if cell is None or self.status() in ("Running", "Paused"):
            return  # editing mid-search would invalidate the algorithm state
        self.reset_search()
        if cell == self.start:
            self.drag = "start"
        elif cell == self.goal:
            self.drag = "goal"
        else:
            self.drag = "erase" if cell in self.walls else "wall"
            self.mouse_drag(pos)

    def mouse_drag(self, pos):
        if self.drag == "speed":
            share = min(max((pos[0] - self.slider.x) / self.slider.width, 0), 1)
            self.speed = int(1 + share * 199)
            return
        cell = self.cell_at(pos)
        if cell is None or self.status() in ("Running", "Paused"):
            return
        self.reset_search()
        if self.drag == "start" and cell not in self.walls and cell != self.goal:
            self.start = cell
        elif self.drag == "goal" and cell not in self.walls and cell != self.start:
            self.goal = cell
        elif self.drag == "wall" and cell not in (self.start, self.goal):
            self.walls.add(cell)
        elif self.drag == "erase":
            self.walls.discard(cell)

    # ---------- drawing ----------
    def text(self, value, x, y, size=18, color=TEXT):
        self.screen.blit(self.fonts[size].render(str(value), True, color), (x, y))

    def box(self, rect, color, radius=10):
        pygame.draw.rect(self.screen, color, rect, border_radius=radius)

    def cell_color(self, cell):
        search = self.search
        if cell in self.walls:
            return WALL
        if search:
            if cell in search.path:
                return YELLOW
            if cell == search.current:
                return BLUE
            if cell in search.closed_set:
                return PURPLE
            if cell in search.open_set:
                return CYAN
        return EMPTY

    def draw_grid(self):
        self.box(GRID.inflate(12, 12), CARD, 14)
        for cell, old in self.colors.items():
            target = self.cell_color(cell)
            # Move 30% of the way to the target color for a smooth fade.
            self.colors[cell] = tuple(round(a + (b - a) * 0.3) for a, b in zip(old, target))
            rect = pygame.Rect(GRID.x + cell[1] * CELL, GRID.y + cell[0] * CELL, CELL - 2, CELL - 2)
            self.box(rect, self.colors[cell], 5)
            if self.search and cell == self.search.neighbor and not self.search.done:
                pygame.draw.rect(self.screen, TEXT, rect, 2, border_radius=5)
        for node, color, letter in ((self.start, GREEN, "S"), (self.goal, RED, "G")):
            center = (GRID.x + node[1] * CELL + 12, GRID.y + node[0] * CELL + 12)
            pygame.draw.circle(self.screen, color, center, 15)
            pygame.draw.circle(self.screen, TEXT, center, 15, 2)
            self.text(letter, center[0] - 5, center[1] - 11, 15)

    def draw_panel(self):
        search = self.search
        g = h = f = "-"
        current = "-"
        if search and search.current:
            current = search.current
            g = search.g_score[current]
            h = manhattan(current, self.goal)
            f = g + h
        stats = [
            ("Visited / Closed", len(search.closed_set) if search else 0),
            ("Open Set", len(search.open_set) if search else 0),
            ("Current (row, col)", current), ("g / h / f", f"{g} / {h} / {f}"),
            ("Path Length", len(search.path) - 1 if search and search.found else "-"),
            ("Total Steps", self.step_count),
            ("Search Time", f"{self.compute_time * 1000:.2f} ms"),
            ("Animation Time", f"{self.total_time:.1f} s"),
        ]
        for i, (label, value) in enumerate(stats):
            x, y = 850 + (i % 2) * 208, 84 + (i // 2) * 62
            self.box((x, y, 200, 56), CARD)
            self.text(label, x + 12, y + 5, 15, MUTED)
            self.text(value, x + 12, y + 26, 22, CYAN)
        self.box((850, 338, 408, 82), CARD)
        self.text("f(n) = g(n) + h(n)", 862, 342, 22, PURPLE)
        self.text("g: real cost from Start.  h: estimated cost to Goal.", 862, 372, 15, MUTED)
        self.text("f: estimated total cost. h = |r1-r2| + |c1-c2|", 862, 394, 15, MUTED)
        self.box((850, 430, 408, 56), HEADER)
        self.text("CURRENT STEP", 862, 434, 15, BLUE)
        self.text(self.message, 862, 456, 15)
        self.box((850, 496, 408, 232), CARD)
        for i, code in enumerate(PSEUDOCODE):
            if i == self.line:
                self.box((858, 504 + i * 24, 392, 24), BLUE, 6)
            self.text(code, 866, 505 + i * 24, 15)
        legend = [("Start", GREEN), ("Goal", RED), ("Wall", WALL), ("Unvisited", EMPTY),
                  ("Open", CYAN), ("Closed", PURPLE), ("Current", BLUE), ("Path", YELLOW)]
        for i, (name, color) in enumerate(legend):
            x, y = 854 + (i % 4) * 103, 742 + (i // 4) * 24
            self.box((x, y + 3, 14, 14), color, 4)
            self.text(name, x + 20, y, 15, MUTED)

    def draw(self):
        self.screen.fill(BG)
        self.box((0, 0, 1280, 70), HEADER, 0)
        self.text("PATHFINDER", 20, 6, 32, CYAN)
        self.text("Interactive A* Search Algorithm Visualizer", 20, 46, 15, MUTED)
        self.text("Algorithm: A* (Manhattan)", 850, 24, 18, PURPLE)
        status = self.status()
        colors = {"Completed": GREEN, "No Path Found": RED, "Running": BLUE, "Paused": YELLOW}
        self.box((1100, 18, 158, 34), CARD, 17)
        pygame.draw.circle(self.screen, colors.get(status, MUTED), (1117, 35), 6)
        self.text(status, 1130, 23)
        self.draw_grid()
        for name, rect in self.buttons.items():
            hover = rect.collidepoint(pygame.mouse.get_pos())
            self.box(rect.move(0, 3), (5, 8, 18))  # shadow
            self.box(rect, BLUE if hover or name == "Start" else CARD)
            label = "Resume" if name == "Start" and status == "Paused" else name
            image = self.fonts[18].render(label, True, TEXT)
            self.screen.blit(image, image.get_rect(center=rect.center))
        self.text(f"Speed: {self.speed} steps/s", 20, 758)
        self.box(self.slider, CARD, 3)
        knob_x = self.slider.x + (self.speed - 1) / 199 * self.slider.width
        pygame.draw.circle(self.screen, CYAN, (round(knob_x), self.slider.centery), 10)
        self.draw_panel()
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        while True:
            seconds = clock.tick(60) / 1000  # no sleep(): the window stays responsive
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.mouse_down(event.pos)
                elif event.type == pygame.MOUSEMOTION and self.drag:
                    self.mouse_drag(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP:
                    self.drag = None
            if self.running:
                self.total_time += seconds
                self.budget += seconds * self.speed
                while self.budget >= 1 and self.running:
                    self.step()
                    self.budget -= 1
            self.draw()


if __name__ == "__main__":
    App().run()
