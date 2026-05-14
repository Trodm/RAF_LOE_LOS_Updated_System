from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pathlib import Path
import shutil

from .database import Base, engine, get_db
from . import models, schemas
from .config import settings
from .services.extraction import read_document, extract_ip_fields, extract_excel_learning_patterns
from .services.calculations import calculate_loe, calculate_los
from .services.narratives import generate_earnings_description
from .services.reports import create_word_report, create_pdf_report

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"system": settings.app_name, "status": "running", "modules": ["IP Report Reader", "AI Learning", "LOE", "LOS", "Word/PDF Reports"]}

@app.post("/cases")
def create_case(payload: schemas.CaseCreate, db: Session = Depends(get_db)):
    case = models.Case(**payload.model_dump())
    db.add(case); db.commit(); db.refresh(case)
    return case

@app.get("/cases")
def list_cases(db: Session = Depends(get_db)):
    return db.query(models.Case).order_by(models.Case.id.desc()).all()

@app.post("/documents/upload/{case_id}")
def upload_document(case_id: int, document_type: str = "IP Report", file: UploadFile = File(...), db: Session = Depends(get_db)):
    case = db.query(models.Case).get(case_id)
    if not case: raise HTTPException(404, "Case not found")
    path = settings.upload_dir / file.filename
    with path.open("wb") as f: shutil.copyfileobj(file.file, f)
    text = read_document(path)
    extracted = extract_ip_fields(text) if "IP" in document_type.upper() else {"document_summary": text[:1500]}
    doc = models.Document(case_id=case_id, filename=file.filename, document_type=document_type, extracted_text=text, extracted_json=extracted)
    db.add(doc); db.commit(); db.refresh(doc)
    if "IP" in document_type.upper():
        lr = models.LearningRecord(source_type="IP_REPORT", title=file.filename, summary=text[:2000], structured_patterns=extracted)
        db.add(lr); db.commit()
    return {"document_id": doc.id, "filename": file.filename, "extracted_fields": extracted}

@app.post("/learning/upload-loe-excel")
def upload_loe_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    path = settings.upload_dir / file.filename
    with path.open("wb") as f: shutil.copyfileobj(file.file, f)
    text = read_document(path)
    patterns = extract_excel_learning_patterns(text)
    lr = models.LearningRecord(source_type="LOE_EXCEL", title=file.filename, summary=text[:3000], structured_patterns=patterns)
    db.add(lr); db.commit(); db.refresh(lr)
    return {"learning_record_id": lr.id, "message": "LOE Excel calculation model ingested for learning", "patterns": patterns}

@app.get("/learning/records")
def learning_records(db: Session = Depends(get_db)):
    return db.query(models.LearningRecord).order_by(models.LearningRecord.id.desc()).all()

@app.post("/earnings-description/{case_id}")
def earnings_description(case_id: int, db: Session = Depends(get_db)):
    doc = db.query(models.Document).filter(models.Document.case_id == case_id).order_by(models.Document.id.desc()).first()
    extracted = doc.extracted_json if doc else {}
    narrative = generate_earnings_description(extracted or {})
    return {"case_id": case_id, "earnings_description": narrative}

@app.post("/calculate/loe")
def loe(payload: schemas.LOEInputs, db: Session = Depends(get_db)):
    case = db.query(models.Case).get(payload.case_id)
    if not case: raise HTTPException(404, "Case not found")
    doc = db.query(models.Document).filter(models.Document.case_id == payload.case_id).order_by(models.Document.id.desc()).first()
    extracted = doc.extracted_json if doc else {}
    narrative = generate_earnings_description(extracted or {}, "LOE")
    results = calculate_loe(payload)
    calc = models.Calculation(case_id=payload.case_id, calculation_type="LOE", inputs=payload.model_dump(), results=results, earnings_description=narrative)
    db.add(calc); db.commit(); db.refresh(calc)
    return {"calculation_id": calc.id, "earnings_description": narrative, "results": results}

@app.post("/calculate/los")
def los(payload: schemas.LOSInputs, db: Session = Depends(get_db)):
    case = db.query(models.Case).get(payload.case_id)
    if not case: raise HTTPException(404, "Case not found")
    doc = db.query(models.Document).filter(models.Document.case_id == payload.case_id).order_by(models.Document.id.desc()).first()
    extracted = doc.extracted_json if doc else {}
    narrative = generate_earnings_description(extracted or {}, "LOS")
    results = calculate_los(payload)
    calc = models.Calculation(case_id=payload.case_id, calculation_type="LOS", inputs=payload.model_dump(), results=results, earnings_description=narrative)
    db.add(calc); db.commit(); db.refresh(calc)
    return {"calculation_id": calc.id, "earnings_description": narrative, "results": results}

@app.post("/reports/generate")
def generate_report(payload: schemas.ReportRequest, db: Session = Depends(get_db)):
    case = db.query(models.Case).get(payload.case_id)
    calc = db.query(models.Calculation).get(payload.calculation_id)
    if not case or not calc: raise HTTPException(404, "Case or calculation not found")
    word = create_word_report(case, calc, payload.report_type.upper())
    pdf = create_pdf_report(case, calc, payload.report_type.upper())
    report = models.Report(case_id=case.id, report_type=payload.report_type.upper(), word_path=str(word), pdf_path=str(pdf))
    db.add(report); db.commit(); db.refresh(report)
    return {"report_id": report.id, "word_download": f"/download/{word.name}", "pdf_download": f"/download/{pdf.name}"}

@app.get("/download/{filename}")
def download(filename: str):
    path = settings.generated_dir / filename
    if not path.exists(): raise HTTPException(404, "File not found")
    return FileResponse(path, filename=filename)
