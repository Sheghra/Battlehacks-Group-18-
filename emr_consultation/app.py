import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import uuid
from database import db, Patient, Consultation, Prescription, Investigation, Referral
from formulary import formulary
from prescription_checker import validator

# Page configuration
st.set_page_config(
    page_title="EMR Consultation System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2e86ab;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #2e86ab;
        padding-bottom: 0.5rem;
    }
    .patient-card {
        background-color: #f8f9fa;
        border: 2px solid #dee2e6;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 15px;
        margin: 10px 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 15px;
        margin: 10px 0;
    }
    .drug-card {
        background-color: #e8f4f8;
        border: 1px solid #b8d4e3;
        border-radius: 5px;
        padding: 10px;
        margin: 5px 0;
    }
    .tab-content {
        padding: 20px 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    if 'prescriptions' not in st.session_state:
        st.session_state.prescriptions = []
    if 'investigations' not in st.session_state:
        st.session_state.investigations = []
    if 'referrals' not in st.session_state:
        st.session_state.referrals = []
    if 'current_patient' not in st.session_state:
        st.session_state.current_patient = None
    if 'user' not in st.session_state:
        st.session_state.user = None

def login_page():
    st.markdown('<div class="main-header">🏥 EMR Consultation System - Login</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("login_form"):
            st.subheader("User Login")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login")
            
            if login_button:
                user = db.authenticate_user(username, password)
                if user:
                    st.session_state.user = user
                    st.success(f"Welcome, {user.name}!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
        
        # Demo credentials
        st.info("**Demo Credentials:**\n- Username: admin\n- Password: admin123")

def calculate_age(dob):
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

def main_app():
    st.markdown('<div class="main-header">🏥 EMR Consultation System</div>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title(f"Welcome, {st.session_state.user.name}")
    st.sidebar.write(f"Role: {st.session_state.user.role}")
    st.sidebar.write(f"Specialization: {st.session_state.user.specialization}")
    
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.session_state.current_patient = None
        st.rerun()
    
    # Main navigation
    menu = st.sidebar.radio("Navigation", [
        "Patient Registration",
        "Patient Search", 
        "New Consultation", 
        "Patient History",
        "Drug Formulary",
        "User Management"
    ])
    
    if menu == "Patient Registration":
        patient_registration()
    elif menu == "Patient Search":
        patient_search()
    elif menu == "New Consultation":
        new_consultation()
    elif menu == "Patient History":
        patient_history()
    elif menu == "Drug Formulary":
        drug_formulary()
    elif menu == "User Management":
        user_management()

def patient_registration():
    st.markdown('<div class="section-header">👶 Patient Registration</div>', unsafe_allow_html=True)
    
    with st.form("patient_registration"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name *")
            date_of_birth = st.date_input("Date of Birth *", max_value=date.today())
            gender = st.selectbox("Gender *", ["Male", "Female", "Other"])
            blood_group = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "Unknown"])
        
        with col2:
            contact_number = st.text_input("Contact Number")
            emergency_contact = st.text_input("Emergency Contact")
            address = st.text_area("Address")
        
        # Medical Information
        st.subheader("Medical Information")
        col3, col4 = st.columns(2)
        
        with col3:
            medical_history = st.text_area("Past Medical History")
            allergies = st.text_area("Known Allergies")
        
        with col4:
            current_medications = st.text_area("Current Medications")
            family_history = st.text_area("Family Medical History")
        
        submit_button = st.form_submit_button("Register Patient")
        
        if submit_button:
            if not name or not date_of_birth or not gender:
                st.error("Please fill in all required fields (*)")
            else:
                age = calculate_age(date_of_birth)
                patient_data = {
                    'name': name,
                    'date_of_birth': date_of_birth,
                    'age': age,
                    'gender': gender,
                    'blood_group': blood_group,
                    'contact_number': contact_number,
                    'emergency_contact': emergency_contact,
                    'address': address,
                    'medical_history': medical_history,
                    'allergies': allergies,
                    'current_medications': current_medications,
                    'family_history': family_history
                }
                
                patient_id = db.add_patient(patient_data)
                st.success(f"✅ Patient registered successfully!")
                st.info(f"**Patient ID:** {patient_id}")
                st.info("Please note this Patient ID for future reference.")

def patient_search():
    st.markdown('<div class="section-header">🔍 Patient Search</div>', unsafe_allow_html=True)
    
    search_term = st.text_input("Search by Patient ID, Name, or Contact Number")
    
    if search_term:
        patients = db.search_patients(search_term)
        
        if patients:
            st.write(f"Found {len(patients)} patient(s):")
            
            for patient in patients:
                with st.container():
                    st.markdown(f"""
                    <div class="patient-card">
                        <h3>👤 {patient.name} (ID: {patient.id})</h3>
                        <p><strong>Age:</strong> {patient.age} years | <strong>Gender:</strong> {patient.gender} | <strong>Blood Group:</strong> {patient.blood_group}</p>
                        <p><strong>Contact:</strong> {patient.contact_number} | <strong>Emergency:</strong> {patient.emergency_contact}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button(f"Select Patient", key=f"select_{patient.id}"):
                            st.session_state.current_patient = patient
                            st.success(f"Patient {patient.name} selected for consultation")
                            st.rerun()
                    
                    with col2:
                        if st.button(f"View History", key=f"history_{patient.id}"):
                            st.session_state.current_patient = patient
                            st.session_state.show_history = True
                            st.rerun()
        else:
            st.info("No patients found matching your search criteria.")

def new_consultation():
    st.markdown('<div class="section-header">🩺 New Consultation</div>', unsafe_allow_html=True)
    
    if not st.session_state.current_patient:
        st.warning("Please select a patient first from the Patient Search page.")
        return
    
    patient = st.session_state.current_patient
    st.markdown(f"""
    <div class="patient-card">
        <h3>Current Patient: 👤 {patient.name} (ID: {patient.id})</h3>
        <p><strong>Age:</strong> {patient.age} years | <strong>Gender:</strong> {patient.gender} | <strong>Blood Group:</strong> {patient.blood_group}</p>
        <p><strong>Allergies:</strong> {patient.allergies or 'None recorded'}</p>
        <p><strong>Current Medications:</strong> {patient.current_medications or 'None recorded'}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Vital Signs
    st.subheader("Vital Signs")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        bp_systolic = st.number_input("BP Systolic", min_value=60, max_value=250, value=120)
        bp_diastolic = st.number_input("BP Diastolic", min_value=40, max_value=150, value=80)
    with col2:
        pulse = st.number_input("Pulse (bpm)", min_value=40, max_value=200, value=72)
        resp_rate = st.number_input("Respiratory Rate", min_value=8, max_value=50, value=16)
    with col3:
        temperature = st.number_input("Temperature (°C)", min_value=35.0, max_value=42.0, value=37.0, step=0.1)
        spo2 = st.number_input("SpO2 (%)", min_value=70, max_value=100, value=98)
    with col4:
        weight = st.number_input("Weight (kg)", min_value=1.0, max_value=200.0, value=70.0, step=0.1)
        height = st.number_input("Height (cm)", min_value=50, max_value=250, value=170)
    
    vital_signs = {
        'bp': f"{bp_systolic}/{bp_diastolic}",
        'pulse': pulse,
        'respiratory_rate': resp_rate,
        'temperature': temperature,
        'spo2': spo2,
        'weight': weight,
        'height': height
    }
    
    # Consultation Details
    st.subheader("Consultation Details")
    chief_complaint = st.text_area("Chief Complaint *", placeholder="Patient's main reason for visit...")
    history_of_present_illness = st.text_area("History of Present Illness", height=100, 
                                            placeholder="Detailed description of current illness...")
    examination_findings = st.text_area("Examination Findings", height=100,
                                      placeholder="Physical examination findings...")
    diagnosis = st.text_area("Diagnosis *", placeholder="Provisional/Final diagnosis...")
    assessment = st.text_area("Assessment", height=80, placeholder="Clinical assessment...")
    treatment_plan = st.text_area("Treatment Plan", height=80, placeholder="Overall treatment approach...")
    
    # Prescriptions Section
    st.markdown('<div class="section-header">💊 Prescriptions</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        drug_search_term = st.text_input("Search Drug", key="drug_search")
        if drug_search_term:
            search_results = formulary.search_drugs(drug_search_term)
            if not search_results.empty:
                st.write("**Search Results:**")
                for _, drug in search_results.iterrows():
                    if st.button(f"➕ {drug['generic_name']}", key=f"add_{drug['drug_id']}"):
                        new_prescription = {
                            'drug_id': drug['drug_id'],
                            'generic_name': drug['generic_name'],
                            'brand_names': drug['brand_names'],
                            'formulations': drug['formulations'],
                            'strengths': drug['strengths']
                        }
                        st.session_state.prescriptions.append(new_prescription)
                        st.rerun()
    
    # Display current prescriptions
    if st.session_state.prescriptions:
        st.write("**Current Prescriptions:**")
        for i, prescription in enumerate(st.session_state.prescriptions):
            with st.expander(f"Prescription {i+1}: {prescription['generic_name']}", expanded=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    formulation = st.selectbox(
                        "Formulation *",
                        prescription['formulations'],
                        key=f"form_{i}"
                    )
                    strength = st.selectbox(
                        "Strength *",
                        prescription['strengths'],
                        key=f"str_{i}"
                    )
                    brand_preference = st.selectbox(
                        "Brand Preference",
                        prescription['brand_names'],
                        key=f"brand_{i}"
                    )
                
                with col2:
                    dosage = st.text_input("Dosage *", "1 tablet twice daily", key=f"dosage_{i}")
                    duration = st.text_input("Duration *", "7 days", key=f"duration_{i}")
                    quantity = st.text_input("Quantity *", "14 tablets", key=f"quantity_{i}")
                    instructions = st.text_input("Instructions", "After meals", key=f"instructions_{i}")
                
                # Validate prescription
                issues = validator.validate_dosage(
                    prescription['generic_name'], 
                    strength, 
                    dosage, 
                    formulation
                )
                
                if issues:
                    for issue in issues:
                        st.warning(issue)
                
                if st.button("Remove Prescription", key=f"remove_{i}"):
                    st.session_state.prescriptions.pop(i)
                    st.rerun()
    
    # Investigations Section
    st.markdown('<div class="section-header">🔬 Investigation Orders</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        test_search = st.text_input("Search Test")
        if test_search:
            test_results = formulary.search_lab_tests(test_search)
            if not test_results.empty:
                selected_test = st.selectbox(
                    "Select Test",
                    test_results['test_name'].tolist(),
                    key="test_select"
                )
    
    with col2:
        test_type = st.selectbox("Test Type", ["Blood Test", "Imaging", "Urine Test", "Other"])
    with col3:
        urgency = st.selectbox("Urgency", ["Routine", "Urgent", "STAT"])
    
    instructions = st.text_input("Special Instructions")
    
    if st.button("Add Investigation") and 'selected_test' in locals():
        st.session_state.investigations.append({
            'test_name': selected_test,
            'test_type': test_type,
            'urgency': urgency,
            'instructions': instructions
        })
        st.rerun()
    
    # Display investigations
    if st.session_state.investigations:
        st.write("**Ordered Investigations:**")
        for i, investigation in enumerate(st.session_state.investigations):
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**{investigation['test_name']}** ({investigation['test_type']}) - {investigation['urgency']}")
                if investigation['instructions']:
                    st.write(f"*Instructions: {investigation['instructions']}*")
            with col3:
                if st.button("Remove", key=f"inv_remove_{i}"):
                    st.session_state.investigations.pop(i)
                    st.rerun()
    
    # Referrals Section
    st.markdown('<div class="section-header">👥 Referrals</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        referred_specialty = st.selectbox("Specialty", [
            "Cardiology", "Neurology", "Orthopedics", "Dermatology", 
            "Psychiatry", "Gastroenterology", "Endocrinology", 
            "Ophthalmology", "ENT", "General Surgery", "Other"
        ])
    with col2:
        referred_doctor = st.text_input("Referred to Doctor")
        referred_facility = st.text_input("Facility/Department")
    with col3:
        referral_urgency = st.selectbox("Urgency", ["Routine", "Urgent", "Emergency"])
    
    clinical_summary = st.text_area("Clinical Summary", height=80,
                                  placeholder="Brief clinical summary for referral...")
    referral_reason = st.text_area("Reason for Referral", height=60,
                                 placeholder="Specific reason for referral...")
    
    if st.button("Add Referral") and referred_specialty:
        st.session_state.referrals.append({
            'specialty': referred_specialty,
            'doctor': referred_doctor,
            'facility': referred_facility,
            'urgency': referral_urgency,
            'clinical_summary': clinical_summary,
            'reason': referral_reason
        })
        st.rerun()
    
    # Display referrals
    if st.session_state.referrals:
        st.write("**Current Referrals:**")
        for i, referral in enumerate(st.session_state.referrals):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"**{referral['specialty']}** - Dr. {referral['doctor']} ({referral['urgency']})")
                if referral['reason']:
                    st.write(f"*Reason: {referral['reason']}*")
            with col2:
                if st.button("Remove", key=f"ref_remove_{i}"):
                    st.session_state.referrals.pop(i)
                    st.rerun()
    
    # Save Consultation
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("💾 Save Complete Consultation", type="primary", use_container_width=True):
            if not chief_complaint or not diagnosis:
                st.error("Please fill in required fields (Chief Complaint and Diagnosis)")
                return
            
            # Validate prescriptions
            if st.session_state.prescriptions:
                prescription_issues = formulary.validate_prescription(st.session_state.prescriptions)
                if prescription_issues:
                    st.warning("**Prescription Issues Found:**")
                    for issue in prescription_issues:
                        st.write(f"- {issue['type']}: {issue['details']}")
            
            # Create consultation
            consultation_id = db.add_consultation({
                'patient_id': patient.id,
                'doctor_id': st.session_state.user.id,
                'doctor_name': st.session_state.user.name,
                'chief_complaint': chief_complaint,
                'history_of_present_illness': history_of_present_illness,
                'examination_findings': examination_findings,
                'diagnosis': diagnosis,
                'assessment': assessment,
                'treatment_plan': treatment_plan,
                'vital_signs': vital_signs
            })
            
            # Add prescriptions
            for i, prescription in enumerate(st.session_state.prescriptions):
                prescription_data = {
                    'consultation_id': consultation_id,
                    'patient_id': patient.id,
                    'drug_id': prescription['drug_id'],
                    'drug_name': prescription['generic_name'],
                    'generic_name': prescription['generic_name'],
                    'formulation': st.session_state.get(f'form_{i}'),
                    'strength': st.session_state.get(f'str_{i}'),
                    'dosage': st.session_state.get(f'dosage_{i}'),
                    'duration': st.session_state.get(f'duration_{i}'),
                    'quantity': st.session_state.get(f'quantity_{i}'),
                    'brand_preference': st.session_state.get(f'brand_{i}'),
                    'instructions': st.session_state.get(f'instructions_{i}')
                }
                db.add_prescription(prescription_data)
            
            # Add investigations
            for investigation in st.session_state.investigations:
                investigation_data = {
                    'consultation_id': consultation_id,
                    'patient_id': patient.id,
                    'test_name': investigation['test_name'],
                    'test_type': investigation['test_type'],
                    'urgency': investigation['urgency'],
                    'instructions': investigation.get('instructions', '')
                }
                db.add_investigation(investigation_data)
            
            # Add referrals
            for referral in st.session_state.referrals:
                referral_data = {
                    'consultation_id': consultation_id,
                    'patient_id': patient.id,
                    'referred_to_specialty': referral['specialty'],
                    'referred_to_doctor': referral.get('doctor', ''),
                    'referred_to_facility': referral.get('facility', ''),
                    'reason': referral.get('reason', ''),
                    'clinical_summary': referral.get('clinical_summary', ''),
                    'urgency': referral['urgency']
                }
                db.add_referral(referral_data)
            
            st.success("✅ Consultation saved successfully!")
            st.info(f"**Consultation ID:** {consultation_id}")
            
            # Clear session state
            st.session_state.prescriptions = []
            st.session_state.investigations = []
            st.session_state.referrals = []

def patient_history():
    st.markdown('<div class="section-header">📋 Patient History</div>', unsafe_allow_html=True)
    
    if not st.session_state.current_patient:
        st.warning("Please select a patient first from the Patient Search page.")
        return
    
    patient = st.session_state.current_patient
    
    st.markdown(f"""
    <div class="patient-card">
        <h3>Patient History: 👤 {patient.name} (ID: {patient.id})</h3>
        <p><strong>Age:</strong> {patient.age} years | <strong>Gender:</strong> {patient.gender}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tabs for different types of history
    tab1, tab2, tab3, tab4 = st.tabs(["Consultations", "Prescriptions", "Investigations", "Referrals"])
    
    with tab1:
        st.subheader("Consultation History")
        consultations = db.get_patient_consultations(patient.id)
        
        if consultations:
            for consult in consultations:
                with st.expander(f"Consultation on {consult.consultation_date.strftime('%Y-%m-%d %H:%M')} - Dr. {consult.doctor_name}", expanded=False):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Chief Complaint:** {consult.chief_complaint}")
                        st.write(f"**Diagnosis:** {consult.diagnosis}")
                        if consult.assessment:
                            st.write(f"**Assessment:** {consult.assessment}")
                    
                    with col2:
                        if consult.history_of_present_illness:
                            st.write(f"**History:** {consult.history_of_present_illness}")
                        if consult.examination_findings:
                            st.write(f"**Examination:** {consult.examination_findings}")
                        if consult.treatment_plan:
                            st.write(f"**Treatment Plan:** {consult.treatment_plan}")
        else:
            st.info("No consultation history found for this patient.")
    
    with tab2:
        st.subheader("Prescription History")
        prescriptions = db.get_patient_prescriptions(patient.id, active_only=False)
        
        if prescriptions:
            for rx in prescriptions:
                status_color = "🟢" if rx.status == 'Active' else "⚪"
                st.write(f"{status_color} **{rx.drug_name}** {rx.strength} - {rx.dosage} for {rx.duration}")
                st.write(f"   *Started: {rx.start_date.strftime('%Y-%m-%d')} | Status: {rx.status}*")
                if rx.instructions:
                    st.write(f"   *Instructions: {rx.instructions}*")
                st.write("---")
        else:
            st.info("No prescription history found for this patient.")
    
    with tab3:
        st.subheader("Investigation History")
        investigations = db.get_patient_investigations(patient.id)
        
        if investigations:
            for inv in investigations:
                status_color = "🔵" if inv.status == 'Requested' else "🟢" if inv.status == 'Completed' else "🟡"
                st.write(f"{status_color} **{inv.test_name}** - {inv.urgency} ({inv.status})")
                st.write(f"   *Ordered: {inv.id} | Type: {inv.test_type}*")
                if inv.results:
                    st.write(f"   **Results:** {inv.results}")
                st.write("---")
        else:
            st.info("No investigation history found for this patient.")
    
    with tab4:
        st.subheader("Referral History")
        referrals = db.get_patient_referrals(patient.id)
        
        if referrals:
            for ref in referrals:
                status_color = "🟡" if ref.status == 'Pending' else "🟢" if ref.status == 'Accepted' else "🔵"
                st.write(f"{status_color} **{ref.referred_to_specialty}** - {ref.urgency} ({ref.status})")
                st.write(f"   *Referred to: Dr. {ref.referred_to_doctor} at {ref.referred_to_facility}*")
                if ref.reason:
                    st.write(f"   **Reason:** {ref.reason}")
                if ref.feedback:
                    st.write(f"   **Feedback:** {ref.feedback}")
                st.write("---")
        else:
            st.info("No referral history found for this patient.")

def drug_formulary():
    st.markdown('<div class="section-header">💊 Drug Formulary</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Drug Search", "Interaction Checker"])
    
    with tab1:
        search_term = st.text_input("Search for drugs (generic or brand name)")
        
        if search_term:
            results = formulary.search_drugs(search_term)
            
            if not results.empty:
                st.write(f"Found {len(results)} matching drugs:")
                
                for _, drug in results.iterrows():
                    with st.expander(f"💊 {drug['generic_name']} ({drug['therapeutic_class']})", expanded=False):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Brand Names:** {', '.join(drug['brand_names'])}")
                            st.write(f"**Formulations:** {', '.join(drug['formulations'])}")
                            st.write(f"**Strengths:** {', '.join(drug['strengths'])}")
                            st.write(f"**Category:** {drug['category']}")
                        
                        with col2:
                            st.write(f"**Availability:** {'✅ Available' if drug['available'] else '❌ Not Available'}")
                            st.write(f"**Stock Level:** {drug['stock_level']}")
                            
                            if drug['side_effects']:
                                st.write(f"**Common Side Effects:** {', '.join(drug['side_effects'])}")
                            
                            if drug['contraindications']:
                                st.write(f"**Contraindications:** {', '.join(drug['contraindications'])}")
            else:
                st.info("No drugs found matching your search term.")
    
    with tab2:
        st.subheader("Drug Interaction Checker")
        
        col1, col2 = st.columns(2)
        
        with col1:
            drug1_search = st.text_input("Search Drug 1")
            if drug1_search:
                results1 = formulary.search_drugs(drug1_search)
                if not results1.empty:
                    selected_drug1 = st.selectbox(
                        "Select Drug 1",
                        results1['generic_name'].tolist(),
                        key="interaction_drug1"
                    )
                    drug1_id = results1[results1['generic_name'] == selected_drug1]['drug_id'].iloc[0]
        
        with col2:
            drug2_search = st.text_input("Search Drug 2")
            if drug2_search:
                results2 = formulary.search_drugs(drug2_search)
                if not results2.empty:
                    selected_drug2 = st.selectbox(
                        "Select Drug 2",
                        results2['generic_name'].tolist(),
                        key="interaction_drug2"
                    )
                    drug2_id = results2[results2['generic_name'] == selected_drug2]['drug_id'].iloc[0]
        
        if st.button("Check Interaction") and 'drug1_id' in locals() and 'drug2_id' in locals():
            interaction = formulary.check_drug_interaction(drug1_id, drug2_id)
            if interaction:
                st.warning(f"⚠️ **Drug Interaction Found:**")
                st.write(f"**Severity:** {interaction['severity']}")
                st.write(f"**Description:** {interaction['description']}")
                st.write(f"**Recommendation:** {interaction['recommendation']}")
            else:
                st.success("✅ No significant interactions found between these drugs")

def user_management():
    if st.session_state.user.role != 'admin':
        st.warning("You need administrator privileges to access this page.")
        return
    
    st.markdown('<div class="section-header">👥 User Management</div>', unsafe_allow_html=True)
    
    st.info("User management functionality would be implemented here for adding new doctors, nurses, and administrative staff.")

def main():
    initialize_session_state()
    
    if st.session_state.user is None:
        login_page()
    else:
        main_app()

if __name__ == "__main__":
    main()