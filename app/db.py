"""Connexion à la base de données.

L'URL vient d'une variable d'environnement : SQLite en local,
PostgreSQL en staging/production (aucun secret dans le code).
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hotelsync.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Fournit une session par requête (injection de dépendance FastAPI)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
