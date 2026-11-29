import pygame as pg
import src.core.constants as c
import src.ui.panels as p


class Renderer:
    def __init__(self, small_font, float_font, btc_img):
        # Store fonts and coin sprite / Uložení fontů a obrázku mince
        self.small_font = small_font
        self.float_font = float_font
        self.btc_img = btc_img

    def Draw(self, screen, state, modals, mouse_pos):
        # Clear background / Vyčištění pozadí
        screen.fill("White")

        # Draw main layout panels / Vykreslení hlavních panelů rozhraní
        pg.draw.rect(screen, (40, 30, 30), p.main_window, border_radius=12)
        pg.draw.rect(screen, (72, 68, 68), p.upgrade_panel, border_radius=10)
        pg.draw.rect(screen, (80, 80, 80), p.stats_panel, border_radius=10)
        pg.draw.rect(screen, (29, 29, 29), p.money_panel, border_top_left_radius=10, border_top_right_radius=10)

        # Draw top-left buttons (SET / BUG) / Vykreslení horních levých tlačítek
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

        # Draw current balance / Vykreslení aktuálního zůstatku
        money_surf = c.font.render(f"{c.FormatingNumber(state.data['money'])} BTC", True, "white")
        screen.blit(money_surf, money_surf.get_rect(center=p.money_panel.center))

        # Draw player stats / Vykreslení statistik hráče
        self._DrawStats(screen, state)

        # Draw clipped upgrade cards / Vykreslení oříznutých karet vylepšení
        if not modals.IsOpen():
            screen.set_clip(p.upgrade_panel)
            for upg in state.upgrades:
                upg.DrawAndBuy(screen, state.data, p.upgrade_panel, state.scroll_y)
            screen.set_clip(None)

        # Draw main coin and combo bar / Vykreslení hlavní mince a combo lišty
        self._DrawMainCoin(screen, state)

        # Draw active Golden Bitcoin and Bull Run timer / Vykreslení Golden Bitcoinu a odpočtu Bull Runu
        if state.golden_btc is not None:
            state.golden_btc.draw(screen, self.float_font)

        if state.bull_run_frames > 0:
            secs_left = (state.bull_run_frames // 60) + 1
            buff_surf = self.small_font.render(f"BULL RUN 3x: {secs_left}s", True, (255, 220, 60))
            screen.blit(buff_surf, buff_surf.get_rect(center=(p.main_window.centerx, p.main_window.top + 25)))

        # Draw modals and floating numbers on top / Vykreslení modálních oken a plovoucích čísel navrchu
        modals.Draw(screen, state)
        for ft in state.floating_texts:
            ft.draw(screen)

        pg.display.flip()

    def _DrawStats(self, screen, state):
        # Format playtime and render all stat lines / Formátování času a vykreslení všech řádků statistik
        data = state.data
        prestige_multi = state.GetPrestigeMultiplier()
        eff_click = int(data["btc_per_sec"] * prestige_multi)
        eff_sec = int(data["btc_per_sec"] * prestige_multi)
        
        total_mins, secs = divmod(data.get("playtime_sec", 0), 60)
        total_hours, mins = divmod(total_mins, 60)
        days, hours = divmod(total_hours, 24)
        stats_lines = [
            f"Per click: {c.FormatingNumber(data['btc_per_click'])} BTC",
            f"Passive: {c.FormatingNumber(data['btc_per_sec'])} BTC/s",
            f"Total: {c.FormatingNumber(data.get('total_earned', 0))} BTC",
            f"Clicks: {c.FormatingNumber(data.get('total_clicks', 0))}",
            f"Crits: {c.FormatingNumber(data.get('crit_clicks', 0))}",
            f"Time: {days}d {hours}h {mins}m {secs}s"
        ]
        for idx, line in enumerate(stats_lines):
            surf = self.small_font.render(line, True, "white" if idx < 2 else (210, 215, 225))
            screen.blit(surf, (p.stats_panel.x + 15, p.money_panel.bottom + 20 + idx * 28))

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