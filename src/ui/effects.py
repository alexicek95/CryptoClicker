import random
import pygame as pg
class FloatingText:
    def __init__(self, x, y, text, font, color=(255, 215, 0)):
        self.x = x
        self.y = y
        self.alpha = 255
        self.surface = font.render(text, True, color).convert_alpha()

    def update(self):
        self.y -= 1.5
        self.alpha -= 5
        if self.alpha < 0:
            self.alpha = 0
        self.surface.set_alpha(self.alpha)

    def draw(self, surface):
        rect = self.surface.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(self.surface, rect)

    def IsDead(self):
        return self.alpha <= 0

class GoldenBitcoin:
    def __init__(self, bonus_rect):
        self.radius = 22
        margin = 45
        self.x = random.randint(bonus_rect.left + margin, bonus_rect.right - margin)
        self.y = random.randint(bonus_rect.top + margin, bonus_rect.bottom - margin)
        self.rect = pg.Rect(0, 0, self.radius * 2, self.radius * 2)
        self.rect.center = (self.x, self.y)
        self.lifetime = 8.0 * 60
        self.pulse = 0.0

    def update(self):
        self.lifetime -= 1
        self.pulse += 0.12
        
    def draw(self, surface, font):
        if self.lifetime <= 0:
            return
        r = self.radius + int(3 * pg.math.Vector2(1, 0).rotate_rad(self.pulse).x)
        pg.draw.circle(surface, (255, 215, 0), (self.x, self.y), r)
        pg.draw.circle(surface, (255, 245, 160), (self.x, self.y), r, width=2)
        lbl = font.render("B", True, (60, 40, 0))
        surface.blit(lbl, lbl.get_rect(center=(self.x, self.y)))
        
    def IsDead(self):
        return self.lifetime <= 0