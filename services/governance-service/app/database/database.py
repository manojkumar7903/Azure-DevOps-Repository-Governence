from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import get_settings

settings = get_settings()
try:
    engine = create_engine(settings.database_url, connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})
    with engine.connect():
        pass
except Exception:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})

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
        },
        "findings": {
            "rule_name": "VARCHAR NOT NULL DEFAULT ''",
            "repository_name": "VARCHAR NOT NULL DEFAULT ''",
            "status": "VARCHAR NOT NULL DEFAULT 'NEEDS_REVIEW'",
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
