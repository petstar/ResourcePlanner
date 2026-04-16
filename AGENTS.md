# ResourcePlanner

## Project Structure

```
ResourcePlanner/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/              # API routes (team.py, fte.py, project.py, pioneer.py, role.py)
│   │   ├── db/               # Database connection (LiteSQL)
│   │   ├── schemas/          # Pydantic models (team.py, fte.py, project.py, pioneer.py, role.py)
│   │   └── main.py           # FastAPI app entry
│   └── requirements.txt
├── frontend/                  # Vue3 + Element Plus frontend
│   ├── src/
│   │   ├── api/              # Axios API clients (team.js, fte.js, project.js, pioneer.js, role.js)
│   │   ├── router/           # Vue Router config
│   │   ├── views/            # Page components
│   │   │   ├── team/         # Team management page
│   │   │   ├── fte/          # FTE management page
│   │   │   ├── project/     # Project management page
│   │   │   ├── pioneer/      # Pioneer management page
│   │   │   ├── role/         # Role management page
│   │   │   ├── generator/    # Allocation Generator page
│   │   │   └── report/       # Report pages (FTE/Team Pioneer Reports)
│   │   ├── App.vue           # Root component with sidebar
│   │   └── main.js           # Vue app entry
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── data/                      # SQLite database file
└── AGENTS.md
```

## Running the Project

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Note:** If table schema changes are made, delete the database file at `backend/data/resource_planner.db` to reinitialize.

## API Endpoints

### Teams

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/teams/ | List all teams |
| GET | /api/teams/{id} | Get team by ID |
| GET | /api/teams/by-year/{year} | Get teams by year |
| POST | /api/teams/ | Create new team |
| PUT | /api/teams/{id} | Update team |
| DELETE | /api/teams/{id} | Delete team |

### FTEs

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/ftes/ | List all FTEs |
| GET | /api/ftes/{id} | Get FTE by ID |
| POST | /api/ftes/ | Create new FTE |
| PUT | /api/ftes/{id} | Update FTE |
| DELETE | /api/ftes/{id} | Delete FTE |

### Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/projects/ | List all projects |
| GET | /api/projects/{id} | Get project by ID |
| POST | /api/projects/ | Create new project |
| PUT | /api/projects/{id} | Update project |
| DELETE | /api/projects/{id} | Delete project |

### Pioneers

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/pioneers/ | List all pioneers |
| GET | /api/pioneers/{id} | Get pioneer by ID |
| GET | /api/pioneers/by-fte/{fte_id} | Get pioneers by FTE |
| GET | /api/pioneers/by-team/{team_id} | Get pioneers by team |
| GET | /api/pioneers/by-project/{project_id} | Get pioneers by project |
| GET | /api/pioneers/report/fte/{fte_id} | Get FTE Pioneer Report |
| GET | /api/pioneers/report/team/{team_id} | Get Team Pioneer Report |
| POST | /api/pioneers/ | Create new pioneer |
| POST | /api/pioneers/upsert | Insert or update pioneer (for same FTE+Project+Year) |
| POST | /api/pioneers/generator | Generate allocation based on project, difficulty and FTE members |
| PUT | /api/pioneers/{id} | Update pioneer |
| DELETE | /api/pioneers/{id} | Delete pioneer |

### Roles

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/roles/ | List all roles |
| GET | /api/roles/{id} | Get role by ID |
| POST | /api/roles/ | Create new role |
| PUT | /api/roles/{id} | Update role |
| DELETE | /api/roles/{id} | Delete role |

## Data Models

### Team

- **name**: Team name
- **description**: Optional description
- **service_code**: Unique service identifier (unique with year)
- **unit_rate**: USD per HCM (base rate)
- **unit_rate_jan ~ unit_rate_dec**: Monthly unit rates (optional)
- **factor**: Working hours per month (default 144, supports decimal like 139.5)
- **country**: Country/Zone code
- **vat**: VAT percentage
- **year**: Fiscal year

### FTE

- **name**: FTE name
- **staff_id**: Unique staff identifier
- **country**: Country/Zone code
- **team_id**: Foreign key to Team
- **role**: Job role (e.g., Engineer, Architect)
- **service_code**: Service identifier

### Project

- **name**: Project name (unique)
- **description**: Optional description
- **start_date**: Project start date (YYYY-MM-DD)
- **end_date**: Project end date (YYYY-MM-DD)
- **bp**: Billable Product identifier
- **clarity_id**: Clarity system ID (optional)
- **status**: Project status (Active, Inactive, Completed)
- **total_hcm**: Total HCM
- **total_cost**: Total cost (USD)
- **market**: Market identifier
- **country**: Country/Zone code
- **vat**: VAT percentage

