import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent.parent.parent / "data" / "resource_planner.db"
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            service_code TEXT NOT NULL,
            unit_rate REAL NOT NULL,
            unit_rate_jan REAL,
            unit_rate_feb REAL,
            unit_rate_mar REAL,
            unit_rate_apr REAL,
            unit_rate_may REAL,
            unit_rate_jun REAL,
            unit_rate_jul REAL,
            unit_rate_aug REAL,
            unit_rate_sep REAL,
            unit_rate_oct REAL,
            unit_rate_nov REAL,
            unit_rate_dec REAL,
            factor REAL NOT NULL DEFAULT 144.0,
            country TEXT NOT NULL,
            vat REAL NOT NULL DEFAULT 0.0,
            year INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(service_code, year)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ftes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            staff_id TEXT NOT NULL UNIQUE,
            country TEXT NOT NULL,
            team_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            service_code TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (team_id) REFERENCES teams(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            bp TEXT NOT NULL,
            clarity_id TEXT,
            status TEXT NOT NULL DEFAULT 'Active',
            total_hcm REAL DEFAULT 0,
            total_cost REAL DEFAULT 0,
            market TEXT NOT NULL,
            country TEXT NOT NULL,
            vat REAL NOT NULL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pioneers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fte_id INTEGER NOT NULL,
            team_id INTEGER NOT NULL,
            project_id INTEGER NOT NULL,
            year INTEGER NOT NULL,
            jan_pct REAL DEFAULT 0.0,
            feb_pct REAL DEFAULT 0.0,
            mar_pct REAL DEFAULT 0.0,
            apr_pct REAL DEFAULT 0.0,
            may_pct REAL DEFAULT 0.0,
            jun_pct REAL DEFAULT 0.0,
            jul_pct REAL DEFAULT 0.0,
            aug_pct REAL DEFAULT 0.0,
            sep_pct REAL DEFAULT 0.0,
            oct_pct REAL DEFAULT 0.0,
            nov_pct REAL DEFAULT 0.0,
            dec_pct REAL DEFAULT 0.0,
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (fte_id) REFERENCES ftes(id),
            FOREIGN KEY (team_id) REFERENCES teams(id),
            FOREIGN KEY (project_id) REFERENCES projects(id),
            UNIQUE(fte_id, project_id, year)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT NOT NULL UNIQUE,
            description TEXT,
            is_engineering INTEGER DEFAULT 0,
            senior_coefficient INTEGER DEFAULT 5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()