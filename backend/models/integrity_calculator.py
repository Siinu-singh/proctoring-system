from collections import defaultdict

class IntegrityCalculator:
    """Calculate integrity score based on proctoring events"""
    
    def __init__(self):
        self.deductions = {
            'focus_loss': 5,
            'focus_loss_extended': 10,
            'face_absence': 15,
            'face_absence_extended': 20,
            'multiple_faces': 20,
            'drowsiness': 8,
            'eyes_closed': 5,
            'unauthorized_object': 10,
            'background_voice': 5,
            'phone_sound': 5,
            'paper_rustling': 3,
            'typing_sound': 2,
        }
    
    def calculate_score(self, events):
        """Calculate integrity score from events list"""
        score = 100
        event_counts = defaultdict(int)
        
        for event in events:
            event_type = event.get('event_type', '')
            event_counts[event_type] += 1
            deduction = self.deductions.get(event_type, 0)
            score -= deduction
        
        return max(0, score), dict(event_counts)
    
    def get_risk_level(self, score):
        """Get risk level based on score"""
        if score >= 90:
            return {'level': 'LOW', 'color': 'green', 'description': 'Minimal violations detected'}
        elif score >= 70:
            return {'level': 'MEDIUM', 'color': 'yellow', 'description': 'Some violations detected'}
        elif score >= 50:
            return {'level': 'HIGH', 'color': 'orange', 'description': 'Multiple violations detected'}
        else:
            return {'level': 'CRITICAL', 'color': 'red', 'description': 'Severe violations detected'}