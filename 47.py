import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import io
import base64

# Page configuration
st.set_page_config(
    page_title="Digital Accreditation Management System",
    page_icon="🏥",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2e86ab;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2e86ab;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #2e86ab;
        margin-bottom: 1rem;
    }
    .compliance-status {
        padding: 0.5rem;
        border-radius: 5px;
        text-align: center;
        font-weight: bold;
    }
    .compliant {
        background-color: #d4edda;
        color: #155724;
    }
    .non-compliant {
        background-color: #f8d7da;
        color: #721c24;
    }
    .pending {
        background-color: #fff3cd;
        color: #856404;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🏥 Digital Accreditation Management System</div>', unsafe_allow_html=True)

# Initialize session state for data storage
if 'documents' not in st.session_state:
    st.session_state.documents = []
if 'audits' not in st.session_state:
    st.session_state.audits = []
if 'compliance_data' not in st.session_state:
    st.session_state.compliance_data = []

# Sample data generation
def generate_sample_documents():
    return pd.DataFrame({
        'Document ID': [f'DOC-{i:03d}' for i in range(1, 11)],
        'Document Name': [f'Policy_{i}' for i in range(1, 11)],
        'Version': [f'v{i}.0' for i in range(1, 11)],
        'Document Type': np.random.choice(['Policy', 'Procedure', 'Form', 'Record'], 10),
        'Accreditation': np.random.choice(['NABH', 'NABL', 'NIRF', 'NMC', 'NACC'], 10),
        'Status': np.random.choice(['Approved', 'Pending Review', 'Draft', 'Archived'], 10),
        'Last Updated': [datetime.now() - timedelta(days=np.random.randint(1, 365)) for _ in range(10)],
        'Owner': [f'Department {i}' for i in range(1, 11)]
    })

def generate_sample_audits():
    return pd.DataFrame({
        'Audit ID': [f'AUD-{i:03d}' for i in range(1, 6)],
        'Accreditation': ['NABH', 'NABL', 'NIRF', 'NMC', 'NACC'],
        'Type': ['Internal', 'External', 'Surveillance', 'Recertification', 'Internal'],
        'Scheduled Date': [datetime.now() + timedelta(days=i*30) for i in range(1, 6)],
        'Status': ['Scheduled', 'In Progress', 'Scheduled', 'Completed', 'Scheduled'],
        'Auditor': ['Auditor A', 'Auditor B', 'Auditor C', 'Auditor D', 'Auditor E'],
        'Findings': [0, 3, 0, 5, 0]
    })

def generate_compliance_data():
    standards = ['NABH Standard 1', 'NABH Standard 2', 'NABL ISO 15189', 'NIRF Parameter 1', 'NMC Regulation 1']
    return pd.DataFrame({
        'Standard': standards,
        'Description': [f'Compliance requirement for {std}' for std in standards],
        'Status': ['Compliant', 'Non-Compliant', 'Compliant', 'Pending', 'Compliant'],
        'Due Date': [datetime.now() + timedelta(days=i*60) for i in range(5)],
        'Responsible Dept': ['Quality', 'Lab', 'Admin', 'Academic', 'Medical'],
        'Evidence Count': [5, 2, 8, 1, 6]
    })

# Sidebar for navigation
st.sidebar.title("Navigation")
section = st.sidebar.radio("Go to:", [
    "Dashboard",
    "Document Control",
    "Audit Management", 
    "Compliance Tracking",
    "Training Logs",
    "Evidence Upload",
    "Reports & Analytics"
])

# Accreditation selector
accreditations = st.sidebar.multiselect(
    "Filter by Accreditation:",
    ["NABH", "NABL", "NIRF", "NMC", "NACC"],
    default=["NABH", "NABL", "NIRF", "NMC", "NACC"]
)

# Main application logic
if section == "Dashboard":
    st.markdown('<div class="section-header">📊 Accreditation Dashboard</div>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Documents", "156", "12 New")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Pending Audits", "3", "1 Due Soon")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Compliance Rate", "82%", "+5%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Open Findings", "8", "-2")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Recent activities and alerts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Recent Documents")
        documents_df = generate_sample_documents()
        st.dataframe(documents_df.head(5), use_container_width=True)
    
    with col2:
        st.subheader("Upcoming Audits")
        audits_df = generate_sample_audits()
        st.dataframe(audits_df, use_container_width=True)
        
        # Alert for upcoming audits
        st.subheader("Alerts")
        for _, audit in audits_df.iterrows():
            days_until = (audit['Scheduled Date'] - datetime.now()).days
            if 0 <= days_until <= 7:
                st.warning(f"🚨 {audit['Accreditation']} audit in {days_until} days")

elif section == "Document Control":
    st.markdown('<div class="section-header">📄 Document Control Center</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Document repository
        st.subheader("Document Repository")
        documents_df = generate_sample_documents()
        filtered_docs = documents_df[documents_df['Accreditation'].isin(accreditations)]
        st.dataframe(filtered_docs, use_container_width=True)
    
    with col2:
        # Document upload
        st.subheader("Upload New Document")
        with st.form("document_upload"):
            doc_name = st.text_input("Document Name")
            doc_type = st.selectbox("Document Type", ["Policy", "Procedure", "Form", "Record", "Guideline"])
            accreditation = st.selectbox("Accreditation", ["NABH", "NABL", "NIRF", "NMC", "NACC"])
            version = st.text_input("Version", "v1.0")
            owner = st.text_input("Document Owner")
            uploaded_file = st.file_uploader("Upload Document", type=['pdf', 'doc', 'docx'])
            
            if st.form_submit_button("Submit Document"):
                if uploaded_file is not None:
                    st.success(f"Document '{doc_name}' uploaded successfully!")
                    # Here you would save the file and metadata to your database
    
    # Document validation and version control
    st.subheader("Document Validation & Version Control")
    selected_doc = st.selectbox("Select Document for Review", documents_df['Document Name'].tolist())
    
    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Current Version", "v2.0")
        st.selectbox("Review Status", ["Approved", "Pending Review", "Revisions Required"])
        st.text_area("Review Comments", "Document meets all accreditation requirements.")
    
    with col2:
        st.date_input("Effective Date", datetime.now())
        st.date_input("Review Date", datetime.now() + timedelta(days=365))
        if st.button("Create New Version"):
            st.success("New version created successfully!")

elif section == "Audit Management":
    st.markdown('<div class="section-header">🔍 Audit Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Audit schedule
        st.subheader("Audit Schedule")
        audits_df = generate_sample_audits()
        filtered_audits = audits_df[audits_df['Accreditation'].isin(accreditations)]
        st.dataframe(filtered_audits, use_container_width=True)
    
    with col2:
        # Schedule new audit
        st.subheader("Schedule New Audit")
        with st.form("audit_scheduling"):
            audit_type = st.selectbox("Audit Type", ["Internal", "External", "Surveillance", "Recertification"])
            accreditation = st.selectbox("Accreditation Body", ["NABH", "NABL", "NIRF", "NMC", "NACC"])
            scheduled_date = st.date_input("Scheduled Date")
            auditor = st.text_input("Lead Auditor")
            
            if st.form_submit_button("Schedule Audit"):
                st.success(f"{accreditation} audit scheduled successfully!")
    
    # Audit execution
    st.subheader("Audit Execution")
    selected_audit = st.selectbox("Select Audit for Execution", audits_df['Audit ID'].tolist())
    
    tab1, tab2, tab3 = st.tabs(["Checklist", "Findings", "Evidence"])
    
    with tab1:
        st.write("Audit Checklist")
        # Simulated checklist
        checklist_items = [
            "Document Control System in place",
            "Staff training records available",
            "Equipment calibration up to date",
            "Quality metrics being monitored"
        ]
        for item in checklist_items:
            st.checkbox(item)
    
    with tab2:
        st.write("Audit Findings")
        findings_df = pd.DataFrame({
            'Finding': ['Incomplete documentation', 'Staff training overdue', 'Calibration records missing'],
            'Severity': ['Major', 'Minor', 'Major'],
            'Status': ['Open', 'Open', 'Closed'],
            'Action Plan': ['Update documents', 'Schedule training', 'Retrieve records']
        })
        st.dataframe(findings_df, use_container_width=True)
    
    with tab3:
        st.write("Evidence Collection")
        evidence_files = st.file_uploader("Upload Audit Evidence", accept_multiple_files=True)
        if evidence_files:
            st.success(f"{len(evidence_files)} evidence file(s) uploaded")

elif section == "Compliance Tracking":
    st.markdown('<div class="section-header">✅ Compliance Tracking</div>', unsafe_allow_html=True)
    
    # Compliance dashboard
    compliance_df = generate_compliance_data()
    filtered_compliance = compliance_df[compliance_df['Standard'].str.contains('|'.join(accreditations))]
    
    # Display compliance status with colors
    for _, row in filtered_compliance.iterrows():
        col1, col2, col3 = st.columns([2, 1, 2])
        with col1:
            st.write(f"{row['Standard']}")
            st.write(row['Description'])
        with col2:
            status_class = row['Status'].lower().replace('-', '').replace(' ', '')
            st.markdown(f'<div class="compliance-status {status_class}">{row["Status"]}</div>', unsafe_allow_html=True)
        with col3:
            st.write(f"Due: {row['Due Date'].strftime('%Y-%m-%d')}")
            st.write(f"Dept: {row['Responsible Dept']}")
        st.progress(75 if row['Status'] == 'Compliant' else 25 if row['Status'] == 'Non-Compliant' else 50)
        st.divider()
    
    # Compliance mapping
    st.subheader("Compliance Mapping")
    mapping_data = pd.DataFrame({
        'Accreditation Standard': ['NABH Std 1', 'NABL ISO 15189', 'NIRF Param 1', 'NMC Reg 1'],
        'Internal Process': ['Document Control', 'Lab Testing', 'Academic Reporting', 'Medical Records'],
        'Status': ['Mapped', 'Mapped', 'Pending', 'Mapped'],
        'Last Verified': [datetime.now() - timedelta(days=30) for _ in range(4)]
    })
    st.dataframe(mapping_data, use_container_width=True)

elif section == "Training Logs":
    st.markdown('<div class="section-header">🎓 Training Logs Management</div>', unsafe_allow_html=True)
    
    # Training records
    training_data = pd.DataFrame({
        'Employee ID': [f'Emp{id:03d}' for id in range(101, 111)],
        'Employee Name': [f'Employee {i}' for i in range(1, 11)],
        'Training Topic': ['NABH Protocols', 'Safety Procedures', 'Document Control', 'Quality Systems'] * 3,
        'Accreditation': ['NABH', 'NABL', 'NIRF', 'NMC'] * 3,
        'Completion Date': [datetime.now() - timedelta(days=i*30) for i in range(10)],
        'Status': ['Completed', 'Completed', 'In Progress', 'Not Started'] * 3,
        'Certificate': ['Available', 'Available', 'Pending', 'Not Applicable'] * 3
    })
    
    st.dataframe(training_data, use_container_width=True)
    
    # Add training record
    with st.form("add_training"):
        st.subheader("Add Training Record")
        col1, col2 = st.columns(2)
        with col1:
            emp_name = st.text_input("Employee Name")
            training_topic = st.text_input("Training Topic")
            accreditation = st.selectbox("Related Accreditation", ["NABH", "NABL", "NIRF", "NMC", "NACC"])
        with col2:
            completion_date = st.date_input("Completion Date")
            status = st.selectbox("Status", ["Completed", "In Progress", "Not Started"])
            certificate = st.file_uploader("Upload Certificate", type=['pdf'])
        
        if st.form_submit_button("Add Training Record"):
            st.success("Training record added successfully!")

elif section == "Evidence Upload":
    st.markdown('<div class="section-header">📎 Evidence Upload Center</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Bulk evidence upload
        st.subheader("Bulk Evidence Upload")
        uploaded_evidence = st.file_uploader(
            "Upload Evidence Files", 
            type=['pdf', 'jpg', 'png', 'doc', 'docx', 'xlsx'],
            accept_multiple_files=True
        )
        
        if uploaded_evidence:
            st.success(f"{len(uploaded_evidence)} file(s) selected for upload")
            
            # Evidence metadata
            st.subheader("Evidence Metadata")
            evidence_type = st.selectbox("Evidence Type", ["Document", "Photo", "Record", "Certificate", "Report"])
            related_standard = st.text_input("Related Standard/Requirement")
            description = st.text_area("Description")
            
            if st.button("Upload Evidence"):
                st.success("Evidence uploaded and linked successfully!")
    
    with col2:
        # Evidence library
        st.subheader("Evidence Library")
        evidence_library = pd.DataFrame({
            'File Name': [f'evidence_{i}.pdf' for i in range(1, 6)],
            'Type': ['Document', 'Photo', 'Record', 'Certificate', 'Report'],
            'Related Standard': ['NABH Std 1', 'NABL ISO 15189', 'NIRF Param 1', 'NMC Reg 1', 'NACC Standard'],
            'Upload Date': [datetime.now() - timedelta(days=i) for i in range(5, 0, -1)],
            'Status': ['Verified', 'Pending', 'Verified', 'Rejected', 'Verified']
        })
        st.dataframe(evidence_library, use_container_width=True)

elif section == "Reports & Analytics":
    st.markdown('<div class="section-header">📈 Reports & Analytics</div>', unsafe_allow_html=True)
    
    # Report generation options
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Reports")
        report_type = st.selectbox("Report Type", [
            "Compliance Status Report",
            "Audit Summary Report",
            "Document Control Report",
            "Training Compliance Report",
            "Accreditation Readiness Report"
        ])
        
        date_range = st.date_input(
            "Report Period",
            [datetime.now() - timedelta(days=90), datetime.now()]
        )
        
        if st.button("Generate Report"):
            with st.spinner("Generating report..."):
                # Simulate report generation
                import time
                time.sleep(2)
                
                # Sample report data
                report_data = pd.DataFrame({
                    'Metric': ['Total Documents', 'Compliance Rate', 'Completed Audits', 'Open Findings', 'Training Completion'],
                    'Value': [156, '82%', 12, 8, '78%'],
                    'Trend': ['↑', '↑', '→', '↓', '↑']
                })
                
                st.success("Report generated successfully!")
                st.dataframe(report_data, use_container_width=True)
                
                # Download button
                csv = report_data.to_csv(index=False)
                st.download_button(
                    label="Download Report as CSV",
                    data=csv,
                    file_name=f"{report_type.replace(' ', '')}{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    
    with col2:
        st.subheader("Regulatory Submissions")
        st.info("Prepare and submit compliance reports to accreditation bodies")
        
        submission_type = st.selectbox("Submission Type", [
            "NABH Application",
            "NABL Surveillance",
            "NIRF Data Submission",
            "NMC Compliance Report",
            "NACC Accreditation"
        ])
        
        if st.button("Prepare Submission Package"):
            st.success("Submission package prepared successfully!")
            st.write("*Included Documents:*")
            st.write("- Compliance Status Report")
            st.write("- Audit Summary")
            st.write("- Document Control Evidence")
            st.write("- Training Records")

# Footer
st.markdown("---")
st.markdown("*Digital Accreditation Management System* | Centralized platform for NABH/NABL/NIRF/NMC/NACC compliance")