### Pioneer

- **fte_id**: Foreign key to FTE
- **team_id**: Foreign key to Team
- **project_id**: Foreign key to Project
- **year**: Fiscal year
- **jan_pct ~ dec_pct**: Monthly allocation percentage (0.00-1.00)
- **remark**: Optional remark (max 100 chars)

### Role

- **name**: Role name (e.g., Engineer, Architect)
- **code**: Unique role code (e.g., ENG, ARCH)
- **description**: Optional description
- **is_engineering**: Boolean indicating if it's an engineering role
- **senior_coefficient**: Senior coefficient (1-10) for allocation priority

## Frontend Pages

| Route | Page | Description |
|-------|------|-------------|
| / | Home | Notification placeholder |
| /teams | Team Management | Manage teams with yearly/monthly rates |
| /ftes | FTE Management | Manage FTEs with Staff ID |
| /projects | Project Management | Manage projects |
| /pioneers | Pioneer Management | Manage FTE allocation records |
| /roles | Role Management | Manage roles with senior coefficients |
| /generator | Allocation Generator | Auto-generate pioneer allocations |
| /reports/fte-pioneer | FTE Pioneer Report | Individual FTE allocation report |
| /reports/team-pioneer | Team Pioneer Report | Team-based allocation report |

## Key Domain Concepts

- **FTE**: Full Time Employee
- **HCM**: Head Count Month (1 FTE × 1 month workload, cost metric)
- **Unit Rate**: USD per HCM, varies by team
- **Factor**: Working hours per month (default 144), hourly rate = Unit Rate / Factor
- **VAT**: Based on project market (country), not team location
- **BP**: Billable Product (funding source)
- **Pioneer**: Planning system for FTE allocation across BPs
- **Clarity**: Time tracking system linked to BPs

## Fiscal Year

Dec 1 to Nov 30 of the following year.

## Project Phases

1. Team/project allocation planning with Pioneer integration
2. Clarity time tracking and cost monitoring
3. Project complexity calculator

## Bug Fixes & Improvements

### UI Fixes

1. **Team Dialog Month Grid Layout**: Fixed overflow issue when displaying 12 monthly unit rates in the create/edit dialog. Changed from 6-column to 4-column grid layout with smaller input controls.

2. **Team Table Monthly Rates**: Team management table now displays all 12 monthly unit rates (Jan-Dec) as separate columns instead of just a single base rate and a "Has Monthly Rates" flag.

3. **Pioneer Dialog Month Grid Layout**: Same 4-column grid layout fix applied to Pioneer management dialog for monthly allocation percentages.

4. **Pioneer Report Monthly Summary**: Fixed monthly summary in FTE and Team Pioneer Reports to display horizontally (same column structure as main table) for easy comparison:
   - Two summary rows: Allocation (%) and Amount (金额)
   - Columns align with main table: Jan, Feb, Mar...Dec, Total
   - Warning highlighting for months where total allocation != 1.00 (100%)
   - Amount = monthly allocation % × monthly unit rate of FTE's team (uses team-specific monthly rates if defined, falls back to base rate)

5. **Pioneer Management Cascading Dropdowns**: FTE and Team dropdowns are now cascaded:
   - Selecting an FTE automatically sets the Team to the FTE's associated team
   - Selecting a Team filters the FTE dropdown to only show FTEs belonging to that team (and clears selection if current FTE doesn't belong)

6. **Dialog Close Behavior**: All create/edit dialogs (Team, FTE, Project, Pioneer, Role) now only close when clicking the Cancel button, preventing accidental data loss from clicking outside the dialog.

7. **Pioneer Uniqueness Constraint**: Same FTE + same Project + same Year can only have one Pioneer record. Database constraint added, and upsert API provided for the Allocation Generator.

8. **Project Resource Allocation Generator**: New feature to auto-generate pioneer allocations:
   - Select project, difficulty coefficient (1-10), and team members
   - Generates pioneer records based on senior coefficient priority
   - Senior FTEs get 70% budget allocation when difficulty >= senior_coefficient
   - Allocation only for project duration months
   - Total FTE costs <= project total cost
   - Scrum Master allocation capped at 50%
   - Generated allocations are editable with real-time total usage calculation
   - Validation prevents saving when total exceeds project total cost