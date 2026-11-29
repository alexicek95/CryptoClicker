import webbrowser
import pygame as pg
import src.core.constants as c
import src.core.leaderboard as lb
from src.core.game_state import ACHIEVEMENTS_DEF

class ModalManager:
    def __init__(self, center_pos, title_font, btn_font, github_url):
        self.active_modal = None
        self.center_pos = center_pos
        self.github_url = github_url
        self.title_font = title_font
        self.btn_font = btn_font
        self.confirm_reset = False
        
        self.box = pg.Rect(0, 0, 340, 290)
        self.box.center = center_pos
        
        self.btn_save = pg.Rect(self.box.x + 40, self.box.y + 75, 260, 46)
        self.btn_reset = pg.Rect(self.box.x + 40, self.box.y + 135, 260, 46)
        self.btn_close = pg.Rect(self.box.x + 40, self.box.y + 215, 260, 46)
        
        self.btn_github = pg.Rect(self.box.x + 40, self.box.y + 135, 260, 46)
        self.btn_prestige = pg.Rect(self.box.x + 40, self.box.y + 155, 260, 46)
        
    def _LayoutButtons(self):
        cx = self.box.centerx
        self.btn_save = pg.Rect(self.box.x + 40, self.box.y + 75, 260, 46)
        self.btn_save.centerx = cx
        
        self.btn_reset = pg.Rect(self.box.x + 40, self.box.y + 135, 260, 46)
        self.btn_reset.centerx = cx
        
        self.btn_close = pg.Rect(self.box.x + 40, self.box.bottom - 62, 260, 44)
        self.btn_close.centerx = cx
        
        self.btn_github = pg.Rect(self.box.x + 40, self.box.y + 135, 260, 46)
        self.btn_github.centerx = cx
        
        self.btn_prestige = pg.Rect(self.box.x + 40, self.box.y + 155, 260, 46)
        self.btn_prestige.centerx = cx

        
    def Open(self, modal_name, state=None):
        self.active_modal = modal_name
        self.confirm_reset = False
        if modal_name in ("achievements", "leaderboard"):
            self.box = pg.Rect(0, 0, 430, 430)
        else:
            self.boc = pg.Rect(0, 0, 340, 290)
        self.box.center = self.center_pos
        self._LayoutButtons()
        
        if modal_name == "leaderboard" and state is not None:
            lb.SubmitScore(state.data)
            self.top_players = lb.FetchTopPlayers(10)
        
    def Close(self):
        self.active_modal = None
        self.confirm_reset = False
    
    def IsOpen(self):
        return self.active_modal is not None
    
    def HandleClick(self, pos):
        if not self.IsOpen():
            return None

        if not self.box.collidepoint(pos) or self.btn_close.collidepoint(pos):
            self.Close()
            return None

        if self.active_modal == "settings":
            if self.btn_save.collidepoint(pos):
                self.confirm_reset = False
                return "save"
            if self.btn_reset.collidepoint(pos):
                if not self.confirm_reset:
                    self.confirm_reset = True
                    return None
                self.confirm_reset = False
                return "reset"

        elif self.active_modal == "bug":
            if self.btn_github.collidepoint(pos):
                webbrowser.open(self.github_url)
                self.Close()
                return None
        
        elif self.active_modal == "prestige":
            if self.btn_prestige.collidepoint(pos):
                return "prestige"

        return None
    
    def Draw(self, surface, state=None):
        if not self.IsOpen():
            return
        
        overlay = pg.Surface(surface.get_size(), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))
        
        pg.draw.rect(surface, (45, 45, 48), self.box, border_radius=12)
        pg.draw.rect(surface, (120, 120, 125), self.box, width=2, border_radius=12)
        
        mouse_pos = pg.mouse.get_pos()
        
        if self.active_modal == "settings":
            title = self.title_font.render("Settings", True, "white")
            surface.blit(title, title.get_rect(center=(self.box.centerx, self.box.y + 35)))
            
            self._DrawButton(surface, self.btn_save, "Save Game", (45, 115, 65), (60, 149, 85), mouse_pos)
            
            reset_text = "Click Again to Confirm!" if self.confirm_reset else "Reset Progress"
            reset_base = (190, 45, 45) if self.confirm_reset else (140, 50, 50)
            reset_hover = (220, 60, 60) if self.confirm_reset else (170, 65, 65)
            self._DrawButton(surface, self.btn_reset, reset_text, reset_base, reset_hover, mouse_pos)
            
        elif self.active_modal == "bug":
            title = self.title_font.render("Report a Bug", True, "White")
            surface.blit(title, title.get_rect(center=(self.box.centerx, self.box.y + 35)))
            
            info1 = self.btn_font.render("Found a glitch or balance issue?", True, (210, 210, 210))
            info2 = self.btn_font.render("Open an issue on GitHub:", True, (210, 210, 210))
            surface.blit(info1, info1.get_rect(center=(self.box.centerx, self.box.y + 80)))
            surface.blit(info2, info2.get_rect(center=(self.box.centerx, self.box.y + 105)))
            
            self._DrawButton(surface, self.btn_github, "Open GitHub Issues", (55, 95, 160), (75, 120, 195), mouse_pos)
           
        elif self.active_modal == "prestige":
            title = self.title_font.render("Hard Fork (Prestige)", True, (255, 215, 80))
            surface.blit(title, title.get_rect(center=(self.box.centerx, self.box.y + 32)))

            shards = state.data.get("genesis_shards", 0)
            claimable = state.GetClaimableShards()
            bonus_pct = shards * 10

            line1 = self.btn_font.render(f"Genesis Shards: {shards} (+{bonus_pct}%)", True, "white")
            line2 = self.btn_font.render(f"Run Earned: {c.FormatingNumber(state.data.get('run_earned', 0))} BTC", True, (200, 205, 215))
            line3 = self.btn_font.render("Requires 1.00M BTC in current run", True, (165, 170, 180))

            surface.blit(line1, line1.get_rect(center=(self.box.centerx, self.box.y + 72)))
            surface.blit(line2, line2.get_rect(center=(self.box.centerx, self.box.y + 98)))
            surface.blit(line3, line3.get_rect(center=(self.box.centerx, self.box.y + 124)))

            if claimable > 0:
                btn_lbl = f"Fork for +{claimable} Shard{'s' if claimable > 1 else ''}"
                self._DrawButton(surface, self.btn_prestige, btn_lbl, (175, 115, 25), (210, 140, 35), mouse_pos)
            else:
                self._DrawButton(surface, self.btn_prestige, "Need 1.00M Run BTC", (65, 65, 70), (65, 65, 70), mouse_pos)

        elif self.active_modal == "achievements" and state is not None:
            unlocked = state.data.get("achievements", [])
            title = self.title_font.render(f"Achievements ({len(unlocked)}/{len(ACHIEVEMENTS_DEF)})", True, (110, 220, 255))
            surface.blit(title, title.get_rect(center=(self.box.centerx, self.box.y + 28)))
            
            for i, (ach_id, ach_title, desc, _) in enumerate(ACHIEVEMENTS_DEF):
                is_done = ach_id in unlocked
                row_rect = pg.Rect(self.box.x + 20, self.box.y + 55 + i * 36, self.box.width - 40, 31)
                bg_col = (45, 95, 65) if is_done else (35, 35, 38)
                pg.draw.rect(surface, bg_col, row_rect, border_radius=6)
                
                status_tag = "[DONE]" if is_done else "[LOCK]"
                txt = self.btn_font.render(f"{status_tag} {ach_title} - {desc}", True, "white")
                surface.blit(txt, (row_rect.x + 10, row_rect.y + 7))
                
        elif self.active_modal == "leaderboard" and state is not None:
            title = self.title_font.render("Top 10 Leaderboard", True, (247, 147, 26))
            surface.blit(title, title.get_rect(center=(self.box.centerx, self.box.y + 28)))

            if self.top_players is None:
                err = self.btn_font.render("Could not load leaderboard (offline).", True, (255, 110, 110))
                surface.blit(err, err.get_rect(center=(self.box.centerx, self.box.centery - 15)))
            elif len(self.top_players) == 0:
                empty = self.btn_font.render("No players yet!", True, (200, 200, 200))
                surface.blit(empty, empty.get_rect(center=(self.box.centerx, self.box.centery - 15)))
            else:
                my_name = state.data.get("username", "").lower()
                for idx, entry in enumerate(self.top_players):
                    row_rect = pg.Rect(self.box.x + 20, self.box.y + 54 + idx * 28, self.box.width - 40, 24)
                    is_me = entry.get("name", "").lower() == my_name
                    bg_col = (75, 65, 35) if is_me else (35, 35, 38)
                    pg.draw.rect(surface, bg_col, row_rect, border_radius=5)

                    line = f"#{idx + 1}  {entry.get('name', '?')}  |  {entry.get('shards', 0)} Shards  |  {c.FormatingNumber(entry.get('total_earned', 0))} BTC"
                    txt = self.btn_font.render(line, True, (255, 225, 110) if is_me else "white")
                    surface.blit(txt, (row_rect.x + 10, row_rect.y + 2))
        
        self._DrawButton(surface, self.btn_close, "Close (ESC)", (80, 80, 85), (105, 105, 110), mouse_pos)
        
    def _DrawButton(self, surface, rect, text, color, hover_color, mouse_pos):
        c = hover_color if rect.collidepoint(mouse_pos) else color
        pg.draw.rect(surface, c, rect, border_radius=8)
        lbl = self.btn_font.render(text, True, "white")
        surface.blit(lbl, lbl.get_rect(center=rect.center))