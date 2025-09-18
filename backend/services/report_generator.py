import json
import csv
from datetime import datetime
from core.database import get_session_report
import os

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️  ReportLab not available - PDF export disabled")

class ReportGenerator:
    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_comprehensive_report(self, session_id, format_type="json"):
        """Generate comprehensive proctoring report in specified format"""
        
        # Get session data
        report_data = get_session_report(session_id)
        
        if "error" in report_data:
            return None
        
        # Enhance report with additional analysis
        enhanced_report = self._enhance_report_data(report_data)
        
        # Generate report in requested format
        if format_type.lower() == "pdf" and PDF_AVAILABLE:
            return self._generate_pdf_report(enhanced_report)
        elif format_type.lower() == "csv":
            return self._generate_csv_report(enhanced_report)
        else:
            return self._generate_json_report(enhanced_report)
    
    def _enhance_report_data(self, report_data):
        """Enhance report with additional analysis and insights"""
        
        # Calculate additional metrics
        total_events = report_data.get('total_events', 0)
        duration_minutes = self._calculate_duration_minutes(report_data.get('created_at'))
        
        # Event analysis
        event_analysis = self._analyze_events(report_data.get('events', []))
        
        # Risk assessment
        risk_level = self._assess_risk_level(report_data.get('integrity_score', 100))
        
        # Recommendations
        recommendations = self._generate_recommendations(report_data)
        
        enhanced_report = {
            **report_data,
            'analysis': {
                'duration_minutes': duration_minutes,
                'events_per_minute': round(total_events / max(duration_minutes, 1), 2),
                'risk_level': risk_level,
                'event_analysis': event_analysis,
                'recommendations': recommendations
            },
            'generated_at': datetime.now().isoformat(),
            'report_version': '2.0'
        }
        
        return enhanced_report
    
    def _analyze_events(self, events):
        """Analyze event patterns and frequency"""
        
        event_types = {}\n        time_distribution = {'first_half': 0, 'second_half': 0}
        
        if not events:
            return {'event_types': event_types, 'time_distribution': time_distribution}
        
        # Count event types
        for event in events:
            event_type = event.get('type', 'unknown')
            event_types[event_type] = event_types.get(event_type, 0) + 1
        
        # Analyze time distribution (assuming events are chronologically ordered)
        mid_point = len(events) // 2
        time_distribution['first_half'] = mid_point
        time_distribution['second_half'] = len(events) - mid_point
        
        # Most frequent violation
        most_frequent = max(event_types.items(), key=lambda x: x[1]) if event_types else ('none', 0)
        
        return {
            'event_types': event_types,
            'time_distribution': time_distribution,
            'most_frequent_violation': most_frequent[0],
            'most_frequent_count': most_frequent[1]
        }
    
    def _assess_risk_level(self, integrity_score):
        """Assess risk level based on integrity score"""
        if integrity_score >= 90:
            return {'level': 'LOW', 'color': 'green', 'description': 'Minimal risk detected'}
        elif integrity_score >= 70:
            return {'level': 'MEDIUM', 'color': 'yellow', 'description': 'Moderate risk detected'}
        elif integrity_score >= 50:
            return {'level': 'HIGH', 'color': 'orange', 'description': 'High risk detected'}
        else:
            return {'level': 'CRITICAL', 'color': 'red', 'description': 'Critical violations detected'}
    
    def _generate_recommendations(self, report_data):
        """Generate recommendations based on detected violations"""
        recommendations = []
        
        event_summary = report_data.get('event_summary', {})
        
        if event_summary.get('focus_loss', 0) > 5:
            recommendations.append("Consider providing clearer instructions about maintaining eye contact with the camera")
        
        if event_summary.get('unauthorized_object', 0) > 3:
            recommendations.append("Implement stricter pre-interview environment checks")
        
        if event_summary.get('multiple_faces', 0) > 0:
            recommendations.append("Ensure candidate is in a private, controlled environment")
        
        if event_summary.get('face_absence', 0) > 2:
            recommendations.append("Verify technical setup and camera positioning")
        
        if not recommendations:
            recommendations.append("Excellent performance - no specific recommendations")
        
        return recommendations
    
    def _calculate_duration_minutes(self, created_at):
        """Calculate interview duration in minutes"""
        try:
            start_time = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            # For demo purposes, assume 30-minute interview
            return 30
        except:
            return 30
    
    def _generate_pdf_report(self, report_data):
        """Generate PDF report"""
        if not PDF_AVAILABLE:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.output_dir}/proctoring_report_{report_data['candidate_name'].replace(' ', '_')}_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, spaceAfter=30)
        story.append(Paragraph("ProctorTrack - Interview Proctoring Report", title_style))
        story.append(Spacer(1, 20))
        
        # Candidate Information
        story.append(Paragraph("Candidate Information", styles['Heading2']))
        candidate_data = [
            ['Candidate Name:', report_data['candidate_name']],
            ['Interview Type:', report_data['interview_type']],
            ['Date:', datetime.fromisoformat(report_data['created_at']).strftime('%Y-%m-%d %H:%M:%S')],
            ['Session ID:', report_data['session_id'][:8] + '...'],
            ['Report Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        candidate_table = Table(candidate_data, colWidths=[2*inch, 4*inch])
        candidate_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
        ]))
        story.append(candidate_table)
        story.append(Spacer(1, 20))
        
        # Integrity Score
        story.append(Paragraph("Integrity Assessment", styles['Heading2']))
        score = report_data['integrity_score']
        risk = report_data['analysis']['risk_level']
        
        score_data = [
            ['Integrity Score:', f"{score}%"],
            ['Risk Level:', f"{risk['level']} - {risk['description']}"],
            ['Total Events:', str(report_data['total_events'])],
            ['Events per Minute:', str(report_data['analysis']['events_per_minute'])]
        ]
        
        score_table = Table(score_data, colWidths=[2*inch, 4*inch])
        score_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ]))
        story.append(score_table)
        story.append(Spacer(1, 20))
        
        # Event Summary
        story.append(Paragraph("Violation Summary", styles['Heading2']))
        event_summary = report_data['event_summary']
        
        violation_data = [
            ['Violation Type', 'Count', 'Severity'],
            ['Focus Loss', str(event_summary.get('focus_loss', 0)), 'Medium'],
            ['Face Absence', str(event_summary.get('face_absence', 0)), 'High'],
            ['Multiple Faces', str(event_summary.get('multiple_faces', 0)), 'High'],
            ['Unauthorized Objects', str(event_summary.get('unauthorized_object', 0)), 'High']
        ]
        
        violation_table = Table(violation_data, colWidths=[2*inch, 1*inch, 1.5*inch])
        violation_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(violation_table)
        story.append(Spacer(1, 20))
        
        # Recommendations
        story.append(Paragraph("Recommendations", styles['Heading2']))
        for i, rec in enumerate(report_data['analysis']['recommendations'], 1):
            story.append(Paragraph(f"{i}. {rec}", styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        return filename
    
    def _generate_csv_report(self, report_data):
        """Generate CSV report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.output_dir}/proctoring_report_{report_data['candidate_name'].replace(' ', '_')}_{timestamp}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header information
            writer.writerow(['ProctorTrack - Interview Proctoring Report'])
            writer.writerow([])
            writer.writerow(['Candidate Information'])
            writer.writerow(['Candidate Name', report_data['candidate_name']])
            writer.writerow(['Interview Type', report_data['interview_type']])
            writer.writerow(['Date', report_data['created_at']])
            writer.writerow(['Session ID', report_data['session_id']])
            writer.writerow(['Integrity Score', f"{report_data['integrity_score']}%"])
            writer.writerow(['Risk Level', report_data['analysis']['risk_level']['level']])
            writer.writerow([])
            
            # Event summary
            writer.writerow(['Violation Summary'])
            writer.writerow(['Type', 'Count'])
            event_summary = report_data['event_summary']
            writer.writerow(['Focus Loss', event_summary.get('focus_loss', 0)])
            writer.writerow(['Face Absence', event_summary.get('face_absence', 0)])
            writer.writerow(['Multiple Faces', event_summary.get('multiple_faces', 0)])
            writer.writerow(['Unauthorized Objects', event_summary.get('unauthorized_object', 0)])
            writer.writerow([])
            
            # Detailed events
            writer.writerow(['Detailed Events'])
            writer.writerow(['ID', 'Type', 'Description', 'Timestamp'])
            for event in report_data.get('events', []):
                writer.writerow([
                    event.get('id', ''),
                    event.get('type', ''),
                    event.get('description', ''),
                    event.get('timestamp', '')
                ])
        
        return filename
    
    def _generate_json_report(self, report_data):
        """Generate JSON report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.output_dir}/proctoring_report_{report_data['candidate_name'].replace(' ', '_')}_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(report_data, jsonfile, indent=2, ensure_ascii=False)
        
        return filename