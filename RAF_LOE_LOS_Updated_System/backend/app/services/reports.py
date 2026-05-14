from pathlib import Path
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from ..config import settings
from .narratives import actuarial_opinion


def create_word_report(case, calc, report_type: str) -> Path:
    doc = Document()
    doc.add_heading(f"Actuarial {report_type} Report", 0)
    doc.add_paragraph(f"Reference: {case.reference}")
    doc.add_paragraph(f"Claimant / Matter: {case.claimant_name}")
    doc.add_paragraph(f"Attorney: {case.attorney or ''}")
    doc.add_heading("Documents and Information Considered", level=1)
    doc.add_paragraph("Industrial Psychologist report, extracted earnings information, user inputs, and calculation assumptions captured in the system.")
    doc.add_heading("Earnings Description", level=1)
    doc.add_paragraph(calc.earnings_description or "No earnings description available.")
    doc.add_heading("Actuarial Calculation Results", level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Item"
    table.rows[0].cells[1].text = "Value"
    def add_row(k,v):
        row = table.add_row().cells; row[0].text = str(k); row[1].text = str(v)
    if report_type == "LOE":
        for k in ["past_gross_loss","future_gross_loss","past_net_loss","future_net_loss","total_net_loss"]:
            add_row(k.replace("_"," ").title(), f"{calc.results.get(k,0):,.2f}")
        total = calc.results.get("total_net_loss", 0)
    else:
        for b in calc.results.get("beneficiaries", []):
            add_row(f"{b['beneficiary']} ({b['relationship']})", f"{b['net_loss']:,.2f}")
        add_row("Total Net Loss", f"{calc.results.get('total_net_loss',0):,.2f}")
        total = calc.results.get("total_net_loss", 0)
    doc.add_heading("Actuarial Opinion", level=1)
    doc.add_paragraph(actuarial_opinion(report_type, total))
    out = settings.generated_dir / f"{case.reference}_{report_type}_Actuarial_Report.docx"
    doc.save(out)
    return out


def create_pdf_report(case, calc, report_type: str) -> Path:
    out = settings.generated_dir / f"{case.reference}_{report_type}_Actuarial_Report.pdf"
    styles = getSampleStyleSheet()
    story = [Paragraph(f"Actuarial {report_type} Report", styles['Title']), Spacer(1, 12)]
    for line in [f"Reference: {case.reference}", f"Claimant / Matter: {case.claimant_name}", f"Attorney: {case.attorney or ''}"]:
        story.append(Paragraph(line, styles['Normal']))
    story += [Spacer(1,12), Paragraph("Earnings Description", styles['Heading1']), Paragraph((calc.earnings_description or "No earnings description available.").replace('\n','<br/>'), styles['BodyText']), Spacer(1,12)]
    data = [["Item", "Value"]]
    if report_type == "LOE":
        for k in ["past_gross_loss","future_gross_loss","past_net_loss","future_net_loss","total_net_loss"]:
            data.append([k.replace("_"," ").title(), f"{calc.results.get(k,0):,.2f}"])
        total = calc.results.get("total_net_loss", 0)
    else:
        for b in calc.results.get("beneficiaries", []):
            data.append([f"{b['beneficiary']} ({b['relationship']})", f"{b['net_loss']:,.2f}"])
        data.append(["Total Net Loss", f"{calc.results.get('total_net_loss',0):,.2f}"])
        total = calc.results.get("total_net_loss", 0)
    tbl = Table(data, colWidths=[250,150]); tbl.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.5,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.lightgrey)]))
    story += [Paragraph("Calculation Results", styles['Heading1']), tbl, Spacer(1,12), Paragraph("Actuarial Opinion", styles['Heading1']), Paragraph(actuarial_opinion(report_type,total), styles['BodyText'])]
    SimpleDocTemplate(str(out), pagesize=A4).build(story)
    return out
