import json 
import time

save_file = "save.json"

default_data = {
    "money": 0,
    "total_earned": 0,
    "total_clicks": 0,
    "crit_clicks": 0,
    "playtime_sec": 0,
    "btc_per_click": 1,
    "btc_per_sec": 0,
    "better_mouse": 0,
    "old_laptop": 0,
    "usb_miner": 0,
    "gpu_rig": 0,
    "overclock_script": 0,
    "asic_miner": 0,
    "mining_farm": 0,
    "quantum_rig": 0,
    "ai_mining": 0,
    "ai_cluster": 0,
    "last_saved": 0,
    "run_earned": 0,
    "genesis_shards": 0,
    "username": "",
    "achievements": [],
}

def LoadSave():
    # Load progress from JSON or create a new save
    try:
        with open(save_file, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            for key, val in default_data.items():
                loaded.setdefault(key, val)
            return loaded
    except (FileNotFoundError, json.JSONDecodeError):
        SaveGame(default_data)
        return default_data.copy()


def SaveGame(data):
    # Save current progress with timestamp
    data["last_saved"] = time.time()
    with open(save_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def ResetSave():
    # Wipe progress back to defaults and keep only name
    current_username = ""
    try:
        with open(save_file, "r", encoding="utf-8") as f:
            old_data = json.load(f)
            current_username = old_data.get("username", "")
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    
    fresh_data = default_data.copy()
    fresh_data["achievements"] = []
    fresh_data["username"] = current_username
    SaveGame(fresh_data)
    return fresh_data


def CalculatedOfflineEarnings(data):
    # Calculate passive BTC earned while offline, max 8 hours
    last_saved = data.get("last_saved", 0)
    btc_per_sec = data.get("btc_per_sec", 0)
    if last_saved <= 0 or btc_per_sec <= 0:
        return 0

    seconds_afk = int(time.time() - last_saved)
    if seconds_afk < 5:
        return 0

    capped_seconds = min(seconds_afk, 8 * 3600)
    prestige_multi = 1.0 + data.get("genesis_shards", 0) * 0.10
    return int(capped_seconds * btc_per_sec * prestige_multi)