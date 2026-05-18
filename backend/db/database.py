"""SQLite database setup and models."""
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class ScanRecord(Base):
    __tablename__ = "scan_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    skill_name = Column(String, nullable=False)
    skill_path = Column(String, nullable=False)
    ecosystem = Column(String, nullable=False)
    risk_score = Column(Integer, nullable=False)
    recommendation = Column(String, nullable=False)
    findings_json = Column(Text, default="[]")
    gemini_analysis_json = Column(Text, default="{}")
    files_scanned = Column(Integer, default=0)
    scan_duration_ms = Column(Integer, default=0)
    scanned_at = Column(DateTime, default=datetime.utcnow)


class PostureRecord(Base):
    __tablename__ = "posture_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    grade = Column(String(1), nullable=False)
    score = Column(Integer, nullable=False)
    summary = Column(Text, default="")
    findings_json = Column(Text, default="[]")
    ecosystems_checked = Column(Text, default="[]")
    scanned_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String, nullable=False)  # scan, posture, shield, vault_proxy
    details_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=datetime.utcnow)


class VaultEntry(Base):
    __tablename__ = "vault_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)
    service = Column(String, nullable=False)
    encrypted_key = Column(Text, nullable=False)
    nonce = Column(Text, nullable=False)
    allowed_scopes = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used = Column(DateTime, nullable=True)


def init_db():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Yield a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
