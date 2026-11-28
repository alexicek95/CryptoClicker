import pygame as pg
import constants as c
import panels as p
import save_manager as sm
from Buttons import Button
from upgrades import UpgradeCard
import sys, os

def ResourcePath(RelativePath):
    # Get absolute path to resource, works for dev and for PyInstaller (--onefile)
    BasePath = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(BasePath, RelativePath)

data = sm.LoadSave()

pg.init()
screen = pg.display.set_mode((c.Height, c.Width))
pg.display.set_caption("CryptoClicker")
clock = pg.time.Clock()

SmallFont = pg.font.Font(None, 24)

# images + buttons
CryptoImgBTC = pg.image.load(ResourcePath("assets/crypto/btc-branded-128.png")).convert_alpha()
MainButton = Button(564, 229, CryptoImgBTC)

# upgrades
card_w = p.UpgradePanel.width - 20
card_x = p.UpgradePanel.x + 10
card_y = p.UpgradePanel.y + 15

upgrades = [
    UpgradeCard(card_x, card_y, card_w, 62, "Better Mouse", int(15 * (1.5 ** data["better_mouse"])), 1, "click", "better_mouse", SmallFont),
    UpgradeCard(card_x, card_y + 75, card_w, 62, "USB Miner", int(25 * (1.5 ** data["usb_miner"])), 1, "passive", "usb_miner", SmallFont),
    UpgradeCard(card_x, card_y + 150, card_w, 62, "GPU Rig", int(100 * (1.5 ** data["gpu_rig"])), 5, "passive", "gpu_rig", SmallFont)
    
]

# passive income timer
LastTick = pg.time.get_ticks()

running = True
while running:
    
    # events
    
    for event in pg.event.get():
        if event.type == pg.MOUSEBUTTONDOWN:
            data["money"] += data["btc_per_click"]
        if event.type == pg.QUIT:
            sm.SaveGame(data)
            running = False
    
    # Passive income every second        
    CurrentTime = pg.time.get_ticks()
    if CurrentTime - LastTick >= 1000:
        data["money"] += data.get("btc_per_sec", 0)
        LastTick = CurrentTime
               
    # drawing
    screen.fill("White")
    pg.draw.rect(screen, (40, 30, 30), p.mainwindow, border_radius=12)
    pg.draw.rect(screen, (72, 68, 68), p.UpgradePanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.settingsPanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.reportBugPanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.StatsPanel, border_radius=10)
    pg.draw.rect(screen, (29, 29, 29), p.MoneyPanel, border_top_left_radius=10, border_top_right_radius=10)
    
    # Render balance in Money Panel
    money_surf = c.font.render(f"{data['money']} BTC", True, "white")
    money_rect = money_surf.get_rect(center=p.MoneyPanel.center)
    screen.blit(money_surf, money_rect)
    
    # Render stats in Status Panel
    per_click_surface = SmallFont.render(f"Per click: {data['btc_per_click']} BTC", True, "white")
    per_sec_surface = SmallFont.render(f"Passive: {data['btc_per_sec']} BTC/s", True, "white")
    screen.blit(per_click_surface, (p.StatsPanel.x + 15, p.MoneyPanel.bottom + 20))
    screen.blit(per_sec_surface, (p.StatsPanel.x + 15, p.MoneyPanel.bottom + 50))
    
    for upg in upgrades:
        upg.DrawAndBuy(screen, data)

    MainButton.draw(screen)
    
    pg.display.flip()
    clock.tick(c.FPS)
    
pg.quit()