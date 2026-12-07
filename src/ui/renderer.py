import pygame as pg
import src.core.constants as c
import src.ui.panels as p
from src.core.game_state import ACHIEVEMENTS_DEF

class Renderer:
    def __init__(self, small_font, float_font, btc_img):
        # Store fonts and coin sprite 
        self.small_font = small_font
        self.float_font = float_font
        self.btc_img = btc_img

    def GetBuyModeRects(self):
        modes = [1, 10, "MAX"]
        gap = 6
        btn_w = (p.upgrade_panel.width - 20 - gap * 2) // 3
        btn_h = 26
        y = p.upgrade_panel.y + 10
        rects = []
        for i, mode in enumerate(modes):
            x = p.upgrade_panel.x + 10 + i * (btn_w + gap)
            rects.append((mode, pg.Rect(x, y, btn_w, btn_h)))
        return rects
    
    def Draw(self, screen, state, modals, mouse_pos):
        # Clear background 
        screen.fill("White")

        # Draw main layout panels 
        pg.draw.rect(screen, (40, 30, 30), p.main_window, border_radius=12)
        pg.draw.rect(screen, (72, 68, 68), p.upgrade_panel, border_radius=10)
        pg.draw.rect(screen, (80, 80, 80), p.stats_panel, border_radius=10)
        pg.draw.rect(screen, (29, 29, 29), p.money_panel, border_top_left_radius=10, border_top_right_radius=10)

        # Draw top-left buttons (SET / BUG / PRG) 
        set_col = (105, 105, 105) if p.settings_panel.collidepoint(mouse_pos) else (80, 80, 80)
        bug_col = (105, 105, 105) if p.report_bug_panel.collidepoint(mouse_pos) else (80, 80, 80)
        can_prestige = state.GetClaimableShards() > 0
        prg_base = (175, 115, 25) if can_prestige else (80, 80, 80)
        prg_hover = (210, 140, 35) if can_prestige else (105, 105, 105)
        prg_col = prg_hover if p.prestige_panel.collidepoint(mouse_pos) else prg_base
        
        pg.draw.rect(screen, set_col, p.settings_panel, border_radius=10)
        pg.draw.rect(screen, bug_col, p.report_bug_panel, border_radius=10)
        pg.draw.rect(screen, prg_col, p.prestige_panel, border_radius=10)

        set_lbl = self.small_font.render("SET", True, "white")
        bug_lbl = self.small_font.render("BUG", True, "white")
        prg_lbl = self.small_font.render("PRG", True, "white")
        screen.blit(set_lbl, set_lbl.get_rect(center=p.settings_panel.center))
        screen.blit(bug_lbl, bug_lbl.get_rect(center=p.report_bug_panel.center))
        screen.blit(prg_lbl, prg_lbl.get_rect(center=p.prestige_panel.center))

        ach_col = (105, 105, 105) if p.achievements_panel.collidepoint(mouse_pos) else (80, 80, 80)
        top_col = (105, 105, 105) if p.leaderboard_panel.collidepoint(mouse_pos) else (80, 80, 80)
        pg.draw.rect(screen, ach_col, p.achievements_panel, border_radius=10)
        pg.draw.rect(screen, top_col, p.leaderboard_panel, border_radius=10)
        
        ach_txt = self.small_font.render(f"ACH ({len(state.data.get('achievements', []))}/{len(ACHIEVEMENTS_DEF)})", True, "white")
        top_txt = self.small_font.render("TOP 10", True, (255, 215, 80))
        screen.blit(ach_txt, ach_txt.get_rect(center=p.achievements_panel.center))
        screen.blit(top_txt, top_txt.get_rect(center=p.leaderboard_panel.center))
        
        # Draw current balance 
        money_surf = c.font.render(f"{c.FormatingNumber(state.data['money'])} BTC", True, "white")
        screen.blit(money_surf, money_surf.get_rect(center=p.money_panel.center))

        # Draw player stats 
        self._DrawStats(screen, state)
        
        for mode, rect in self.GetBuyModeRects():
            is_active = state.buy_mode == mode
            is_hover = rect.collidepoint(mouse_pos) and not modals.IsOpen()
            col = (247, 147, 26) if is_active else ((110, 110, 115) if is_hover else (52, 52, 56))
            pg.draw.rect(screen, col, rect, border_radius=6)
            label_text = f"{mode}x" if isinstance(mode, int) else mode
            lbl = self.small_font.render(label_text, True, "white")
            screen.blit(lbl, lbl.get_rect(center=rect.center))
        
        shop_list_rect = pg.Rect(p.upgrade_panel.x, p.upgrade_panel.y + 42, p.upgrade_panel.width, p.upgrade_panel.height - 42)

        # Draw clipped upgrade cards 
        if not modals.IsOpen():
            screen.set_clip(shop_list_rect)
            for upg in state.upgrades:
                upg.DrawAndBuy(screen, state.data, shop_list_rect, state.scroll_y, state.buy_mode)
            screen.set_clip(None)

            # Draw scrollbar indicator
            unlocked_count = sum(1 for u in state.upgrades if u.IsUnlocked(state.data))
            total_h = 48 + unlocked_count * 74
            if total_h > p.upgrade_panel.height:
                bar_area_h = shop_list_rect.height - 8
                thumb_h = max(24, int(bar_area_h * (shop_list_rect.height / total_h)))
                max_scroll = total_h - p.upgrade_panel.height
                scroll_ratio = abs(state.scroll_y) / max_scroll if max_scroll > 0 else 0
                thumb_y = shop_list_rect.y + 4 + int((bar_area_h - thumb_h) * scroll_ratio)
                pg.draw.rect(screen, (150, 150, 155), (p.upgrade_panel.right - 5, thumb_y, 3, thumb_h), border_radius=2)

        # Draw main coin and combo bar 
        self._DrawMainCoin(screen, state)

        # Draw active Golden Bitcoin and Bull Run timer 
        if state.golden_btc is not None:
            state.golden_btc.draw(screen, self.float_font)

        if state.bull_run_frames > 0:
            secs_left = (state.bull_run_frames // 60) + 1
            buff_surf = self.small_font.render(f"BULL RUN 3x: {secs_left}s", True, (255, 220, 60))
            screen.blit(buff_surf, buff_surf.get_rect(center=(p.main_window.centerx, p.main_window.top + 25)))

        # Draw modals and floating numbers on top 
        modals.Draw(screen, state)
        for ft in state.floating_texts:
            ft.draw(screen)

        pg.display.flip()

    def _DrawStats(self, screen, state):
        data = state.data
        total_multi = state.GetTotalMultiplier()
        eff_click = int(data["btc_per_click"] * total_multi)
        eff_sec = int(data["btc_per_sec"] * total_multi)

        total_mins, secs = divmod(data.get("playtime_sec", 0), 60)
        total_hours, mins = divmod(total_mins, 60)
        days, hours = divmod(total_hours, 24)
        stats_lines = [
            f"Miner: {data.get('username', 'Anon')}",
            f"Per click: {c.FormatingNumber(eff_click)} BTC",
            f"Passive: {c.FormatingNumber(eff_sec)} BTC/s",
            f"Shards: {data.get('genesis_shards', 0)} ({total_multi:.2f}x)",
            f"Total: {c.FormatingNumber(data.get('total_earned', 0))} BTC",
            f"Clicks: {c.FormatingNumber(data.get('total_clicks', 0))}",
            f"Crits: {c.FormatingNumber(data.get('crit_clicks', 0))}",
            f"Time: {days}d {hours}h {mins}m {secs}s"
        ]
        for idx, line in enumerate(stats_lines):
            col = (247, 147, 26) if idx == 0 else ((255, 215, 80) if idx == 3 else ("white" if idx < 3 else (210, 215, 225)))
            surf = self.small_font.render(line, True, col)
            screen.blit(surf, (p.stats_panel.x + 15, p.money_panel.bottom + 14 + idx * 26))
    
    def _DrawMainCoin(self, screen, state):
        # Scale and draw main Bitcoin sprite / Změna měřítka a vykreslení hlavní mince
        scaled_w = int(self.btc_img.get_width() * state.btc_scale)
        scaled_h = int(self.btc_img.get_height() * state.btc_scale)
        scaled_btc = pg.transform.smoothscale(self.btc_img, (scaled_w, scaled_h))
        screen.blit(scaled_btc, scaled_btc.get_rect(center=state.btc_rect.center))

        # Draw combo progress bar below coin / Vykreslení combo lišty pod mincí
        bar_w, bar_h = 180, 14
        bar_rect = pg.Rect(0, 0, bar_w, bar_h)
        bar_rect.center = (state.btc_rect.centerx, state.btc_rect.bottom + 35)
        pg.draw.rect(screen, (35, 38, 48), bar_rect, border_radius=7)

        if state.combo_charge > 0:
            fill_w = int(bar_w * (state.combo_charge / 100.0))
            fill_col = (255, 80, 80) if state.combo_charge >= 85 else ((247, 147, 26) if state.combo_charge >= 50 else (80, 190, 110))
            pg.draw.rect(screen, fill_col, (bar_rect.x, bar_rect.y, fill_w, bar_h), border_radius=7)

        pg.draw.rect(screen, (90, 95, 115), bar_rect, width=1, border_radius=7)
        combo_lbl = self.small_font.render(f"Combo: {state.GetComboMultiplier()}x", True, (220, 220, 220))
        screen.blit(combo_lbl, combo_lbl.get_rect(center=(bar_rect.centerx, bar_rect.bottom + 14)))