import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from dateutil.relativedelta import relativedelta
import io
import base64

# Page configuration
st.set_page_config(
    page_title="MEDIATION - Compliance Management System",
    page_icon="📋",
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
        font-weight: bold;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2e86ab;
        margin-top: 2rem;
        margin-bottom: 1rem;
        font-weight: 600;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
        margin-bottom: 1rem;
    }
    .alert-critical {
        background-color: #ffcccc;
        padding: 0.5rem;
        border-radius: 5px;
        border-left: 4px solid #ff0000;
    }
    .alert-warning {
        background-color: #fff3cd;
        padding: 0.5rem;
        border-radius: 5px;
        border-left: 4px solid #ffc107;
    }
    .status-active { color: #28a745; font-weight: bold; }
    .status-expired { color: #dc3545; font-weight: bold; }
    .status-pending { color: #ffc107; font-weight: bold; }
    .status-renewal { color: #17a2b8; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

class ComplianceManagementSystem:
    def __init__(self):
        self.license_categories = [
            'Business License', 'Health & Safety', 'Environmental', 
            'Data Protection', 'Financial Services', 'Professional Certification',
            'Import/Export', 'Tax Registration', 'Building Permit', 'Zoning License'
        ]
        self.regulatory_bodies = [
            'FDA', 'EPA', 'OSHA', 'SEC', 'FCC', 'IRS', 
            'State Department', 'Local Municipality', 'ISO', 'PCI DSS'
        ]
        self.compliance_statuses = ['Active', 'Expired', 'Pending Renewal', 'Under Review', 'Suspended']
        
    def generate_sample_data(self, num_records=50):
        """Generate sample license and compliance data"""
        np.random.seed(42)
        
        licenses = []
        current_date = datetime.now()
        
        for i in range(num_records):
            license_id = f"LIC{str(i+1).zfill(4)}"
            issue_date = current_date - timedelta(days=np.random.randint(30, 365*3))
            expiry_date = issue_date + timedelta(days=np.random.randint(90, 365*2))
            
            # Determine status based on dates
            days_until_expiry = (expiry_date - current_date).days
            if days_until_expiry < 0:
                status = 'Expired'
            elif days_until_expiry <= 30:
                status = 'Pending Renewal'
            else:
                status = 'Active'
            
            license_data = {
                'license_id': license_id,
                'license_name': f"{np.random.choice(self.license_categories)} License",
                'category': np.random.choice(self.license_categories),
                'regulatory_body': np.random.choice(self.regulatory_bodies),
                'issue_date': issue_date,
                'expiry_date': expiry_date,
                'status': status,
                'renewal_required': np.random.choice([True, False], p=[0.8, 0.2]),
                'renewal_lead_time': np.random.randint(30, 90),
                'compliance_officer': f"Officer {np.random.randint(1, 10)}",
                'department': np.random.choice(['Finance', 'Operations', 'HR', 'IT', 'Legal', 'Manufacturing']),
                'penalty_risk': np.random.choice(['Low', 'Medium', 'High']),
                'last_audit_date': issue_date + timedelta(days=np.random.randint(100, 300)),
                'document_path': f"/documents/{license_id}.pdf",
                'notes': f"Sample notes for {license_id}"
            }
            licenses.append(license_data)
        
        return pd.DataFrame(licenses)

def main():
    # Initialize compliance system
    compliance_system = ComplianceManagementSystem()
    
    # Header
    st.markdown('<div class="main-header">📋 MEDIATION - Compliance Management System</div>', unsafe_allow_html=True)
    st.markdown("### Centralized License Tracking and Regulatory Compliance Management")
    
    # Sidebar
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3063/3063812.png", width=80)
    st.sidebar.title("Navigation")
    
    menu_options = [
        "Dashboard Overview",
        "License Management",
        "Renewal Tracking",
        "Compliance Monitoring",
        "Audit Reports",
        "Regulatory Updates",
        "Settings"
    ]
    
    selected_menu = st.sidebar.selectbox("Select Module", menu_options)
    
    # Generate sample data
    licenses_df = compliance_system.generate_sample_data(100)
    
    if selected_menu == "Dashboard Overview":
        show_dashboard(licenses_df, compliance_system)
    elif selected_menu == "License Management":
        show_license_management(licenses_df, compliance_system)
    elif selected_menu == "Renewal Tracking":
        show_renewal_tracking(licenses_df)
    elif selected_menu == "Compliance Monitoring":
        show_compliance_monitoring(licenses_df)
    elif selected_menu == "Audit Reports":
        show_audit_reports(licenses_df)
    elif selected_menu == "Regulatory Updates":
        show_regulatory_updates()
    elif selected_menu == "Settings":
        show_settings()

def show_dashboard(licenses_df, compliance_system):
    st.markdown('<div class="section-header">📊 Compliance Dashboard Overview</div>', unsafe_allow_html=True)
    
    # Calculate key metrics
    total_licenses = len(licenses_df)
    active_licenses = len(licenses_df[licenses_df['status'] == 'Active'])
    expired_licenses = len(licenses_df[licenses_df['status'] == 'Expired'])
    pending_renewal = len(licenses_df[licenses_df['status'] == 'Pending Renewal'])
    
    # High-risk licenses (expiring in 30 days or expired)
    high_risk_licenses = licenses_df[
        (licenses_df['status'] == 'Expired') | 
        (licenses_df['status'] == 'Pending Renewal')
    ]
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Licenses", total_licenses)
    
    with col2:
        st.metric("Active Licenses", active_licenses)
    
    with col3:
        st.metric("Expired Licenses", expired_licenses, delta=-expired_licenses)
    
    with col4:
        st.metric("Pending Renewal", pending_renewal, delta=-pending_renewal)
    
    # Alerts Section
    st.markdown("### 🔔 Critical Alerts")
    
    if len(high_risk_licenses) > 0:
        for _, license in high_risk_licenses.head(3).iterrows():
            alert_class = "alert-critical" if license['status'] == 'Expired' else "alert-warning"
            st.markdown(f"""
            <div class="{alert_class}">
                <strong>{license['license_id']}</strong> - {license['license_name']} 
                - Status: <span class="status-{license['status'].lower().replace(' ', '-')}">{license['status']}</span>
                - Expires: {license['expiry_date'].strftime('%Y-%m-%d')}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("No critical alerts at this time.")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution
        status_counts = licenses_df['status'].value_counts()
        fig1 = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="License Status Distribution",
            color=status_counts.index,
            color_discrete_map={
                'Active': '#28a745',
                'Expired': '#dc3545', 
                'Pending Renewal': '#ffc107'
            }
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Category distribution
        category_counts = licenses_df['category'].value_counts()
        fig2 = px.bar(
            x=category_counts.values,
            y=category_counts.index,
            title="Licenses by Category",
            orientation='h'
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Upcoming renewals
    st.markdown("### 📅 Upcoming Renewals (Next 30 Days)")
    upcoming_renewals = licenses_df[
        (licenses_df['expiry_date'] > datetime.now()) & 
        (licenses_df['expiry_date'] <= datetime.now() + timedelta(days=30))
    ].sort_values('expiry_date')
    
    if len(upcoming_renewals) > 0:
        st.dataframe(
            upcoming_renewals[['license_id', 'license_name', 'category', 'expiry_date', 'status', 'compliance_officer']],
            use_container_width=True
        )
    else:
        st.info("No renewals due in the next 30 days.")

def show_license_management(licenses_df, compliance_system):
    st.markdown('<div class="section-header">📄 License Management</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Add New License")
        
        with st.form("add_license_form"):
            license_name = st.text_input("License Name")
            category = st.selectbox("Category", compliance_system.license_categories)
            regulatory_body = st.selectbox("Regulatory Body", compliance_system.regulatory_bodies)
            issue_date = st.date_input("Issue Date")
            expiry_date = st.date_input("Expiry Date")
            renewal_lead_time = st.number_input("Renewal Lead Time (days)", min_value=30, max_value=180, value=60)
            compliance_officer = st.text_input("Compliance Officer")
            department = st.selectbox("Department", ['Finance', 'Operations', 'HR', 'IT', 'Legal', 'Manufacturing'])
            uploaded_file = st.file_uploader("Upload License Document", type=['pdf', 'doc', 'docx'])
            
            submitted = st.form_submit_button("Add License")
            if submitted:
                st.success(f"License '{license_name}' added successfully!")
    
    with col2:
        st.subheader("License Inventory")
        
        # Filters
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            category_filter = st.multiselect("Filter by Category", compliance_system.license_categories)
        with col_f2:
            status_filter = st.multiselect("Filter by Status", compliance_system.compliance_statuses)
        with col_f3:
            department_filter = st.multiselect("Filter by Department", licenses_df['department'].unique())
        
        # Apply filters
        filtered_df = licenses_df.copy()
        if category_filter:
            filtered_df = filtered_df[filtered_df['category'].isin(category_filter)]
        if status_filter:
            filtered_df = filtered_df[filtered_df['status'].isin(status_filter)]
        if department_filter:
            filtered_df = filtered_df[filtered_df['department'].isin(department_filter)]
        
        # Display filtered data
        st.dataframe(
            filtered_df[['license_id', 'license_name', 'category', 'regulatory_body', 'expiry_date', 'status', 'department']],
            use_container_width=True
        )
        
        # Export functionality
        if st.button("Export to CSV"):
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="license_inventory.csv",
                mime="text/csv"
            )

def show_renewal_tracking(licenses_df):
    st.markdown('<div class="section-header">🔄 Renewal Tracking</div>', unsafe_allow_html=True)
    
    # Renewal status breakdown
    renewal_status = licenses_df[licenses_df['renewal_required'] == True]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        due_soon = len(renewal_status[
            (renewal_status['expiry_date'] > datetime.now()) & 
            (renewal_status['expiry_date'] <= datetime.now() + timedelta(days=30))
        ])
        st.metric("Renewals Due Soon", due_soon)
    
    with col2:
        overdue = len(renewal_status[renewal_status['expiry_date'] < datetime.now()])
        st.metric("Overdue Renewals", overdue)
    
    with col3:
        completed = len(renewal_status[renewal_status['status'] == 'Active'])
        st.metric("Recently Renewed", completed)
    
    # Renewal timeline
    st.subheader("Renewal Timeline")
    
    # Create timeline data
    timeline_data = []
    for _, license in renewal_status.iterrows():
        days_until_expiry = (license['expiry_date'] - datetime.now()).days
        timeline_data.append({
            'License': license['license_id'],
            'License Name': license['license_name'],
            'Days Until Expiry': days_until_expiry,
            'Expiry Date': license['expiry_date'],
            'Status': 'Critical' if days_until_expiry < 0 else 'Warning' if days_until_expiry <= 30 else 'Normal'
        })
    
    timeline_df = pd.DataFrame(timeline_data)
    
    if len(timeline_df) > 0:
        fig = px.scatter(
            timeline_df,
            x='Expiry Date',
            y='License Name',
            color='Status',
            size='Days Until Expiry',
            title="License Renewal Timeline",
            color_discrete_map={
                'Critical': 'red',
                'Warning': 'orange', 
                'Normal': 'green'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Renewal actions
    st.subheader("Renewal Actions Required")
    critical_renewals = renewal_status[renewal_status['expiry_date'] <= datetime.now() + timedelta(days=30)]
    
    for _, license in critical_renewals.iterrows():
        col1, col2, col3 = st.columns([3, 2, 1])
        
        with col1:
            st.write(f"**{license['license_id']}** - {license['license_name']}")
            st.write(f"Expires: {license['expiry_date'].strftime('%Y-%m-%d')} | Officer: {license['compliance_officer']}")
        
        with col2:
            days_left = (license['expiry_date'] - datetime.now()).days
            if days_left < 0:
                st.error(f"Expired {abs(days_left)} days ago")
            else:
                st.warning(f"{days_left} days remaining")
        
        with col3:
            if st.button("Initiate Renewal", key=license['license_id']):
                st.success(f"Renewal initiated for {license['license_id']}")

def show_compliance_monitoring(licenses_df):
    st.markdown('<div class="section-header">🔍 Compliance Monitoring</div>', unsafe_allow_html=True)
    
    # Compliance score calculation
    total_licenses = len(licenses_df)
    compliant_licenses = len(licenses_df[licenses_df['status'] == 'Active'])
    compliance_score = (compliant_licenses / total_licenses) * 100 if total_licenses > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Overall Compliance Score", f"{compliance_score:.1f}%")
    
    with col2:
        st.metric("Non-Compliant Items", total_licenses - compliant_licenses)
    
    with col3:
        high_risk_items = len(licenses_df[licenses_df['penalty_risk'] == 'High'])
        st.metric("High Risk Items", high_risk_items)
    
    # Risk analysis
    st.subheader("Risk Analysis by Category")
    
    risk_analysis = licenses_df.groupby(['category', 'penalty_risk']).size().unstack(fill_value=0)
    
    if not risk_analysis.empty:
        fig = px.bar(
            risk_analysis,
            title="Risk Distribution by License Category",
            barmode='stack'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Regulatory body compliance
    st.subheader("Regulatory Body Compliance Status")
    
    regulatory_compliance = licenses_df.groupby('regulatory_body').agg({
        'license_id': 'count',
        'status': lambda x: (x == 'Active').sum()
    }).rename(columns={'license_id': 'total', 'status': 'active'})
    
    regulatory_compliance['compliance_rate'] = (regulatory_compliance['active'] / regulatory_compliance['total']) * 100
    
    fig2 = px.bar(
        regulatory_compliance,
        x=regulatory_compliance.index,
        y='compliance_rate',
        title="Compliance Rate by Regulatory Body"
    )
    st.plotly_chart(fig2, use_container_width=True)

def show_audit_reports(licenses_df):
    st.markdown('<div class="section-header">📋 Audit Reports</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Generate Audit Report")
        
        report_type = st.selectbox("Report Type", [
            "Compliance Status Report",
            "Renewal Schedule Report", 
            "Risk Assessment Report",
            "Regulatory Body Report",
            "Department Compliance Report"
        ])
        
        date_from = st.date_input("From Date", datetime.now() - timedelta(days=365))
        date_to = st.date_input("To Date", datetime.now())
        
        if st.button("Generate Report"):
            st.success(f"Generating {report_type}...")
            display_audit_report(report_type, licenses_df, date_from, date_to)
    
    with col2:
        st.subheader("Report Templates")
        
        templates = {
            "Quarterly Compliance Review": "Standard template for quarterly compliance assessment",
            "Annual Regulatory Audit": "Comprehensive annual audit template",
            "Risk Management Report": "Focus on high-risk licenses and mitigation strategies",
            "Renewal Forecast Report": "Upcoming renewals and resource planning"
        }
        
        for template, description in templates.items():
            with st.expander(f"📄 {template}"):
                st.write(description)
                if st.button("Use Template", key=template):
                    st.info(f"Loading {template}...")

def display_audit_report(report_type, licenses_df, date_from, date_to):
    """Display sample audit report based on type"""
    st.subheader(f"Audit Report: {report_type}")
    st.write(f"Period: {date_from} to {date_to}")
    
    if report_type == "Compliance Status Report":
        status_summary = licenses_df['status'].value_counts()
        st.table(status_summary)
        
        # Compliance trends
        st.write("### Compliance Trends")
        # Add trend analysis here
        
    elif report_type == "Renewal Schedule Report":
        upcoming_renewals = licenses_df[
            (licenses_df['expiry_date'] >= pd.to_datetime(date_from)) & 
            (licenses_df['expiry_date'] <= pd.to_datetime(date_to))
        ].sort_values('expiry_date')
        
        st.dataframe(upcoming_renewals, use_container_width=True)
    
    elif report_type == "Risk Assessment Report":
        risk_summary = licenses_df.groupby(['penalty_risk', 'category']).size().unstack(fill_value=0)
        st.dataframe(risk_summary, use_container_width=True)

def show_regulatory_updates():
    st.markdown('<div class="section-header">📰 Regulatory Updates</div>', unsafe_allow_html=True)
    
    # Sample regulatory updates
    updates = [
        {
            "date": "2024-01-15",
            "body": "FDA",
            "update": "New guidelines for medical device licensing",
            "impact": "High",
            "deadline": "2024-06-30"
        },
        {
            "date": "2024-01-10", 
            "body": "EPA",
            "update": "Updated environmental compliance requirements",
            "impact": "Medium",
            "deadline": "2024-12-31"
        },
        {
            "date": "2024-01-05",
            "body": "OSHA",
            "update": "New workplace safety standards",
            "impact": "High", 
            "deadline": "2024-09-01"
        }
    ]
    
    for update in updates:
        with st.expander(f"📢 {update['body']} - {update['update']} (Impact: {update['impact']})"):
            st.write(f"**Date:** {update['date']}")
            st.write(f"**Deadline:** {update['deadline']}")
            st.write(f"**Description:** Sample description of the regulatory update and its implications.")
            
            if update['impact'] == 'High':
                st.error("High Impact - Immediate action required")
            elif update['impact'] == 'Medium':
                st.warning("Medium Impact - Plan for implementation")
            else:
                st.info("Low Impact - Monitor for changes")
    
    # Subscription feature
    st.subheader("Regulatory Update Subscriptions")
    col1, col2 = st.columns(2)
    
    with col1:
        st.checkbox("FDA Updates", value=True)
        st.checkbox("EPA Updates", value=True)
        st.checkbox("OSHA Updates", value=True)
    
    with col2:
        st.checkbox("SEC Updates")
        st.checkbox("IRS Updates")
        st.checkbox("Local Municipality Updates")
    
    if st.button("Save Subscription Preferences"):
        st.success("Subscription preferences updated!")

def show_settings():
    st.markdown('<div class="section-header">⚙️ System Settings</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Notification Settings", "User Management", "System Configuration"])
    
    with tab1:
        st.subheader("Alert and Notification Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.number_input("Renewal Alert Days", min_value=7, max_value=180, value=30)
            st.number_input("Expiry Warning Days", min_value=1, max_value=30, value=7)
            st.checkbox("Email Notifications", value=True)
            st.checkbox("SMS Alerts", value=False)
        
        with col2:
            st.text_input("Primary Contact Email")
            st.text_input("Secondary Contact Email")
            st.selectbox("Report Frequency", ["Daily", "Weekly", "Monthly"])
    
    with tab2:
        st.subheader("User Management")
        
        # Sample users table
        users_data = {
            'Username': ['admin', 'compliance_officer1', 'auditor1'],
            'Role': ['Administrator', 'Compliance Officer', 'Auditor'],
            'Department': ['All', 'Legal', 'Compliance'],
            'Last Login': ['2024-01-15', '2024-01-14', '2024-01-13']
        }
        st.dataframe(users_data, use_container_width=True)
        
        if st.button("Add New User"):
            st.info("User management functionality would be implemented here")
    
    with tab3:
        st.subheader("System Configuration")
        
        st.text_input("Company Name", value="MEDIATION Corp")
        st.text_area("Compliance Policy URL")
        st.text_input("Document Storage Path")
        st.number_input("Data Retention Period (months)", min_value=12, max_value=120, value=60)
        
        if st.button("Save Configuration"):
            st.success("System configuration saved!")

if __name__ == "__main__":
    main()