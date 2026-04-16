from fastapi import APIRouter, HTTPException
from typing import List
from app.db.database import get_db_connection, init_db
from app.schemas.team import TeamCreate, TeamUpdate, TeamResponse

router = APIRouter(prefix="/api/teams", tags=["teams"])


@router.get("/", response_model=List[TeamResponse])
def get_teams():
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM teams ORDER BY year DESC, created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get("/{team_id}", response_model=TeamResponse)
def get_team(team_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM teams WHERE id = ?", (team_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Team not found")
    return dict(row)


@router.post("/", response_model=TeamResponse, status_code=201)
def create_team(team: TeamCreate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO teams (name, description, service_code, unit_rate,
               unit_rate_jan, unit_rate_feb, unit_rate_mar, unit_rate_apr,
               unit_rate_may, unit_rate_jun, unit_rate_jul, unit_rate_aug,
               unit_rate_sep, unit_rate_oct, unit_rate_nov, unit_rate_dec,
               factor, country, vat, year)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (team.name, team.description, team.service_code, team.unit_rate,
             team.unit_rate_jan, team.unit_rate_feb, team.unit_rate_mar, team.unit_rate_apr,
             team.unit_rate_may, team.unit_rate_jun, team.unit_rate_jul, team.unit_rate_aug,
             team.unit_rate_sep, team.unit_rate_oct, team.unit_rate_nov, team.unit_rate_dec,
             team.factor, team.country, team.vat, team.year)
        )
        conn.commit()
        team_id = cursor.lastrowid
        cursor.execute("SELECT * FROM teams WHERE id = ?", (team_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{team_id}", response_model=TeamResponse)
def update_team(team_id: int, team: TeamUpdate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM teams WHERE id = ?", (team_id,))
    existing = cursor.fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Team not found")

    update_data = team.model_dump(exclude_unset=True)
    if not update_data:
        conn.close()
        raise HTTPException(status_code=400, detail="No fields to update")

    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values()) + [team_id]

    cursor.execute(f"UPDATE teams SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()

    cursor.execute("SELECT * FROM teams WHERE id = ?", (team_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result)


@router.delete("/{team_id}", status_code=204)
def delete_team(team_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM teams WHERE id = ?", (team_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Team not found")

    cursor.execute("DELETE FROM teams WHERE id = ?", (team_id,))
    conn.commit()
    conn.close()
    return None


@router.get("/by-year/{year}", response_model=List[TeamResponse])
def get_teams_by_year(year: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM teams WHERE year = ? ORDER BY name", (year,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]