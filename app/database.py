import os
import pymysql.cursors
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

ALLOWED_SORT_COLUMNS = {
    "name","type","city","province",
    "postalCode","phoneNumbers","webAddress","capacity"
}

def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

def get_locations_raw(page: int = 1, per_page: int = 10):
    offset = (page - 1) * per_page
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            sql = """
              SELECT *FROM Location
               ORDER BY name
               LIMIT %s OFFSET %s
            """
            cur.execute(sql, (per_page, offset))
            return cur.fetchall()
    finally:
        conn.close()

def insert_location_raw(name, loc_type, address, city, province, postalCode, phoneNumbers, webAddress, capacity):
    conn = get_db_connection()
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
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            sql = "DELETE FROM Location WHERE name = %s"
            cur.execute(sql, (location_name,))
        conn.commit()
    finally:
        conn.close()

def search_locations(q: str, page: int = 1, per_page: int = 10):
    like_q = f"%{q}%"
    offset = (page - 1) * per_page
    sql = """
      SELECT name, type, address, city, province, postalCode, phoneNumbers, webAddress, capacity
        FROM Location
       WHERE name              LIKE %s
         OR type              LIKE %s
         OR city              LIKE %s
         OR province          LIKE %s
         OR postalCode        LIKE %s
         OR phoneNumbers      LIKE %s
         OR webAddress        LIKE %s
         OR CAST(capacity AS CHAR) LIKE %s
       ORDER BY name
       LIMIT %s OFFSET %s
    """
    params = tuple([like_q] * 8) + (per_page, offset)

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()

def fetch_locations(
    page: int = 1,
    per_page: int = 10,
    sort_by: str | None = None,
    sort_dir: str | None = None,
    filters: dict | None = None,
    search: str | None = None,
):
    filters = filters or {}
    where_clauses = []
    params = []

    # per-column filters
    for col, val in filters.items():
        if val and col in ALLOWED_SORT_COLUMNS:
            where_clauses.append(f"{col} LIKE %s")
            params.append(f"%{val}%")

    # top-level search across all columns
    if search:
        or_parts = []
        for col in ALLOWED_SORT_COLUMNS:
            or_parts.append(f"{col} LIKE %s")
            params.append(f"%{search}%")
        where_clauses.append("(" + " OR ".join(or_parts) + ")")

    where_sql = ""
    if where_clauses:
        where_sql = "WHERE " + " AND ".join(where_clauses)

    # only ORDER BY if user clicked a header
    order_sql = ""
    if sort_by in ALLOWED_SORT_COLUMNS and sort_dir:
        dir_sql = "DESC" if sort_dir.lower() == "desc" else "ASC"
        order_sql = f"ORDER BY {sort_by} {dir_sql}"

    offset = (page - 1) * per_page
    sql = f"""
      SELECT name, type, address, city, province,
             postalCode, phoneNumbers, webAddress, capacity
        FROM Location
      {where_sql}
      {order_sql}
      LIMIT %s OFFSET %s
    """
    params.extend([per_page, offset])

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()

def update_location_raw(
    name: str,
    loc_type: str,
    address: str,
    city: str,
    province: str,
    postalCode: str,
    phoneNumbers: str,
    webAddress: str,
    capacity: int
):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            sql = """
            UPDATE Location
               SET type = %s, address = %s, city = %s, province = %s,
                   postalCode = %s, phoneNumbers = %s, webAddress = %s, capacity = %s
             WHERE name = %s
            """
            cur.execute(sql, (
                loc_type, address, city, province, postalCode, phoneNumbers, webAddress, capacity, name
            ))
        conn.commit()
    finally:
        conn.close()