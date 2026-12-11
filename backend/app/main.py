
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine
from app.routes import auth, residents, vehicles, admin, security


app = FastAPI(
    title="GateWatch API",
    description="AI-Based Apartment Vehicle Monitoring and Security System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(residents.router)
app.include_router(vehicles.router)
app.include_router(admin.router)
app.include_router(security.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to GateWatch API",
        "project": "GateWatch",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "GateWatch Backend"
    }


@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "connected",
            "database": "gatewatch_db",
            "message": "PostgreSQL connection successful"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


@app.get("/api/dashboard/stats")
def dashboard_stats():
    try:
        with engine.connect() as connection:
            residents_count = connection.execute(
                text("""
                    SELECT COUNT(*) FROM residents
                    WHERE verification_status = 'approved'
                """)
            ).scalar()

            vehicles_count = connection.execute(
                text("""
                    SELECT COUNT(*) FROM vehicles
                    WHERE approval_status = 'approved'
                """)
            ).scalar()

            entries_count = connection.execute(
                text("""
                    SELECT COUNT(*) FROM entry_logs
                    WHERE entry_timestamp::date = CURRENT_DATE
                """)
            ).scalar()

            unknown_count = connection.execute(
                text("""
                    SELECT COUNT(*) FROM unknown_vehicles
                    WHERE verification_status = 'pending'
                """)
            ).scalar()

        return {
            "residents": residents_count,
            "vehicles": vehicles_count,
            "today_entries": entries_count,
            "unknown_vehicles": unknown_count
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not load dashboard statistics"
        )
