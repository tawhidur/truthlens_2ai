from __future__ import annotations

import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.schemas import AnalysisReport, VERDICT_LABELS


def generate_pdf_report(report: AnalysisReport) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=22,
        spaceAfter=12,
        textColor=colors.HexColor("#2563EB"),
    )
    story.append(Paragraph("TruthLens AI — Authenticity Report", title_style))
    story.append(Paragraph(f"Verification ID: {report.verificationId}", styles["Normal"]))
    story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles["Normal"]))
    story.append(Spacer(1, 0.3 * inch))

    story.append(Paragraph("Executive Summary", styles["Heading2"]))
    verdict_label = VERDICT_LABELS.get(report.verdict, str(report.verdict.value))
    story.append(Paragraph(f"<b>Verdict:</b> {verdict_label}", styles["Normal"]))
    story.append(Paragraph(f"<b>Confidence:</b> {report.scores.confidence}%", styles["Normal"]))
    story.append(Paragraph(f"<b>File:</b> {report.fileName}", styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Probability Scores", styles["Heading2"]))
    score_data = [
        ["Metric", "Score"],
        ["AI Generated", f"{report.scores.aiProbability}%"],
        ["Manipulation", f"{report.scores.manipulationProbability}%"],
        ["Deepfake", f"{report.scores.deepfakeProbability}%"],
        ["Authenticity", f"{report.scores.authenticityScore}%"],
    ]
    table = Table(score_data, colWidths=[3 * inch, 2 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Explanation", styles["Heading2"]))
    story.append(Paragraph(report.explanation, styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Evidence Findings", styles["Heading2"]))
    for item in report.evidence:
        story.append(Paragraph(f"<b>{item.title}</b> [{item.category}]", styles["Normal"]))
        story.append(Paragraph(item.description, styles["Normal"]))
        story.append(Spacer(1, 0.1 * inch))

    story.append(Spacer(1, 0.3 * inch))
    story.append(
        Paragraph(
            "<i>AI-generated content detection is probabilistic. Results are based on "
            "forensic indicators and machine learning models and should be used as "
            "supporting evidence rather than definitive proof.</i>",
            styles["Normal"],
        )
    )

    doc.build(story)
    return buffer.getvalue()
