import pygame as pg
import src.core.constants as c 
import src.core.leaderboard as lb
import src.core.save_manager as sm

class StartMenu:
    def __init__(self, title_font, menu_font, small_font, btc_img):
        self.title_font = title_font
        self.menu_font = menu_font
        self.small_font = small_font
        self.btc_img = btc_img
        
        self.data = sm.LoadSave()
        self.input_text = self.data.get("username", "")
        self.has_account = bool(self.input_text.strip())
        self.error_msg = ""
        self.status_msg = ""
        
        self.input_rect = pg.Rect(0, 0, 320, 48)
        self.input_rect.center = (c.width // 2, 330)
        
        self.btn_play = pg.Rect(0, 0, 320, 50)
        self.btn_play.center = (c.width // 2, 405)
        
    def Run(self, screen, clock):
        while True:
            mouse_pos = pg.mouse.get_pos()
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    return False
                
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_RETURN:
                        if self._TryStart(screen):
                            return False
                    elif not self.has_account:
                        if event.key == pg.K_BACKSPACE:
                            self.input_text = self.input_text[:-1]
                            self.error_msg = ""
                        elif len(self.input_text) < 16 and event.unicode.isprintable():
                            self.input_text += event.unicode
                            self.error_msg = ""
                            
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_play.collidepoint(event.pos):
                        if self._TryStart(screen):
                            return True
                        
            self._Draw(screen, mouse_pos)
            clock.tick(c.FPS)
            
    def _TryStart(self, screen):
        if self.has_account:
            return True
        
        self.status_msg = "Checking username..."
        self.error_msg = ""
        self._Draw(screen, pg.mouse.get_pos())
        
        ok, msg = lb.CheckAndRegisterUsername(self.input_text)
        self.status_msg = ""
        if ok:
            self.data["username"] = self.input_text.strip()
            sm.SaveGame(self.data)
            return True
        else:
            self.error_msg = msg
            return False
        
    def _Draw(self, screen, mouse_pos):
        screen.fill((24, 24, 28))
        
        screen.blit(self.btc_img, self.btc_img.get_rect(center=(c.width // 2, 120)))
        title = self.title_font.render("CRYPTO CLICKER", True, (247, 147, 26))
        screen.blit(title, title.get_rect(center=(c.width // 2, 215)))
        
        if self.has_account:
            welcome = self.menu_font.render(f"Welcome back, {self.input_text}!", True, "white")
            screen.blit(welcome, welcome.get_rect(center=(c.width // 2, 315)))
            btn_label = "PLAY"
        else:
            prompt = self.small_font.render("Enter unique nickname for online Leaderboard", True, (210, 215, 225))
            screen.blit(prompt, prompt.get_rect(center=(c.width // 2, 285)))
            
            pg.draw.rect(screen, (42, 44, 52), self.input_rect, border_radius=8)
            pg.draw.rect(screen, (247, 147, 26), self.input_rect, width=2, border_radius=8)
            
            cursor = "|" if (pg.time.get_ticks() // 500) % 2 == 0 else ""
            txt_surf = self.menu_font.render(self.input_text + cursor, True, "white")
            screen.blit(txt_surf, txt_surf.get_rect(center=self.input_rect.center))
            btn_label = "REGISTER & PLAY"
            
        btn_col = (65, 155, 85) if self.btn_play.collidepoint(mouse_pos) else (45, 120, 65)
        pg.draw.rect(screen, btn_col, self.btn_play, border_radius=10)
        lbl = self.menu_font.render(btn_label, True, "white")
        screen.blit(lbl, lbl.get_rect(center=self.btn_play.center))
        
        if self.error_msg:
            err = self.small_font.render(self.error_msg, True, (255, 95, 95))
            screen.blit(err, err.get_rect(center=(c.width // 2, 465)))
        elif self.status_msg:
            st = self.small_font.render(self.status_msg, True, (255, 215, 80))
            screen.blit(st, st.get_rect(center=(c.width // 2, 465)))
            
        pg.display.flip()