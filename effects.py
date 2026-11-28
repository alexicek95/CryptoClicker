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
