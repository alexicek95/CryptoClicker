import sys
import os
import pygame as pg
import constants as c
import panels as p
import save_manager as sm
from Buttons import Button
from upgrades import UpgradeCard
from effects import FloatingText
from modals import ModalManager


def ResourcePath(RelativePath):
    # Get absolute path to resource, works for dev and for PyInstaller (--onefile)
    BasePath = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(BasePath, RelativePath)


def CreateUpgrades(data, font):
    card_w = p.UpgradePanel.width - 20
    card_x = p.UpgradePanel.x + 10
    card_y = p.UpgradePanel.y + 15
    items = [
        ("Better Mouse", 15, 1, "click", "better_mouse"),
        ("USB Miner", 65, 1, "passive", "usb_miner"),
        ("Overclock Script", 150, 5, "click", "overclock_script"),
        ("GPU Rig", 350, 12, "passive", "gpu_rig"),
        ("ASIC Miner", 1200, 55, "passive", "asic_miner"),
        ("Mining Farm", 7500, 320, "passive", "mining_farm"),
        ("Quantum Rig", 50000, 2000, "passive", "quantum_rig"),
    ]
    cards = []
    for i, (name, base_cost, bonus, upg_type, key) in enumerate(items):
        scaled_cost = int(base_cost * (1.5 ** data.get(key, 0)))
        unlock_threshold = max(0, base_cost - 50)
        cards.append(UpgradeCard(card_x, card_y + i * 74, card_w, 62, name, scaled_cost, bonus, upg_type, key, font, unlock_threshold))
    return cards


data = sm.LoadSave()
offline_btc = sm.CalculatedOfflineEarnings(data)
if offline_btc > 0:
    data["money"] += offline_btc
    data["total_earned"] = data.get("total_earned", 0) + offline_btc

pg.init()
screen = pg.display.set_mode((c.Height, c.Width))
pg.display.set_caption("CryptoClicker")
clock = pg.time.Clock()

SmallFont = pg.font.Font(None, 24)
FloatFont = pg.font.Font(None, 32)
MenuFont = pg.font.Font(None, 36)

# Images + main BTC button
CryptoImgBTC = pg.image.load(ResourcePath("assets/crypto/btc-branded-128.png")).convert_alpha()
MainButton = Button(564, 229, CryptoImgBTC)
btc_rect = MainButton.rect.copy()

BTCScale = 1.0
FloatingTexts = []
scroll_y = 0

if offline_btc > 0:
    FloatingTexts.append(FloatingText(btc_rect.centerx, btc_rect.top - 25, f"Offline: +{c.FormatingNumber(offline_btc)}", FloatFont, color=(120, 255, 140)))

# Upgrades & Modals
upgrades = CreateUpgrades(data, SmallFont)
modals = ModalManager(p.mainwindow.center, MenuFont, SmallFont, "https://github.com/alexicek95/CryptoClicker/issues")

# Passive income timer
LastTick = pg.time.get_ticks()

