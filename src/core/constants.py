import pygame as pg

pg.init()
# Main Window resolution
height = 600
width = 1000
FPS = 60
font = pg.font.Font(None, 32)

def FormatingNumber(num):
    if num is None:
        return "0"
    if num < 0:
        return "-" + FormatingNumber(-num)
    if num < 1000:
        return str(int(num))
        
    num_int = int(num)
    digits = len(str(num_int))
    tier = (digits - 1) // 3
    suffixes = ["", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc"]
    
    divisor = 10 ** (tier * 3 - 2)
    short_val = (num_int // divisor) / 100.0
    
    if tier < len(suffixes):
        return f"{short_val:.2f}{suffixes[tier]}"
    return f"{short_val:.2f}e+{tier * 3}"