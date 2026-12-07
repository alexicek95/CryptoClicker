import random
import pygame as pg
import src.core.constants as c
import src.ui.panels as p 
import src.core.save_manager as sm
import src.core.leaderboard as lb
from src.ui.upgrades import UpgradeCard
from src.ui.effects import FloatingText, GoldenBitcoin

ACHIEVEMENTS_DEF = [
    ("first_click", "First Block", "Click the coin 1st time", lambda d: d.get("total_clicks", 0) >= 1),
    ("clicker_100", "Finger Warmup", "Reach 100 clicks", lambda d: d.get("total_clicks", 0) >= 100),
    ("clicker_1k", "Click Maniac", "Reach 1,000 clicks", lambda d: d.get("total_clicks", 0) >= 1000),
    ("crit_25", "Lucky Hash", "Land 25 critical clicks", lambda d: d.get("crit_clicks", 0) >= 25),
    ("rich_10k", "Small Whale", "Earn 10.00K total BTC", lambda d: d.get("total_earned", 0) >= 10_000),
    ("rich_1m", "Crypto Millionaire", "Earn 1.00M total BTC", lambda d: d.get("total_earned", 0) >= 1_000_000),
    ("quantum_owner", "Quantum Leap", "Own 1 Quantum Rig", lambda d: d.get("quantum_rig", 0) >= 1),
    ("first_prestige", "Reborn Chain", "Prestige at least once", lambda d: d.get("genesis_shards", 0) >= 1),
]

