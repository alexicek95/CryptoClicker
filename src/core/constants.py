import pygame as pg

pg.init()
# Main Window resolution
height = 600
width = 1000
FPS = 60
font = pg.font.Font(None, 32)

def FormatingNumber(num):
    # Format large numbers with K, M, B and other suffixes
    if num < 1000:
        return str(int(num))
    suffixes = ["", "K", "M", "B", "T", "Qa", "Qi"]
    magnitude = 0
    val = float(num)
    while abs(val) >= 1000 and magnitude < len(suffixes) - 1:
        magnitude += 1
        val /= 1000.0
    return f"{val:.2f}{suffixes[magnitude]}"