class Button():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topright = (x, y)
        
    def draw(self, surface):
        surface.blit(self.image, (self.rect.x, self.rect.y))