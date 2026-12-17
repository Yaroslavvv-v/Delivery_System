import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

database_url = TEST_DATABASE_URL if os.getenv("TESTING") == "1" else DATABASE_URL

if not database_url:
    raise ValueError("Не задан URL базы данных в файле .env")

engine = create_engine(database_url)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    bind=engine
)

def init_db():
    from models import Base
    Base.metadata.create_all(engine)
