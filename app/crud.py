from .db import get_db_connection

def fetch_all(
    table: str,
    columns: list[str],
    order_by: str,
    sort_dir: str,
    page: int,
    per_page: int,
    filters: dict[str,str] = None
):
    cols = ", ".join(columns)
    offset = (page - 1) * per_page

    where_clause = ""
    params = []
    if filters:
        clauses = []
        for col, val in filters.items():
            clauses.append(f"{col} LIKE %s")
            params.append(f"%{val}%")
        where_clause = "WHERE " + " AND ".join(clauses)

    sort_dir = sort_dir.lower()
    if sort_dir not in ("asc","desc"):
        sort_dir = "asc"

    sql = f"""
      SELECT {cols}
        FROM {table}
      {where_clause}
      ORDER BY {order_by} {sort_dir.upper()}
      LIMIT %s OFFSET %s
    """
    params += [per_page, offset]

    with get_db_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()

def insert(table: str, data: dict[str, any]):
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["%s"] * len(data))
    sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
    with get_db_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, list(data.values()))
        conn.commit()

def update(table: str, pk_col: str, pk_val: any, data: dict[str, any]):
    assignments = ", ".join([f"{k} = %s" for k in data])
    sql = f"UPDATE {table} SET {assignments} WHERE {pk_col} = %s"
    with get_db_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, list(data.values()) + [pk_val])
        conn.commit()

def delete(table: str, pk_col: str, pk_val: any):
    sql = f"DELETE FROM {table} WHERE {pk_col} = %s"
    with get_db_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (pk_val,))
        conn.commit()

def search_all(table, columns, order_by, sort_dir, page, per_page, q):
    cols = ", ".join(columns)
    offset = (page - 1) * per_page
    like = f"%{q}%"
    ors = " OR ".join(f"{c} LIKE %s" for c in columns)
    sql = f"""
      SELECT {cols}
        FROM {table}
       WHERE {ors}
       ORDER BY {order_by} {sort_dir.upper()}
       LIMIT %s OFFSET %s
    """
    params = [like]*len(columns) + [per_page, offset]
    with get_db_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()

