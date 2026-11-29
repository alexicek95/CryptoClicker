import pygame as pg
import src.core.constants as c

# Main play area
main_window = pg.Rect(0, 0, 500, 585)
main_window.center = (c.width // 2, c.height // 2)

# Right shop panel for upgrades
upgrade_panel = pg.Rect(0, 0, 210, 585)
upgrade_panel.topleft = (main_window.right + 20, main_window.top)

# Top left settings button
settings_panel = pg.Rect(0, 0, 45, 45)
settings_panel.topright = (main_window.left - 185, main_window.top)

# Top left report bug button
report_bug_panel = pg.Rect(0, 0, 45, 45)
report_bug_panel.topright = (settings_panel.right + 60, settings_panel.top)

# Top left prestige button
prestige_panel = pg.Rect(0, 0, 45, 45)
prestige_panel.topright = (report_bug_panel.right + 60, settings_panel.top)

# Left stats and current balance panels
stats_panel = pg.Rect(0, 0, 210, 325)
stats_panel.midright = (main_window.left - 20, main_window.centery)

money_panel = pg.Rect(0, 0, 210, 64)
money_panel.midright = (stats_panel.right, stats_panel.top)

achievements_panel = pg.Rect(stats_panel.left, stats_panel.bottom + 15, 98, 42)
leaderboard_panel = pg.Rect(stats_panel.right - 98, stats_panel.bottom + 15, 98, 42)
