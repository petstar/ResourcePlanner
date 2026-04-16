import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "data" / "resource_planner.db"
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

# Create roles table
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

# Default roles
default_roles = [
    ('Engineer', 'ENG', 'Software Engineer', 1, 5),
    ('Senior Engineer', 'SEN', 'Senior Software Engineer', 1, 7),
    ('Architect', 'ARCH', 'Solution Architect', 1, 8),
    ('Scrum Master', 'SM', 'Scrum Master', 0, 6),
    ('Manager', 'MGR', 'Project Manager', 0, 7),
    ('Tech Lead', 'TL', 'Technical Lead', 1, 8),
    ('Junior Engineer', 'JRE', 'Junior Software Engineer', 1, 3),
    ('QA Engineer', 'QA', 'Quality Assurance Engineer', 1, 4),
    ('DevOps Engineer', 'DEV', 'DevOps Engineer', 1, 6),
    ('Data Engineer', 'DE', 'Data Engineer', 1, 6),
]

for role in default_roles:
    cursor.execute("""
        INSERT OR IGNORE INTO roles (name, code, description, is_engineering, senior_coefficient)
        VALUES (?, ?, ?, ?, ?)
    """, role)

conn.commit()

cursor.execute("SELECT COUNT(*) FROM roles")
count = cursor.fetchone()[0]
print(f"Roles table created. Total roles: {count}")

conn.close()
print("Migration completed!")