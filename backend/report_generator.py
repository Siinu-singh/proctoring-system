import os
import json
from datetime import datetime
from collections import defaultdict
from database import get_session_report

# Note: The 'reportlab' library must be installed in your virtual environment.
# `pip install reportlab`
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

class ReportGenerator:
    """
    Generates comprehensive reports in various formats (PDF, JSON).
    """
    def __init__(self, reports_dir="reports"):
        self.reports_dir = reports_dir
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)

    def _calculate_score_and_stats(self, events: list):
        """Calculates the integrity score and aggregates event statistics."""
        score = 100
        stats = defaultdict(int)
        
        deductions = {
            'focus_loss': 5,
            'face_absence_extended': 15,
            'multiple_faces': 20,
            'drowsiness': 8,
            'unauthorized_object': 10,
            'background_voice': 5,
            'phone_sound': 5,
        }

        for event in events:
            event_type = event['event_type']
            stats[event_type] += 1
            score -= deductions.get(event_type, 0)

        return max(0, score), dict(stats)

    def _generate_pdf_report(self, session_id: str, report_data: dict):
        """Creates a professional PDF report using reportlab."""
        if not REPORTLAB_AVAILABLE:
            return None
        filename = os.path.join(self.reports_dir, f"report_{session_id}.pdf")
        doc = SimpleDocTemplate(filename, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Title
        story.append(Paragraph("Proctoring Session Report", styles['h1']))
        story.append(Spacer(1, 0.2 * inch))

        # Session Info
        session_info = report_data['session_info']
        story.append(Paragraph(f"<b>Session ID:</b> {session_info['id']}", styles['Normal']))
        story.append(Paragraph(f"<b>Candidate:</b> {session_info['candidate_name']}", styles['Normal']))
        story.append(Paragraph(f"<b>Date:</b> {datetime.fromisoformat(session_info['created_at']).strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 0.2 * inch))

        # Score and Summary
        score, stats = self._calculate_score_and_stats(report_data['events'])
        story.append(Paragraph(f"<b>Final Integrity Score: {score}/100</b>", styles['h2']))
        story.append(Spacer(1, 0.1 * inch))

        summary_data = [['Violation Type', 'Count']]
        for key, value in stats.items():
            summary_data.append([key.replace('_', ' ').title(), value])
        
        summary_table = Table(summary_data, colWidths=[3 * inch, 1 * inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkslategray),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 0.2 * inch))

        # Detailed Event Log
        story.append(Paragraph("Detailed Event Log", styles['h2']))
        event_data = [['Timestamp', 'Event Type', 'Description']]
        for event in report_data['events']:
            ts = datetime.fromisoformat(event['timestamp']).strftime('%H:%M:%S')
            event_data.append([ts, event['event_type'], event['description']])
        
        event_table = Table(event_data, colWidths=[1.5 * inch, 1.5 * inch, 3 * inch])
        event_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkslategray),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(event_table)

        doc.build(story)
        return filename

    def generate_comprehensive_report(self, session_id: str, format_type: str = "json"):
        """Main method to generate a report in the specified format."""
        report_data = get_session_report(session_id)
        if not report_data:
            return None

        if format_type.lower() == "pdf":
            return self._generate_pdf_report(session_id, report_data)
        
        # Default to JSON
        filename = os.path.join(self.reports_dir, f"report_{session_id}.json")
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=4)
        return filename