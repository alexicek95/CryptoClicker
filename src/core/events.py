import pygame as pg
import src.ui.panels as p
import src.core.save_manager as sm
import src.core.leaderboard as lb
from src.ui.effects import FloatingText

def HandleEvents(state, modals, mouse_pos):
    # Process all user input events
    for event in pg.event.get():
        if event.type == pg.QUIT:
            # Before closing window game will save
            sm.SaveGame(state.data)
            lb.SubmitScore(state.data)
            return False
        
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
            # Toggle settings modal with ESC
                if modals.IsOpen():
                    modals.Close()
                else:
                    modals.Open("settings")
            elif event.key == pg.K_b and not modals.IsOpen():
                order = [1, 10, "MAX"]
                state.buy_mode = order[(order.index(state.buy_mode) + 1) % len(order)]
                
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if modals.IsOpen():
                # Handle modal buttons when open
                action = modals.HandleClick(event.pos)
                if action == "save":
                    sm.SaveGame(state.data)
                    lb.SubmitScore(state.data)
                    state.floating_texts.append(FloatingText(modals.box.centerx, modals.box.top - 15, "Game Saved!", state.float_font, color=(120, 255, 140)))
                elif action == "reset":
                    keep_name = state.data.get("username", "")
                    state.data = sm.ResetSave()
                    state.upgrades = state.CreateUpgrades()
                    state.scroll_y = 0
                    lb.SubmitScore(state.data)
                    state.floating_texts.append(FloatingText(modals.box.centerx, modals.box.top - 15, "Progress Reset!", state.float_font, color=(255, 100, 100)))
                elif action == "prestige":
                    gained = state.GetClaimableShards()
                    if state.DoPrestige():
                        modals.Close()
                        state.floating_texts.append(FloatingText(p.main_window.centerx, p.main_window.centery - 60, f"HARD FORK! +{gained} SHARDS", state.float_font, color=(255, 215, 80)))
                
            else:
                modes = [1, 10, "MAX"]
                gap = 6
                btn_w = (p.upgrade_panel.width - 20 - gap * 2) // 3
                clicked_mode = False
                for i, mode in enumerate(modes):
                    btn_rect = pg.Rect(p.upgrade_panel.x + 10 + i * (btn_w + gap), p.upgrade_panel.y + 10, btn_w, 26)
                    if btn_rect.collidepoint(event.pos):
                        state.buy_mode = mode
                        clicked_mode = True
                        break
                    
                if clicked_mode:
                    pass
                # Handle gameplay clicks
                if p.settings_panel.collidepoint(event.pos):
                    modals.Open("settings")
                elif p.report_bug_panel.collidepoint(event.pos):
                    modals.Open("bug")
                elif p.prestige_panel.collidepoint(event.pos):
                    modals.Open("prestige")
                elif p.achievements_panel.collidepoint(event.pos):
                    modals.Open("achievements", state)
                elif p.leaderboard_panel.collidepoint(event.pos):
                    modals.Open("leaderboard", state)
                elif state.golden_btc is not None and state.golden_btc.rect.collidepoint(event.pos):
                    state.golden_btc = None
                    state.bull_run_frames = 15 * 60
                    state.floating_texts.append(FloatingText(event.pos[0], event.pos[1] - 20, "BULL RUN! 3x INCOME FOR 15s", state.float_font, color=(255, 255, 60)))
                elif state.btc_rect.collidepoint(event.pos):
                    state.ClickMainCoin(event.pos)
                        
        if event.type == pg.MOUSEWHEEL and not modals.IsOpen():
            # Scroll upgrade list when hovering over shop
            if p.upgrade_panel.collidepoint(mouse_pos):
                state.scroll_y += event.y * 25
                unlocked_count = sum(1 for u in state.upgrades if u.IsUnlocked(state.data))
                total_h = unlocked_count * 74 + 20
                min_scroll = min(0, p.upgrade_panel.height - total_h)
                state.scroll_y = max(min_scroll, min(0, state.scroll_y))
                    
    return True