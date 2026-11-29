import json 
import time

SaveFile = "save.json"

DefaultData = {
   "money": 0,
    "total_earned": 0,
    "total_clicks": 0,
    "crit_clicks": 0,
    "playtime_sec": 0,
    "btc_per_click": 1,
    "btc_per_sec": 0,
    "better_mouse": 0,
    "usb_miner": 0,
    "gpu_rig": 0,
    "overclock_script": 0,
    "asic_miner": 0,
    "mining_farm": 0,
    "quantum_rig": 0,
    "last_saved": 0
    
}

def LoadSave():
    try:
        with open(SaveFile, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            for key, val in DefaultData.items():
                loaded.setdefault(key, val)
            return loaded
    except (FileNotFoundError, json.JSONDecodeError):
        SaveGame(DefaultData)
        return DefaultData.copy()
    
def SaveGame(data):
    data["last_saved"] = time.time()
    with open(SaveFile, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
        
def ResetSave():
    fresh_data = DefaultData.copy()
    SaveGame(fresh_data)
    return fresh_data
        
def CalculatedOfflineEarnings(data):
    last_saved = data.get("last_saved", 0)
    btc_per_sec = data.get("btc_per_sec", 0)
    if last_saved <= 0 or btc_per_sec <= 0:
        return 0
    
    seconds_afk = int(time.time() - last_saved)
    if seconds_afk < 5:
        return 0
    
    capped_seconds = min(seconds_afk, 8 * 3600)
    return capped_seconds * btc_per_sec