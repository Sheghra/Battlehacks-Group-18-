import streamlit as st
import pandas as pd
import datetime
from datetime import datetime, timedelta
import json

# -------------------- Page Config --------------------
st.set_page_config(
    page_title="Digital Consultation Platform",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- Custom Styling --------------------
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .consultation-card {
        background: white;
        padding: 1.5rem;
        margin: 1rem 0;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .prescription-item {
        background: #f8f9fa;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
        border-left: 4px solid #28a745;
    }
    .drug-interaction-warning {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
    }
    .drug-interaction-critical {
        background: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- Initialize Session State --------------------
if "consultations" not in st.session_state:
    st.session_state.consultations = []
if "prescriptions" not in st.session_state:
    st.session_state.prescriptions = []
if "investigations" not in st.session_state:
    st.session_state.investigations = []
if "referrals" not in st.session_state:
    st.session_state.referrals = []

# -------------------- Drug Database --------------------
DRUG_FORMULARY = {
    "Paracetamol": {
        "generic": "Paracetamol",
        "brands": ["Crocin", "Calpol", "Panda", "Tylenol"],
        "forms": ["Tablet", "Syrup", "Injection"],
        "strengths": ["500mg", "650mg"],
        "interactions": ["Warfarin"],
        "category": "Analgesic"
    },
    "Amoxicillin": {
        "generic": "Amoxicillin",
        "brands": ["Amoxil", "Mox", "Clavam", "Augmentin"],
        "forms": ["Capsule", "Syrup", "Injection"],
        "strengths": ["250mg", "500mg"],
        "interactions": ["Oral Contraceptives"],
        "category": "Antibiotic"
    },
    "Metformin": {
        "generic": "Metformin",
        "brands": ["Glyciphage", "Metfar", "Gluconorm"],
        "forms": ["Tablet"],
        "strengths": ["500mg", "850mg", "1000mg"],
        "interactions": ["Contrast Dye"],
        "category": "Anti-diabetic"
    },
    "Atorvastatin": {
        "generic": "Atorvastatin",
        "brands": ["Atorva", "Lipitor", "Storvas"],
        "forms": ["Tablet"],
        "strengths": ["10mg", "20mg", "40mg"],
        "interactions": ["Grapefruit", "Clarithromycin"],
        "category": "Statin"
    },
    "Amlodipine": {
        "generic": "Amlodipine",
        "brands": ["Amlopin", "Stamlo", "Amcard"],
        "forms": ["Tablet"],
        "strengths": ["5mg", "10mg"],
        "interactions": ["Grapefruit"],
        "category": "Calcium Channel Blocker"
    }
}

# -------------------- Investigation Database --------------------
INVESTIGATIONS = {
    "Blood Tests": ["CBC", "Blood Sugar", "Lipid Profile", "Liver Function", "Renal Function", "Thyroid Profile"],
    "Imaging": ["X-Ray Chest", "X-Ray Limb", "Ultrasound", "CT Scan", "MRI"],
    "Cardiac": ["ECG", "Echo", "Stress Test", "Holter Monitor"],
    "Other": ["Urine Analysis", "Stool Test", "Biopsy"]
}

# -------------------- Specialist Database --------------------
SPECIALISTS = {
    "Cardiology": ["Dr. Sharma", "Dr. Patel", "Dr. Kumar"],
    "Neurology": ["Dr. Gupta", "Dr. Singh", "Dr. Reddy"],
    "Orthopedics": ["Dr. Joshi", "Dr. Malhotra", "Dr. Choudhary"],
    "Gastroenterology": ["Dr. Verma", "Dr. Agarwal", "Dr. Mehta"],
    "Dermatology": ["Dr. Kapoor", "Dr. Tiwari", "Dr. Nair"]
}

# -------------------- Helper Functions --------------------
def check_drug_interactions(selected_drugs):
    """Check for potential drug interactions"""
    interactions = []
    drug_names = list(selected_drugs.keys())
    
    for i, drug1 in enumerate(drug_names):
        for drug2 in drug_names[i+1:]:
            drug1_info = DRUG_FORMULARY.get(drug1, {})
            drug2_info = DRUG_FORMULARY.get(drug2, {})
            
            # Check if drugs interact with each other
            if drug2 in drug1_info.get('interactions', []):
                interactions.append({
                    'severity': 'critical',
                    'message': f"🚨 CRITICAL: {drug1} interacts with {drug2}",
                    'drugs': [drug1, drug2]
                })
            elif drug1 in drug2_info.get('interactions', []):
                interactions.append({
                    'severity': 'critical',
                    'message': f"🚨 CRITICAL: {drug2} interacts with {drug1}",
                    'drugs': [drug1, drug2]
                })
    
    return interactions

def generate_prescription_id():
    return f"RX{datetime.now().strftime('%Y%m%d')}{len(st.session_state.prescriptions) + 1:03d}"

def save_consultation(patient_id, doctor_id, notes, diagnosis, prescription_data, investigation_data, referral_data):
    """Save complete consultation data"""
    consultation_id = f"CONS{datetime.now().strftime('%Y%m%d')}{len(st.session_state.consultations) + 1:03d}"
    
    consultation = {
        "consultation_id": consultation_id,
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "notes": notes,
        "diagnosis": diagnosis,
        "prescription": prescription_data,
        "investigations": investigation_data,
        "referrals": referral_data,
        "status": "completed"
    }
    
    st.session_state.consultations.append(consultation)
    return consultation_id

# -------------------- Header --------------------
st.markdown('<div class="main-header">🩺 Digital Consultation & E-Prescription Platform</div>', unsafe_allow_html=True)

# -------------------- Main Layout --------------------
tab1, tab2, tab3, tab4 = st.tabs(["📝 New Consultation", "💊 Prescription Manager", "🔍 Investigations", "📋 Patient Records"])

with tab1:
    st.subheader("New Patient Consultation")
    
    # Patient Information
    col1, col2 = st.columns(2)
    with col1:
        patient_id = st.text_input("Patient ID*", placeholder="P001")
        patient_name = st.text_input("Patient Name", placeholder="Enter patient name")
    with col2:
        doctor_id = st.text_input("Doctor ID*", placeholder="D001")
        consultation_date = st.date_input("Consultation Date", value=datetime.now())
    
    # Clinical Notes
    st.subheader("Clinical Assessment")
    chief_complaint = st.text_area("Chief Complaint*", placeholder="Describe the patient's main complaint...")
    history = st.text_area("History of Present Illness", placeholder="Detailed history...")
    examination = st.text_area("Physical Examination", placeholder="Examination findings...")
    diagnosis = st.text_input("Diagnosis*", placeholder="Primary diagnosis")
    
    # Prescription Section
    st.subheader("💊 E-Prescription")
    
    if 'prescription_items' not in st.session_state:
        st.session_state.prescription_items = []
    
    # Add medication interface
    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
    with col1:
        drug_search = st.selectbox("Select Medication", list(DRUG_FORMULARY.keys()))
    with col2:
        selected_brand = st.selectbox("Brand", DRUG_FORMULARY[drug_search]["brands"])
    with col3:
        dosage = st.text_input("Dosage", placeholder="e.g., 1-0-1")
    with col4:
        duration = st.text_input("Days", placeholder="7")
    
    col5, col6, col7 = st.columns(3)
    with col5:
        form = st.selectbox("Form", DRUG_FORMULARY[drug_search]["forms"])
    with col6:
        strength = st.selectbox("Strength", DRUG_FORMULARY[drug_search]["strengths"])
    with col7:
        instructions = st.text_input("Instructions", placeholder="After food")
    
    if st.button("➕ Add Medication"):
        if drug_search and dosage and duration:
            medication = {
                "drug": drug_search,
                "brand": selected_brand,
                "dosage": dosage,
                "duration": f"{duration} days",
                "form": form,
                "strength": strength,
                "instructions": instructions
            }
            st.session_state.prescription_items.append(medication)
            st.success(f"Added {drug_search} to prescription")
        else:
            st.error("Please fill all required medication fields")
    
    # Display current prescription items
    if st.session_state.prescription_items:
        st.subheader("Current Prescription")
        for i, med in enumerate(st.session_state.prescription_items):
            with st.container():
                col1, col2, col3 = st.columns([3, 2, 1])
                with col1:
                    st.write(f"**{med['drug']}** ({med['brand']}) - {med['strength']} {med['form']}")
                    st.write(f"Dosage: {med['dosage']} for {med['duration']}")
                    if med['instructions']:
                        st.write(f"Instructions: {med['instructions']}")
                with col3:
                    if st.button("🗑️", key=f"del_{i}"):
                        st.session_state.prescription_items.pop(i)
                        st.rerun()
                st.divider()
        
        # Check for drug interactions
        selected_drugs = {item['drug']: item for item in st.session_state.prescription_items}
        interactions = check_drug_interactions(selected_drugs)
        
        if interactions:
            st.subheader("🚨 Drug Interaction Alerts")
            for interaction in interactions:
                if interaction['severity'] == 'critical':
                    st.markdown(f'<div class="drug-interaction-critical">{interaction["message"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="drug-interaction-warning">{interaction["message"]}</div>', unsafe_allow_html=True)
    
    # Investigations Section
    st.subheader("🔍 Investigation Orders")
    
    investigation_type = st.selectbox("Investigation Category", list(INVESTIGATIONS.keys()))
    selected_investigations = st.multiselect("Select Investigations", INVESTIGATIONS[investigation_type])
    
    if selected_investigations:
        st.write("**Selected Investigations:**")
        for inv in selected_investigations:
            st.write(f"• {inv}")
    
    # Referral Section
    st.subheader("👥 Specialist Referral")
    
    referral_specialty = st.selectbox("Refer to Specialty", list(SPECIALISTS.keys()))
    referred_doctor = st.selectbox("Select Doctor", SPECIALISTS[referral_specialty])
    referral_reason = st.text_area("Referral Reason", placeholder="Reason for referral...")
    
    # Save Consultation
    st.markdown("---")
    if st.button("💾 Save Complete Consultation", type="primary", use_container_width=True):
        if patient_id and doctor_id and chief_complaint and diagnosis:
            # Prepare prescription data
            prescription_data = {
                "prescription_id": generate_prescription_id(),
                "medications": st.session_state.prescription_items.copy(),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Prepare investigation data
            investigation_data = {
                "orders": selected_investigations,
                "category": investigation_type
            }
            
            # Prepare referral data
            referral_data = {
                "specialty": referral_specialty,
                "referred_doctor": referred_doctor,
                "reason": referral_reason
            } if referral_reason else {}
            
            # Save consultation
            consultation_id = save_consultation(
                patient_id, doctor_id,
                {
                    "chief_complaint": chief_complaint,
                    "history": history,
                    "examination": examination
                },
                diagnosis,
                prescription_data,
                investigation_data,
                referral_data
            )
            
            st.success(f"✅ Consultation saved successfully! Consultation ID: {consultation_id}")
            
            # Reset form
            st.session_state.prescription_items = []
            st.rerun()
        else:
            st.error("Please fill all required fields (marked with *)")

with tab2:
    st.subheader("💊 Prescription Management")
    
    if st.session_state.consultations:
        for consultation in st.session_state.consultations[-5:][::-1]:  # Show last 5
            with st.expander(f"Prescription for {consultation['patient_id']} - {consultation['timestamp']}"):
                st.write(f"**Diagnosis:** {consultation['diagnosis']}")
                st.write(f"**Doctor:** {consultation['doctor_id']}")
                
                if consultation['prescription']['medications']:
                    st.subheader("Medications Prescribed")
                    for med in consultation['prescription']['medications']:
                        st.markdown(f"""
                        <div class="prescription-item">
                            <strong>{med['drug']}</strong> ({med['brand']}) - {med['strength']} {med['form']}<br>
                            <strong>Dosage:</strong> {med['dosage']} for {med['duration']}<br>
                            <strong>Instructions:</strong> {med.get('instructions', 'As directed')}
                        </div>
                        """, unsafe_allow_html=True)
                
                # Print prescription button
                if st.button("🖨️ Print Prescription", key=f"print_{consultation['consultation_id']}"):
                    st.info("Prescription sent to printer/pharmacy")
    else:
        st.info("No prescriptions generated yet")

with tab3:
    st.subheader("🔍 Investigation Orders")
    
    if st.session_state.consultations:
        investigation_data = []
        for consultation in st.session_state.consultations:
            if consultation['investigations']['orders']:
                investigation_data.append({
                    'Patient ID': consultation['patient_id'],
                    'Consultation ID': consultation['consultation_id'],
                    'Investigations': ', '.join(consultation['investigations']['orders']),
                    'Category': consultation['investigations']['category'],
                    'Date': consultation['timestamp']
                })
        
        if investigation_data:
            df = pd.DataFrame(investigation_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No investigation orders found")
    else:
        st.info("No consultations recorded yet")

with tab4:
    st.subheader("📋 Patient Consultation Records")
    
    if st.session_state.consultations:
        # Patient search
        search_patient = st.text_input("Search by Patient ID")
        
        filtered_consultations = [
            cons for cons in st.session_state.consultations 
            if search_patient.lower() in cons['patient_id'].lower()
        ] if search_patient else st.session_state.consultations
        
        for consultation in filtered_consultations[::-1]:  # Show newest first
            with st.container():
                st.markdown(f"""
                <div class="consultation-card">
                    <h4>Patient: {consultation['patient_id']} | Doctor: {consultation['doctor_id']} | {consultation['timestamp']}</h4>
                    <p><strong>Diagnosis:</strong> {consultation['diagnosis']}</p>
                    <p><strong>Chief Complaint:</strong> {consultation['notes']['chief_complaint']}</p>
                    <p><strong>Medications Prescribed:</strong> {len(consultation['prescription']['medications'])}</p>
                    <p><strong>Investigations Ordered:</strong> {len(consultation['investigations']['orders'])}</p>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No patient records available")

# -------------------- Footer --------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "🏥 Digital Consultation Platform v2.0 | EMR-Integrated Prescription System"
    "</div>",
    unsafe_allow_html=True
)