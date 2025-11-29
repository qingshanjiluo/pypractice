import pygame
import random
import sys
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
import logging

logging.getLogger('matplotlib').setLevel(logging.ERROR)

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("3D 数据流下落动画")

BLACK = (0, 0, 0)
GREEN = (0, 255, 0)

class DataStream:
    def __init__(self, x, y, font_size):
        self.x = x
        self.y = y
        self.speed = random.randint(2, 10)
        self.font_size = font_size
        self.font = pygame.font.SysFont("Courier", self.font_size)
        self.characters = self.generate_characters()
        self.alpha = 255

    def generate_characters(self):
        return [random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()") for _ in range(20)]

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = -self.font_size * len(self.characters)
            self.speed = random.randint(2, 10)
            self.characters = self.generate_characters()
            self.alpha = 255

    def draw(self, surface):
        for i, char in enumerate(self.characters):
            fade_alpha = max(0, self.alpha - i * 12)
            char_surface = self.font.render(char, True, GREEN)
            char_surface.set_alpha(fade_alpha)
            surface.blit(char_surface, (self.x, self.y + i * self.font_size))

streams = [DataStream(random.randint(0, WIDTH), random.randint(-HEIGHT, 0), random.randint(15, 30)) for _ in range(50)]

fig = plt.figure(figsize=(4, 3), dpi=100)
ax = fig.add_subplot(111, projection='3d')
canvas = FigureCanvas(fig)

X = np.linspace(70, 40, 4)
Y = np.linspace(5, 2, 4)
X, Y = np.meshgrid(X, Y)
Z = np.array([
    [1223.539555, 1428.075086, 1714.479425, 2144.053223],
    [1567.26647, 1829.056119, 2990.416079, 2745.320067],
    [2135.163957, 2491.534201, 2990.416079, 3738.761638],
    [3257.280827, 3800.655101, 4561.372117, 5702.458776],
])
surf = ax.plot_surface(X, Y, Z, cmap='jet', edgecolor='none')
ax.set_zlim(0, Z.max())
ax.set_xlabel('Axial Length [mm]')
ax.set_ylabel('nbTurns')
ax.set_zlabel('RPM')

clock = pygame.time.Clock()
dragging = False
last_mouse_pos = None

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                dragging = True
                last_mouse_pos = event.pos
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                dragging = False
        elif event.type == pygame.MOUSEMOTION:
            if dragging:
                dx, dy = event.rel
                ax.view_init(elev=ax.elev - dy * 0.5, azim=ax.azim + dx * 0.5)

    screen.fill(BLACK)

    for stream in streams:
        stream.update()
        stream.draw(screen)

    canvas.draw()
    raw_data = np.frombuffer(canvas.tostring_argb(), dtype=np.uint8)
    raw_data = raw_data.reshape(canvas.get_width_height()[::-1] + (4,))
    raw_data = raw_data[:, :, [1, 2, 3]]
    pygame_surface = pygame.image.frombuffer(raw_data, canvas.get_width_height(), "RGB")
    screen.blit(pygame_surface, (WIDTH - canvas.get_width_height()[0], 0))

    pygame.display.flip()
    clock.tick(30)
