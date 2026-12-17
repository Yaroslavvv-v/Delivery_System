import os
from uuid import uuid4
import pytest
from dotenv import load_dotenv

load_dotenv()
os.environ["TESTING"] = "1"
os.environ.setdefault("TEST_DATABASE_URL", "sqlite://")
from database.connection import engine
from models import Base


@pytest.fixture(scope="session", autouse=True)
def isolated_schema():
    schema = "test_" + uuid4().hex
    if engine.dialect.name == "postgresql":
        with engine.begin() as db:
            db.exec_driver_sql(f"CREATE SCHEMA {schema}")
        engine.update_execution_options(schema_translate_map={None: schema})
    elif str(engine.url) != "sqlite://":
        raise RuntimeError("Используйте PostgreSQL или SQLite в памяти")
    try:
        Base.metadata.create_all(engine)
        yield
    finally:
        if engine.dialect.name == "postgresql":
            with engine.begin() as db:
                db.exec_driver_sql(f"DROP SCHEMA {schema} CASCADE")
        engine.dispose()


@pytest.fixture(autouse=True)
def clean():
    with engine.begin() as db:
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(table.delete())
