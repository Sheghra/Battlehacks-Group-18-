import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import io
import base64

# Page configuration
st.set_page_config(
    page_title="Accounts & Finance Automation System",
    page_icon="💰",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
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
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">💰 Accounts & Finance Automation System</div>', unsafe_allow_html=True)

# Sidebar for navigation
st.sidebar.title("Navigation")
section = st.sidebar.radio("Go to:", [
    "Dashboard",
    "Invoice Processing", 
    "Expense Tracking",
    "Financial Reports",
    "Budget Management",
    "Audit Reports"
])

# Sample data generation functions
def generate_sample_transactions():
    dates = [datetime.now() - timedelta(days=x) for x in range(30)]
    return pd.DataFrame({
        'Date': dates,
        'Description': [f"Transaction {i}" for i in range(30)],
        'Amount': np.random.uniform(-5000, 5000, 30),
        'Category': np.random.choice(['Revenue', 'Expense', 'Investment', 'Salary'], 30),
        'Status': np.random.choice(['Pending', 'Approved', 'Rejected'], 30)
    })

def generate_budget_data():
    departments = ['Sales', 'Marketing', 'R&D', 'Operations', 'HR']
    return pd.DataFrame({
        'Department': departments,
        'Allocated Budget': [50000, 30000, 70000, 40000, 20000],
        'Spent': [45000, 28000, 65000, 42000, 19000],
        'Remaining': [5000, 2000, 5000, -2000, 1000]
    })

# Main application logic
if section == "Dashboard":
    st.markdown('<div class="section-header">📊 Financial Dashboard</div>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Revenue", "$125,430", "+12%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Expenses", "$89,210", "+8%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Net Profit", "$36,220", "+15%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Pending Approvals", "12", "-3")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts and data
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Recent Transactions")
        transactions = generate_sample_transactions()
        st.dataframe(transactions.head(10), use_container_width=True)
    
    with col2:
        st.subheader("Budget Overview")
        budget_data = generate_budget_data()
        st.dataframe(budget_data, use_container_width=True)
        
        # Budget alerts
        st.subheader("Budget Alerts")
        for _, row in budget_data.iterrows():
            if row['Remaining'] < 0:
                st.error(f"🚨 {row['Department']} exceeded budget by ${abs(row['Remaining'])}")
            elif row['Remaining'] < row['Allocated Budget'] * 0.1:
                st.warning(f"⚠ {row['Department']} has only ${row['Remaining']} remaining")

elif section == "Invoice Processing":
    st.markdown('<div class="section-header">🧾 Invoice Processing</div>', unsafe_allow_html=True)
    
    # File upload for invoices
    uploaded_files = st.file_uploader(
        "Upload Invoices/Receipts", 
        type=['pdf', 'png', 'jpg', 'jpeg'], 
        accept_multiple_files=True,
        help="Upload invoices and receipts for OCR processing"
    )
    
    if uploaded_files:
        st.success(f"{len(uploaded_files)} file(s) uploaded successfully!")
        
        # Simulate OCR processing
        if st.button("Process Invoices with OCR"):
            with st.spinner("Extracting data from documents..."):
                # Simulate processing time
                import time
                time.sleep(2)
                
                # Simulated OCR results
                ocr_results = pd.DataFrame({
                    'Document': [f.name for f in uploaded_files],
                    'Vendor': ['Vendor A', 'Vendor B', 'Vendor C'][:len(uploaded_files)],
                    'Amount': [1250.50, 890.75, 2100.00][:len(uploaded_files)],
                    'Date': ['2024-01-15', '2024-01-16', '2024-01-17'][:len(uploaded_files)],
                    'Status': ['Extracted', 'Extracted', 'Extracted'][:len(uploaded_files)]
                })
                
                st.subheader("OCR Extraction Results")
                st.dataframe(ocr_results, use_container_width=True)
                
                # Policy validation
                st.subheader("Policy Validation")
                for _, row in ocr_results.iterrows():
                    if row['Amount'] > 2000:
                        st.warning(f"⚠ {row['Document']}: Amount exceeds single transaction limit")
                    else:
                        st.success(f"✅ {row['Document']}: Compliant with policies")

elif section == "Expense Tracking":
    st.markdown('<div class="section-header">💳 Expense Tracking</div>', unsafe_allow_html=True)
    
    # Expense entry form
    with st.form("expense_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            expense_date = st.date_input("Expense Date")
            amount = st.number_input("Amount", min_value=0.0, format="%.2f")
            category = st.selectbox("Category", ["Travel", "Meals", "Equipment", "Software", "Other"])
        
        with col2:
            vendor = st.text_input("Vendor")
            description = st.text_area("Description")
            receipt_upload = st.file_uploader("Upload Receipt", type=['pdf', 'png', 'jpg'])
        
        submitted = st.form_submit_button("Submit Expense")
        if submitted:
            st.success("Expense submitted for approval!")
    
    # Expense history
    st.subheader("Expense History")
    expenses = generate_sample_transactions()
    expenses = expenses[expenses['Amount'] < 0]  # Show only expenses
    st.dataframe(expenses, use_container_width=True)

elif section == "Financial Reports":
    st.markdown('<div class="section-header">📈 Financial Reports</div>', unsafe_allow_html=True)
    
    report_type = st.selectbox("Select Report Type", [
        "Income Statement",
        "Balance Sheet", 
        "Cash Flow Statement",
        "Department-wise Breakdown"
    ])
    
    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))
    with col2:
        end_date = st.date_input("End Date", datetime.now())
    
    if st.button("Generate Report"):
        with st.spinner("Generating report..."):
            import time
            time.sleep(1)
            
            # Simulated report data
            if report_type == "Income Statement":
                data = {
                    'Category': ['Revenue', 'COGS', 'Gross Profit', 'Operating Expenses', 'Net Income'],
                    'Amount': [125430, 75258, 50172, 13952, 36220]
                }
                df = pd.DataFrame(data)
                st.dataframe(df, use_container_width=True)
                
                # Chart
                st.bar_chart(df.set_index('Category')['Amount'])
            
            elif report_type == "Balance Sheet":
                st.write("Balance Sheet report would be displayed here")
            
            # Export functionality
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download Report as CSV",
                data=csv,
                file_name=f"{report_type.replace(' ', '')}{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )

elif section == "Budget Management":
    st.markdown('<div class="section-header">📋 Budget Management</div>', unsafe_allow_html=True)
    
    budget_data = generate_budget_data()
    
    # Budget overview
    st.subheader("Department Budget Overview")
    st.dataframe(budget_data, use_container_width=True)
    
    # Budget allocation form
    st.subheader("Allocate New Budget")
    with st.form("budget_allocation"):
        department = st.selectbox("Department", budget_data['Department'].tolist())
        amount = st.number_input("Allocation Amount", min_value=0, value=10000)
        
        if st.form_submit_button("Allocate Budget"):
            st.success(f"Budget of ${amount:,.2f} allocated to {department}")

elif section == "Audit Reports":
    st.markdown('<div class="section-header">🔍 Audit Reports</div>', unsafe_allow_html=True)
    
    st.info("Audit-ready reports with complete transaction trails and compliance documentation")
    
    audit_options = st.multiselect(
        "Select Audit Components",
        ["Transaction Log", "Approval Workflow", "Policy Compliance", "User Activity", "System Changes"]
    )
    
    if st.button("Generate Audit Report"):
        with st.spinner("Compiling audit report..."):
            import time
            time.sleep(2)
            
            st.success("Audit report generated successfully!")
            
            # Simulated audit findings
            st.subheader("Audit Findings")
            findings = pd.DataFrame({
                'Area': ['Expense Policy', 'Approval Workflow', 'Data Integrity'],
                'Status': ['Compliant', 'Needs Review', 'Compliant'],
                'Details': ['All expenses within policy limits', '2 pending approvals overdue', 'No data discrepancies found']
            })
            st.dataframe(findings, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("*Accounts & Finance Automation System* | Multi-department financial consolidation and automation")