from sqlalchemy import Column, Integer, String, Float, Text, DateTime, JSON
from datetime import datetime
from .database import Base

class Case(Base):
    __tablename__ = "cases"
    id = Column(Integer, primary_key=True, index=True)
    reference = Column(String, unique=True, index=True)
    claimant_name = Column(String, index=True)
    matter_type = Column(String, default="LOE")
    attorney = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="Open")

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, index=True)
    filename = Column(String)
    document_type = Column(String, default="IP Report")
    extracted_text = Column(Text)
    extracted_json = Column(JSON, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

class LearningRecord(Base):
    __tablename__ = "learning_records"
    id = Column(Integer, primary_key=True, index=True)
    source_type = Column(String)  # IP_REPORT, LOE_EXCEL, LOS_MODEL, ACTUARIAL_REPORT, USER_CORRECTION
    title = Column(String)
    summary = Column(Text)
    structured_patterns = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Calculation(Base):
    __tablename__ = "calculations"
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, index=True)
    calculation_type = Column(String) # LOE or LOS
    inputs = Column(JSON)
    results = Column(JSON)
    earnings_description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, index=True)
    report_type = Column(String)
    word_path = Column(String)
    pdf_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
