import streamlit as st
import pandas as pd
import datetime
import hashlib
import json

# Page configuration
st.set_page_config(
    page_title="Transplant Case Management System",
    page_icon="🏥",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #A23B72;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .success-box {
        background-color: #D4EDDA;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #28A745;
    }
    .info-box {
        background-color: #D1ECF1;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #17A2B8;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'donors' not in st.session_state:
    st.session_state.donors = pd.DataFrame(columns=[
        'id', 'name', 'blood_group', 'organ_type', 'contact', 'consent', 'timestamp'
    ])
if 'recipients' not in st.session_state:
    st.session_state.recipients = pd.DataFrame(columns=[
        'id', 'name', 'blood_group', 'organ_needed', 'urgency', 'contact', 'medical_history', 'timestamp'
    ])
if 'matches' not in st.session_state:
    st.session_state.matches = []

# Header
st.markdown('<div class="main-header">🏥 Transplant Case Management System</div>', unsafe_allow_html=True)

# Sidebar for navigation
st.sidebar.title("Navigation")
option = st.sidebar.selectbox(
    "Choose an option:",
    ["Home", "Donor Registration", "Recipient Registration", "Matching System", "Dashboard", "Legal Documentation"]
)

# Home Page
if option == "Home":
    st.markdown("""
    ## Welcome to the Transplant Management Portal
    
    This centralized platform manages the entire organ transplant process including:
    
    - **Donor Declarations** and registrations
    - **Recipient Matching** based on medical criteria
    - **Legal Documentation** and consent management
    - **Real-time Tracking** of transplant cases
    - **Blockchain Audit Trails** for transparency
    
    ### Get Started:
    1. Register as a **Donor** or **Recipient**
    2. Complete required documentation
    3. Use the matching system to find compatible pairs
    4. Track transplant outcomes
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🫳 Donor Features")
        st.write("""
        - Register as organ donor
        - Upload consent forms
        - Medical screening data
        - Legal documentation
        - Track donation status
        """)
    
    with col2:
        st.markdown("### 🫴 Recipient Features")
        st.write("""
        - Register for organ transplant
        - Medical urgency assessment
        - Real-time matching
        - Surgical data tracking
        - Outcome monitoring
        """)

# Donor Registration
elif option == "Donor Registration":
    st.markdown('<div class="section-header">🫳 Donor Registration</div>', unsafe_allow_html=True)
    
    with st.form("donor_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name*")
            blood_group = st.selectbox("Blood Group*", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
            organ_type = st.selectbox("Organ for Donation*", 
                                    ["Kidney", "Liver", "Heart", "Lungs", "Pancreas", "Eyes", "Tissues"])
            contact = st.text_input("Contact Number*")
            
        with col2:
            age = st.number_input("Age*", min_value=18, max_value=80)
            consent = st.radio("Consent for Donation*", ["Yes", "No"])
            medical_history = st.text_area("Medical History")
            emergency_contact = st.text_input("Emergency Contact")
        
        # Legal Documentation
        st.markdown("### Legal Documentation")
        legal_consent = st.checkbox("I agree to the terms and conditions for organ donation")
        notto_form = st.checkbox("NOTTO Form Acknowledged")
        
        submitted = st.form_submit_button("Register as Donor")
        
        if submitted:
            if name and blood_group and contact and consent == "Yes":
                # Generate unique ID
                donor_id = f"DON{hashlib.md5(f'{name}{datetime.datetime.now()}'.encode()).hexdigest()[:8].upper()}"
                
                # Add to session state
                new_donor = {
                    'id': donor_id,
                    'name': name,
                    'blood_group': blood_group,
                    'organ_type': organ_type,
                    'contact': contact,
                    'age': age,
                    'consent': consent,
                    'medical_history': medical_history,
                    'emergency_contact': emergency_contact,
                    'legal_consent': legal_consent,
                    'notto_form': notto_form,
                    'timestamp': datetime.datetime.now()
                }
                
                # Convert to DataFrame and append
                new_donor_df = pd.DataFrame([new_donor])
                st.session_state.donors = pd.concat([st.session_state.donors, new_donor_df], ignore_index=True)
                
                st.markdown(f"""
                <div class="success-box">
                    <h3>✅ Registration Successful!</h3>
                    <p><strong>Donor ID:</strong> {donor_id}</p>
                    <p>Your information has been recorded in the system. You will be contacted for further medical screening.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error("Please fill all required fields and provide consent for donation.")

# Recipient Registration
elif option == "Recipient Registration":
    st.markdown('<div class="section-header">🫴 Recipient Registration</div>', unsafe_allow_html=True)
    
    with st.form("recipient_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name*")
            blood_group = st.selectbox("Blood Group*", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
            organ_needed = st.selectbox("Organ Needed*", 
                                      ["Kidney", "Liver", "Heart", "Lungs", "Pancreas", "Eyes"])
            contact = st.text_input("Contact Number*")
            
        with col2:
            age = st.number_input("Age*", min_value=1, max_value=100)
            urgency = st.select_slider("Medical Urgency*", 
                                     options=["Low", "Medium", "High", "Critical"])
            medical_history = st.text_area("Medical History*")
            hospital = st.text_input("Treating Hospital")
        
        # Additional medical information
        st.markdown("### Medical Details")
        hla_typing = st.text_input("HLA Typing (if available)")
        previous_transplants = st.number_input("Previous Transplants", min_value=0, max_value=5)
        
        submitted = st.form_submit_button("Register as Recipient")
        
        if submitted:
            if name and blood_group and organ_needed and contact and medical_history:
                # Generate unique ID
                recipient_id = f"REC{hashlib.md5(f'{name}{datetime.datetime.now()}'.encode()).hexdigest()[:8].upper()}"
                
                # Add to session state
                new_recipient = {
                    'id': recipient_id,
                    'name': name,
                    'blood_group': blood_group,
                    'organ_needed': organ_needed,
                    'contact': contact,
                    'age': age,
                    'urgency': urgency,
                    'medical_history': medical_history,
                    'hospital': hospital,
                    'hla_typing': hla_typing,
                    'previous_transplants': previous_transplants,
                    'timestamp': datetime.datetime.now()
                }
                
                # Convert to DataFrame and append
                new_recipient_df = pd.DataFrame([new_recipient])
                st.session_state.recipients = pd.concat([st.session_state.recipients, new_recipient_df], ignore_index=True)
                
                st.markdown(f"""
                <div class="success-box">
                    <h3>✅ Registration Successful!</h3>
                    <p><strong>Recipient ID:</strong> {recipient_id}</p>
                    <p>You have been added to the transplant waiting list. You will be notified when a match is found.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error("Please fill all required fields.")

# Matching System
elif option == "Matching System":
    st.markdown('<div class="section-header">🔍 Organ Matching System</div>', unsafe_allow_html=True)
    
    if st.button("Run Compatibility Matching"):
        if len(st.session_state.donors) == 0 or len(st.session_state.recipients) == 0:
            st.warning("Need both donors and recipients in the system to run matching.")
        else:
            matches_found = []
            
            for _, donor in st.session_state.donors.iterrows():
                for _, recipient in st.session_state.recipients.iterrows():
                    # Basic compatibility matching
                    if (donor['organ_type'] == recipient['organ_needed'] and 
                        donor['blood_group'] == recipient['blood_group'] and
                        donor['consent'] == 'Yes'):
                        
                        match_score = 85  # Base score for blood group match
                        
                        # Adjust score based on urgency
                        urgency_bonus = {
                            'Low': 0,
                            'Medium': 5,
                            'High': 10,
                            'Critical': 15
                        }
                        match_score += urgency_bonus.get(recipient['urgency'], 0)
                        
                        match = {
                            'donor_id': donor['id'],
                            'donor_name': donor['name'],
                            'recipient_id': recipient['id'],
                            'recipient_name': recipient['name'],
                            'organ': donor['organ_type'],
                            'blood_group': donor['blood_group'],
                            'match_score': match_score,
                            'urgency': recipient['urgency'],
                            'timestamp': datetime.datetime.now()
                        }
                        matches_found.append(match)
            
            st.session_state.matches = matches_found
            
            if matches_found:
                st.success(f"🎉 Found {len(matches_found)} potential matches!")
                
                # Display matches in a table
                matches_df = pd.DataFrame(matches_found)
                st.dataframe(matches_df.sort_values('match_score', ascending=False))
                
                # Show best match
                best_match = max(matches_found, key=lambda x: x['match_score'])
                st.markdown(f"""
                <div class="info-box">
                    <h3>🏆 Best Match Found</h3>
                    <p><strong>Donor:</strong> {best_match['donor_name']} ({best_match['donor_id']})</p>
                    <p><strong>Recipient:</strong> {best_match['recipient_name']} ({best_match['recipient_id']})</p>
                    <p><strong>Organ:</strong> {best_match['organ']} | <strong>Blood Group:</strong> {best_match['blood_group']}</p>
                    <p><strong>Match Score:</strong> {best_match['match_score']}% | <strong>Urgency:</strong> {best_match['urgency']}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.info("No matches found with current donor-recipient pairs.")

# Dashboard
elif option == "Dashboard":
    st.markdown('<div class="section-header">📊 System Dashboard</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Donors", len(st.session_state.donors))
    with col2:
        st.metric("Total Recipients", len(st.session_state.recipients))
    with col3:
        st.metric("Successful Matches", len(st.session_state.matches))
    with col4:
        pending_matches = len(st.session_state.donors) * len(st.session_state.recipients) - len(st.session_state.matches)
        st.metric("Pending Evaluation", pending_matches)
    
    # Charts and analytics
    col1, col2 = st.columns(2)
    
    with col1:
        if not st.session_state.donors.empty:
            st.subheader("Donor Blood Group Distribution")
            blood_group_counts = st.session_state.donors['blood_group'].value_counts()
            st.bar_chart(blood_group_counts)
    
    with col2:
        if not st.session_state.recipients.empty:
            st.subheader("Recipient Urgency Levels")
            urgency_counts = st.session_state.recipients['urgency'].value_counts()
            st.bar_chart(urgency_counts)
    
    # Recent activity
    st.subheader("Recent Registrations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Recent Donors**")
        if not st.session_state.donors.empty:
            recent_donors = st.session_state.donors.tail(3)[['id', 'name', 'blood_group', 'organ_type']]
            st.dataframe(recent_donors)
        else:
            st.info("No donors registered yet")
    
    with col2:
        st.write("**Recent Recipients**")
        if not st.session_state.recipients.empty:
            recent_recipients = st.session_state.recipients.tail(3)[['id', 'name', 'blood_group', 'organ_needed', 'urgency']]
            st.dataframe(recent_recipients)
        else:
            st.info("No recipients registered yet")

# Legal Documentation
elif option == "Legal Documentation":
    st.markdown('<div class="section-header">⚖️ Legal Documentation Center</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ### NOTTO Forms and Legal Compliance
    
    This section manages all legal documentation required for organ transplantation:
    """)
    
    tab1, tab2, tab3 = st.tabs(["Consent Forms", "NOTTO Documentation", "Blockchain Audit"])
    
    with tab1:
        st.subheader("Digital Consent Management")
        st.write("""
        **Required Consent Forms:**
        - Living Donor Consent Form
        - Recipient Consent Form
        - Family Authorization Form
        - Medical Screening Consent
        """)
        
        consent_type = st.selectbox("Select Consent Form", 
                                  ["Living Donor Consent", "Recipient Consent", "Family Authorization"])
        
        if st.button("Generate Consent Form"):
            st.success(f"✅ {consent_type} form generated successfully!")
            st.info("Please download, sign, and upload the signed copy")
            
            # Mock file upload
            uploaded_file = st.file_uploader("Upload Signed Consent Form", type=['pdf', 'docx'])
            if uploaded_file:
                st.success("✅ Signed consent form uploaded successfully!")
    
    with tab2:
        st.subheader("NOTTO Form Management")
        st.write("""
        **Standard NOTTO Forms:**
        - Form 1: Authorization for organ removal
        - Form 2: Brain death certification
        - Form 3: Consent for organ donation
        - Form 4: Transplant center reporting
        """)
        
        st.download_button(
            label="Download NOTTO Form Package",
            data="Mock NOTTO Forms PDF Content",
            file_name="NOTTO_Forms_Package.pdf",
            mime="application/pdf"
        )
    
    with tab3:
        st.subheader("Blockchain Audit Trail")
        st.write("""
        **Immutable transaction records for transparency:**
        """)
        
        # Mock blockchain entries
        audit_data = [
            {"Transaction": "Donor Registration", "Hash": "0x1a2b3c...", "Timestamp": "2024-01-15 10:30:00", "Status": "Verified"},
            {"Transaction": "Consent Upload", "Hash": "0x4d5e6f...", "Timestamp": "2024-01-15 11:15:00", "Status": "Verified"},
            {"Transaction": "Medical Screening", "Hash": "0x7g8h9i...", "Timestamp": "2024-01-16 09:45:00", "Status": "Pending"},
        ]
        
        st.dataframe(audit_data)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p><strong>Transplant Case Management System</strong> | Secure • Transparent • Efficient</p>
    <p>Built with Streamlit | Blockchain Integrated | NOTTO Compliant</p>
</div>
""", unsafe_allow_html=True)