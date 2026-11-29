import pygame as pg
import constants as c

mainwindow = pg.Rect(0, 0, 500, 585)
mainwindow.center = (c.Height // 2, c.Width // 2)
UpgradePanel = pg.Rect(0, 0, 210, 585)
UpgradePanel.topleft = (mainwindow.right + 20, mainwindow.top)
settingsPanel = pg.Rect(0, 0, 45, 45)
settingsPanel.topright = (mainwindow.left - 185, mainwindow.top)
reportBugPanel = pg.Rect(0, 0, 45, 45)
reportBugPanel.topright = (settingsPanel.right + 60, settingsPanel.top)
StatsPanel = pg.Rect(0, 0, 210, 325)
StatsPanel.midright = (mainwindow.left - 20, mainwindow.centery)
MoneyPanel = pg.Rect(0, 0, 210, 64)
MoneyPanel.midright = (StatsPanel.right, StatsPanel.top)
