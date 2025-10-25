import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="MEDAUTION - Hospital Billing Management",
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

class HospitalBillingSystem:
    def __init__(self):
        self.departments = ['Pharmacy', 'Lab', 'Consultations', 'Procedures', 'Radiology', 'Emergency']
        self.patient_data = self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        # Sample patient data
        patients = []
        for i in range(1, 101):
            patient = {
                'patient_id': f'P{str(i).zfill(4)}',
                'name': f'Patient {i}',
                'age': np.random.randint(18, 80),
                'admission_date': datetime.now() - timedelta(days=np.random.randint(1, 30)),
                'department': np.random.choice(self.departments),
                'status': np.random.choice(['Active', 'Discharged', 'Pending']),
                'total_charges': 0
            }
            patients.append(patient)
        return pd.DataFrame(patients)
    
    def generate_charges(self):
        charges_data = []
        for _, patient in self.patient_data.iterrows():
            # Generate random charges for different departments
            pharmacy_charges = np.random.uniform(50, 500) if np.random.random() > 0.3 else 0
            lab_charges = np.random.uniform(100, 1000) if np.random.random() > 0.4 else 0
            consultation_charges = np.random.uniform(80, 300) if np.random.random() > 0.2 else 0
            procedure_charges = np.random.uniform(200, 2000) if np.random.random() > 0.5 else 0
            
            total_charges = pharmacy_charges + lab_charges + consultation_charges + procedure_charges
            
            charges_data.append({
                'patient_id': patient['patient_id'],
                'patient_name': patient['name'],
                'pharmacy': pharmacy_charges,
                'lab': lab_charges,
                'consultations': consultation_charges,
                'procedures': procedure_charges,
                'total_charges': total_charges,
                'billing_date': datetime.now() - timedelta(days=np.random.randint(0, 30)),
                'status': np.random.choice(['Paid', 'Pending', 'Partial']),
                'insurance_covered': np.random.uniform(0, total_charges * 0.8)
            })
        
        return pd.DataFrame(charges_data)

def main():
    # Initialize billing system
    billing_system = HospitalBillingSystem()
    
    # Header
    st.markdown('<div class="main-header">🏥 MEDAUTION - Hospital Billing Management System</div>', unsafe_allow_html=True)
    st.markdown("### Centralized Billing Software for Consolidated Charges")
    
    # Sidebar
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2000/2000867.png", width=100)
    st.sidebar.title("Navigation")
    
    menu_options = [
        "Dashboard Overview",
        "Patient Billing",
        "Departmental Charges",
        "Revenue Analytics",
        "Insurance Claims",
        "Reports"
    ]
    
    selected_menu = st.sidebar.selectbox("Select Module", menu_options)
    
    # Generate sample charges data
    charges_df = billing_system.generate_charges()
    
    if selected_menu == "Dashboard Overview":
        show_dashboard(charges_df, billing_system)
    elif selected_menu == "Patient Billing":
        show_patient_billing(charges_df)
    elif selected_menu == "Departmental Charges":
        show_departmental_charges(charges_df, billing_system)
    elif selected_menu == "Revenue Analytics":
        show_revenue_analytics(charges_df)
    elif selected_menu == "Insurance Claims":
        show_insurance_claims(charges_df)
    elif selected_menu == "Reports":
        show_reports(charges_df)

