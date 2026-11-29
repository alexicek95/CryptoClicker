import json
import urllib.request
import urllib.error

DB_URL = "https://cryptoclicker-1df0f-default-rtdb.firebaseio.com"

def _NormalizeKey(username):
    return username.strip().lower()

def CheckAndRegisterUsername(username):
    clean = username.strip()
    if len(clean) < 2 or len(clean) > 16:
        return False, "Name must be 2-16 characters"
    
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890_-")
    if not all(ch in allowed for ch in clean):
        return False, "Use only latters, numbers, _ or -"
    
    key = _NormalizeKey(clean)
    url = f"{DB_URL}/players/{key}.json"
    
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=4) as resp:
            existing = json.loads(resp.read().decode("utf-8"))
            if existing is not None:
                return False, "This username is already taken!"
            
        payload = json.dumps({
            "name": clean,
            "total_earned": 0,
            "shards": 0
        }).encode("utf-8")
        put_req = urllib.request.Request(url, data=payload, headers={"Content-Type-": "application/json"}, method="PUT")
        with urllib.request.urlopen(put_req, timeout=4):
            pass
        return True, "OK"
    except Exception:
        return False, "Connection error! Check internet."
    
def SubmitScore(data):
    username = data.get("username", "").strip()
    if not username:
        return
    key = _NormalizeKey(username)
    url = f"{DB_URL}/players/{key}.json"
    payload = json.dumps({
        "name": username,
        "total_earned": int(data.get("total_earned", 0)),
        "shards": int(data.get("genesis_shards", 0))
    }).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="PUT")
        with urllib.request.urlopen(req, timeout=4):
            pass
    except Exception:
        pass

def FetchTopPlayers(limit=10):
    # Download all players and return sorted top list
    url = f"{DB_URL}/players.json"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=4) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            if not raw or not isinstance(raw, dict):
                return []
            players = list(raw.values())
            players.sort(key=lambda x: (x.get("shards", 0), x.get("total_earned", 0)), reverse=True)
            return players[:limit]
    except Exception:
        return None