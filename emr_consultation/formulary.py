import pandas as pd

class FormularyManager:
    def __init__(self):
        self.drugs = self._initialize_formulary()
        self.drug_interactions = self._initialize_drug_interactions()
        self.lab_tests = self._initialize_lab_tests()
    
    def _initialize_formulary(self):
        # Comprehensive drug formulary
        drugs_data = [
            {
                'drug_id': 'D001',
                'generic_name': 'Metformin',
                'brand_names': ['Glucophage', 'Glumetza', 'Fortamet'],
                'formulations': ['Tablet', 'Extended Release Tablet'],
                'strengths': ['500mg', '850mg', '1000mg'],
                'therapeutic_class': 'Antidiabetic',
                'category': 'Chronic',
                'available': True,
                'stock_level': 'High',
                'side_effects': ['Nausea', 'Diarrhea', 'Abdominal discomfort'],
                'contraindications': ['Renal impairment', 'Metabolic acidosis']
            },
            {
                'drug_id': 'D002',
                'generic_name': 'Amlodipine',
                'brand_names': ['Norvasc', 'Amcard', 'Amlopin'],
                'formulations': ['Tablet'],
                'strengths': ['2.5mg', '5mg', '10mg'],
                'therapeutic_class': 'Antihypertensive',
                'category': 'Chronic',
                'available': True,
                'stock_level': 'Medium',
                'side_effects': ['Edema', 'Headache', 'Flushing'],
                'contraindications': ['Severe hypotension']
            },
            {
                'drug_id': 'D003',
                'generic_name': 'Atorvastatin',
                'brand_names': ['Lipitor', 'Atorva', 'Storvas'],
                'formulations': ['Tablet'],
                'strengths': ['10mg', '20mg', '40mg', '80mg'],
                'therapeutic_class': 'Statin',
                'category': 'Chronic',
                'available': True,
                'stock_level': 'High',
                'side_effects': ['Myalgia', 'Headache', 'Nausea'],
                'contraindications': ['Active liver disease', 'Pregnancy']
            },
            {
                'drug_id': 'D004',
                'generic_name': 'Amoxicillin',
                'brand_names': ['Amoxil', 'Moxatag', 'Trimox'],
                'formulations': ['Capsule', 'Tablet', 'Suspension'],
                'strengths': ['250mg', '500mg', '875mg'],
                'therapeutic_class': 'Antibiotic',
                'category': 'Acute',
                'available': True,
                'stock_level': 'High',
                'side_effects': ['Diarrhea', 'Nausea', 'Rash'],
                'contraindications': ['Penicillin allergy']
            },
            {
                'drug_id': 'D005',
                'generic_name': 'Losartan',
                'brand_names': ['Cozaar', 'Losacard', 'Repace'],
                'formulations': ['Tablet'],
                'strengths': ['25mg', '50mg', '100mg'],
                'therapeutic_class': 'ARB',
                'category': 'Chronic',
                'available': True,
                'stock_level': 'Medium',
                'side_effects': ['Dizziness', 'Hyperkalemia'],
                'contraindications': ['Pregnancy']
            },
            {
                'drug_id': 'D006',
                'generic_name': 'Paracetamol',
                'brand_names': ['Crocin', 'Calpol', 'Tylenol'],
                'formulations': ['Tablet', 'Syrup', 'Suppository'],
                'strengths': ['500mg', '125mg/5ml'],
                'therapeutic_class': 'Analgesic',
                'category': 'Acute',
                'available': True,
                'stock_level': 'High',
                'side_effects': ['Rare at therapeutic doses'],
                'contraindications': ['Severe liver impairment']
            }
        ]
        return pd.DataFrame(drugs_data)
    
    def _initialize_drug_interactions(self):
        interactions = {
            ('D002', 'D003'): {
                'severity': 'Moderate',
                'description': 'Increased risk of myopathy',
                'recommendation': 'Monitor for muscle pain and weakness'
            },
            ('D001', 'D004'): {
                'severity': 'Minor',
                'description': 'May affect blood glucose levels',
                'recommendation': 'Monitor blood glucose closely'
            },
            ('D005', 'D006'): {
                'severity': 'Minor',
                'description': 'Potential additive hypotensive effects',
                'recommendation': 'Monitor blood pressure'
            }
        }
        return interactions
    
    def _initialize_lab_tests(self):
        lab_tests = [
            {'test_code': 'CBC', 'test_name': 'Complete Blood Count', 'category': 'Hematology'},
            {'test_code': 'LFT', 'test_name': 'Liver Function Test', 'category': 'Biochemistry'},
            {'test_code': 'RFT', 'test_name': 'Renal Function Test', 'category': 'Biochemistry'},
            {'test_code': 'TFT', 'test_name': 'Thyroid Function Test', 'category': 'Endocrinology'},
            {'test_code': 'LIPID', 'test_name': 'Lipid Profile', 'category': 'Biochemistry'},
            {'test_code': 'BSL', 'test_name': 'Blood Sugar Levels', 'category': 'Biochemistry'},
            {'test_code': 'ECG', 'test_name': 'Electrocardiogram', 'category': 'Cardiology'},
            {'test_code': 'XRAY', 'test_name': 'X-Ray Chest', 'category': 'Radiology'},
            {'test_code': 'USG', 'test_name': 'Ultrasound Abdomen', 'category': 'Radiology'},
            {'test_code': 'MRI', 'test_name': 'MRI Brain', 'category': 'Radiology'}
        ]
        return pd.DataFrame(lab_tests)
    
    def search_drugs(self, search_term):
        search_term = search_term.lower()
        results = self.drugs[
            self.drugs['generic_name'].str.lower().str.contains(search_term) |
            self.drugs['brand_names'].apply(lambda x: any(search_term in brand.lower() for brand in x))
        ]
        return results
    
    def get_drug_details(self, drug_id):
        drug = self.drugs[self.drugs['drug_id'] == drug_id]
        if not drug.empty:
            return drug.iloc[0].to_dict()
        return None
    
    def get_available_brands(self, generic_name):
        drug = self.drugs[self.drugs['generic_name'] == generic_name]
        if not drug.empty:
            return drug.iloc[0]['brand_names']
        return []
    
    def check_drug_interaction(self, drug1_id, drug2_id):
        key1 = (drug1_id, drug2_id)
        key2 = (drug2_id, drug1_id)
        
        if key1 in self.drug_interactions:
            return self.drug_interactions[key1]
        elif key2 in self.drug_interactions:
            return self.drug_interactions[key2]
        else:
            return None
    
    def validate_prescription(self, prescriptions):
        issues = []
        
        # Check for drug interactions
        drug_ids = [p.get('drug_id') for p in prescriptions if p.get('drug_id')]
        for i in range(len(drug_ids)):
            for j in range(i + 1, len(drug_ids)):
                interaction = self.check_drug_interaction(drug_ids[i], drug_ids[j])
                if interaction:
                    issues.append({
                        'type': 'interaction',
                        'drugs': [drug_ids[i], drug_ids[j]],
                        'details': interaction
                    })
        
        # Check drug availability
        for prescription in prescriptions:
            drug_id = prescription.get('drug_id')
            if drug_id:
                drug_info = self.get_drug_details(drug_id)
                if drug_info and not drug_info['available']:
                    issues.append({
                        'type': 'availability',
                        'drug': drug_id,
                        'details': f"{drug_info['generic_name']} is currently unavailable"
                    })
        
        return issues
    
    def search_lab_tests(self, search_term):
        search_term = search_term.lower()
        results = self.lab_tests[
            self.lab_tests['test_name'].str.lower().str.contains(search_term) |
            self.lab_tests['test_code'].str.lower().str.contains(search_term)
        ]
        return results

formulary = FormularyManager()