def show_dashboard(charges_df, billing_system):
    st.markdown('<div class="section-header">📊 Dashboard Overview</div>', unsafe_allow_html=True)
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_revenue = charges_df['total_charges'].sum()
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
    
    with col2:
        pending_amount = charges_df[charges_df['status'] == 'Pending']['total_charges'].sum()
        st.metric("Pending Amount", f"${pending_amount:,.2f}")
    
    with col3:
        avg_charge = charges_df['total_charges'].mean()
        st.metric("Average Charge per Patient", f"${avg_charge:.2f}")
    
    with col4:
        total_patients = len(charges_df)
        st.metric("Total Patients Billed", total_patients)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Department-wise revenue
        dept_revenue = charges_df[['pharmacy', 'lab', 'consultations', 'procedures']].sum()
        fig1 = px.pie(
            values=dept_revenue.values, 
            names=dept_revenue.index,
            title="Revenue Distribution by Department"
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Payment status distribution
        status_counts = charges_df['status'].value_counts()
        fig2 = px.bar(
            x=status_counts.index,
            y=status_counts.values,
            title="Payment Status Distribution",
            color=status_counts.index
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Recent transactions
    st.markdown("### Recent Billing Transactions")
    recent_transactions = charges_df.nlargest(10, 'billing_date')[['patient_id', 'patient_name', 'total_charges', 'status', 'billing_date']]
    st.dataframe(recent_transactions, use_container_width=True)

def show_patient_billing(charges_df):
    st.markdown('<div class="section-header">👥 Patient Billing Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Search Patient")
        patient_id = st.text_input("Enter Patient ID")
        search_button = st.button("Search")
        
        if search_button and patient_id:
            patient_data = charges_df[charges_df['patient_id'] == patient_id]
            if not patient_data.empty:
                st.success(f"Found patient: {patient_data.iloc[0]['patient_name']}")
                display_patient_details(patient_data.iloc[0])
            else:
                st.error("Patient not found")
    
    with col2:
        st.subheader("All Patient Bills")
        
        # Filters
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            status_filter = st.multiselect("Filter by Status", charges_df['status'].unique())
        with col_f2:
            min_charge, max_charge = st.slider("Charge Range", 
                                             float(charges_df['total_charges'].min()), 
                                             float(charges_df['total_charges'].max()),
                                             (0.0, float(charges_df['total_charges'].max())))
        
        filtered_df = charges_df.copy()
        if status_filter:
            filtered_df = filtered_df[filtered_df['status'].isin(status_filter)]
        filtered_df = filtered_df[(filtered_df['total_charges'] >= min_charge) & 
                                (filtered_df['total_charges'] <= max_charge)]
        
        st.dataframe(filtered_df[['patient_id', 'patient_name', 'total_charges', 'status', 'billing_date']], 
                    use_container_width=True)

def display_patient_details(patient_data):
    st.subheader("Patient Billing Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Patient ID:** {patient_data['patient_id']}")
        st.write(f"**Name:** {patient_data['patient_name']}")
        st.write(f"**Total Charges:** ${patient_data['total_charges']:.2f}")
    
    with col2:
        st.write(f"**Status:** {patient_data['status']}")
        st.write(f"**Insurance Covered:** ${patient_data['insurance_covered']:.2f}")
        st.write(f"**Patient Responsibility:** ${patient_data['total_charges'] - patient_data['insurance_covered']:.2f}")
    
    # Departmental breakdown
    st.subheader("Departmental Charges Breakdown")
    dept_charges = {
        'Pharmacy': patient_data['pharmacy'],
        'Lab': patient_data['lab'],
        'Consultations': patient_data['consultations'],
        'Procedures': patient_data['procedures']
    }
    
    fig = px.bar(
        x=list(dept_charges.keys()),
        y=list(dept_charges.values()),
        title="Departmental Charges"
    )
    st.plotly_chart(fig, use_container_width=True)

def show_departmental_charges(charges_df, billing_system):
    st.markdown('<div class="section-header">🏪 Departmental Charges Analysis</div>', unsafe_allow_html=True)
    
    # Department selection
    selected_dept = st.selectbox("Select Department", billing_system.departments)
    
    # Department statistics
    dept_cols = ['pharmacy', 'lab', 'consultations', 'procedures']
    dept_mapping = {
        'Pharmacy': 'pharmacy',
        'Lab': 'lab', 
        'Consultations': 'consultations',
        'Procedures': 'procedures',
        'Radiology': 'procedures',  # Simplified mapping
        'Emergency': 'consultations'  # Simplified mapping
    }
    
    if selected_dept in dept_mapping:
        dept_column = dept_mapping[selected_dept]
        dept_data = charges_df[dept_column]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(f"Total {selected_dept} Revenue", f"${dept_data.sum():,.2f}")
        with col2:
            st.metric(f"Average {selected_dept} Charge", f"${dept_data.mean():.2f}")
        with col3:
            st.metric(f"Maximum {selected_dept} Charge", f"${dept_data.max():.2f}")
        with col4:
            st.metric(f"Number of {selected_dept} Services", f"{len(dept_data[dept_data > 0])}")
        
        # Department charge distribution
        fig = px.histogram(dept_data[dept_data > 0], title=f"{selected_dept} Charges Distribution")
        st.plotly_chart(fig, use_container_width=True)

def show_revenue_analytics(charges_df):
    st.markdown('<div class="section-header">📈 Revenue Analytics</div>', unsafe_allow_html=True)
    
    # Time series analysis
    charges_df['billing_date'] = pd.to_datetime(charges_df['billing_date'])
    daily_revenue = charges_df.groupby(charges_df['billing_date'].dt.date)['total_charges'].sum()
    
    fig1 = px.line(
        x=daily_revenue.index,
        y=daily_revenue.values,
        title="Daily Revenue Trend",
        labels={'x': 'Date', 'y': 'Revenue ($)'}
    )
    st.plotly_chart(fig1, use_container_width=True)
    
    # Department comparison
    st.subheader("Department Performance Comparison")
    dept_totals = charges_df[['pharmacy', 'lab', 'consultations', 'procedures']].sum()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig2 = px.bar(
            x=dept_totals.index,
            y=dept_totals.values,
            title="Total Revenue by Department",
            color=dept_totals.index
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        # Payment status analytics
        status_analysis = charges_df.groupby('status')['total_charges'].agg(['sum', 'count'])
        fig3 = px.pie(
            values=status_analysis['sum'],
            names=status_analysis.index,
            title="Revenue by Payment Status"
        )
        st.plotly_chart(fig3, use_container_width=True)

def show_insurance_claims(charges_df):
    st.markdown('<div class="section-header">🛡️ Insurance Claims Management</div>', unsafe_allow_html=True)
    
    total_insurance = charges_df['insurance_covered'].sum()
    total_charges = charges_df['total_charges'].sum()
    insurance_coverage_rate = (total_insurance / total_charges) * 100
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Insurance Coverage", f"${total_insurance:,.2f}")
    with col2:
        st.metric("Insurance Coverage Rate", f"{insurance_coverage_rate:.1f}%")
    with col3:
        st.metric("Patient Responsibility Total", f"${(total_charges - total_insurance):,.2f}")
    
    # Insurance claims by status
    st.subheader("Insurance Claims Analysis")
    
    # Simulate insurance claim status
    np.random.seed(42)
    claim_status = np.random.choice(['Approved', 'Pending', 'Rejected', 'Under Review'], 
                                  len(charges_df), p=[0.6, 0.2, 0.1, 0.1])
    
    claims_df = charges_df.copy()
    claims_df['claim_status'] = claim_status
    claims_df['claim_amount'] = claims_df['insurance_covered']
    
    claim_summary = claims_df.groupby('claim_status').agg({
        'claim_amount': 'sum',
        'patient_id': 'count'
    }).rename(columns={'patient_id': 'claim_count'})
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig1 = px.bar(
            x=claim_summary.index,
            y=claim_summary['claim_amount'],
            title="Insurance Claims by Status (Amount)",
            color=claim_summary.index
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        fig2 = px.pie(
            values=claim_summary['claim_count'],
            names=claim_summary.index,
            title="Insurance Claims by Status (Count)"
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Claims details table
    st.subheader("Insurance Claims Details")
    st.dataframe(claims_df[['patient_id', 'patient_name', 'claim_amount', 'claim_status', 'billing_date']],
                use_container_width=True)

def show_reports(charges_df):
    st.markdown('<div class="section-header">📋 Reports & Exports</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Reports")
        report_type = st.selectbox("Select Report Type", [
            "Revenue Summary",
            "Department Performance", 
            "Payment Status Report",
            "Insurance Claims Report",
            "Patient Billing Details"
        ])
        
        date_range = st.date_input("Select Date Range", [])
        generate_report = st.button("Generate Report")
        
        if generate_report:
            st.success(f"Generating {report_type} report...")
            # Simulate report generation
            display_sample_report(report_type, charges_df)
    
    with col2:
        st.subheader("Export Data")
        export_format = st.radio("Select Export Format", ["CSV", "Excel", "PDF"])
        
        if st.button("Export Current Data"):
            # Convert dataframe to different formats
            if export_format == "CSV":
                csv = charges_df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name="hospital_billing_data.csv",
                    mime="text/csv"
                )
            elif export_format == "Excel":
                # For Excel export, you would typically use pandas ExcelWriter
                st.info("Excel export functionality would be implemented here")
            else:
                st.info("PDF export functionality would be implemented here")

def display_sample_report(report_type, charges_df):
    st.subheader(f"Sample {report_type}")
    
    if report_type == "Revenue Summary":
        summary_data = {
            'Metric': ['Total Revenue', 'Average Charge', 'Pending Amount', 'Insurance Covered'],
            'Value': [
                f"${charges_df['total_charges'].sum():,.2f}",
                f"${charges_df['total_charges'].mean():.2f}",
                f"${charges_df[charges_df['status'] == 'Pending']['total_charges'].sum():,.2f}",
                f"${charges_df['insurance_covered'].sum():,.2f}"
            ]
        }
        st.table(summary_data)
    
    elif report_type == "Department Performance":
        dept_performance = charges_df[['pharmacy', 'lab', 'consultations', 'procedures']].sum()
        st.table(dept_performance.reset_index().rename(columns={'index': 'Department', 0: 'Total Revenue'}))
    
    elif report_type == "Payment Status Report":
        status_report = charges_df.groupby('status').agg({
            'total_charges': ['sum', 'count'],
            'insurance_covered': 'sum'
        })
        st.table(status_report)
    
    elif report_type == "Patient Billing Details":
        st.dataframe(charges_df, use_container_width=True)

if __name__ == "__main__":
    main()