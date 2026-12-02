import pygame as pg
import src.core.constants as c

class UpgradeCard:
    def __init__(self, x, y, width, height, name, cost, bonus, upgrade_type, key, font, unlock_at=0):
        self.base_y = y
        self.rect = pg.Rect(x, y, width, height)
        self.name = name
        self.cost = cost
        self.bonus = bonus
        self.upgrade_type = upgrade_type
        self.key = key
        self.font = font
        self.unlock_at = unlock_at
        self.clicked = False

    def IsUnlocked(self, data):
        return data.get("total_earned", data["money"]) >= self.unlock_at or data.get(self.key, 0) > 0
    
    def GetBulkInfo(self, money, buy_mode):
        temp_cost = self.cost
        total_cost = 0
        count = 0
        
        if buy_mode == "MAX":
            while money >= total_cost + temp_cost:
                total_cost += temp_cost
                temp_cost = (temp_cost * 3) // 2
                count += 1
            if count == 0:
                return 1, self.cost, (temp_cost * 3) // 2
            return count, total_cost, temp_cost
        else:
            target = int(buy_mode)
            for _ in range(target):
                total_cost += temp_cost
                temp_cost = (temp_cost * 3) // 2
            return target, total_cost, temp_cost
        
    def DrawAndBuy(self, surface, data, shop_area, scroll_y=0, buy_mode=1):
        if not self.IsUnlocked(data):
            return
        
        self.rect.y = self.base_y + scroll_y

        if self.rect.bottom < shop_area.top or self.rect.top > shop_area.bottom:
            return

        qty, total_cost, next_cost = self.GetBulkInfo(data["money"], buy_mode)
        pos = pg.mouse.get_pos()
        is_hovered = shop_area.collidepoint(pos) and self.rect.collidepoint(pos)
        can_afford = data["money"] >= total_cost

        if can_afford:
            background_color = (60, 120, 75) if is_hovered else (45, 95, 60)
        else:
            background_color = (45, 45, 45)

        pg.draw.rect(surface, background_color, self.rect, border_radius=8)
        pg.draw.rect(surface, (110, 110, 110), self.rect, width=1, border_radius=8)

        if is_hovered and pg.mouse.get_pressed()[0] == 1 and not self.clicked:
            self.clicked = True
            if can_afford:
                data["money"] -= total_cost
                data[self.key] = data.get(self.key, 0) + qty
                self.cost = next_cost

                if self.upgrade_type == "click":
                    data["btc_per_click"] += self.bonus * qty
                elif self.upgrade_type == "passive":
                    data["btc_per_sec"] += self.bonus * qty

        if pg.mouse.get_pressed()[0] == 0:
            self.clicked = False

        owned = data.get(self.key, 0)
        unit = "/click" if self.upgrade_type == "click" else "/s"
        qty_tag = f" [x{qty}]" if qty > 1 else ""
        title_surface = self.font.render(f"{self.name} (Lvl {owned}){qty_tag}", True, "white")
        cost_surface = self.font.render(
            f"{c.FormatingNumber(total_cost)} BTC (+{c.FormatingNumber(self.bonus * qty)}{unit})",
            True,
            (220, 220, 220)
        )

        surface.blit(title_surface, (self.rect.x + 10, self.rect.y + 8))
        surface.blit(cost_surface, (self.rect.x + 10, self.rect.y + 34))