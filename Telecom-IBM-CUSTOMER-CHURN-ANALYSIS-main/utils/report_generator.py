"""
report_generator.py
====================
Builds downloadable prediction reports (CSV, TXT, and PDF) summarizing a
single customer's churn risk assessment.
"""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any

import pandas as pd

from utils.prediction import PredictionResult


def _report_rows(raw: dict[str, Any], result: PredictionResult,
                  risk_factors: list[str], protective_factors: list[str],
                  recommendations: list[str]) -> dict[str, Any]:
    row = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Selected Model": result.selected_model,
        "Predicted Class": "Churn" if result.predicted_class == 1 else "No Churn",
        "Churn Probability (%)": round(result.display_probability * 100, 2),
        "Risk Level": result.risk_level,
    }
    for p in result.per_model:
        row[f"{p.model_name} Probability (%)"] = round(p.probability * 100, 2)
    row["Model Consensus"] = f"{result.consensus_votes_churn}/{result.consensus_total} models predict churn"
    row["Risk Factors"] = "; ".join(risk_factors) if risk_factors else "None identified"
    row["Protective Factors"] = "; ".join(protective_factors) if protective_factors else "None identified"
    row["Recommendations"] = "; ".join(recommendations)
    row.update({f"Input: {k}": v for k, v in raw.items()})
    return row


def build_csv_report(raw, result, risk_factors, protective_factors, recommendations) -> bytes:
    row = _report_rows(raw, result, risk_factors, protective_factors, recommendations)
    df = pd.DataFrame([row])
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


def build_txt_report(raw, result, risk_factors, protective_factors, recommendations) -> bytes:
    lines = []
    lines.append("TELCO CHURN INTELLIGENCE PLATFORM")
    lines.append("Customer Risk Assessment Report")
    lines.append("=" * 50)
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")
    lines.append(f"Selected Model : {result.selected_model}")
    lines.append(f"Prediction     : {'Churn' if result.predicted_class == 1 else 'No Churn'}")
    lines.append(f"Churn Probability : {result.display_probability * 100:.1f}%")
    lines.append(f"Risk Level     : {result.risk_level}")
    lines.append("")
    lines.append("MODEL PREDICTIONS")
    lines.append("-" * 50)
    for p in result.per_model:
        lines.append(f"  {p.model_name:<22}: {p.probability * 100:5.1f}%  ({'Churn' if p.predicted_class else 'No Churn'})")
    lines.append(f"  Consensus: {result.consensus_votes_churn}/{result.consensus_total} models predict CHURN")
    lines.append("")
    lines.append("RISK FACTORS")
    lines.append("-" * 50)
    for f in (risk_factors or ["None identified"]):
        lines.append(f"  - {f}")
    lines.append("")
    lines.append("PROTECTIVE FACTORS")
    lines.append("-" * 50)
    for f in (protective_factors or ["None identified"]):
        lines.append(f"  - {f}")
    lines.append("")
    lines.append("RECOMMENDED RETENTION ACTIONS")
    lines.append("-" * 50)
    for r in recommendations:
        lines.append(f"  - {r}")
    lines.append("")
    lines.append("CUSTOMER ATTRIBUTES")
    lines.append("-" * 50)
    for k, v in raw.items():
        lines.append(f"  {k}: {v}")
    return "\n".join(lines).encode("utf-8")


def build_pdf_report(raw, result, risk_factors, protective_factors, recommendations) -> bytes | None:
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
        )
    except ImportError:
        return None

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], textColor=colors.HexColor("#4F46E5"))
    heading_style = ParagraphStyle("HeadingCustom", parent=styles["Heading2"], textColor=colors.HexColor("#7C3AED"))
    body = styles["BodyText"]

    story = [
        Paragraph("Telco Churn Intelligence Platform", title_style),
        Paragraph("Customer Risk Assessment", styles["Heading3"]),
        Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", body),
        Spacer(1, 12),
        Paragraph("Prediction Summary", heading_style),
        Table(
            [
                ["Selected Model", result.selected_model],
                ["Prediction", "Churn" if result.predicted_class == 1 else "No Churn"],
                ["Churn Probability", f"{result.display_probability * 100:.1f}%"],
                ["Risk Level", result.risk_level],
                ["Model Consensus", f"{result.consensus_votes_churn}/{result.consensus_total} models predict churn"],
            ],
            colWidths=[6 * cm, 9 * cm],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F8FAFC")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]),
        ),
        Spacer(1, 14),
        Paragraph("Risk Factors", heading_style),
        Paragraph("<br/>".join(f"&bull; {r}" for r in (risk_factors or ["None identified"])), body),
        Spacer(1, 10),
        Paragraph("Protective Factors", heading_style),
        Paragraph("<br/>".join(f"&bull; {r}" for r in (protective_factors or ["None identified"])), body),
        Spacer(1, 10),
        Paragraph("Recommended Retention Actions", heading_style),
        Paragraph("<br/>".join(f"&bull; {r}" for r in recommendations), body),
        Spacer(1, 10),
        Paragraph("Customer Attributes", heading_style),
        Table(
            [[str(k), str(v)] for k, v in raw.items()],
            colWidths=[6 * cm, 9 * cm],
            style=TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]),
        ),
    ]

    doc.build(story)
    return buf.getvalue()
