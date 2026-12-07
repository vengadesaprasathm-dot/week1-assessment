"""Run once to create the Task 4 API table in the configured database."""
from .database import Base, engine
from . import models  # noqa: F401

Base.metadata.create_all(bind=engine)
print("Task 4 API tables created.")
