import sys
import os
import random
import pygame as pg
import constants as c
import panels as p
import save_manager as sm
from Buttons import Button
from upgrades import UpgradeCard
from effects import FloatingText, GoldenBitcoin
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

# Combo charge
combo_charge = 0.0

# In-Game events
golden_btc = None
golden_spawn_timer = random.randint(25 * 60, 45 * 60)
bull_run_frames = 0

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
                elif golden_btc is not None and golden_btc.rect.collidepoint(event.pos):
                    golden_btc = None
                    bull_run_frames = 15 * 60
                    FloatingTexts.append(FloatingText(event.pos[0], event.pos[1] - 20, "BULL RUN! 3x INCOME FOR 15s", FloatFont, color=(255, 255, 60)))             
                elif btc_rect.collidepoint(event.pos):
                    # Combo + multi 
                    combo_charge = min(100.0, combo_charge + 12.0)
                    combo_multi = 2.0 if combo_charge >= 85 else (1.5 if combo_charge >= 50 else 1.0)
                    
                    is_crit = random.random() < 0.08
                    crit_multi = 3.0 if is_crit else 1.0
                    event_multi = 3 if bull_run_frames > 0 else 1
                    
                    earned = int(data["btc_per_click"] * combo_multi * crit_multi * event_multi)
                    data["money"] += earned
                    data["total_earned"] = data.get("total_earned", 0) + earned
                    data["total_clicks"] = data.get("total_clicks", 0) + 1
                    if is_crit:
                        data["crit_clicks"] = data.get("crit_clicks", 0) + 1
                        
                    BTCScale = 1.18 if is_crit else 1.12
                    label = f"CRIT +{c.FormatingNumber(earned)}!" if is_crit else f"+{c.FormatingNumber(earned)}"
                    col = (255, 90, 90) if is_crit else (255, 215, 0)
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
        data["playtime_sec"] = data.get("playtime_sec", 0) + 1
        event_multi = 3 if bull_run_frames > 0 else 1
        passive_earned = data.get("btc_per_sec", 0) * event_multi
        if passive_earned > 0:
            data["money"] += passive_earned
            data["total_earned"] = data.get("total_earned", 0) + passive_earned
            FloatingTexts.append(
                FloatingText(btc_rect.centerx, btc_rect.top - 10, f"+{c.FormatingNumber(passive_earned)}", FloatFont, color=(120, 255, 140))
            )
        LastTick = CurrentTime

    if combo_charge > 0:
        combo_charge = max(0.0, combo_charge - 0.35)
        
    if bull_run_frames > 0:
        bull_run_frames -= 1
        
    if golden_btc is not None:
        golden_btc.update()
        if golden_btc.IsDead():
            golden_btc = None
    else:
        golden_spawn_timer -= 1
        if golden_spawn_timer <= 0:
            golden_btc = GoldenBitcoin(p.mainwindow)
            golden_spawn_timer = random.randint(45 * 60, 80 * 60)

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

    # New version of rendering stats in Stats Panel
    total_mins, secs = divmod(data.get("playtime_sec", 0), 60)
    total_hours, mins = divmod(total_mins, 60)
    days, hours = divmod(total_hours, 24)
    stats_lines = [
        f"Per click: {c.FormatingNumber(data['btc_per_click'])} BTC",
        f"Passive: {c.FormatingNumber(data['btc_per_sec'])} BTC/s",
        f"Total: {c.FormatingNumber(data.get('total_earned'))} BTC",
        f"Clicks: {c.FormatingNumber(data.get('total_clicks'))}",
        f"Crits: {c.FormatingNumber(data.get('crit_clicks'))}",
        f"time: {days}d {hours}h {mins}m {secs}s"
    ]
    for idx, line in enumerate(stats_lines):
        surf = SmallFont.render(line, True, "white" if idx < 2 else (210, 215, 225))
        screen.blit(surf, (p.StatsPanel.x + 15, p.MoneyPanel.bottom + 20 + idx * 28))
    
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
    
    bar_w, bar_h = 180, 14
    bar_rect = pg.Rect(0, 0, bar_w, bar_h)
    bar_rect.center = (btc_rect.centerx, btc_rect.bottom + 35)
    pg.draw.rect(screen, (35, 38, 48), bar_rect, border_radius=7)
    
    if combo_charge > 0:
        fill_w = int(bar_w * (combo_charge/100.0))
        fill_col = (255, 80, 80) if combo_charge >= 85 else ((247, 147, 26) if combo_charge >= 50 else (80, 190, 110))
        pg.draw.rect(screen, fill_col, (bar_rect.x, bar_rect.y, fill_w, bar_h), border_radius=7)
        
    pg.draw.rect(screen, (90, 95, 115), bar_rect, width=1, border_radius=7)
    combo_multi = 2.0 if combo_charge >= 85 else (1.5 if combo_charge >= 50 else 1.0)
    combo_lbl = SmallFont.render(f"Combo: {combo_multi}x", True, (220, 220, 220))
    screen.blit(combo_lbl, combo_lbl.get_rect(center=(bar_rect.centerx, bar_rect.bottom + 14)))

    if golden_btc is not None:
        golden_btc.draw(screen, FloatFont)
    
    if bull_run_frames > 0:
        secs_left = (bull_run_frames // 60) + 1
        buff_surf = SmallFont.render(f"BULL RUN 3x: {secs_left}s", True, (255, 220, 60))
        screen.blit(buff_surf, buff_surf.get_rect(center=(p.mainwindow.centerx, p.mainwindow.top + 25)))

    # Draw active modal (Settings / Bug Report)
    modals.Draw(screen)

    # Draw floating numbers on top of everything
    for ft in FloatingTexts:
        ft.draw(screen)

    pg.display.flip()
    clock.tick(c.FPS)

pg.quit()