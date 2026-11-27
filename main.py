import pygame as pg
import constants as c
import panels as p
from Buttons import Button

money = 0
screen = pg.display.set_mode((c.Height, c.Width))
pg.display.set_caption("CryptoClicker")

pg.init()

clock = pg.time.Clock()

# images + drawing
CryptoImgBTC = pg.image.load("assets/crypto/btc-branded-128.png").convert_alpha()


# buttons
MainButton = Button(564, 229, CryptoImgBTC)

running = True
while running:
    
    # events
    
    for event in pg.event.get():
        if event.type == pg.MOUSEBUTTONDOWN:
            money += 1
            print(f"clicked + you have: {money}")
        if event.type == pg.QUIT:
            running = False
          
          
# drawing
    screen.fill("White")
   
    pg.draw.rect(screen, (40, 30, 30), p.mainwindow, border_radius=12)
    pg.draw.rect(screen, (72, 68, 68), p.UpgradePanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.settingsPanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.reportBugPanel, border_radius=10)
    pg.draw.rect(screen, (80, 80, 80), p.StatsPanel, border_radius=10)
    pg.draw.rect(screen, (29, 29, 29), p.MoneyPanel, border_top_left_radius=10, border_top_right_radius=10)
    money_surf = c.font.render(f"{money} BTC", True, "white")
    money_rect = money_surf.get_rect(center=p.MoneyPanel.center)
    screen.blit(money_surf, money_rect)
    MainButton.draw(screen)
    

    pg.display.flip()
    clock.tick(c.FPS)
pg.quit()