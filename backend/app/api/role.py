from fastapi import APIRouter, HTTPException
from typing import List
from app.db.database import get_db_connection, init_db
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse

router = APIRouter(prefix="/api/roles", tags=["roles"])


@router.get("/", response_model=List[RoleResponse])
def get_roles():
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM roles ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get("/{role_id}", response_model=RoleResponse)
def get_role(role_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM roles WHERE id = ?", (role_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Role not found")
    return dict(row)


@router.post("/", response_model=RoleResponse, status_code=201)
def create_role(role: RoleCreate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM roles WHERE code = ?", (role.code,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Role code already exists")

    try:
        cursor.execute(
            """INSERT INTO roles (name, code, description, is_engineering, senior_coefficient)
               VALUES (?, ?, ?, ?, ?)""",
            (role.name, role.code, role.description, role.is_engineering, role.senior_coefficient)
        )
        conn.commit()
        role_id = cursor.lastrowid
        cursor.execute("SELECT * FROM roles WHERE id = ?", (role_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{role_id}", response_model=RoleResponse)
def update_role(role_id: int, role: RoleUpdate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM roles WHERE id = ?", (role_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Role not found")

    update_data = role.model_dump(exclude_unset=True)
    if not update_data:
        conn.close()
        raise HTTPException(status_code=400, detail="No fields to update")

    if "code" in update_data:
        cursor.execute("SELECT id FROM roles WHERE code = ? AND id != ?", (update_data["code"], role_id))
        if cursor.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="Role code already exists")

    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values()) + [role_id]

    cursor.execute(f"UPDATE roles SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()

    cursor.execute("SELECT * FROM roles WHERE id = ?", (role_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result)


@router.delete("/{role_id}", status_code=204)
def delete_role(role_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM roles WHERE id = ?", (role_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Role not found")

    cursor.execute("DELETE FROM roles WHERE id = ?", (role_id,))
    conn.commit()
    conn.close()
    return None