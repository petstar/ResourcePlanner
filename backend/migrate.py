"""
Migration script to add roles table and convert existing data.
Run this script to migrate an existing database to the new schema.
"""
import sqlite3
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))

DATABASE_PATH = Path(__file__).parent.parent / "data" / "resource_planner.db"
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_existing_tables():
    """Initialize basic tables if they don't exist (for migration of existing DB)"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create teams table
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

    # Create ftes table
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

    # Create projects table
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

    # Create pioneers table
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
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
    """)

    conn.commit()
    conn.close()
    print("✓ Initialized existing tables if needed")


def check_table_exists(cursor, table_name):
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name=?
    """, (table_name,))
    return cursor.fetchone() is not None


def check_column_exists(cursor, table_name, column_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    return column_name in columns


def migrate():
    # First, ensure existing tables exist
    init_existing_tables()

    conn = get_db_connection()
    cursor = conn.cursor()

    print("\nStarting migration...")
    if not check_table_exists(cursor, 'roles'):
        cursor.execute("""
            CREATE TABLE roles (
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
        print("✓ Created 'roles' table")
    else:
        print("- 'roles' table already exists")

    # Step 2: Extract unique roles from FTE table and create Role records
    cursor.execute("SELECT DISTINCT role FROM ftes WHERE role IS NOT NULL AND role != ''")
    existing_roles = cursor.fetchall()

    default_roles = [
        {'name': 'Engineer', 'code': 'ENG', 'description': 'Software Engineer', 'is_engineering': 1, 'senior_coefficient': 5},
        {'name': 'Senior Engineer', 'code': 'SEN', 'description': 'Senior Software Engineer', 'is_engineering': 1, 'senior_coefficient': 7},
        {'name': 'Architect', 'code': 'ARCH', 'description': 'Solution Architect', 'is_engineering': 1, 'senior_coefficient': 8},
        {'name': 'Scrum Master', 'code': 'SM', 'description': 'Scrum Master', 'is_engineering': 0, 'senior_coefficient': 6},
        {'name': 'Manager', 'code': 'MGR', 'description': 'Project Manager', 'is_engineering': 0, 'senior_coefficient': 7},
        {'name': 'Tech Lead', 'code': 'TL', 'description': 'Technical Lead', 'is_engineering': 1, 'senior_coefficient': 8},
        {'name': 'Junior Engineer', 'code': 'JRE', 'description': 'Junior Software Engineer', 'is_engineering': 1, 'senior_coefficient': 3},
        {'name': 'QA Engineer', 'code': 'QA', 'description': 'Quality Assurance Engineer', 'is_engineering': 1, 'senior_coefficient': 4},
        {'name': 'DevOps Engineer', 'code': 'DEV', 'description': 'DevOps Engineer', 'is_engineering': 1, 'senior_coefficient': 6},
        {'name': 'Data Engineer', 'code': 'DE', 'description': 'Data Engineer', 'is_engineering': 1, 'senior_coefficient': 6},
    ]

    # Insert default roles first
    for role in default_roles:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO roles (name, code, description, is_engineering, senior_coefficient)
                VALUES (?, ?, ?, ?, ?)
            """, (role['name'], role['code'], role['description'], role['is_engineering'], role['senior_coefficient']))
        except Exception as e:
            print(f"  Warning: Could not insert role {role['code']}: {e}")

    # Insert roles from existing FTE data
    for row in existing_roles:
        role_text = row['role']
        if role_text:
            # Try to match with default roles by code or name
            matched = False
            for default_role in default_roles:
                if default_role['code'].upper() == role_text.upper() or default_role['name'].upper() == role_text.upper():
                    try:
                        cursor.execute("""
                            INSERT OR IGNORE INTO roles (name, code, description, is_engineering, senior_coefficient)
                            VALUES (?, ?, ?, ?, ?)
                        """, (default_role['name'], default_role['code'], default_role['description'],
                              default_role['is_engineering'], default_role['senior_coefficient']))
                        matched = True
                    except:
                        pass
                    break

            # If no match, create a new role with the text as both name and code
            if not matched:
                code = role_text.upper().replace(' ', '_')[:10]
                try:
                    cursor.execute("""
                        INSERT OR IGNORE INTO roles (name, code, description, is_engineering, senior_coefficient)
                        VALUES (?, ?, ?, ?, ?)
                    """, (role_text, code, f'Role: {role_text}', 1, 5))
                    print(f"  Created role from existing data: {role_text} -> {code}")
                except sqlite3.IntegrityError:
                    pass  # Role already exists

    print("✓ Migrated roles data")

    # Step 3: Verify data
    cursor.execute("SELECT COUNT(*) as count FROM roles")
    role_count = cursor.fetchone()['count']
    print(f"✓ Total roles in database: {role_count}")

    conn.commit()
    conn.close()

    print("\nMigration completed successfully!")
    print("Note: Please restart the backend server to ensure schema changes take effect.")


if __name__ == "__main__":
    migrate()