import sys
import os
import pygame as pg
import src.core.constants as c
import src.ui.panels as p
from src.ui.Buttons import Button
from src.ui.modals import ModalManager
from src.core.game_state import GameState
from src.core.events import HandleEvents
from src.ui.renderer import Renderer

def ResourcePath(relative_path):
    base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(base_path, relative_path)

pg.init()
screen = pg.display.set_mode((c.width, c.height))
pg.display.set_caption("CryptoClicker")
clock = pg.time.Clock()

small_font = pg.font.Font(None, 24)
float_font = pg.font.Font(None, 32)
menu_font = pg.font.Font(None, 36)

crypto_img_btc = pg.image.load(ResourcePath("assets/crypto/btc-branded-128.png")).convert_alpha()
btc_rect = crypto_img_btc.get_rect(center=(p.main_window.centerx, p.main_window.centery - 20))

state = GameState(small_font, float_font, btc_rect)
modals = ModalManager(p.main_window.center, menu_font, small_font, "https://github.com/alexicek95/CryptoClicker/issues")
renderer = Renderer(small_font, float_font, crypto_img_btc)

run = True
while run:
    mouse_pos = pg.mouse.get_pos()
    run = HandleEvents(state, modals, mouse_pos)
    state.Update()
    renderer.Draw(screen, state, modals, mouse_pos)
    clock.tick(c.FPS)
    
pg.quit()