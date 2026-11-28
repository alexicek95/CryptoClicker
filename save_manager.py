import json 

SaveFile = "save.json"

DefaultData = {
    "money": 0,
    "btc_per_click": 1,
    "btc_per_sec": 0,
    "better_mouse": 0,
    "usb_miner": 0,
    "gpu_rig": 0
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
    with open(SaveFile, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)