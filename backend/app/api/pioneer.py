from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
from app.db.database import get_db_connection, init_db
from app.schemas.pioneer import (
    PioneerCreate, PioneerUpdate, PioneerResponse,
    FTEPioneerReportItem, TeamPioneerReportItem,
    AllocationGeneratorRequest, AllocationGeneratorResponse, GeneratedAllocationItem
)

router = APIRouter(prefix="/api/pioneers", tags=["pioneers"])


@router.get("/", response_model=List[PioneerResponse])
def get_pioneers():
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
               f.country as fte_country, f.service_code as fte_service_code,
               t.name as team_name, t.service_code as team_service_code,
               t.country as team_country, t.unit_rate as team_unit_rate,
               pr.name as project_name, pr.bp as project_bp,
               pr.country as project_country
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        ORDER BY p.year DESC, p.created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get("/{pioneer_id}", response_model=PioneerResponse)
def get_pioneer(pioneer_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
               f.country as fte_country, f.service_code as fte_service_code,
               t.name as team_name, t.service_code as team_service_code,
               t.country as team_country, t.unit_rate as team_unit_rate,
               pr.name as project_name, pr.bp as project_bp,
               pr.country as project_country
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        WHERE p.id = ?
    """, (pioneer_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Pioneer not found")
    return dict(row)


@router.post("/", response_model=PioneerResponse, status_code=201)
def create_pioneer(pioneer: PioneerCreate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM ftes WHERE id = ?", (pioneer.fte_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="FTE not found")

    cursor.execute("SELECT id FROM teams WHERE id = ?", (pioneer.team_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Team not found")

    cursor.execute("SELECT id FROM projects WHERE id = ?", (pioneer.project_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Project not found")

    cursor.execute(
        "SELECT id FROM pioneers WHERE fte_id = ? AND project_id = ? AND year = ?",
        (pioneer.fte_id, pioneer.project_id, pioneer.year)
    )
    existing = cursor.fetchone()
    if existing:
        conn.close()
        raise HTTPException(
            status_code=400,
            detail=f"Pioneer record already exists for this FTE and Project in year {pioneer.year}. Please update the existing record instead."
        )

    try:
        cursor.execute(
            """INSERT INTO pioneers (fte_id, team_id, project_id, year,
               jan_pct, feb_pct, mar_pct, apr_pct, may_pct, jun_pct,
               jul_pct, aug_pct, sep_pct, oct_pct, nov_pct, dec_pct, remark)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (pioneer.fte_id, pioneer.team_id, pioneer.project_id, pioneer.year,
             pioneer.jan_pct, pioneer.feb_pct, pioneer.mar_pct, pioneer.apr_pct,
             pioneer.may_pct, pioneer.jun_pct, pioneer.jul_pct, pioneer.aug_pct,
             pioneer.sep_pct, pioneer.oct_pct, pioneer.nov_pct, pioneer.dec_pct, pioneer.remark)
        )
        conn.commit()
        pioneer_id = cursor.lastrowid
        cursor.execute("""
            SELECT p.*,
                   f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
                   f.country as fte_country, f.service_code as fte_service_code,
                   t.name as team_name, t.service_code as team_service_code,
                   t.country as team_country, t.unit_rate as team_unit_rate,
                   pr.name as project_name, pr.bp as project_bp,
                   pr.country as project_country
            FROM pioneers p
            LEFT JOIN ftes f ON p.fte_id = f.id
            LEFT JOIN teams t ON p.team_id = t.id
            LEFT JOIN projects pr ON p.project_id = pr.id
            WHERE p.id = ?
        """, (pioneer_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upsert", response_model=PioneerResponse)
def upsert_pioneer(pioneer: PioneerCreate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM ftes WHERE id = ?", (pioneer.fte_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="FTE not found")

    cursor.execute("SELECT id FROM teams WHERE id = ?", (pioneer.team_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Team not found")

    cursor.execute("SELECT id FROM projects WHERE id = ?", (pioneer.project_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Project not found")

    cursor.execute(
        "SELECT id FROM pioneers WHERE fte_id = ? AND project_id = ? AND year = ?",
        (pioneer.fte_id, pioneer.project_id, pioneer.year)
    )
    existing = cursor.fetchone()

    try:
        if existing:
            pioneer_id = existing[0]
            cursor.execute("""
                UPDATE pioneers SET
                    team_id = ?, jan_pct = ?, feb_pct = ?, mar_pct = ?, apr_pct = ?,
                    may_pct = ?, jun_pct = ?, jul_pct = ?, aug_pct = ?, sep_pct = ?,
                    oct_pct = ?, nov_pct = ?, dec_pct = ?, remark = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (pioneer.team_id, pioneer.jan_pct, pioneer.feb_pct, pioneer.mar_pct,
                  pioneer.apr_pct, pioneer.may_pct, pioneer.jun_pct, pioneer.jul_pct,
                  pioneer.aug_pct, pioneer.sep_pct, pioneer.oct_pct, pioneer.nov_pct,
                  pioneer.dec_pct, pioneer.remark, pioneer_id))
        else:
            cursor.execute(
                """INSERT INTO pioneers (fte_id, team_id, project_id, year,
                   jan_pct, feb_pct, mar_pct, apr_pct, may_pct, jun_pct,
                   jul_pct, aug_pct, sep_pct, oct_pct, nov_pct, dec_pct, remark)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (pioneer.fte_id, pioneer.team_id, pioneer.project_id, pioneer.year,
                 pioneer.jan_pct, pioneer.feb_pct, pioneer.mar_pct, pioneer.apr_pct,
                 pioneer.may_pct, pioneer.jun_pct, pioneer.jul_pct, pioneer.aug_pct,
                 pioneer.sep_pct, pioneer.oct_pct, pioneer.nov_pct, pioneer.dec_pct, pioneer.remark)
            )
            pioneer_id = cursor.lastrowid

        conn.commit()
        cursor.execute("""
            SELECT p.*,
                   f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
                   f.country as fte_country, f.service_code as fte_service_code,
                   t.name as team_name, t.service_code as team_service_code,
                   t.country as team_country, t.unit_rate as team_unit_rate,
                   pr.name as project_name, pr.bp as project_bp,
                   pr.country as project_country
            FROM pioneers p
            LEFT JOIN ftes f ON p.fte_id = f.id
            LEFT JOIN teams t ON p.team_id = t.id
            LEFT JOIN projects pr ON p.project_id = pr.id
            WHERE p.id = ?
        """, (pioneer_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{pioneer_id}", response_model=PioneerResponse)
def update_pioneer(pioneer_id: int, pioneer: PioneerUpdate):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM pioneers WHERE id = ?", (pioneer_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Pioneer not found")

    update_data = pioneer.model_dump(exclude_unset=True)
    if not update_data:
        conn.close()
        raise HTTPException(status_code=400, detail="No fields to update")

    if "fte_id" in update_data:
        cursor.execute("SELECT id FROM ftes WHERE id = ?", (update_data["fte_id"],))
        if not cursor.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="FTE not found")

    if "team_id" in update_data:
        cursor.execute("SELECT id FROM teams WHERE id = ?", (update_data["team_id"],))
        if not cursor.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="Team not found")

    if "project_id" in update_data:
        cursor.execute("SELECT id FROM projects WHERE id = ?", (update_data["project_id"],))
        if not cursor.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="Project not found")

    set_clause = ", ".join([f"{k} = ?" for k in update_data.keys()])
    values = list(update_data.values()) + [pioneer_id]

    cursor.execute(f"UPDATE pioneers SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()

    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
               f.country as fte_country, f.service_code as fte_service_code,
               t.name as team_name, t.service_code as team_service_code,
               t.country as team_country, t.unit_rate as team_unit_rate,
               pr.name as project_name, pr.bp as project_bp,
               pr.country as project_country
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        WHERE p.id = ?
    """, (pioneer_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result)


@router.delete("/{pioneer_id}", status_code=204)
def delete_pioneer(pioneer_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pioneers WHERE id = ?", (pioneer_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Pioneer not found")

    cursor.execute("DELETE FROM pioneers WHERE id = ?", (pioneer_id,))
    conn.commit()
    conn.close()
    return None


@router.get("/by-fte/{fte_id}", response_model=List[PioneerResponse])
def get_pioneers_by_fte(fte_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
               f.country as fte_country, f.service_code as fte_service_code,
               t.name as team_name, t.service_code as team_service_code,
               t.country as team_country, t.unit_rate as team_unit_rate,
               pr.name as project_name, pr.bp as project_bp,
               pr.country as project_country
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        WHERE p.fte_id = ?
        ORDER BY p.year DESC
    """, (fte_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get("/by-team/{team_id}", response_model=List[PioneerResponse])
def get_pioneers_by_team(team_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
               f.country as fte_country, f.service_code as fte_service_code,
               t.name as team_name, t.service_code as team_service_code,
               t.country as team_country, t.unit_rate as team_unit_rate,
               pr.name as project_name, pr.bp as project_bp,
               pr.country as project_country
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        WHERE p.team_id = ?
        ORDER BY p.year DESC
    """, (team_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get("/by-project/{project_id}", response_model=List[PioneerResponse])
def get_pioneers_by_project(project_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id as fte_staff_id, f.role as fte_role,
               f.country as fte_country, f.service_code as fte_service_code,
               t.name as team_name, t.service_code as team_service_code,
               t.country as team_country, t.unit_rate as team_unit_rate,
               pr.name as project_name, pr.bp as project_bp,
               pr.country as project_country
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        WHERE p.project_id = ?
        ORDER BY p.year DESC
    """, (project_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@router.get("/report/fte/{fte_id}", response_model=List[FTEPioneerReportItem])
def get_fte_pioneer_report(fte_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id, f.role, f.country, f.service_code,
               t.name as team_name, t.unit_rate,
               t.unit_rate_jan, t.unit_rate_feb, t.unit_rate_mar, t.unit_rate_apr,
               t.unit_rate_may, t.unit_rate_jun, t.unit_rate_jul, t.unit_rate_aug,
               t.unit_rate_sep, t.unit_rate_oct, t.unit_rate_nov, t.unit_rate_dec,
               t.vat as team_vat,
               pr.name as project_name, pr.bp, pr.country as project_country, pr.vat as project_vat
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        WHERE p.fte_id = ?
        ORDER BY p.year DESC, pr.name
    """, (fte_id,))
    rows = cursor.fetchall()
    conn.close()

    report_items = []
    for row in rows:
        item = dict(row)
        jan_rate = item.get('unit_rate_jan') or item.get('unit_rate', 0) or 0
        feb_rate = item.get('unit_rate_feb') or item.get('unit_rate', 0) or 0
        mar_rate = item.get('unit_rate_mar') or item.get('unit_rate', 0) or 0
        apr_rate = item.get('unit_rate_apr') or item.get('unit_rate', 0) or 0
        may_rate = item.get('unit_rate_may') or item.get('unit_rate', 0) or 0
        jun_rate = item.get('unit_rate_jun') or item.get('unit_rate', 0) or 0
        jul_rate = item.get('unit_rate_jul') or item.get('unit_rate', 0) or 0
        aug_rate = item.get('unit_rate_aug') or item.get('unit_rate', 0) or 0
        sep_rate = item.get('unit_rate_sep') or item.get('unit_rate', 0) or 0
        oct_rate = item.get('unit_rate_oct') or item.get('unit_rate', 0) or 0
        nov_rate = item.get('unit_rate_nov') or item.get('unit_rate', 0) or 0
        dec_rate = item.get('unit_rate_dec') or item.get('unit_rate', 0) or 0
        vat = item.get('project_vat', 0) or 0
        jan_amount = item['jan_pct'] * jan_rate * (1 + vat / 100)
        feb_amount = item['feb_pct'] * feb_rate * (1 + vat / 100)
        mar_amount = item['mar_pct'] * mar_rate * (1 + vat / 100)
        apr_amount = item['apr_pct'] * apr_rate * (1 + vat / 100)
        may_amount = item['may_pct'] * may_rate * (1 + vat / 100)
        jun_amount = item['jun_pct'] * jun_rate * (1 + vat / 100)
        jul_amount = item['jul_pct'] * jul_rate * (1 + vat / 100)
        aug_amount = item['aug_pct'] * aug_rate * (1 + vat / 100)
        sep_amount = item['sep_pct'] * sep_rate * (1 + vat / 100)
        oct_amount = item['oct_pct'] * oct_rate * (1 + vat / 100)
        nov_amount = item['nov_pct'] * nov_rate * (1 + vat / 100)
        dec_amount = item['dec_pct'] * dec_rate * (1 + vat / 100)

        report_items.append({
            'fte_name': item['fte_name'],
            'staff_id': item['staff_id'],
            'team_name': item['team_name'],
            'role': item['role'],
            'service_code': item['service_code'],
            'country': item['country'],
            'project_name': item['project_name'],
            'bp': item['bp'],
            'jan_pct': item['jan_pct'],
            'feb_pct': item['feb_pct'],
            'mar_pct': item['mar_pct'],
            'apr_pct': item['apr_pct'],
            'may_pct': item['may_pct'],
            'jun_pct': item['jun_pct'],
            'jul_pct': item['jul_pct'],
            'aug_pct': item['aug_pct'],
            'sep_pct': item['sep_pct'],
            'oct_pct': item['oct_pct'],
            'nov_pct': item['nov_pct'],
            'dec_pct': item['dec_pct'],
            'total_pct': item['jan_pct'] + item['feb_pct'] + item['mar_pct'] +
                        item['apr_pct'] + item['may_pct'] + item['jun_pct'] +
                        item['jul_pct'] + item['aug_pct'] + item['sep_pct'] +
                        item['oct_pct'] + item['nov_pct'] + item['dec_pct'],
            'jan_amount': jan_amount,
            'feb_amount': feb_amount,
            'mar_amount': mar_amount,
            'apr_amount': apr_amount,
            'may_amount': may_amount,
            'jun_amount': jun_amount,
            'jul_amount': jul_amount,
            'aug_amount': aug_amount,
            'sep_amount': sep_amount,
            'oct_amount': oct_amount,
            'nov_amount': nov_amount,
            'dec_amount': dec_amount,
            'total_amount': jan_amount + feb_amount + mar_amount + apr_amount +
                           may_amount + jun_amount + jul_amount + aug_amount +
                           sep_amount + oct_amount + nov_amount + dec_amount
        })

    return report_items


@router.get("/report/team/{team_id}", response_model=List[TeamPioneerReportItem])
def get_team_pioneer_report(team_id: int):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT p.*,
               f.name as fte_name, f.staff_id, f.role,
               t.name as team_name, t.service_code as team_service_code,
               t.country as team_country, t.unit_rate,
               t.unit_rate_jan, t.unit_rate_feb, t.unit_rate_mar, t.unit_rate_apr,
               t.unit_rate_may, t.unit_rate_jun, t.unit_rate_jul, t.unit_rate_aug,
               t.unit_rate_sep, t.unit_rate_oct, t.unit_rate_nov, t.unit_rate_dec,
               t.vat as team_vat,
               pr.name as project_name, pr.bp, pr.country as project_country, pr.vat as project_vat
        FROM pioneers p
        LEFT JOIN ftes f ON p.fte_id = f.id
        LEFT JOIN teams t ON p.team_id = t.id
        LEFT JOIN projects pr ON p.project_id = pr.id
        WHERE p.team_id = ?
        ORDER BY p.year DESC, pr.name
    """, (team_id,))
    rows = cursor.fetchall()
    conn.close()

    report_items = []
    for row in rows:
        item = dict(row)
        jan_rate = item.get('unit_rate_jan') or item.get('unit_rate', 0) or 0
        feb_rate = item.get('unit_rate_feb') or item.get('unit_rate', 0) or 0
        mar_rate = item.get('unit_rate_mar') or item.get('unit_rate', 0) or 0
        apr_rate = item.get('unit_rate_apr') or item.get('unit_rate', 0) or 0
        may_rate = item.get('unit_rate_may') or item.get('unit_rate', 0) or 0
        jun_rate = item.get('unit_rate_jun') or item.get('unit_rate', 0) or 0
        jul_rate = item.get('unit_rate_jul') or item.get('unit_rate', 0) or 0
        aug_rate = item.get('unit_rate_aug') or item.get('unit_rate', 0) or 0
        sep_rate = item.get('unit_rate_sep') or item.get('unit_rate', 0) or 0
        oct_rate = item.get('unit_rate_oct') or item.get('unit_rate', 0) or 0
        nov_rate = item.get('unit_rate_nov') or item.get('unit_rate', 0) or 0
        dec_rate = item.get('unit_rate_dec') or item.get('unit_rate', 0) or 0
        vat = item.get('project_vat', 0) or 0
        jan_amount = item['jan_pct'] * jan_rate * (1 + vat / 100)
        feb_amount = item['feb_pct'] * feb_rate * (1 + vat / 100)
        mar_amount = item['mar_pct'] * mar_rate * (1 + vat / 100)
        apr_amount = item['apr_pct'] * apr_rate * (1 + vat / 100)
        may_amount = item['may_pct'] * may_rate * (1 + vat / 100)
        jun_amount = item['jun_pct'] * jun_rate * (1 + vat / 100)
        jul_amount = item['jul_pct'] * jul_rate * (1 + vat / 100)
        aug_amount = item['aug_pct'] * aug_rate * (1 + vat / 100)
        sep_amount = item['sep_pct'] * sep_rate * (1 + vat / 100)
        oct_amount = item['oct_pct'] * oct_rate * (1 + vat / 100)
        nov_amount = item['nov_pct'] * nov_rate * (1 + vat / 100)
        dec_amount = item['dec_pct'] * dec_rate * (1 + vat / 100)

        report_items.append({
            'team_name': item['team_name'],
            'service_code': item['team_service_code'],
            'country': item['team_country'],
            'project_name': item['project_name'],
            'bp': item['bp'],
            'fte_name': item['fte_name'],
            'staff_id': item['staff_id'],
            'role': item['role'],
            'jan_pct': item['jan_pct'],
            'feb_pct': item['feb_pct'],
            'mar_pct': item['mar_pct'],
            'apr_pct': item['apr_pct'],
            'may_pct': item['may_pct'],
            'jun_pct': item['jun_pct'],
            'jul_pct': item['jul_pct'],
            'aug_pct': item['aug_pct'],
            'sep_pct': item['sep_pct'],
            'oct_pct': item['oct_pct'],
            'nov_pct': item['nov_pct'],
            'dec_pct': item['dec_pct'],
            'total_pct': item['jan_pct'] + item['feb_pct'] + item['mar_pct'] +
                        item['apr_pct'] + item['may_pct'] + item['jun_pct'] +
                        item['jul_pct'] + item['aug_pct'] + item['sep_pct'] +
                        item['oct_pct'] + item['nov_pct'] + item['dec_pct'],
            'jan_amount': jan_amount,
            'feb_amount': feb_amount,
            'mar_amount': mar_amount,
            'apr_amount': apr_amount,
            'may_amount': may_amount,
            'jun_amount': jun_amount,
            'jul_amount': jul_amount,
            'aug_amount': aug_amount,
            'sep_amount': sep_amount,
            'oct_amount': oct_amount,
            'nov_amount': nov_amount,
            'dec_amount': dec_amount,
            'total_amount': jan_amount + feb_amount + mar_amount + apr_amount +
                           may_amount + jun_amount + jul_amount + aug_amount +
                           sep_amount + oct_amount + nov_amount + dec_amount
        })

    return report_items


@router.post("/generator", response_model=AllocationGeneratorResponse)
def generate_allocation(request: AllocationGeneratorRequest):
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM projects WHERE id = ?", (request.project_id,))
    project = cursor.fetchone()
    if not project:
        conn.close()
        raise HTTPException(status_code=404, detail="Project not found")
    project = dict(project)

    if request.difficulty < 1 or request.difficulty > 10:
        conn.close()
        raise HTTPException(status_code=400, detail="Difficulty must be between 1 and 10")

    if not request.fte_ids:
        conn.close()
        raise HTTPException(status_code=400, detail="At least one FTE must be selected")

    placeholders = ','.join(['?'] * len(request.fte_ids))
    cursor.execute(f"SELECT * FROM ftes WHERE id IN ({placeholders})", request.fte_ids)
    ftes = [dict(row) for row in cursor.fetchall()]

    if len(ftes) != len(request.fte_ids):
        conn.close()
        raise HTTPException(status_code=400, detail="Some FTE IDs are invalid")

    team_ids = list(set([fte['team_id'] for fte in ftes]))
    placeholders = ','.join(['?'] * len(team_ids))
    cursor.execute(f"SELECT * FROM teams WHERE id IN ({placeholders})", team_ids)
    teams = {row['id']: dict(row) for row in cursor.fetchall()}

    cursor.execute("SELECT * FROM roles")
    roles = {row['code']: dict(row) for row in cursor.fetchall()}

    project_start = datetime.strptime(project['start_date'], '%Y-%m-%d')
    project_end = datetime.strptime(project['end_date'], '%Y-%m-%d')
    project_months = []
    current = project_start
    while current <= project_end:
        project_months.append((current.month, current.year))
        if current.month == 12:
            current = datetime(current.year + 1, 1, 1)
        else:
            current = datetime(current.year, current.month + 1, 1)

    months_map = {
        1: 'jan', 2: 'feb', 3: 'mar', 4: 'apr',
        5: 'may', 6: 'jun', 7: 'jul', 8: 'aug',
        9: 'sep', 10: 'oct', 11: 'nov', 12: 'dec'
    }

    is_senior = {}
    for fte in ftes:
        role_code = fte['role']
        if role_code in roles:
            is_senior[fte['id']] = roles[role_code]['senior_coefficient'] >= request.difficulty
        else:
            is_senior[fte['id']] = False

    senior_ftes = [f for f in ftes if is_senior.get(f['id'], False)]
    junior_ftes = [f for f in ftes if not is_senior.get(f['id'], True)]

    total_project_cost = project['total_cost']
    remaining_cost = total_project_cost

    allocations = []

    if senior_ftes:
        senior_budget = total_project_cost * 0.7
        per_senior = senior_budget / len(senior_ftes) if senior_ftes else 0
        for fte in senior_ftes:
            team = teams.get(fte['team_id'], {})
            allocations.append({
                'fte': fte,
                'budget': per_senior,
                'priority': 'senior'
            })
            remaining_cost -= per_senior

    if junior_ftes:
        per_junior = remaining_cost / len(junior_ftes) if junior_ftes else 0
        for fte in junior_ftes:
            team = teams.get(fte['team_id'], {})
            allocations.append({
                'fte': fte,
                'budget': per_junior,
                'priority': 'junior'
            })

    generated_items = []
    total_allocated_cost = 0

    for allocation in allocations:
        fte = allocation['fte']
        team = teams.get(fte['team_id'], {})
        fte_budget = allocation['budget']

        vat = project.get('vat', 0) or 0
        role_code = fte['role']
        senior_coeff = roles.get(role_code, {}).get('senior_coefficient', 5) if role_code in roles else 5

        monthly_rates = []
        for month, year in project_months:
            rate_field = f'unit_rate_{months_map[month]}'
            rate = team.get(rate_field) or team.get('unit_rate', 0) or 0
            monthly_rates.append((month, year, rate))

        month_count = len(monthly_rates)
        if month_count == 0:
            month_count = 1

        per_month_budget = fte_budget / month_count

        pct_per_month = {}
        amount_per_month = {}
        total_pct = 0
        total_amount = 0

        for month, year, rate in monthly_rates:
            month_key = months_map[month]
            monthly_amount = per_month_budget / (rate * (1 + vat / 100)) if rate > 0 else 0
            monthly_pct = min(monthly_amount, 1.0)

            if role_code.upper() in ['SCRUM MASTER', 'SM'] and total_pct + monthly_pct > 0.5:
                monthly_pct = max(0.5 - total_pct, 0)

            pct_per_month[month_key] = round(monthly_pct, 2)
            amount_per_month[month_key] = round(monthly_pct * rate * (1 + vat / 100), 2)
            total_pct += monthly_pct
            total_amount += amount_per_month[month_key]

        generated_items.append({
            'fte_id': fte['id'],
            'fte_name': fte['name'],
            'staff_id': fte['staff_id'],
            'team_id': fte['team_id'],
            'team_name': team.get('name', ''),
            'role': fte['role'],
            'senior_coefficient': senior_coeff,
            'project_id': project['id'],
            'project_name': project['name'],
            'bp': project['bp'],
            'year': project_start.year,
            'jan_pct': pct_per_month.get('jan', 0),
            'feb_pct': pct_per_month.get('feb', 0),
            'mar_pct': pct_per_month.get('mar', 0),
            'apr_pct': pct_per_month.get('apr', 0),
            'may_pct': pct_per_month.get('may', 0),
            'jun_pct': pct_per_month.get('jun', 0),
            'jul_pct': pct_per_month.get('jul', 0),
            'aug_pct': pct_per_month.get('aug', 0),
            'sep_pct': pct_per_month.get('sep', 0),
            'oct_pct': pct_per_month.get('oct', 0),
            'nov_pct': pct_per_month.get('nov', 0),
            'dec_pct': pct_per_month.get('dec', 0),
            'total_pct': round(total_pct, 2),
            'jan_amount': amount_per_month.get('jan', 0),
            'feb_amount': amount_per_month.get('feb', 0),
            'mar_amount': amount_per_month.get('mar', 0),
            'apr_amount': amount_per_month.get('apr', 0),
            'may_amount': amount_per_month.get('may', 0),
            'jun_amount': amount_per_month.get('jun', 0),
            'jul_amount': amount_per_month.get('jul', 0),
            'aug_amount': amount_per_month.get('aug', 0),
            'sep_amount': amount_per_month.get('sep', 0),
            'oct_amount': amount_per_month.get('oct', 0),
            'nov_amount': amount_per_month.get('nov', 0),
            'dec_amount': amount_per_month.get('dec', 0),
            'total_amount': round(total_amount, 2)
        })
        total_allocated_cost += total_amount

    conn.close()

    return {
        'project_name': project['name'],
        'project_bp': project['bp'],
        'project_start': project['start_date'],
        'project_end': project['end_date'],
        'project_total_cost': project['total_cost'],
        'total_allocation_cost': round(total_allocated_cost, 2),
        'items': generated_items
    }