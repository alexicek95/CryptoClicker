import sys
import os
import pygame as pg
import constants as c
import panels as p
import save_manager as sm
from Buttons import Button
from upgrades import UpgradeCard
from effects import FloatingText


def ResourcePath(RelativePath):
    # Get absolute path to resource, works for dev and for PyInstaller (--onefile)
    BasePath = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(BasePath, RelativePath)


data = sm.LoadSave()
offline_btc = sm.CalculatedOfflineEarnings(data)
if offline_btc > 0:
    data["money"] += offline_btc

pg.init()
screen = pg.display.set_mode((c.Height, c.Width))
pg.display.set_caption("CryptoClicker")
clock = pg.time.Clock()

SmallFont = pg.font.Font(None, 24)
FloatFont = pg.font.Font(None, 32)

# images + buttons
CryptoImgBTC = pg.image.load(ResourcePath("assets/crypto/btc-branded-128.png")).convert_alpha()
MainButton = Button(564, 229, CryptoImgBTC)
btc_rect = MainButton.rect.copy()

BTCScale = 1.0
FloatingTexts = []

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
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if btc_rect.collidepoint(event.pos):
                earned = data["btc_per_click"]
                data["money"] += earned

                BTCScale = 1.12
                FloatingTexts.append(FloatingText(event.pos[0], event.pos[1] - 15, f"+ {earned}", FloatFont))

        if event.type == pg.QUIT:
            sm.SaveGame(data)
            running = False

    # Passive income every second 
    CurrentTime = pg.time.get_ticks()
    if CurrentTime - LastTick >= 1000:
        passive_earned = data.get("btc_per_sec", 0)
        if passive_earned > 0:
            data["money"] += passive_earned
            FloatingTexts.append(
                FloatingText(btc_rect.centerx, btc_rect.top - 10, f"+ {passive_earned}", FloatFont, color=(120, 255, 140))
            )
        LastTick = CurrentTime

    if BTCScale > 1.0:
        BTCScale -= 0.02
        if BTCScale < 1.0:
            BTCScale = 1.0

    for ft in FloatingTexts[:]:
        ft.update()
        if ft.IsDead():
            FloatingTexts.remove(ft)

    # drawing
    screen.fill("White")
    pg.draw.rect(screen, (40, 30, 30), p.mainwindow, border_radius=12)
    pg.draw.rect(screen, (72, 68, 68), p.UpgradePanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.settingsPanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.reportBugPanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.StatsPanel, border_radius=10)
    pg.draw.rect(screen, (29, 29, 29), p.MoneyPanel, border_top_left_radius=10, border_top_right_radius=10)

    # Render balance in Money Panel
    money_surf = c.font.render(f"{c.FormatingNumber(data['money'])} BTC", True, "white")
    money_rect = money_surf.get_rect(center=p.MoneyPanel.center)
    screen.blit(money_surf, money_rect)

    # Render stats in Status Panel
    per_click_surface = SmallFont.render(f"Per click: {data['btc_per_click']} BTC", True, "white")
    per_sec_surface = SmallFont.render(f"Passive: {data['btc_per_sec']} BTC/s", True, "white")
    screen.blit(per_click_surface, (p.StatsPanel.x + 15, p.MoneyPanel.bottom + 20))
    screen.blit(per_sec_surface, (p.StatsPanel.x + 15, p.MoneyPanel.bottom + 50))

    for upg in upgrades:
        upg.DrawAndBuy(screen, data)

    scaled_w = int(CryptoImgBTC.get_width() * BTCScale)
    scaled_h = int(CryptoImgBTC.get_height() * BTCScale)
    scaled_btc = pg.transform.smoothscale(CryptoImgBTC, (scaled_w, scaled_h))
    scaled_rect = scaled_btc.get_rect(center=MainButton.rect.center)
    screen.blit(scaled_btc, scaled_rect)

    for ft in FloatingTexts:
        ft.draw(screen)

    pg.display.flip()
    clock.tick(c.FPS)

pg.quit()
