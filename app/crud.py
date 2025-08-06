from .db import get_db_connection

def fetch_all(
    table: str,
    columns: list[str],
    sort_by: str | None,
    sort_dir: str | None,
    page: int,
    per_page: int,
    filters: dict[str,str] | None = None
):
    cols = ", ".join(columns)
    offset = (page - 1) * per_page

    # build WHERE clause
    where_clause = ""
    params = []
    if filters:
        clauses = []
        for col, val in filters.items():
            clauses.append(f"{col} LIKE %s")
            params.append(f"%{val}%")
        where_clause = "WHERE " + " AND ".join(clauses)

    # build ORDER BY only if sort_by provided
    order_clause = ""
    if sort_by:
        sd = (sort_dir or "asc").lower()
        if sd not in ("asc","desc"):
            sd = "asc"
        order_clause = f" ORDER BY {sort_by} {sd.upper()}"

    sql = f"""
      SELECT {cols}
        FROM {table}
      {where_clause}
      {order_clause}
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

def search_all(
    table: str,
    columns: list[str],
    sort_by: str | None,
    sort_dir: str,
    page: int,
    per_page: int,
    q: str,
):
    cols = ", ".join(columns)
    offset = (page - 1) * per_page

    # build the WHERE with ORs
    like = f"%{q}%"
    ors = " OR ".join(f"{c} LIKE %s" for c in columns)

    # only build ORDER BY if sort_by is truthy
    order_clause = ""
    if sort_by:
        sd = sort_dir.lower()
        if sd not in ("asc", "desc"):
            sd = "asc"
        order_clause = f" ORDER BY {sort_by} {sd.upper()}"

    sql = f"""
      SELECT {cols}
        FROM {table}
       WHERE {ors}
      {order_clause}
       LIMIT %s OFFSET %s
    """

    params = [like] * len(columns) + [per_page, offset]

    with get_db_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()

