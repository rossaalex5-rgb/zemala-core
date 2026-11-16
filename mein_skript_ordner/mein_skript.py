import pygame
import random
import math

# --- Konfiguration ---
WIDTH, HEIGHT = 800, 600
NUM_AGENTS = 100
SPEED = 2
AGENT_RADIUS = 4

# Farben
BG_COLOR = (30, 30, 30)
AGENT_COLOR = (0, 200, 255)

# --- Agenten-Klasse ---
class Agent:
    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(0, HEIGHT)
        self.vx = random.uniform(-SPEED, SPEED)
        self.vy = random.uniform(-SPEED, SPEED)
    
    def move(self):
        # Position aktualisieren
        self.x += self.vx
        self.y += self.vy
        
        # Wand-Kollision
        if self.x <= 0 or self.x >= WIDTH:
            self.vx *= -1
        if self.y <= 0 or self.y >= HEIGHT:
            self.vy *= -1
        
        # Interaktion: minimaler Zusammenhalt
        for other in agents:
            if other != self:
                dx = other.x - self.x
                dy = other.y - self.y
                dist = math.hypot(dx, dy)
                if dist < 20 and dist > 0:
                    # leichte Anziehung/Abstoßung
                    self.vx += dx/dist * 0.05
                    self.vy += dy/dist * 0.05

# --- Pygame Initialisierung ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Emergenz Visualizer")
clock = pygame.time.Clock()

# --- Agenten erzeugen ---
agents = [Agent() for _ in range(NUM_AGENTS)]

# --- Hauptloop ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # Bewegung aktualisieren
    for agent in agents:
        agent.move()
    
    # Bildschirm löschen
    screen.fill(BG_COLOR)
    
    # Agenten zeichnen
    for agent in agents:
        pygame.draw.circle(screen, AGENT_COLOR, (int(agent.x), int(agent.y)), AGENT_RADIUS)
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
