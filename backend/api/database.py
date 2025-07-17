import psycopg2
import json

def insert_user_pg(name, user_id, image_paths, embeddings):
    conn = psycopg2.connect(
        dbname='face_ai', user='postgres', password='Innovorex@1', host='localhost'
    )
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO face_users (name, user_id, image_paths, embeddings)
        VALUES (%s, %s, %s, %s)
    """, (name, user_id, image_paths, json.dumps(embeddings)))
    conn.commit()
    cur.close()
    conn.close()