import os
from contextlib import contextmanager
import pymysql
from dotenv import load_dotenv

load_dotenv(/home/c/c_ziad/.env)

DB_CONFIG = {
    "host"       : os.getenv("DB_HOST", "localhost"),
    "user"       : os.getenv("DB_USER", "root"),
    "password"   : os.getenv("DB_PASS", ""),
    "db"         : os.getenv("DB_NAME", "mydb"),
    "port"       : int(os.getenv("DB_PORT", 3306)),
    "cursorclass": pymysql.cursors.DictCursor,
}

@contextmanager
def get_db_connection():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        yield conn
    finally:
        conn.close()
