import json
import os
import numpy as np

TEMP_USER_PATH = "api/user_temp.json"

import psycopg2
import json
import numpy as np

def load_users_from_db():
    conn = psycopg2.connect(
        dbname='face_ai', user='postgres', password='Innovorex@1', host='localhost'
    )
    cur = conn.cursor()
    cur.execute("SELECT name, embeddings FROM face_users;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    users = {}
    for name, embeddings in rows:
        if isinstance(embeddings, str):
            emb_list = json.loads(embeddings)
        else:
            emb_list = embeddings
        users[name] = [np.array(e) for e in emb_list]
    return users

