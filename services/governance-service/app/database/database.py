import os
import sys

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import get_settings

settings = get_settings()
try:
    database_url = settings.database_url
    if os.getenv("TEST_DATABASE_URL"):
        database_url = os.environ["TEST_DATABASE_URL"]
    elif "pytest" in sys.modules and database_url.startswith("sqlite"):
        database_url = "sqlite:///:memory:"
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False} if database_url.startswith("sqlite") else {},
    )
    with engine.connect():
        pass
except Exception as exc:
    raise RuntimeError(
        f"Database configuration error: unable to initialize DATABASE_URL={settings.database_url!r}"
    ) from exc

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def migrate_sqlite_schema() -> None:
    if not settings.database_url.startswith("sqlite"):
        return

    migrations = {
        "assessments": {
            "evaluated_rules": "INTEGER NOT NULL DEFAULT 0",
            "passed_rules": "INTEGER NOT NULL DEFAULT 0",
            "failed_rules": "INTEGER NOT NULL DEFAULT 0",
            "rules_requiring_review": "INTEGER NOT NULL DEFAULT 0",
            "provisional": "BOOLEAN NOT NULL DEFAULT 0",
            "rule_config_version": "VARCHAR",
            "applied_weights": "TEXT",
            "rule_contributions": "TEXT",
            "total_applicable_weight": "FLOAT",
            "earned_weight": "FLOAT",
            "methodology": "TEXT",
            "explanation": "TEXT",
        },
        "findings": {
            "rule_name": "VARCHAR NOT NULL DEFAULT ''",
            "repository_name": "VARCHAR NOT NULL DEFAULT ''",
            "status": "VARCHAR NOT NULL DEFAULT 'NEEDS_REVIEW'",
            "weight": "FLOAT",
            "contribution": "FLOAT",
        },
    }

    with engine.begin() as connection:
        for table_name, columns in migrations.items():
            existing = {
                row[1]
                for row in connection.exec_driver_sql(f"PRAGMA table_info('{table_name}')")
            }
            for column_name, column_definition in columns.items():
                if column_name not in existing:
                    connection.exec_driver_sql(
                        f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_definition}"
                    )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
