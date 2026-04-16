from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.team import router as team_router
from app.api.fte import router as fte_router
from app.api.project import router as project_router
from app.api.pioneer import router as pioneer_router
from app.api.role import router as role_router
from app.db.database import init_db

app = FastAPI(title="ResourcePlanner API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(team_router)
app.include_router(fte_router)
app.include_router(project_router)
app.include_router(pioneer_router)
app.include_router(role_router)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/")
def root():
    return {"message": "ResourcePlanner API"}
