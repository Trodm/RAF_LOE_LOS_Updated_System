from pathlib import Path
import re, json

try:
    import pdfplumber
except Exception:
    pdfplumber = None
try:
    from docx import Document as DocxDocument
except Exception:
    DocxDocument = None
try:
    import pandas as pd
except Exception:
    pd = None

KEYWORDS = {
    "retirement_age": r"retire(?:ment)?\s*(?:age)?\D*(\d{2})",
    "annual_income": r"(?:annual|per annum|p\.a\.)\D{0,20}([0-9][0-9,\s\.]+)",
    "monthly_income": r"(?:monthly|per month)\D{0,20}([0-9][0-9,\s\.]+)",
}

def read_document(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf" and pdfplumber:
        text_parts = []
        with pdfplumber.open(path) as pdf:
            for p in pdf.pages:
                text_parts.append(p.extract_text() or "")
        return "\n".join(text_parts)
    if suffix in [".docx", ".docm"] and DocxDocument:
        doc = DocxDocument(path)
        return "\n".join([p.text for p in doc.paragraphs] + [" | ".join(c.text for c in row.cells) for t in doc.tables for row in t.rows])
    if suffix in [".xlsx", ".xlsm", ".xls"] and pd:
        sheets = pd.read_excel(path, sheet_name=None, header=None)
        return "\n".join([f"SHEET: {name}\n" + df.fillna("").astype(str).to_string(index=False) for name, df in sheets.items()])
    return path.read_text(errors="ignore")

def money_to_float(value: str) -> float:
    cleaned = re.sub(r"[^0-9.]", "", value or "")
    try:
        return float(cleaned)
    except Exception:
        return 0.0

def extract_ip_fields(text: str) -> dict:
    low = text.lower()
    fields = {
        "document_summary": text[:1200],
        "retirement_age": None,
        "annual_income_detected": None,
        "monthly_income_detected": None,
        "education_mentions": [],
        "employment_mentions": [],
        "pre_morbid_mentions": [],
        "post_morbid_mentions": [],
        "contingency_mentions": [],
    }
    for key, pattern in KEYWORDS.items():
        m = re.search(pattern, low, re.I)
        if m:
            fields[key if key != "annual_income" else "annual_income_detected"] = money_to_float(m.group(1)) if "income" in key else int(m.group(1))
    for line in text.splitlines():
        l = line.strip()
        ll = l.lower()
        if not l: continue
        if any(k in ll for k in ["education", "school", "qualification", "grade", "matric"]): fields["education_mentions"].append(l[:300])
        if any(k in ll for k in ["employment", "employed", "occupation", "work", "career"]): fields["employment_mentions"].append(l[:300])
        if "pre-morbid" in ll or "premorbid" in ll: fields["pre_morbid_mentions"].append(l[:300])
        if "post-morbid" in ll or "postmorbid" in ll: fields["post_morbid_mentions"].append(l[:300])
        if "contingenc" in ll: fields["contingency_mentions"].append(l[:300])
    for k in ["education_mentions","employment_mentions","pre_morbid_mentions","post_morbid_mentions","contingency_mentions"]:
        fields[k] = fields[k][:10]
    return fields

def extract_excel_learning_patterns(text: str) -> dict:
    patterns = {
        "sheets_or_sections": re.findall(r"SHEET:\s*(.+)", text),
        "mentions_tax": "tax" in text.lower(),
        "mentions_cap": "cap" in text.lower() or "raf" in text.lower(),
        "mentions_cpi": "cpi" in text.lower() or "inflation" in text.lower(),
        "mentions_contingency": "conting" in text.lower(),
        "sample": text[:2000]
    }
    return patterns
