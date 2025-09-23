from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

from backend.core.config import settings

engine = create_engine(url=settings.DB_URL)

local_session = sessionmaker(autocommit = False, autoflush = False, bind=engine)

def get_db():
    db= local_session()
    try:
        yield db
    finally:
        db.close()