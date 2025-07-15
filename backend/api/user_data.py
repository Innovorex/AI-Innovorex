import json
import os
import numpy as np

TEMP_USER_PATH = "api/user_temp.json"

def load_users():
    if not os.path.exists(TEMP_USER_PATH):
        return {}
    with open(TEMP_USER_PATH, "r") as f:
        data = json.load(f)
        return {name: [np.array(e) for e in emb_list] for name, emb_list in data.items()}

def save_users(temp_users):
    serializable = {
        name: [e.tolist() for e in emb_list]
        for name, emb_list in temp_users.items()
    }
    with open(TEMP_USER_PATH, "w") as f:
        json.dump(serializable, f, indent=2)
