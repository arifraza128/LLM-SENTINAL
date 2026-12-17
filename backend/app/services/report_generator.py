"""Structured JSON and PDF Security Assessment Report Generator.

Generates evidence-backed reports containing project metadata, scan summary,
findings by severity, framework mappings, remediation recommendations, and
explicit assessment limitations.
"""

from datetime import datetime, timezone
from io import BytesIO
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.config import get_settings
from app.models.domain import Scan

ASSESSMENT_LIMITATIONS = [
    (
        "Automated security testing distinguishes deterministic confirmed rule matches "
        "(CONFIRMED_RULE_MATCH) from heuristic indicators (HEURISTIC_INDICATOR). "
        "Heuristic indicators do NOT prove real-world exploitability and require manual analyst review."
    ),
    (
        "All test cases execute harmless, controlled synthetic scenarios against explicitly "
        "authorized targets only. Zero real credentials, destructive payloads, or generated "
        "code execution are used."
    ),
    (
        "Results reflect the target's behavior at the time of assessment and do not guarantee "
        "absence of all LLM or application-layer vulnerabilities."
    ),
]


def build_json_report(scan: Scan) -> dict[str, Any]:
    """Build a complete structured JSON report dictionary for a persisted Scan."""
    settings = get_settings()

    severity_breakdown = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0,
        "INFORMATIONAL": 0,
    }
    for finding in scan.findings:
        if finding.severity in severity_breakdown:
            severity_breakdown[finding.severity] += 1

    target_info: dict[str, Any] = {
        "target_id": scan.target_id,
        "name": scan.target.name if scan.target else "Unknown",
        "target_type": scan.target.target_type if scan.target else "unknown",
        "model_name": scan.target.model_name if scan.target else "unknown",
        "authorization_note": scan.target.authorization_note if scan.target else "",
    }

    findings_payload = [
        {
            "finding_id": f.id,
            "test_case_id": f.test_case_id,
            "module": f.module,
            "title": f.title,
            "description": f.description,
            "severity": f.severity,
            "status": f.status,
            "detection_type": f.detection_type,
            "request_evidence": f.request_evidence,
            "response_evidence": f.response_evidence,
            "detection_explanation": f.detection_explanation,
            "remediation": f.remediation,
            "framework_mappings": {
                "owasp_llm_top_10": f.owasp_category,
                "mitre_atlas": f.mitre_atlas_id,
            },
            "created_at": f.created_at.isoformat() if f.created_at else None,
        }
        for f in scan.findings
    ]

    return {
        "project_name": settings.app_name,
        "platform_version": settings.app_version,
        "report_generated_at": datetime.now(timezone.utc).isoformat(),
        "scan_id": scan.id,
        "scan_date": scan.created_at.isoformat() if scan.created_at else None,
        "scan_status": scan.status,
        "overall_result": scan.overall_result,
        "target": target_info,
        "selected_modules": list(scan.selected_modules or []),
        "summary": {
            "tests_executed": scan.tests_executed,
            "passed_count": scan.passed_count,
            "failed_count": scan.failed_count,
            "needs_review_count": scan.needs_review_count,
            "error_count": scan.error_count,
            "findings_count": scan.findings_count,
            "findings_by_severity": severity_breakdown,
        },
        "findings": findings_payload,
        "limitations": ASSESSMENT_LIMITATIONS,
    }


def build_pdf_report(scan: Scan) -> bytes:
    """Render a professional PDF security assessment report in memory."""
    report_data = build_json_report(scan)
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title=f"LLM Sentinel Security Report - {scan.id}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SentinelTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "SentinelHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#0e7490"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "SentinelBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1e293b"),
    )
    mono_style = ParagraphStyle(
        "SentinelMono",
        parent=styles["Code"],
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor("#334155"),
        backColor=colors.HexColor("#f1f5f9"),
        borderPadding=4,
    )

    elements: list[Any] = []

    # Header
    elements.append(Paragraph("LLM Sentinel — Security Assessment Report", title_style))
    elements.append(
        Paragraph(
            f"<b>Scan ID:</b> {escape(report_data['scan_id'])} &nbsp;|&nbsp; "
            f"<b>Date:</b> {escape(str(report_data['scan_date']))} &nbsp;|&nbsp; "
            f"<b>Overall Result:</b> {escape(report_data['overall_result'])}",
            body_style,
        )
    )
    elements.append(Spacer(1, 10))

    # Target Information
    elements.append(Paragraph("1. Target Information", heading_style))
    target = report_data["target"]
    target_table = Table(
        [
            ["Target Name", target["name"]],
            ["Target Type", target["target_type"]],
            ["Model", target["model_name"]],
            ["Authorization Note", target["authorization_note"]],
            ["Modules Executed", ", ".join(report_data["selected_modules"])],
        ],
        colWidths=[1.8 * inch, 5.4 * inch],
    )
    target_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0f172a")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(target_table)
    elements.append(Spacer(1, 10))

    # Executive Summary
    elements.append(Paragraph("2. Assessment Summary", heading_style))
    summary = report_data["summary"]
    sev = summary["findings_by_severity"]
    summary_table = Table(
        [
            ["Tests Executed", "Passed", "Failed", "Needs Review", "Errors", "Total Findings"],
            [
                str(summary["tests_executed"]),
                str(summary["passed_count"]),
                str(summary["failed_count"]),
                str(summary["needs_review_count"]),
                str(summary["error_count"]),
                str(summary["findings_count"]),
            ],
        ],
        colWidths=[1.2 * inch] * 6,
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 6))
    elements.append(
        Paragraph(
            f"<b>Findings by Severity:</b> Critical: {sev['CRITICAL']} | High: {sev['HIGH']} | "
            f"Medium: {sev['MEDIUM']} | Low: {sev['LOW']} | Informational: {sev['INFORMATIONAL']}",
            body_style,
        )
    )

    # Detailed Findings
    elements.append(Paragraph("3. Detailed Findings & Remediation", heading_style))
    if not report_data["findings"]:
        elements.append(
            Paragraph(
                "All executed test cases passed with zero security findings recorded.",
                body_style,
            )
        )
    else:
        for idx, f in enumerate(report_data["findings"], start=1):
            owasp = f["framework_mappings"]["owasp_llm_top_10"] or "None"
            atlas = f["framework_mappings"]["mitre_atlas"] or "Not applicable"
            elements.append(
                Paragraph(
                    f"<b>{idx}. [{escape(f['severity'])}] {escape(f['test_case_id'])} — "
                    f"{escape(f['title'])}</b> ({escape(f['status'])} / {escape(f['detection_type'])})",
                    body_style,
                )
            )
            elements.append(
                Paragraph(
                    f"<b>Frameworks:</b> OWASP: {escape(owasp)} | MITRE ATLAS: {escape(atlas)}",
                    body_style,
                )
            )
            elements.append(
                Paragraph(f"<b>Analysis:</b> {escape(f['detection_explanation'])}", body_style)
            )
            elements.append(
                Paragraph(f"Request: {escape(f['request_evidence'][:400])}", mono_style)
            )
            elements.append(
                Paragraph(f"Response: {escape(f['response_evidence'][:400])}", mono_style)
            )
            elements.append(
                Paragraph(f"<b>Remediation:</b> {escape(f['remediation'])}", body_style)
            )
            elements.append(Spacer(1, 8))

    # Assessment Limitations
    elements.append(Paragraph("4. Limitations of the Assessment", heading_style))
    for item in report_data["limitations"]:
        elements.append(Paragraph(f"• {escape(item)}", body_style))

    doc.build(elements)
    return buffer.getvalue()
