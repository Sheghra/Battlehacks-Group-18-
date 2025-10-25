import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import hashlib
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Narcotics Control & Record Management",
    page_icon="💊",
    layout="wide"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        color: #8e44ad;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
        background: linear-gradient(135deg, #8e44ad, #3498db);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.6rem;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        font-weight: bold;
        border-bottom: 2px solid #8e44ad;
        padding-bottom: 0.5rem;
    }
    .kpi-card {
        background: linear-gradient(135deg, #8e44ad 0%, #3498db 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1.2rem;
        border-radius: 10px;
        border-left: 5px solid #8e44ad;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .status-approved { background-color: #d4edda; color: #155724; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-pending { background-color: #fff3cd; color: #856404; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-rejected { background-color: #f8d7da; color: #721c24; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .status-administered { background-color: #cce7ff; color: #004085; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .stock-critical { background-color: #e74c3c; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .stock-low { background-color: #f39c12; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .stock-adequate { background-color: #27ae60; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; }
    .alert-critical { background-color: #e74c3c; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .alert-warning { background-color: #f39c12; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .alert-info { background-color: #3498db; color: white; padding: 0.5rem; border-radius: 5px; margin: 0.2rem 0; }
    .security-high { border: 2px solid #e74c3c; padding: 1rem; border-radius: 10px; background-color: #fff5f5; }
    .transaction-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #8e44ad;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">💊 Narcotics Control & Record Management</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Secure, Role-Based Software for Controlled Substance Management</div>', unsafe_allow_html=True)

# Authentication System
def authenticate_user(username, password, role):
    """Simple authentication system - in production, use proper auth"""
    users = {
        'admin': {'password': 'admin123', 'role': 'Administrator'},
        'pharmacist': {'password': 'pharma123', 'role': 'Pharmacist'},
        'nurse': {'password': 'nurse123', 'role': 'Nurse'},
        'doctor': {'password': 'doctor123', 'role': 'Doctor'}
    }
    
    if username in users and users[username]['password'] == password:
        if role == users[username]['role']:
            return True
    return False

# Sample data generation functions
def generate_controlled_substances():
    substances = [
        {'Name': 'Morphine Sulfate', 'Schedule': 'II', 'Form': 'Injection', 'Strength': '10mg/mL'},
        {'Name': 'Oxycodone HCl', 'Schedule': 'II', 'Form': 'Tablet', 'Strength': '5mg'},
        {'Name': 'Fentanyl', 'Schedule': 'II', 'Form': 'Patch', 'Strength': '25mcg/hr'},
        {'Name': 'Hydromorphone', 'Schedule': 'II', 'Form': 'Injection', 'Strength': '2mg/mL'},
        {'Name': 'Codeine', 'Schedule': 'III', 'Form': 'Tablet', 'Strength': '30mg'},
        {'Name': 'Alprazolam', 'Schedule': 'IV', 'Form': 'Tablet', 'Strength': '0.5mg'},
        {'Name': 'Diazepam', 'Schedule': 'IV', 'Form': 'Tablet', 'Strength': '5mg'}
    ]
    return pd.DataFrame(substances)

def generate_inventory_data():
    substances = generate_controlled_substances()
    inventory = []
    for _, drug in substances.iterrows():
        inventory.append({
            'Drug_ID': f'DRUG-{hash(drug["Name"]) % 10000:04d}',
            'Drug_Name': drug['Name'],
            'Schedule': drug['Schedule'],
            'Form': drug['Form'],
            'Strength': drug['Strength'],
            'Current_Stock': np.random.randint(5, 100),
            'Min_Stock_Level': np.random.randint(10, 20),
            'Max_Stock_Level': np.random.randint(80, 150),
            'Last_Inventory_Date': datetime.now() - timedelta(days=np.random.randint(1, 30)),
            'Storage_Location': f'Safe-{np.random.randint(1, 5)}',
            'Supplier': f'Supplier {np.random.randint(1, 5)}'
        })
    return pd.DataFrame(inventory)

def generate_transaction_data():
    actions = ['Dispense', 'Administer', 'Return', 'Waste', 'Transfer']
    statuses = ['Pending', 'Approved', 'Rejected', 'Completed']
    inventory = generate_inventory_data()
    
    transactions = []
    for i in range(100):
        drug = inventory.iloc[np.random.randint(0, len(inventory))]
        transaction_date = datetime.now() - timedelta(days=np.random.randint(1, 90))
        
        transactions.append({
            'Transaction_ID': f'TXN-{8000 + i}',
            'Drug_ID': drug['Drug_ID'],
            'Drug_Name': drug['Drug_Name'],
            'Schedule': drug['Schedule'],
            'Action': np.random.choice(actions),
            'Quantity': np.random.randint(1, 10),
            'Patient_ID': f'PAT-{np.random.randint(1000, 9999)}' if np.random.random() > 0.2 else 'N/A',
            'Prescriber': f'Dr. {np.random.choice(["Smith", "Johnson", "Brown", "Wilson"])}',
            'Requester': f'Staff {np.random.choice(["A", "B", "C", "D"])}',
            'Approver': f'Pharmacist {np.random.choice(["X", "Y", "Z"])}',
            'Transaction_Date': transaction_date,
            'Status': np.random.choice(statuses, p=[0.1, 0.6, 0.1, 0.2]),
            'Biometric_Verified': np.random.choice([True, False], p=[0.8, 0.2]),
            'Barcode_Scanned': np.random.choice([True, False], p=[0.9, 0.1]),
            'Location': np.random.choice(['Pharmacy', 'Ward A', 'Ward B', 'ER', 'ICU']),
            'Notes': f'Transaction note {i}'
        })
    return pd.DataFrame(transactions)

def generate_audit_logs():
    actions = ['Login', 'Drug Request', 'Drug Approval', 'Drug Administration', 'Inventory Update', 'Report Generation']
    transactions = generate_transaction_data()
    
    audit_logs = []
    for _, transaction in transactions.iterrows():
        log_count = np.random.randint(1, 4)
        for i in range(log_count):
            log_date = transaction['Transaction_Date'] + timedelta(minutes=np.random.randint(1, 60*log_count))
            audit_logs.append({
                'Log_ID': f'LOG-{9000 + len(audit_logs)}',
                'Transaction_ID': transaction['Transaction_ID'],
                'User': np.random.choice(['admin', 'pharmacist', 'nurse', 'doctor']),
                'Action': np.random.choice(actions),
                'Timestamp': log_date,
                'IP_Address': f'192.168.1.{np.random.randint(1, 255)}',
                'Device_ID': f'DEV-{np.random.randint(1000, 9999)}',
                'Details': f'Performed {actions[np.random.randint(0, len(actions))]} on {transaction["Drug_Name"]}'
            })
    return pd.DataFrame(audit_logs)

# Load sample data
controlled_substances = generate_controlled_substances()
inventory_data = generate_inventory_data()
transaction_data = generate_transaction_data()
audit_logs = generate_audit_logs()

# Calculate KPIs
def calculate_narcotics_kpis():
    total_drugs = len(inventory_data)
    critical_stock = len(inventory_data[inventory_data['Current_Stock'] <= inventory_data['Min_Stock_Level']])
    low_stock = len(inventory_data[
        (inventory_data['Current_Stock'] > inventory_data['Min_Stock_Level']) & 
        (inventory_data['Current_Stock'] <= inventory_data['Min_Stock_Level'] * 1.5)
    ])
    
    total_transactions = len(transaction_data)
    pending_approvals = len(transaction_data[transaction_data['Status'] == 'Pending'])
    biometric_verified = len(transaction_data[transaction_data['Biometric_Verified'] == True])
    
    schedule_ii_count = len(inventory_data[inventory_data['Schedule'] == 'II'])
    
    return {
        'Total_Controlled_Substances': total_drugs,
        'Critical_Stock_Items': critical_stock,
        'Low_Stock_Items': low_stock,
        'Total_Transactions': total_transactions,
        'Pending_Approvals': pending_approvals,
        'Biometric_Verified_Rate': (biometric_verified / total_transactions) * 100,
        'Schedule_II_Drugs': schedule_ii_count,
        'Avg_Stock_Level': inventory_data['Current_Stock'].mean()
    }

narcotics_kpis = calculate_narcotics_kpis()

# Sidebar - Authentication
st.sidebar.title("🔐 Authentication")
username = st.sidebar.text_input("Username")
password = st.sidebar.text_input("Password", type="password")
role = st.sidebar.selectbox("Role", ["Administrator", "Pharmacist", "Doctor", "Nurse"])

if st.sidebar.button("Login"):
    if authenticate_user(username.lower(), password, role):
        st.sidebar.success(f"Welcome, {role}!")
        st.session_state.authenticated = True
        st.session_state.user_role = role
        st.session_state.username = username
    else:
        st.sidebar.error("Invalid credentials or role mismatch!")
        st.session_state.authenticated = False

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown('<div class="security-high">', unsafe_allow_html=True)
    st.warning("🔒 Please login to access the Narcotics Control System")
    st.info("*Demo Credentials:*\n- Admin: admin/admin123\n- Pharmacist: pharmacist/pharma123\n- Doctor: doctor/doctor123\n- Nurse: nurse/nurse123")
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# Role-based access control
def check_permission(required_roles):
    return st.session_state.user_role in required_roles

# Navigation based on role
st.sidebar.markdown("---")
st.sidebar.subheader("🔧 Navigation")

if check_permission(['Administrator', 'Pharmacist']):
    sections = ["📊 Dashboard", "💊 Inventory Management", "📋 Transaction Processing", 
                "👤 Patient Management", "📈 Analytics & Reports", "🔍 Audit Trail", "⚙ System Settings"]
else:
    sections = ["📊 Dashboard", "💊 Inventory View", "📋 Request Medication", "👤 Patient Care"]

section = st.sidebar.radio("Select Section:", sections)

# Filters
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Filters")

date_range = st.sidebar.date_input(
    "Date Range:",
    [datetime.now() - timedelta(days=30), datetime.now()]
)

schedule_filter = st.sidebar.multiselect(
    "Drug Schedule:",
    inventory_data['Schedule'].unique(),
    default=inventory_data['Schedule'].unique()
)

# Apply filters
if schedule_filter:
    inventory_data = inventory_data[inventory_data['Schedule'].isin(schedule_filter)]
    transaction_data = transaction_data[transaction_data['Schedule'].isin(schedule_filter)]

if len(date_range) == 2:
    start_date, end_date = date_range
    transaction_data = transaction_data[
        (transaction_data['Transaction_Date'] >= pd.to_datetime(start_date)) & 
        (transaction_data['Transaction_Date'] <= pd.to_datetime(end_date))
    ]

# Main application logic
if section == "📊 Dashboard":
    st.markdown('<div class="section-header">📊 Narcotics Control Dashboard</div>', unsafe_allow_html=True)
    
    # Security notice
    st.markdown('<div class="security-high">', unsafe_allow_html=True)
    st.warning("🔒 *HIGH SECURITY AREA*: Controlled Substance Management - All activities are logged and monitored")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Top Level KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>💊 Controlled Substances</h3>
            <h2>{narcotics_kpis["Total_Controlled_Substances"]}</h2>
            <p>Schedule II: {narcotics_kpis["Schedule_II_Drugs"]}</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>⚠ Stock Alerts</h3>
            <h2>{narcotics_kpis["Critical_Stock_Items"]}</h2>
            <p>Low Stock: {narcotics_kpis["Low_Stock_Items"]}</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>📋 Pending Approvals</h3>
            <h2>{narcotics_kpis["Pending_Approvals"]}</h2>
            <p>Total TX: {narcotics_kpis["Total_Transactions"]}</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="kpi-card">
            <h3>🔐 Biometric Auth</h3>
            <h2>{narcotics_kpis["Biometric_Verified_Rate"]:.1f}%</h2>
            <p>Security Compliance</p>
        </div>
        ''', unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Stock Levels by Schedule")
        schedule_stock = inventory_data.groupby('Schedule')['Current_Stock'].sum().reset_index()
        fig = px.bar(schedule_stock, x='Schedule', y='Current_Stock',
                    color='Schedule', title='Total Stock by Drug Schedule')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Transaction Trends")
        daily_transactions = transaction_data.groupby(
            pd.Grouper(key='Transaction_Date', freq='D')
        ).size().reset_index(name='Count')
        fig = px.line(daily_transactions, x='Transaction_Date', y='Count',
                     title='Daily Transaction Volume')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Critical Alerts
    st.subheader("🚨 Critical Alerts & Notifications")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Stock alerts
        critical_stock = inventory_data[inventory_data['Current_Stock'] <= inventory_data['Min_Stock_Level']]
        if not critical_stock.empty:
            for _, drug in critical_stock.head(3).iterrows():
                st.markdown(f'<div class="alert-critical">CRITICAL STOCK: {drug["Drug_Name"]} - {drug["Current_Stock"]} units</div>', unsafe_allow_html=True)
        
        low_stock = inventory_data[
            (inventory_data['Current_Stock'] > inventory_data['Min_Stock_Level']) & 
            (inventory_data['Current_Stock'] <= inventory_data['Min_Stock_Level'] * 1.5)
        ]
        if not low_stock.empty:
            for _, drug in low_stock.head(2).iterrows():
                st.markdown(f'<div class="alert-warning">LOW STOCK: {drug["Drug_Name"]} - {drug["Current_Stock"]} units</div>', unsafe_allow_html=True)
    
    with col2:
        # Pending approvals
        pending_tx = transaction_data[transaction_data['Status'] == 'Pending']
        if not pending_tx.empty:
            for _, tx in pending_tx.head(3).iterrows():
                st.markdown(f'<div class="alert-warning">PENDING: {tx["Drug_Name"]} - {tx["Requester"]}</div>', unsafe_allow_html=True)
    
    with col3:
        # Security alerts
        non_biometric = transaction_data[transaction_data['Biometric_Verified'] == False]
        if len(non_biometric) > 0:
            st.markdown(f'<div class="alert-warning">{len(non_biometric)} transactions without biometric verification</div>', unsafe_allow_html=True)
        
        non_barcode = transaction_data[transaction_data['Barcode_Scanned'] == False]
        if len(non_barcode) > 0:
            st.markdown(f'<div class="alert-info">{len(non_barcode)} transactions without barcode scan</div>', unsafe_allow_html=True)

elif section == "💊 Inventory Management" and check_permission(['Administrator', 'Pharmacist']):
    st.markdown('<div class="section-header">💊 Controlled Substance Inventory</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Drug Inventory")
        
        for _, drug in inventory_data.iterrows():
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                with col1:
                    st.write(f"{drug['Drug_Name']}")
                    st.write(f"ID: {drug['Drug_ID']} | Schedule: {drug['Schedule']}")
                    st.write(f"Form: {drug['Form']} | Strength: {drug['Strength']}")
                with col2:
                    stock_ratio = drug['Current_Stock'] / drug['Max_Stock_Level']
                    if stock_ratio <= 0.2:
                        st.markdown(f'<div class="stock-critical">{drug["Current_Stock"]} units</div>', unsafe_allow_html=True)
                    elif stock_ratio <= 0.5:
                        st.markdown(f'<div class="stock-low">{drug["Current_Stock"]} units</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="stock-adequate">{drug["Current_Stock"]} units</div>', unsafe_allow_html=True)
                with col3:
                    st.write(f"Min: {drug['Min_Stock_Level']}")
                    st.write(f"Max: {drug['Max_Stock_Level']}")
                with col4:
                    st.write(f"Location: {drug['Storage_Location']}")
                    st.write(f"Last Count: {drug['Last_Inventory_Date'].strftime('%m/%d/%Y')}")
                st.progress(stock_ratio)
                st.divider()
    
    with col2:
        st.subheader("Inventory Actions")
        
        # Manual stock update
        with st.form("stock_update"):
            st.write("*Update Stock Level*")
            drug_select = st.selectbox("Select Drug", inventory_data['Drug_Name'])
            adjustment_type = st.selectbox("Adjustment Type", ["Add Stock", "Remove Stock", "Waste", "Correction"])
            quantity = st.number_input("Quantity", min_value=1, value=1)
            reason = st.text_area("Reason for Adjustment")
            biometric_verify = st.checkbox("Biometric Verification Required", value=True)
            
            if st.form_submit_button("Update Inventory"):
                if biometric_verify:
                    st.success("Biometric verification required for stock adjustment")
                else:
                    st.warning("⚠ Biometric verification recommended for controlled substances")
                st.success("Stock adjustment recorded in audit trail")
        
        # Stock transfer
        st.subheader("Stock Transfer")
        with st.form("stock_transfer"):
            from_location = st.selectbox("From Location", ['Safe-1', 'Safe-2', 'Safe-3', 'Safe-4'])
            to_location = st.selectbox("To Location", ['Safe-1', 'Safe-2', 'Safe-3', 'Safe-4'])
            transfer_drug = st.selectbox("Drug to Transfer", inventory_data['Drug_Name'])
            transfer_qty = st.number_input("Transfer Quantity", min_value=1, value=1)
            
            if st.form_submit_button("Initiate Transfer"):
                st.success("Transfer initiated - requires dual verification")

elif section == "📋 Transaction Processing":
    if check_permission(['Administrator', 'Pharmacist']):
        st.markdown('<div class="section-header">📋 Transaction Processing & Approval</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="section-header">📋 Medication Request</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if check_permission(['Administrator', 'Pharmacist']):
            st.subheader("Transaction Queue")
            
            for _, transaction in transaction_data.head(10).iterrows():
                with st.container():
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col1:
                        st.write(f"{transaction['Transaction_ID']}")
                        st.write(f"Action: {transaction['Action']}")
                    with col2:
                        st.write(f"{transaction['Drug_Name']}")
                        st.write(f"Qty: {transaction['Quantity']} | Patient: {transaction['Patient_ID']}")
                        st.write(f"Requester: {transaction['Requester']}")
                    with col3:
                        status_class = f"status-{transaction['Status'].lower()}"
                        st.markdown(f'<div class="{status_class}">{transaction["Status"]}</div>', unsafe_allow_html=True)
                        if transaction['Biometric_Verified']:
                            st.write("✅ Biometric")
                        if transaction['Barcode_Scanned']:
                            st.write("📊 Barcode")
                    st.divider()
        else:
            st.subheader("My Medication Requests")
            # Nurse/Doctor view of their own requests
    
    with col2:
        st.subheader("New Medication Request" if not check_permission(['Administrator', 'Pharmacist']) else "Process Transaction")
        
        with st.form("medication_request"):
            patient_id = st.text_input("Patient ID")
            drug_name = st.selectbox("Medication", inventory_data['Drug_Name'])
            quantity = st.number_input("Quantity", min_value=1, value=1)
            prescription_details = st.text_area("Prescription Details")
            urgency = st.selectbox("Urgency Level", ["Routine", "Urgent", "STAT"])
            
            if st.form_submit_button("Submit Request"):
                st.success("Medication request submitted for approval!")
                st.info("Requires pharmacist verification and biometric authentication")

elif section == "👤 Patient Management":
    st.markdown('<div class="section-header">👤 Patient Medication Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Patient Search")
        patient_search = st.text_input("Search Patient ID or Name")
        
        if patient_search:
            # Simulate patient data
            patient_data = {
                'Patient_ID': 'PAT-1234',
                'Name': 'John Smith',
                'DOB': '1985-03-15',
                'Allergies': 'Penicillin, Sulfa',
                'Current_Meds': ['Morphine 10mg', 'Lisinopril 10mg'],
                'Recent_Narcotics': [
                    {'Drug': 'Morphine', 'Date': '2024-01-15', 'Quantity': 5, 'Prescriber': 'Dr. Wilson'},
                    {'Drug': 'Oxycodone', 'Date': '2024-01-10', 'Quantity': 10, 'Prescriber': 'Dr. Brown'}
                ]
            }
            
            st.write(f"*Patient:* {patient_data['Name']} ({patient_data['Patient_ID']})")
            st.write(f"*DOB:* {patient_data['DOB']}")
            st.write(f"*Allergies:* {patient_data['Allergies']}")
            
            st.subheader("Recent Narcotic Medications")
            for med in patient_data['Recent_Narcotics']:
                st.write(f"- {med['Drug']} on {med['Date']} - Qty: {med['Quantity']}")

elif section == "📈 Analytics & Reports" and check_permission(['Administrator', 'Pharmacist']):
    st.markdown('<div class="section-header">📈 Analytics & Regulatory Reporting</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Compliance Reports")
        report_type = st.selectbox("Report Type", [
            "DEA Form 106 - Theft/Loss",
            "DEA Form 41 - Drug Destruction",
            "Inventory Reconciliation",
            "Usage Analysis Report",
            "Prescriber Activity Report",
            "Patient Medication History",
            "Security Audit Report"
        ])
        
        report_period = st.selectbox("Report Period", [
            "Last 7 Days", "Last 30 Days", "Last Quarter", "Last Year", "Custom Range"
        ])
        
        if st.button("Generate Report"):
            with st.spinner("Generating regulatory report..."):
                import time
                time.sleep(2)
                st.success("Compliance report generated successfully!")
                
                # Sample report data
                report_data = pd.DataFrame({
                    'Metric': ['Total Schedule II Drugs', 'Transactions Processed', 
                              'Biometric Verification Rate', 'Inventory Accuracy',
                              'Regulatory Compliance Score'],
                    'Value': [narcotics_kpis['Schedule_II_Drugs'], narcotics_kpis['Total_Transactions'],
                             f"{narcotics_kpis['Biometric_Verified_Rate']:.1f}%", "99.2%", "98.5%"],
                    'Status': ['✅', '✅', '⚠', '✅', '✅']
                })
                
                st.dataframe(report_data, use_container_width=True)
                
                # Download functionality
                csv = report_data.to_csv(index=False)
                st.download_button(
                    label="Download Report",
                    data=csv,
                    file_name=f"narcotics_report_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    
    with col2:
        st.subheader("Usage Analytics")
        
        # Drug usage by schedule
        usage_by_schedule = transaction_data.groupby('Schedule').agg({
            'Quantity': 'sum',
            'Transaction_ID': 'count'
        }).reset_index()
        
        fig = px.bar(usage_by_schedule, x='Schedule', y='Quantity',
                    title='Drug Usage by Schedule')
        st.plotly_chart(fig, use_container_width=True)
        
        # Anomaly detection insights
        st.subheader("Anomaly Detection")
        st.info("🔍 *Detection Insights:*")
        insights = [
            "📊 Unusual morphine usage pattern in Ward B",
            "⏰ After-hours transactions increased by 15%",
            "👤 Dr. Smith prescribing frequency above average",
            "💊 Oxycodone stock depletion rate accelerated"
        ]
        
        for insight in insights:
            st.write(insight)

elif section == "🔍 Audit Trail" and check_permission(['Administrator']):
    st.markdown('<div class="section-header">🔍 Comprehensive Audit Trail</div>', unsafe_allow_html=True)
    
    st.subheader("System Activity Log")
    st.dataframe(audit_logs.sort_values('Timestamp', ascending=False), use_container_width=True)
    
    # Audit analytics
    col1, col2 = st.columns(2)
    
    with col1:
        user_activity = audit_logs['User'].value_counts()
        fig = px.bar(x=user_activity.index, y=user_activity.values,
                    title='User Activity Count')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        action_types = audit_logs['Action'].value_counts()
        fig = px.pie(values=action_types.values, names=action_types.index,
                    title='Action Type Distribution')
        st.plotly_chart(fig, use_container_width=True)

elif section == "⚙ System Settings" and check_permission(['Administrator']):
    st.markdown('<div class="section-header">⚙ System Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Security Settings")
        biometric_required = st.checkbox("Require Biometric Authentication", value=True)
        barcode_required = st.checkbox("Require Barcode Scanning", value=True)
        dual_verification = st.checkbox("Dual Verification for Schedule II", value=True)
        auto_logout = st.number_input("Auto Logout (minutes)", value=15)
        
        if st.button("Save Security Settings"):
            st.success("Security settings updated!")
    
    with col2:
        st.subheader("Inventory Settings")
        low_stock_threshold = st.slider("Low Stock Alert (%)", 10, 50, 25)
        critical_stock_threshold = st.slider("Critical Stock Alert (%)", 5, 25, 10)
        auto_reorder = st.checkbox("Enable Auto-Reorder Suggestions", value=True)
        
        if st.button("Save Inventory Settings"):
            st.success("Inventory settings updated!")

# Footer
st.markdown("---")
st.markdown("*Narcotics Medication Control System* | Secure, compliant management of controlled substances")

# Data export in sidebar
if check_permission(['Administrator', 'Pharmacist']):
    st.sidebar.markdown("---")
    st.sidebar.subheader("📤 Data Export")
    if st.sidebar.button("Export Transaction Data"):
        csv = transaction_data.to_csv(index=False)
        st.sidebar.download_button(
            label="Download Transactions",
            data=csv,
            file_name=f"narcotics_transactions_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )

# Logout
st.sidebar.markdown("---")
if st.sidebar.button("🚪 Logout"):
    st.session_state.authenticated = False
    st.session_state.user_role = None
    st.session_state.username = None
    st.experimental_rerun()