import pygame as pg

class UpgradeCard:
    def __init__(self, x, y, width, height, name, cost, bonus, upgrade_type, key, font):
        self.rect = pg.Rect(x, y, width, height)
        self.name = name
        self.cost = cost
        self.bonus = bonus
        self.upgrade_type = upgrade_type
        self.key = key
        self.font = font
        self.clicked = False
        
    def DrawAndBuy(self, surface, data):
        pos = pg.mouse.get_pos()
        can_afford = data["money"] >= self.cost
        
        if can_afford:
            background_color = (60, 120, 75) if self.rect.collidepoint(pos) else (45, 95, 60)
        else:
            background_color = (45, 45, 45)
            
        pg.draw.rect(surface, background_color, self.rect, border_radius=8)
        pg.draw.rect(surface, (110, 110, 110), self.rect, width=1, border_radius=8)
        
        if self.rect.collidepoint(pos) and pg.mouse.get_pressed()[0] == 1 and not self.clicked:
            self.clicked = True
            if can_afford:
                data["money"] -= self.cost
                data[self.key] = data.get(self.key, 0) + 1
                self.cost = int(self.cost * 1.5)
                
                if self.upgrade_type == "click":
                    data["btc_per_click"] += self.bonus
                elif self.upgrade_type == "passive":
                    data["btc_per_sec"] += self.bonus
                    
        if pg.mouse.get_pressed()[0] == 0:
            self.clicked = False
            
        owned = data.get(self.key, 0)
        title_surface = self.font.render(f"{self.name} (Lvl {owned})", True, "white")
        cost_surface = self.font.render(f"Cost: {self.cost} BTC (+{self.bonus})", True, (220, 220, 220))
        
        surface.blit(title_surface, (self.rect.x + 10, self.rect.y + 8))
        surface.blit(cost_surface, (self.rect.x + 10, self.rect.y + 34))