running = True
while running:
    mouse_pos = pg.mouse.get_pos()

    # Events
    for event in pg.event.get():
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if modals.IsOpen():
                action = modals.HandleClick(event.pos)
                if action == "save":
                    sm.SaveGame(data)
                    FloatingTexts.append(FloatingText(modals.box.centerx, modals.box.top - 15, "Game Saved!", FloatFont, color=(120, 255, 140)))
                elif action == "reset":
                    data = sm.ResetSave()
                    upgrades = CreateUpgrades(data, SmallFont)
                    scroll_y = 0
                    FloatingTexts.append(FloatingText(modals.box.centerx, modals.box.top - 15, "Progress Reset!", FloatFont, color=(255, 100, 100)))
            else:
                if p.settingsPanel.collidepoint(event.pos):
                    modals.Open("settings")
                elif p.reportBugPanel.collidepoint(event.pos):
                    modals.Open("bug")
                elif btc_rect.collidepoint(event.pos):
                    earned = data["btc_per_click"]
                    data["money"] += earned
                    data["total_earned"] = data.get("total_earned", 0) + earned
                    BTCScale = 1.12
                    FloatingTexts.append(FloatingText(event.pos[0], event.pos[1] - 15, f"+{c.FormatingNumber(earned)}", FloatFont))

        if event.type == pg.MOUSEWHEEL and not modals.IsOpen():
            if p.UpgradePanel.collidepoint(mouse_pos):
                scroll_y += event.y * 25
                unlocked_count = sum(1 for u in upgrades if u.IsUnlocked(data))
                total_h = unlocked_count * 74 + 20
                min_scroll = min(0, p.UpgradePanel.height - total_h)
                scroll_y = max(min_scroll, min(0, scroll_y))

        if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
            if modals.IsOpen():
                modals.Close()
            else:
                modals.Open("settings")

        if event.type == pg.QUIT:
            sm.SaveGame(data)
            running = False

    # Passive income every second
    CurrentTime = pg.time.get_ticks()
    if CurrentTime - LastTick >= 1000:
        passive_earned = data.get("btc_per_sec", 0)
        if passive_earned > 0:
            data["money"] += passive_earned
            data["total_earned"] = data.get("total_earned", 0) + passive_earned
            FloatingTexts.append(
                FloatingText(btc_rect.centerx, btc_rect.top - 10, f"+{c.FormatingNumber(passive_earned)}", FloatFont, color=(120, 255, 140))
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

    # Drawing
    screen.fill("White")
    pg.draw.rect(screen, (40, 30, 30), p.mainwindow, border_radius=12)
    pg.draw.rect(screen, (72, 68, 68), p.UpgradePanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.StatsPanel, border_radius=10)
    pg.draw.rect(screen, (29, 29, 29), p.MoneyPanel, border_top_left_radius=10, border_top_right_radius=10)

    set_col = (105, 105, 105) if p.settingsPanel.collidepoint(mouse_pos) else (80, 80, 80)
    bug_col = (105, 105, 105) if p.reportBugPanel.collidepoint(mouse_pos) else (80, 80, 80)
    pg.draw.rect(screen, set_col, p.settingsPanel, border_radius=10)
    pg.draw.rect(screen, bug_col, p.reportBugPanel, border_radius=10)

    set_lbl = SmallFont.render("SET", True, "white")
    bug_lbl = SmallFont.render("BUG", True, "white")
    screen.blit(set_lbl, set_lbl.get_rect(center=p.settingsPanel.center))
    screen.blit(bug_lbl, bug_lbl.get_rect(center=p.reportBugPanel.center))

    # Render balance in Money Panel
    money_surf = c.font.render(f"{c.FormatingNumber(data['money'])} BTC", True, "white")
    money_rect = money_surf.get_rect(center=p.MoneyPanel.center)
    screen.blit(money_surf, money_rect)

    # Render stats in Stats Panel
    per_click_surface = SmallFont.render(f"Per click: {c.FormatingNumber(data['btc_per_click'])} BTC", True, "white")
    per_sec_surface = SmallFont.render(f"Passive: {c.FormatingNumber(data['btc_per_sec'])} BTC/s", True, "white")
    screen.blit(per_click_surface, (p.StatsPanel.x + 15, p.MoneyPanel.bottom + 20))
    screen.blit(per_sec_surface, (p.StatsPanel.x + 15, p.MoneyPanel.bottom + 50))

    # Draw upgrade cards clipped inside UpgradePanel
    if not modals.IsOpen():
        screen.set_clip(p.UpgradePanel)
        for upg in upgrades:
            upg.DrawAndBuy(screen, data, p.UpgradePanel, scroll_y)
        screen.set_clip(None)

    scaled_w = int(CryptoImgBTC.get_width() * BTCScale)
    scaled_h = int(CryptoImgBTC.get_height() * BTCScale)
    scaled_btc = pg.transform.smoothscale(CryptoImgBTC, (scaled_w, scaled_h))
    scaled_rect = scaled_btc.get_rect(center=btc_rect.center)
    screen.blit(scaled_btc, scaled_rect)

    # Draw active modal (Settings / Bug Report)
    modals.Draw(screen)

    # Draw floating numbers on top of everything
    for ft in FloatingTexts:
        ft.draw(screen)

    pg.display.flip()
    clock.tick(c.FPS)

pg.quit()