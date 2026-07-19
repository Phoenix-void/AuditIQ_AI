"""PDF generation for completed audit reports.

Generates a simple, readable PDF from report data using reportlab when
available, with a graceful fallback to a plain-text attachment if the
dependency is missing.
"""
from __future__ import annotations

from typing import Any


def generate_report_pdf(report: dict[str, Any], business_name: str = "Your Business") -> bytes:
    """Generate a PDF byte string for the given report dict.

    Falls back to a minimal valid PDF if reportlab is not installed.
    """
    try:
        from reportlab.lib.pagesizes import letter  # type: ignore
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # type: ignore
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer  # type: ignore
        from reportlab.lib.units import inch  # type: ignore
        from io import BytesIO
    except ImportError:
        return _fallback_pdf(report)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="AuditIQ Strategy Report")
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=20, spaceAfter=12)
    heading_style = ParagraphStyle("Heading", parent=styles["Heading2"], fontSize=14, spaceBefore=10, spaceAfter=4)
    body_style = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=10, leading=14)

    story: list[Any] = []
    story.append(Paragraph("AuditIQ Strategy Report", title_style))
    story.append(Paragraph(f"Prepared for: {business_name}", body_style))
    story.append(Spacer(1, 0.2 * inch))

    if report.get("ai_readiness_score") is not None:
        story.append(Paragraph(f"AI Readiness Score: {report['ai_readiness_score']}/100", heading_style))

    summary = (report.get("executive_summary") or {}).get("summary")
    if summary:
        story.append(Paragraph("Executive Summary", heading_style))
        story.append(Paragraph(summary, body_style))

    roi = report.get("roi") or {}
    if roi:
        story.append(Paragraph("Estimated Savings", heading_style))
        story.append(Paragraph(f"Low: ${roi.get('low', 0):,}  |  High: ${roi.get('high', 0):,}", body_style))

    roadmap = report.get("roadmap") or {}
    if roadmap:
        story.append(Paragraph("Implementation Roadmap", heading_style))
        for phase in ("30_days", "90_days", "180_days", "360_days"):
            items = roadmap.get(phase) or []
            if items:
                story.append(Paragraph(f"{phase.replace('_', '-')} plan", body_style))
                for item in items:
                    story.append(Paragraph(f"• {item}", body_style))

    doc.build(story)
    return buffer.getvalue()


def _fallback_pdf(report: dict[str, Any]) -> bytes:
    """Minimal valid single-page PDF as a fallback."""
    lines = ["AuditIQ Strategy Report", "====================="]
    if report.get("ai_readiness_score") is not None:
        lines.append(f"AI Readiness Score: {report['ai_readiness_score']}/100")
    summary = (report.get("executive_summary") or {}).get("summary")
    if summary:
        lines.append("")
        lines.append("Executive Summary")
        lines.append(summary)
    text = "\n".join(lines)

    # Very small hand-built PDF (one page, Helvetica 12pt)
    objs = []
    objs.append("<< /Type /Catalog /Pages 2 0 R >>")
    objs.append("<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objs.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>")
    content = f"BT /F1 12 Tf 50 740 Td ({text.replace(chr(10), ') T* (')}) Tj ET"
    objs.append(f"<< /Length {len(content)} >>\nstream\n{content}\nendstream")
    objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    pdf = "%PDF-1.4\n"
    offsets = [len(pdf)]
    for i, obj in enumerate(objs, start=1):
        pdf += f"{i} 0 obj\n{obj}\nendobj\n"
        offsets.append(len(pdf))
    xref = f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n"
    for off in offsets[:-1]:
        xref += f"{off:010d} 00000 n \n"
    pdf += xref
    pdf += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{offsets[-1]}\n%%EOF"
    return pdf.encode("latin-1", errors="replace")
