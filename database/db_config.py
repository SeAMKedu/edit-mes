from typing import Annotated

from fastapi import Depends
from sqlmodel import create_engine, Session, SQLModel

from config import config


# Engine holds connections to the database.
engine = create_engine(
    url=config.database.url,
    connect_args=config.database.connect_args,
)


def create_db_and_tables():
    """Create database tables for all models."""
    SQLModel.metadata.create_all(bind=engine)


def get_session():
    """Get a new session for each request."""
    with Session(bind=engine) as session:
        yield session


# Create an Annotated dependency to simplify the code.
SessionDep = Annotated[Session, Depends(get_session)]
