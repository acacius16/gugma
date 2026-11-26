import math
import random
import sys

import pygame

pygame.init()


W, H = 900, 800
WORDS = ["Palangga Tika", "Gihigugma Tika"]
CENTER_TEXT = "Palangga Tika"
SCALE = 22               
MIN_GAP = 34             
N_OUTLINE = 150          
N_FILL = 260             
OUTLINE_TIME = 8.0       
FILL_START, FILL_END = 3.0, 14.0   
FONT_NAME = "georgia"
COLORS = [(255, 60, 60), (255, 110, 40), (255, 80, 110),
          (255, 170, 150), (230, 40, 40)]
BG = (10, 0, 6)


screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("lanchao")
clock = pygame.time.Clock()
CX, CY = W // 2, H // 2 - 20

_fonts = {}


def get_font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.SysFont(FONT_NAME, size, italic=True)
    return _fonts[size]


def heart_xy(t):
    x = 16 * math.sin(t) ** 3
    y = (13 * math.cos(t) - 5 * math.cos(2 * t)
         - 2 * math.cos(3 * t) - math.cos(4 * t))
    return x, y


def to_screen(x, y):
    return CX + x * SCALE, CY - y * SCALE


class Particle:
    def __init__(self, x, y, word, size, color, delay):
        self.x, self.y, self.delay = x, y, delay
        self.phase = random.uniform(0, math.tau)
        font = get_font(size)
        self.text = font.render(word, True, color).convert_alpha()
        w, h = self.text.get_size()
        self.glow = pygame.transform.smoothscale(
            self.text, (int(w * 1.6), int(h * 1.6)))

    def draw(self, t, pulse):
        age = t - self.delay
        if age <= 0:
            return
        fade = min(1.0, age / 1.5)
        flicker = 0.85 + 0.15 * math.sin(t * 3 + self.phase)
        alpha = int(255 * fade * flicker)

        px = CX + (self.x - CX) * pulse
        py = CY + (self.y - CY) * pulse

        self.glow.set_alpha(alpha // 4)
        screen.blit(self.glow, self.glow.get_rect(center=(px, py)))
        self.text.set_alpha(alpha)
        screen.blit(self.text, self.text.get_rect(center=(px, py)))


def build_particles():
    particles = []
    placed = []

    for i in range(N_OUTLINE):
        t = math.pi + i / N_OUTLINE * math.tau
        sx, sy = to_screen(*heart_xy(t))
        placed.append((sx, sy))
        delay = i / N_OUTLINE * OUTLINE_TIME
        particles.append(Particle(sx, sy, random.choice(WORDS),
                                  random.randint(14, 20),
                                  random.choice(COLORS), delay))

    attempts = 0
    count = 0
    while count < N_FILL and attempts < N_FILL * 80:
        attempts += 1
        t = random.uniform(0, math.tau)
        r = math.sqrt(random.uniform(0.0, 0.80))
        bx, by = heart_xy(t)
        sx, sy = to_screen(bx * r, by * r)
        if any(math.hypot(sx - qx, sy - qy) < MIN_GAP for qx, qy in placed):
            continue
        placed.append((sx, sy))
        delay = random.uniform(FILL_START, FILL_END)
        particles.append(Particle(sx, sy, random.choice(WORDS),
                                  random.randint(12, 18),
                                  random.choice(COLORS), delay))
        count += 1

    return particles

def main():
    particles = build_particles()
    big = pygame.font.SysFont(FONT_NAME, 62, bold=True, italic=True)
    center_surf = big.render(CENTER_TEXT, True, (255, 255, 255)).convert_alpha()
    center_delay = FILL_END - 1
    start = pygame.time.get_ticks()

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (
                    e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                particles = build_particles()
                start = pygame.time.get_ticks()

        t = (pygame.time.get_ticks() - start) / 1000.0

        pulse = 1.0
        if t > FILL_END + 2:
            beat = (t - FILL_END - 2) * 1.6 % 1.0
            pulse = 1.0 + 0.04 * math.sin(beat * math.pi) ** 4

        screen.fill(BG)
        for p in particles:
            p.draw(t, pulse)

        age = t - center_delay
        if age > 0:
            a = int(255 * min(1.0, age / 2.0))
            center_surf.set_alpha(a)
            screen.blit(center_surf,
                        center_surf.get_rect(center=(CX, CY - 10)))

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()