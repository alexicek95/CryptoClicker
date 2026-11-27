import json 

SaveFile = "save.json"

DefaultData = {
    "money": 0,
    "btc_per_click": 1,
    "btc_per_sec": 0
}

def LoadSave():
    try:
        with open(SaveFile, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        SaveGame(DefaultData)
        return DefaultData.copy()
    
def SaveGame(data):
    with open(SaveFile, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)