"""
Database connection and session management.
"""
import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from contextlib import contextmanager
from typing import Generator

# Define Base here to avoid circular imports
Base = declarative_base()


def normalize_database_url(database_url: str) -> str:
    """Select the installed psycopg2 driver without changing connection details."""
    for scheme in ("postgresql+psycopg://", "postgresql://"):
        if database_url.startswith(scheme):
            return "postgresql+psycopg2://" + database_url[len(scheme):]
    return database_url


# Database URL - supports PostgreSQL, SQLite for development
DATABASE_URL = normalize_database_url(
    os.getenv("DATABASE_URL", "sqlite:///./beveragebiz.db")
)
if os.getenv("VERCEL") == "1" and DATABASE_URL.startswith("sqlite:"):
    raise RuntimeError("Vercel deployment requires DATABASE_URL to point to persistent PostgreSQL.")

# Create engine
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False,
    )
else:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        echo=False,
    )

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
    if "simulation_runs" in inspect(engine).get_table_names():
        existing_columns = {
            column["name"] for column in inspect(engine).get_columns("simulation_runs")
        }
        with engine.begin() as connection:
            for column_name in ("parameters_snapshot", "scenario_snapshot"):
                if column_name not in existing_columns:
                    connection.execute(
                        text(f"ALTER TABLE simulation_runs ADD COLUMN {column_name} TEXT")
                    )


def get_db() -> Generator[Session, None, None]:
    """Dependency for FastAPI to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """Context manager for database session (for non-FastAPI usage)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()