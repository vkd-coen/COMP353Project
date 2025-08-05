import os
import pymysql.cursors
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

def get_locations_raw():
    conn = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM Location ORDER BY name")
            return cur.fetchall()
    finally:
        conn.close()

def insert_location_raw(name, loc_type, address, city, province, postalCode, phoneNumbers, webAddress, capacity):
    conn = pymysql.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASS,
        database=DB_NAME
    )
    try:
        with conn.cursor() as cur:
            sql = """
            INSERT INTO Location
              (name, type, address, city, province, postalCode, phoneNumbers, webAddress, capacity)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """
            cur.execute(sql, (
                name, loc_type, address, city, province, postalCode, phoneNumbers, webAddress, capacity
            ))
        conn.commit()
    finally:
        conn.close()

def delete_location_raw(location_name):
    conn = pymysql.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASS,
        database=DB_NAME
    )
    try:
        with conn.cursor() as cur:
            sql = "DELETE FROM Location WHERE name = %s"
            cur.execute(sql, (location_name,))
        conn.commit()
    finally:
        conn.close()