class GameState:
    def __init__(self, small_font, float_font, btc_rect):
        # Fonts and main coin hitbox
        self.small_font = small_font
        self.float_font = float_font
        self.btc_rect = btc_rect
        
        # Core game data and UI lists
        self.data = sm.LoadSave()
        self.upgrades = self.CreateUpgrades()
        self.floating_texts = []
        self.scroll_y = 0
        self.buy_mode = 1
        self.btc_scale = 1.0
        
        # Active mechanics
        self.combo_charge = 0.0
        self.golden_btc = None
        self.golden_spawn_timer = random.randint(25 * 60, 45 * 60)
        self.bull_run_frames = 0
        self.last_tick = pg.time.get_ticks()
        
        # Offline earnings on startup 
        offline_btc = sm.CalculatedOfflineEarnings(self.data)
        if offline_btc > 0:
            self.data["money"] += offline_btc
            self.data["total_earned"] = self.data.get("total_earned", 0) + offline_btc
            self.data["run_earned"] = self.data.get("run_earned", 0) + offline_btc
            self.floating_texts.append(
                FloatingText(btc_rect.centerx, btc_rect.top - 25, f"Offline: +{c.FormatingNumber(offline_btc)}", float_font, color=(120, 255, 140))
            )
    
    def GetTotalMultiplier(self):
        shard_multi = 1.0 + self.data.get("genesis_shards", 0) * 0.10
        ach_multi = 1.0 + len(self.data.get("achievements", [])) * 0.02
        return shard_multi * ach_multi
    
    def CheckAchievements(self):
        unlocked = self.data.setdefault("achievements", [])
        for ach_id, title, _, cond in ACHIEVEMENTS_DEF:
            if ach_id not in unlocked and cond(self.data):
                unlocked.append(ach_id)
                self.floating_texts.append(
                    FloatingText(p.main_window.centerx, p.main_window.top + 55, f"ACHIEVEMENT: {title} (+2%)", self.float_font, color=(110, 220, 255))
                )
        
    
    def GetPrestigeMultiplier(self):
        # +10% permanent income per genesis shard
        return 1.0 + self.data.get("genesis_shards", 0) * 0.10
    
    def GetClaimableShards(self):
        # 1 Shard per 1 Mil BTC earned in current session
        run_earned = self.data.get("run_earned", 0)
        if run_earned < 1000000:
            return 0
        return int((run_earned / 1000000) ** 0.5)
    
    def DoPrestige(self):
        # Reset current run progress in exchange for genesis shards
        gained = self.GetClaimableShards()
        if gained <= 0:
            return False
        
        self.data["genesis_shards"] = self.data.get("genesis_shards", 0) + gained
        self.data["money"] = 0
        self.data["run_earned"] = 0
        self.data["btc_per_click"] = 1
        self.data["btc_per_sec"] = 0
        
        for key in ["better_mouse", "old_laptop", "usb_miner", "gpu_rig", "overclock_script", "asic_miner", "mining_farm", "quantum_rig", "ai_mining", "ai_cluster"]:
            self.data[key] = 0
            
        self.upgrades = self.CreateUpgrades()
        self.scroll_y = 0
        self.combo_charge = 0.0
        self.bull_run_frames = 0
        self.CheckAchievements()
        sm.SaveGame(self.data)
        lb.SubmitScore(self.data)
        return True
            
    def CreateUpgrades(self):
        # Build upgrade cards with scaled costs
        card_w = p.upgrade_panel.width - 20
        card_x = p.upgrade_panel.x + 10
        card_y = p.upgrade_panel.y + 48
        items = [
            ("Better Mouse", 15, 1, "click", "better_mouse"),
            ("Old Laptop", 65, 1, "passive", "old_laptop"),
            ("USB Miner", 150, 5, "passive", "usb_miner"),
            ("Overclock Script", 350, 12, "click", "overclock_script"),
            ("GPU Rig", 1200, 38, "passive", "gpu_rig"),
            ("ASIC Miner", 7500, 95, "passive", "asic_miner"),
            ("Mining Farm", 50000, 780, "passive", "mining_farm"),
            ("Quantum Rig", 100000, 2000, "passive", "quantum_rig"),
            ("AI Mining", 500000, 20000, "passive", "ai_mining"),
            ("AI Cluster", 1000000, 50000, "passive", "ai_cluster")
        ]
        cards = []
        for i, (name, base_cost, bonus, upg_type, key) in enumerate(items):
            lvl = self.data.get(key, 0)
            scaled_cost = (base_cost * (3 ** lvl)) // (2 ** lvl)
            unlock_threshold = int(base_cost * 0.3) if base_cost > 50 else 0
            cards.append(UpgradeCard(card_x, card_y + i * 74, card_w, 62, name, scaled_cost, bonus, upg_type, key, self.small_font, unlock_threshold))
        return cards
    
    def ClickMainCoin(self, pos):
        # Handle main coin click, combo, crits, and event multipliers
        self.combo_charge = min(100.0, self.combo_charge + 12.0)
        combo_multi = self.GetComboMultiplier()

        is_crit = random.random() < 0.08
        crit_multi = 3.0 if is_crit else 1.0
        event_multi = 3 if self.bull_run_frames > 0 else 1
        total_multi = self.GetTotalMultiplier()

        earned = int(self.data["btc_per_click"] * total_multi * combo_multi * crit_multi * event_multi)
        self.data["money"] += earned
        self.data["total_earned"] = self.data.get("total_earned", 0) + earned
        self.data["run_earned"] = self.data.get("run_earned", 0) + earned
        self.data["total_clicks"] = self.data.get("total_clicks", 0) + 1
        if is_crit:
            self.data["crit_clicks"] = self.data.get("crit_clicks", 0) + 1

        self.btc_scale = 1.18 if is_crit else 1.12
        label = f"CRIT +{c.FormatingNumber(earned)}!" if is_crit else f"+{c.FormatingNumber(earned)}"
        col = (255, 90, 90) if is_crit else (255, 215, 0)
        self.floating_texts.append(FloatingText(pos[0], pos[1] - 15, label, self.float_font, color=col))
        
    def GetComboMultiplier(self):
        # Return multiplier based on combo bar charge
        if self.combo_charge >= 85:
            return 2.0
        if self.combo_charge >= 50:
            return 1.5
        return 1.0
    
    def Update(self):
        # 1 second timer for playtime and passive income
        current_time = pg.time.get_ticks()
        if current_time - self.last_tick >= 1000:
            self.data["playtime_sec"] = self.data.get("playtime_sec", 0) + 1
            event_multi = 3 if self.bull_run_frames > 0 else 1
            total_multi = self.GetTotalMultiplier()
            passive_earned = int(self.data.get("btc_per_sec", 0) * total_multi * event_multi)
            if passive_earned > 0:
                self.data["money"] += passive_earned
                self.data["total_earned"] = self.data.get("total_earned", 0) + passive_earned
                self.data["run_earned"] = self.data.get("run_earned", 0) + passive_earned
                self.floating_texts.append(
                    FloatingText(self.btc_rect.centerx, self.btc_rect.top - 10, f"+{c.FormatingNumber(passive_earned)}", self.float_font, color=(120, 255, 140))
                )
            self.last_tick = current_time
            
        self.CheckAchievements()

        # Decay combo bar and Bull Run timer
        if self.combo_charge > 0:
            self.combo_charge = max(0.0, self.combo_charge - 0.35)
        if self.bull_run_frames > 0:
            self.bull_run_frames -= 1

        # Manage Golden Bitcoin spawn and lifetime
        if self.golden_btc is not None:
            self.golden_btc.update()
            if self.golden_btc.IsDead():
                self.golden_btc = None
        else:
            self.golden_spawn_timer -= 1
            if self.golden_spawn_timer <= 0:
                self.golden_btc = GoldenBitcoin(p.main_window)
                self.golden_spawn_timer = random.randint(45 * 60, 80 * 60)

        # Return coin scale to normal
        if self.btc_scale > 1.0:
            self.btc_scale = max(1.0, self.btc_scale - 0.02)

        # Update and remove expired floating texts
        for ft in self.floating_texts[:]:
            ft.update()
            if ft.IsDead():
                self.floating_texts.remove(ft)