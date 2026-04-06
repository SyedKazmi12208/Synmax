import sqlite3
from src.config import DB_NAME, TABLE_NAME


def create_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        API TEXT PRIMARY KEY,
        Operator TEXT,
        Status TEXT,
        Well_Type TEXT,
        Work_Type TEXT,
        Directional_Status TEXT,
        Multi_Lateral TEXT,
        Mineral_Owner TEXT,
        Surface_Owner TEXT,
        Surface_Location TEXT,
        GL_Elevation TEXT,
        KB_Elevation TEXT,
        DF_Elevation TEXT,
        Completion TEXT,
        Potash_Waiver TEXT,
        Spud_Date TEXT,
        Last_Inspection TEXT,
        TVD TEXT,
        Latitude TEXT,
        Longitude TEXT,
        CRS TEXT
    )
    """)
    conn.commit()
    conn.close()


def get_existing_apis() -> set:
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT API FROM {TABLE_NAME}")
        return {row[0] for row in cursor.fetchall()}
    except sqlite3.OperationalError:
        return set()
    finally:
        conn.close()


def insert_data(row: dict):
    conn = create_connection()
    cursor = conn.cursor()
    columns = ", ".join(row.keys())
    placeholders = ", ".join(["?"] * len(row))
    cursor.execute(
        f"INSERT OR REPLACE INTO {TABLE_NAME} ({columns}) VALUES ({placeholders})",
        list(row.values())
    )
    conn.commit()
    conn.close()


def get_well_by_api(api: str) -> dict | None:
    conn = create_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(f"SELECT * FROM {TABLE_NAME} WHERE API = ?", (api,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    return dict(row)


def get_all_well_locations() -> list[dict]:
    conn = create_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(f"""
        SELECT API, Latitude, Longitude
        FROM {TABLE_NAME}
        WHERE Latitude IS NOT NULL
          AND Longitude IS NOT NULL
          AND TRIM(Latitude) != ''
          AND TRIM(Longitude) != ''
    """)
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]