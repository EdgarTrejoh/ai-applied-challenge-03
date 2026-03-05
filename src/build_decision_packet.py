from __future__ import annotations

from typing import Dict, Any
from datetime import datetime
import os

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def build_decision_packet_pdf(
    payload: Dict[str, Any],
    ai_log: Dict[str, Any],
    output_path: str = "outputs/decision_packet.pdf",
) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(output_path, pagesize=LETTER, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    title = ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=18, leading=22, spaceAfter=12)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=14, spaceBefore=12, spaceAfter=6)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontName="Helvetica", fontSize=10.5, leading=14)

    v = payload["variables"]
    base = payload["decisions"]["base"]
    stress = payload["decisions"]["stress"]
    relief = payload["decisions"]["relief"]

    elements = []
    elements.append(Paragraph("AI Applied Challenge #3 — Decision Co-Pilot (Macro Policy)", title))
    elements.append(Paragraph(f"Fecha de ejecución: {payload['timestamp']} | Último dato: {payload['latest_date']} | Ventana: {payload['window_months']} meses", body))
    elements.append(Spacer(1, 0.15 * inch))

    # Key metrics table
    elements.append(Paragraph("1) Inputs y métricas derivadas", h2))

    table_data = [
        ["Variable", "Actual", "Promedio ventana", "Delta (pp)"],
        ["Inflación YoY (%)", f"{v['inflation']['latest']:.2f}", f"{v['inflation']['avg']:.2f}", f"{v['inflation']['delta_pp']:+.2f}"],
        ["Tasa Banxico (%)", f"{v['banxico_rate']['latest']:.2f}", f"{v['banxico_rate']['avg']:.2f}", f"{v['banxico_rate']['delta_pp']:+.2f}"],
        ["SHF HPI YoY (%)", f"{v['shf_hpi']['latest']:.2f}", f"{v['shf_hpi']['avg']:.2f}", f"{v['shf_hpi']['delta_pp']:+.2f}"],
    ]
    t = Table(table_data, colWidths=[2.1*inch, 1.2*inch, 1.4*inch, 1.1*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12284B")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 10),
        ("GRID", (0,0), (-1,-1), 0.25, colors.grey),
        ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,1), (-1,-1), 10),
        ("BACKGROUND", (0,1), (-1,-1), colors.whitesmoke),
    ]))
    elements.append(t)

    # Decisions summary
    elements.append(Paragraph("2) Motor determinista (reglas + score)", h2))
    elements.append(Paragraph(
        f"<b>Semáforo (reglas):</b> {base['status_rules']} &nbsp;&nbsp; "
        f"<b>Score:</b> {base['score']:.0f} &nbsp;&nbsp; "
        f"<b>Semáforo (score):</b> {base['status_score']} &nbsp;&nbsp; "
        f"<b>Revisión humana recomendada:</b> {base['needs_human_review']}",
        body
    ))

    # Scenarios table
    elements.append(Spacer(1, 0.15 * inch))
    elements.append(Paragraph("3) Escenarios", h2))
    scen_data = [
        ["Escenario", "Semáforo (reglas)", "Score", "Shocks (pp)"],
        ["Base", base["status_rules"], f"{base['score']:.0f}", "—"],
        ["Estrés", stress["status_rules"], f"{stress['score']:.0f}",
         f"inf {stress['shocks_pp']['inflation']:+.2f}, tasa {stress['shocks_pp']['rate']:+.2f}, shf {stress['shocks_pp']['shf']:+.2f}"],
        ["Alivio", relief["status_rules"], f"{relief['score']:.0f}",
         f"inf {relief['shocks_pp']['inflation']:+.2f}, tasa {relief['shocks_pp']['rate']:+.2f}, shf {relief['shocks_pp']['shf']:+.2f}"],
    ]
    t2 = Table(scen_data, colWidths=[1.2*inch, 1.4*inch, 0.8*inch, 3.0*inch])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12284B")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("GRID", (0,0), (-1,-1), 0.25, colors.grey),
        ("BACKGROUND", (0,1), (-1,-1), colors.white),
        ("FONTSIZE", (0,0), (-1,-1), 9.5),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
    ]))
    elements.append(t2)

    # AI sections
    elements.append(Spacer(1, 0.15 * inch))
    elements.append(Paragraph("4) Co-piloto IA (resumen ejecutivo)", h2))
    elements.append(Paragraph(ai_log["final"]["exec_summary"]["text"].replace("\n", "<br/>"), body))

    elements.append(Spacer(1, 0.1 * inch))
    elements.append(Paragraph("5) Escenarios (IA)", h2))
    elements.append(Paragraph(ai_log["final"]["scenarios"]["text"].replace("\n", "<br/>"), body))

    elements.append(Spacer(1, 0.15 * inch))
    elements.append(Paragraph("Nota metodológica", h2))
    elements.append(Paragraph(
        "Este documento apoya decisiones de política (nivel macro) y no constituye recomendación de inversión "
        "ni evaluación crediticia individual. La IA opera bajo restricciones explícitas y supervisión humana.",
        body
    ))

    doc.build(elements)
    return output_path