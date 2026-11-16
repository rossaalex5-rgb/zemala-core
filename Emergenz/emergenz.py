import random
import math

WIDTH, HEIGHT = 80, 24
NUM_AGENTS = 30
STEPS = 200

class Agent:
    def __init__(self):
        self.x = random.uniform(0, WIDTH-1)
        self.y = random.uniform(0, HEIGHT-1)
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-1, 1)

    def move(self, agents):
        self.x += self.vx
        self.y += self.vy

        if self.x <= 0 or self.x >= WIDTH-1:
            self.vx *= -1
        if self.y <= 0 or self.y >= HEIGHT-1:
            self.vy *= -1

        for o in agents:
            if o is not self:
                dx = o.x - self.x
                dy = o.y - self.y
                d = math.hypot(dx, dy)
                if 0 < d < 3:
                    self.vx -= dx * 0.05
                    self.vy -= dy * 0.05

agents = [Agent() for _ in range(NUM_AGENTS)]

for step in range(STEPS):
    grid = [[" "]*WIDTH for _ in range(HEIGHT)]
    for a in agents:
        a.move(agents)
        grid[int(a.y)][int(a.x)] = "*"

    print("\033[H\033[J", end="")
    for row in grid:
        print("".join(row))
