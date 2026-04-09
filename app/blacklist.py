# ---------- BLACKLIST CHECK ----------

def load_blacklist():
    with open("../blacklist.txt") as f:
        return [x.strip().upper() for x in f.readlines()]

def is_blacklisted(text):
    blacklist = load_blacklist()
    return text.upper() in blacklist
