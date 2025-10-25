import streamlit as st

# ------------------- Data -------------------
modules_data = [
    {
        "id": 1,
        "category": "Clinical",
        "name": "Clinical Module",
        "modules": [
            {"id": 1, "name": "Unified Digital Registration & Appointment Scheduler"},
            {"id": 2, "name": "Digital Vitals Logging Module"},
            {"id": 3, "name": "Complaint & Query Management Portal"},
            {"id": 4, "name": "Consultation & E-Prescription Platform"},
            {"id": 5, "name": "Pharmacy Information System (PIS)"},
            {"id": 6, "name": "Triage Management Software"},
            {"id": 7, "name": "Diagnostics & Laboratory Information System (LIS)"},
            {"id": 8, "name": "Diagnostics & Therapeutic Information System (DTIS)"},
            {"id": 9, "name": "Hospital Billing Management Software"},
            {"id": 10, "name": "Drug Interactions & ADR Reporting Module"}
        ]
    },
    {
        "id": 2,
        "category": "Emergency",
        "name": "Emergency & Legal Modules",
        "modules": [
            {"id": 11, "name": "Emergency Case Management Software"},
            {"id": 12, "name": "Admission and Bed Management System"},
            {"id": 13, "name": "Medico-Legal Case (MLC) Documentation System"},
            {"id": 14, "name": "AMA (Against Medical Advice) Workflow Automation"},
            {"id": 15, "name": "Brought Dead Record System"},
            {"id": 16, "name": "Digital Security Logging System"}
        ]
    },
    {
        "id": 3,
        "category": "Support",
        "name": "Support & Facility Modules",
        "modules": [
            {"id": 17, "name": "Diet & Nutrition Management Software"},
            {"id": 18, "name": "Food and Beverages (Kitchen) Module"},
            {"id": 19, "name": "Food & Beverage (F&B) Order Management System"},
            {"id": 20, "name": "Physiotherapy Record & Scheduling System"},
            {"id": 21, "name": "Occupational Therapy Module"},
            {"id": 22, "name": "ICU Digital Monitoring & Documentation Module"},
            {"id": 23, "name": "Ward Management Software"},
            {"id": 24, "name": "Operation Theatre Scheduling & Workflow Software"},
            {"id": 25, "name": "Medical Health Check (MHC) Management System"},
            {"id": 26, "name": "Nursing Deployment & Workflow Management System"}
        ]
    },
    {
        "id": 4,
        "category": "Infrastructure",
        "name": "Engineering & Infrastructure Modules",
        "modules": [
            {"id": 27, "name": "Biomedical Equipment Management System"},
            {"id": 28, "name": "Patient Porter System"},
            {"id": 29, "name": "Medical Gas Usage Tracking Module"},
            {"id": 30, "name": "Patient Feedback Management System"},
            {"id": 31, "name": "Outsourced Test Integration Software"},
            {"id": 32, "name": "Discharge Summary Management Module"},
            {"id": 33, "name": "Housekeeping & Bio-Medical Waste Management System"},
            {"id": 34, "name": "AV Documentation and Retrieval System"}
        ]
    },
    {
        "id": 5,
        "category": "HR",
        "name": "HR & Admin Modules",
        "modules": [
            {"id": 35, "name": "Statutory and Regulatory Compliance Management System"},
            {"id": 36, "name": "Mortuary Record Management System"},
            {"id": 37, "name": "Complaints and Issue Tracker Module"},
            {"id": 38, "name": "Transplant Case Management System"},
            {"id": 39, "name": "CSSD Workflow Management System"},
            {"id": 40, "name": "Laundry and Linen Management Module"},
            {"id": 41, "name": "HR & Training Management Platform"},
            {"id": 42, "name": "Performance Review Module for HR/Employees"},
            {"id": 43, "name": "Narcotics Medication Control & Record Management Software"},
            {"id": 44, "name": "Housekeeping Deployment & Waste Management System"},
            {"id": 45, "name": "IT Management Module"}
        ]
    },
    {
        "id": 6,
        "category": "Finance",
        "name": "Finance & Compliance Modules",
        "modules": [
            {"id": 46, "name": "Operations Management Dashboard"},
            {"id": 47, "name": "Accounts & Finance Automation System"},
            {"id": 48, "name": "Quality & Compliance Management Dashboard"},
            {"id": 49, "name": "Digital Accreditation Management System"},
            {"id": 50, "name": "Corporate Tie-ups Management Module"},
            {"id": 51, "name": "Insurance & Claims Management Portal"}
        ]
    },
    {
        "id": 7,
        "category": "Supply",
        "name": "Supply Chain & AI Modules",
        "modules": [
            {"id": 52, "name": "General Purchase and Store Module"},
            {"id": 53, "name": "Medication Error, ADR, and Materiovigilance Monitoring Module"},
            {"id": 54, "name": "Non-Communicable Diseases (NCD) Prevention Chatbot"}
        ]
    }
]

# ------------------- Streamlit App -------------------
st.set_page_config(page_title="Hospital Modules Dashboard", layout="wide")
st.title("🏥 Hospital Modules Dashboard")

# Sidebar for category selection
category_names = [cat["category"] for cat in modules_data]
selected_category = st.sidebar.selectbox("Select Module Category", category_names)

# Find selected category
category = next((cat for cat in modules_data if cat["category"] == selected_category), None)

if category:
    st.header(f"{category['name']}")
    
    # Display modules in collapsible expanders
    for module in category["modules"]:
        with st.expander(f"{module['id']}. {module['name']}"):
            st.write(f"Details about **{module['name']}** can be added here.")
            # Optional button for more actions
            if st.button(f"Open {module['name']}", key=module['id']):
                st.success(f"You clicked on **{module['name']}**")
else:
    st.warning("Category not found")
