
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import engine, Base
from backend import models
from backend.routers.employees import router as employee_router
from backend.routers.employees import analytics_router


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # Create database tables when the application starts
#     Base.metadata.create_all(bind=engine)

#     yield

from sqlalchemy import text

@asynccontextmanager
async def lifespan(app: FastAPI):
    with engine.connect() as connection:
        result = connection.execute(text("""
            SELECT
                current_database(),
                current_schema(),
                current_setting('search_path'),
                current_user
        """))

        print("RENDER DATABASE:", result.fetchone())

        tables = connection.execute(text("""
            SELECT schemaname, tablename
            FROM pg_tables
            WHERE tablename = 'employees'
        """))

        print("EMPLOYEE TABLES:", tables.fetchall())

    Base.metadata.create_all(bind=engine)

    yield

    # Application shutdown


app = FastAPI(
    title="Employee Management API",
    description="REST API for Employee Management Dashboard",
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Employee Management API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


app.include_router(employee_router)
app.include_router(analytics_router)
