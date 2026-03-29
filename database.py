import sqlite3

def create_connection():
    conn = sqlite3.connect('detections.db')
    return conn

def create_table(conn):
    try:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY,
                filename TEXT NOT NULL,
                class TEXT NOT NULL,
                confidence REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
    except Exception as e:
        print(e)

def insert_detection(conn, filename, detection):
    try:
        c = conn.cursor()
        for *box, conf, cls in detection:
            c.execute("INSERT INTO detections (filename, class, confidence) VALUES (?, ?, ?)",
                      (filename, model.names[int(cls)], float(conf)))
        conn.commit()
    except Exception as e:
        print(e)

def get_all_detections(conn):
    try:
        c = conn.cursor()
        c.execute("SELECT * FROM detections ORDER BY timestamp DESC")
        return c.fetchall()
    except Exception as e:
        print(e)
        return []
