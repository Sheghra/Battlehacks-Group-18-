import re
from datetime import datetime, timedelta

class PrescriptionValidator:
    def __init__(self):
        self.common_dosages = {
            'tablet': ['mg', 'mcg', 'g'],
            'capsule': ['mg', 'mcg', 'g'],
            'syrup': ['ml', 'mg/ml', 'mcg/ml'],
            'injection': ['mg/ml', 'mcg/ml', 'units/ml'],
            'cream': ['%', 'mg/g']
        }
    
    def validate_dosage(self, drug_name, strength, dosage, formulation):
        issues = []
        
        # Check strength format
        if not re.match(r'^\d+(\.\d+)?\s*(mg|mcg|g|ml|%|units)$', strength.lower()):
            issues.append(f"Invalid strength format: {strength}")
        
        # Check dosage instructions
        dosage_patterns = [
            r'\d+\s*(tablet|tab|capsule|cap|ml|spoon|drop)s?',
            r'\d+\s*times?\s*(a|per)\s*day',
            r'\d+\s*-\s*\d+\s*times?\s*daily',
            r'once|twice|thrice',
            r'as\s+needed',
            r'before\s+meals',
            r'after\s+meals'
        ]
        
        if not any(re.search(pattern, dosage.lower()) for pattern in dosage_patterns):
            issues.append(f"Unclear dosage instructions: {dosage}")
        
        return issues
    
    def calculate_duration(self, frequency, quantity):
        try:
            # Extract numeric frequency
            freq_match = re.search(r'(\d+)\s*times?\s*(a|per)\s*day', frequency.lower())
            if freq_match:
                times_per_day = int(freq_match.group(1))
            elif 'once' in frequency.lower():
                times_per_day = 1
            elif 'twice' in frequency.lower():
                times_per_day = 2
            elif 'thrice' in frequency.lower():
                times_per_day = 3
            else:
                return "Unable to calculate duration"
            
            # Extract quantity
            qty_match = re.search(r'(\d+)', quantity)
            if qty_match:
                total_units = int(qty_match.group(1))
                days = total_units / times_per_day
                return f"{int(days)} days"
            
            return "Unable to calculate duration"
            
        except:
            return "Unable to calculate duration"
    
    def check_refill_eligibility(self, previous_prescriptions, current_request):
        if not previous_prescriptions:
            return {
                'eligible': True,
                'message': 'First prescription',
                'next_followup': datetime.now() + timedelta(days=30)
            }
        
        last_prescription = previous_prescriptions[0]
        days_since_last = (datetime.now() - last_prescription.start_date).days
        
        if days_since_last < 15:
            return {
                'eligible': False,
                'message': 'Too early for refill',
                'next_followup': last_prescription.start_date + timedelta(days=30)
            }
        
        return {
            'eligible': True,
            'message': 'Refill approved',
            'next_followup': datetime.now() + timedelta(days=30)
        }

validator = PrescriptionValidator()