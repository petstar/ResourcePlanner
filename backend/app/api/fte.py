from fastapi import APIRouter, HTTPException
from typing import List
from app.db.database import get_db_connection, init_db
from app.schemas.fte import FTECreate, FTEUpdate, FTEResponse

router = APIRouter(prefix="/api/ftes", tags=["ftes"])


@router.get("/", response_model=List[FTEResponse])
def get_ftes():
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT f.*, t.name as team_name
        FROM ftes f
        LEFT JOIN teams t ON f.team_id = t.id
        ORDER BY f.created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get("/{fte_id}", response_model=FTEResponse)
def get_fte(fte_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT f.*, t.name as team_name
        FROM ftes f
        LEFT JOIN teams t ON f.team_id = t.id
        WHERE f.id = ?
    """, (fte_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="FTE not found")
    return dict(row)


@router.post("/", response_model=FTEResponse, status_code=201)
def create_fte(fte: FTECreate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM teams WHERE id = ?", (fte.team_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Team not found")

    try:
        cursor.execute(
            """INSERT INTO ftes (name, staff_id, country, team_id, role, service_code)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (fte.name, fte.staff_id, fte.country, fte.team_id, fte.role, fte.service_code)
        )
        conn.commit()
        fte_id = cursor.lastrowid
        cursor.execute("""
            SELECT f.*, t.name as team_name
            FROM ftes f
            LEFT JOIN teams t ON f.team_id = t.id
            WHERE f.id = ?
        """, (fte_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{fte_id}", response_model=FTEResponse)
def update_fte(fte_id: int, fte: FTEUpdate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ftes WHERE id = ?", (fte_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="FTE not found")

    update_data = fte.model_dump(exclude_unset=True)
    if not update_data:
        conn.close()
        raise HTTPException(status_code=400, detail="No fields to update")

    if "team_id" in update_data:
        cursor.execute("SELECT id FROM teams WHERE id = ?", (update_data["team_id"],))
        if not cursor.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="Team not found")

    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values()) + [fte_id]

    cursor.execute(f"UPDATE ftes SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()

    cursor.execute("""
        SELECT f.*, t.name as team_name
        FROM ftes f
        LEFT JOIN teams t ON f.team_id = t.id
        WHERE f.id = ?
    """, (fte_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result)


@router.delete("/{fte_id}", status_code=204)
def delete_fte(fte_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ftes WHERE id = ?", (fte_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="FTE not found")

    cursor.execute("DELETE FROM ftes WHERE id = ?", (fte_id,))
    conn.commit()
    conn.close()
    return None