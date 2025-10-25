import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import time
import io

# Page configuration
st.set_page_config(
    page_title="Complaints & Issue Tracker",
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
    .ticket-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid;
        margin-bottom: 1rem;
    }
    .priority-critical { border-left-color: #dc3545; background-color: #ffe6e6; }
    .priority-high { border-left-color: #fd7e14; background-color: #fff3e6; }
    .priority-medium { border-left-color: #ffc107; background-color: #fffce6; }
    .priority-low { border-left-color: #28a745; background-color: #e6ffe6; }
    .status-open { color: #dc3545; font-weight: bold; }
    .status-in-progress { color: #fd7e14; font-weight: bold; }
    .status-resolved { color: #28a745; font-weight: bold; }
    .status-closed { color: #6c757d; font-weight: bold; }
    .alert-banner {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

class ComplaintsTracker:
    def __init__(self):
        self.departments = [
            'Customer Service', 'Technical Support', 'Billing', 'Medical Services',
            'Facilities', 'HR', 'IT', 'Compliance', 'Operations'
        ]
        self.categories = [
            'Service Quality', 'Billing Issue', 'Technical Problem', 'Medical Concern',
            'Facility Complaint', 'Staff Behavior', 'Privacy Concern', 'Delay in Service',
            'Product Defect', 'Documentation Error'
        ]
        self.priority_levels = ['Low', 'Medium', 'High', 'Critical']
        self.statuses = ['Open', 'In Progress', 'Resolved', 'Closed']
        
    def generate_sample_data(self, num_records=100):
        """Generate sample complaints data"""
        np.random.seed(42)
        
        complaints = []
        current_date = datetime.now()
        
        for i in range(num_records):
            created_date = current_date - timedelta(days=np.random.randint(1, 90))
            
            # Generate priority based on category and other factors
            category = np.random.choice(self.categories)
            priority = self._calculate_priority(category, created_date)
            
            # Determine status with time-based logic
            status = self._determine_status(created_date, priority)
            
            complaint_data = {
                'ticket_id': f"TKT{str(i+1).zfill(5)}",
                'title': f"Complaint about {category} - Case {i+1}",
                'category': category,
                'department': np.random.choice(self.departments),
                'priority': priority,
                'status': status,
                'created_date': created_date,
                'created_by': f"user{np.random.randint(1000, 9999)}",
                'assigned_to': f"agent{np.random.randint(1, 20)}",
                'description': f"Detailed description of the issue regarding {category}. Customer reported concerns that require attention.",
                'last_updated': created_date + timedelta(days=np.random.randint(1, 30)),
                'sla_deadline': created_date + timedelta(days=self._get_sla_days(priority)),
                'sla_status': 'Within SLA',
                'customer_impact': np.random.choice(['Low', 'Medium', 'High', 'Critical']),
                'compliance_risk': np.random.choice(['Low', 'Medium', 'High']),
                'feedback_score': np.random.randint(1, 6) if status in ['Resolved', 'Closed'] else None,
                'resolution_notes': "Resolution in progress" if status == 'In Progress' else 
                                   "Resolved to customer satisfaction" if status in ['Resolved', 'Closed'] else ""
            }
            complaints.append(complaint_data)
        
        return pd.DataFrame(complaints)
    
    def _calculate_priority(self, category, created_date):
        """Calculate priority based on category and other business rules"""
        high_priority_categories = ['Medical Concern', 'Privacy Concern', 'Technical Problem']
        medium_priority_categories = ['Service Quality', 'Staff Behavior', 'Billing Issue']
        
        if category in high_priority_categories:
            return np.random.choice(['High', 'Critical'], p=[0.7, 0.3])
        elif category in medium_priority_categories:
            return np.random.choice(['Medium', 'High'], p=[0.7, 0.3])
        else:
            return np.random.choice(['Low', 'Medium'], p=[0.7, 0.3])
    
    def _determine_status(self, created_date, priority):
        """Determine status based on creation date and priority"""
        days_since_creation = (datetime.now() - created_date).days
        
        if days_since_creation < 1:
            return 'Open'
        elif days_since_creation < 3:
            return np.random.choice(['Open', 'In Progress'], p=[0.3, 0.7])
        elif days_since_creation < 7:
            return np.random.choice(['In Progress', 'Resolved'], p=[0.4, 0.6])
        else:
            return np.random.choice(['Resolved', 'Closed'], p=[0.3, 0.7])
    
    def _get_sla_days(self, priority):
        """Get SLA days based on priority"""
        sla_map = {'Critical': 1, 'High': 2, 'Medium': 5, 'Low': 7}
        return sla_map.get(priority, 7)

def main():
    # Initialize complaints tracker
    tracker = ComplaintsTracker()
    
    # Header
    st.markdown('<div class="main-header">📋 Complaints & Issue Tracker System</div>', unsafe_allow_html=True)
    st.markdown("### Centralized Complaint Management with Automated Prioritization and Compliance Tracking")
    
    # Sidebar
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2830/2830284.png", width=80)
    st.sidebar.title("Navigation")
    
    menu_options = [
        "Dashboard Overview",
        "Submit New Complaint",
        "Ticket Management",
        "My Assignments",
        "Compliance Monitoring",
        "Analytics & Reports",
        "SLA Monitoring",
        "System Settings"
    ]
    
    selected_menu = st.sidebar.selectbox("Select Module", menu_options)
    
    # Generate sample data
    complaints_df = tracker.generate_sample_data(150)
    
    if selected_menu == "Dashboard Overview":
        show_dashboard(complaints_df, tracker)
    elif selected_menu == "Submit New Complaint":
        show_submit_complaint(tracker)
    elif selected_menu == "Ticket Management":
        show_ticket_management(complaints_df, tracker)
    elif selected_menu == "My Assignments":
        show_my_assignments(complaints_df)
    elif selected_menu == "Compliance Monitoring":
        show_compliance_monitoring(complaints_df)
    elif selected_menu == "Analytics & Reports":
        show_analytics_reports(complaints_df)
    elif selected_menu == "SLA Monitoring":
        show_sla_monitoring(complaints_df)
    elif selected_menu == "System Settings":
        show_system_settings()

def show_dashboard(complaints_df, tracker):
    st.markdown('<div class="section-header">📊 Complaints Dashboard</div>', unsafe_allow_html=True)
    
    # Key Metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_tickets = len(complaints_df)
        st.metric("Total Tickets", total_tickets)
    
    with col2:
        open_tickets = len(complaints_df[complaints_df['status'] == 'Open'])
        st.metric("Open Tickets", open_tickets)
    
    with col3:
        critical_tickets = len(complaints_df[complaints_df['priority'] == 'Critical'])
        st.metric("Critical Priority", critical_tickets, delta=-critical_tickets)
    
    with col4:
        avg_resolution_time = "2.3 days"  # This would be calculated from real data
        st.metric("Avg Resolution Time", avg_resolution_time)
    
    with col5:
        satisfaction_score = f"{complaints_df['feedback_score'].mean():.1f}/5" if not complaints_df['feedback_score'].isna().all() else "N/A"
        st.metric("Satisfaction Score", satisfaction_score)
    
    # Alert Banner for Critical Issues
    critical_issues = complaints_df[
        (complaints_df['priority'] == 'Critical') & 
        (complaints_df['status'].isin(['Open', 'In Progress']))
    ]
    
    if len(critical_issues) > 0:
        st.markdown(f"""
        <div class="alert-banner">
            ⚠️ <strong>Alert:</strong> {len(critical_issues)} critical tickets require immediate attention!
            <a href="#sla-monitoring">View Critical Tickets</a>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution
        status_counts = complaints_df['status'].value_counts()
        fig1 = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Ticket Status Distribution",
            color=status_counts.index,
            color_discrete_map={
                'Open': '#dc3545',
                'In Progress': '#fd7e14', 
                'Resolved': '#28a745',
                'Closed': '#6c757d'
            }
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Priority distribution
        priority_counts = complaints_df['priority'].value_counts()
        fig2 = px.bar(
            x=priority_counts.index,
            y=priority_counts.values,
            title="Tickets by Priority Level",
            color=priority_counts.index,
            color_discrete_map={
                'Critical': '#dc3545',
                'High': '#fd7e14',
                'Medium': '#ffc107', 
                'Low': '#28a745'
            }
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Recent Activity
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚨 Recent Critical Tickets")
        critical_tickets = complaints_df[complaints_df['priority'] == 'Critical'].head(5)
        for _, ticket in critical_tickets.iterrows():
            with st.container():
                st.write(f"**{ticket['ticket_id']}** - {ticket['title']}")
                st.write(f"Status: <span class='status-{ticket['status'].lower().replace(' ', '-')}'>{ticket['status']}</span>", unsafe_allow_html=True)
                st.write(f"Department: {ticket['department']} | Created: {ticket['created_date'].strftime('%m/%d')}")
                st.progress(0.7 if ticket['status'] == 'In Progress' else 0.3)
                st.divider()
    
    with col2:
        st.subheader("📈 Performance Metrics")
        
        # SLA Compliance
        sla_compliant = len(complaints_df[complaints_df['sla_status'] == 'Within SLA'])
        sla_compliance_rate = (sla_compliant / len(complaints_df)) * 100
        
        col_metric1, col_metric2 = st.columns(2)
        with col_metric1:
            st.metric("SLA Compliance", f"{sla_compliance_rate:.1f}%")
        with col_metric2:
            avg_feedback = complaints_df['feedback_score'].mean()
            st.metric("Avg Feedback", f"{avg_feedback:.1f}/5" if not pd.isna(avg_feedback) else "N/A")
        
        # Department performance
        st.write("**Department Performance**")
        dept_performance = complaints_df.groupby('department').agg({
            'ticket_id': 'count',
            'feedback_score': 'mean'
        }).round(2)
        st.dataframe(dept_performance.head(5), use_container_width=True)

def show_submit_complaint(tracker):
    st.markdown('<div class="section-header">📝 Submit New Complaint</div>', unsafe_allow_html=True)
    
    with st.form("complaint_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Complaint Details")
            title = st.text_input("Complaint Title*", placeholder="Brief description of the issue")
            category = st.selectbox("Category*", tracker.categories)
            department = st.selectbox("Department*", tracker.departments)
            description = st.text_area("Detailed Description*", height=150, 
                                     placeholder="Please provide detailed information about the issue...")
            
            # Customer impact self-assessment
            customer_impact = st.selectbox("How does this impact you?", 
                                         ['Low', 'Medium', 'High', 'Critical'],
                                         help="Select the level of impact this issue is having")
        
        with col2:
            st.subheader("Contact Information")
            complainant_name = st.text_input("Your Name*")
            contact_email = st.text_input("Email Address*")
            contact_phone = st.text_input("Phone Number")
            preferred_contact = st.radio("Preferred Contact Method", ["Email", "Phone"])
            
            st.subheader("Supporting Documents")
            uploaded_files = st.file_uploader(
                "Upload supporting documents (if any)",
                type=['pdf', 'doc', 'docx', 'jpg', 'png', 'xlsx'],
                accept_multiple_files=True,
                help="You can upload multiple files. Supported formats: PDF, DOC, JPG, PNG, XLSX"
            )
            
            # Urgency level
            urgency = st.slider("How urgent is this issue?", 1, 10, 5,
                              help="1 = Not urgent, 10 = Extremely urgent")
        
        # Compliance acknowledgment
        st.subheader("Compliance & Consent")
        col_ack1, col_ack2 = st.columns(2)
        with col_ack1:
            privacy_consent = st.checkbox("I consent to the collection and processing of my personal data*")
        with col_ack2:
            terms_accept = st.checkbox("I accept the terms of service and privacy policy*")
        
        # Auto-priority calculation preview
        if category and customer_impact:
            estimated_priority = calculate_estimated_priority(category, customer_impact, urgency)
            st.info(f"📊 Estimated Priority: **{estimated_priority}** (based on category, impact, and urgency)")
        
        submitted = st.form_submit_button("Submit Complaint", type="primary")
        
        if submitted:
            if all([title, category, department, description, complainant_name, contact_email, privacy_consent, terms_accept]):
                # Generate ticket
                ticket_id = generate_ticket_id()
                
                with st.spinner("Submitting your complaint and generating ticket..."):
                    time.sleep(2)
                    
                    # Show success message
                    st.success("🎉 Complaint submitted successfully!")
                    st.balloons()
                    
                    # Display ticket information
                    st.subheader("Your Ticket Information")
                    col_info1, col_info2 = st.columns(2)
                    with col_info1:
                        st.write(f"**Ticket ID:** {ticket_id}")
                        st.write(f"**Category:** {category}")
                        st.write(f"**Department:** {department}")
                    with col_info2:
                        st.write(f"**Estimated Priority:** {estimated_priority}")
                        st.write(f"**Submitted:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
                        st.write(f"**Expected Response:** Within 24 hours")
                    
                    # Next steps
                    st.info("""
                    **Next Steps:**
                    - You will receive a confirmation email shortly
                    - Our team will review your complaint and assign it to the appropriate department
                    - You can track progress using your Ticket ID
                    - We'll keep you updated on the resolution progress
                    """)
            else:
                st.error("Please fill all required fields (*) and accept the terms.")

def calculate_estimated_priority(category, impact, urgency):
    """Calculate estimated priority based on inputs"""
    priority_score = 0
    
    # Category weight
    category_weights = {
        'Medical Concern': 4, 'Privacy Concern': 4, 'Technical Problem': 3,
        'Service Quality': 2, 'Staff Behavior': 3, 'Billing Issue': 2
    }
    priority_score += category_weights.get(category, 1)
    
    # Impact weight
    impact_weights = {'Low': 1, 'Medium': 2, 'High': 3, 'Critical': 4}
    priority_score += impact_weights.get(impact, 1)
    
    # Urgency weight (scale 1-10 to 1-4)
    urgency_weight = max(1, min(4, urgency // 3))
    priority_score += urgency_weight
    
    # Determine priority level
    if priority_score >= 10:
        return 'Critical'
    elif priority_score >= 7:
        return 'High'
    elif priority_score >= 5:
        return 'Medium'
    else:
        return 'Low'

def generate_ticket_id():
    """Generate a unique ticket ID"""
    return f"TKT{datetime.now().strftime('%Y%m%d')}{np.random.randint(1000, 9999)}"

def show_ticket_management(complaints_df, tracker):
    st.markdown('<div class="section-header">🎫 Ticket Management</div>', unsafe_allow_html=True)
    
    # Filters and Search
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        status_filter = st.multiselect("Status", tracker.statuses, default=['Open', 'In Progress'])
    with col2:
        priority_filter = st.multiselect("Priority", tracker.priority_levels)
    with col3:
        department_filter = st.multiselect("Department", tracker.departments)
    with col4:
        search_query = st.text_input("Search Tickets")
    
    # Apply filters
    filtered_df = complaints_df.copy()
    if status_filter:
        filtered_df = filtered_df[filtered_df['status'].isin(status_filter)]
    if priority_filter:
        filtered_df = filtered_df[filtered_df['priority'].isin(priority_filter)]
    if department_filter:
        filtered_df = filtered_df[filtered_df['department'].isin(department_filter)]
    if search_query:
        filtered_df = filtered_df[
            filtered_df['title'].str.contains(search_query, case=False) |
            filtered_df['description'].str.contains(search_query, case=False) |
            filtered_df['ticket_id'].str.contains(search_query, case=False)
        ]
    
    # Display tickets
    st.subheader(f"📋 Found {len(filtered_df)} Tickets")
    
    for _, ticket in filtered_df.iterrows():
        priority_class = f"priority-{ticket['priority'].lower()}"
        
        with st.container():
            st.markdown(f'<div class="ticket-card {priority_class}">', unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                st.write(f"### {ticket['ticket_id']} - {ticket['title']}")
                st.write(f"**Category:** {ticket['category']} | **Department:** {ticket['department']}")
                st.write(f"**Description:** {ticket['description'][:100]}...")
                st.write(f"**Created:** {ticket['created_date'].strftime('%Y-%m-%d')} by {ticket['created_by']}")
            
            with col2:
                st.write(f"**Priority:** {ticket['priority']}")
                st.write(f"**Status:** <span class='status-{ticket['status'].lower().replace(' ', '-')}'>{ticket['status']}</span>", unsafe_allow_html=True)
                st.write(f"**Assigned to:** {ticket['assigned_to']}")
                st.write(f"**SLA:** {ticket['sla_status']}")
                
                # Progress indicator
                if ticket['status'] == 'Open':
                    progress = 0.2
                elif ticket['status'] == 'In Progress':
                    progress = 0.6
                else:
                    progress = 1.0
                st.progress(progress)
            
            with col3:
                if st.button("View Details", key=f"view_{ticket['ticket_id']}"):
                    show_ticket_details(ticket)
                if st.button("Take Action", key=f"action_{ticket['ticket_id']}"):
                    show_ticket_actions(ticket)
                if st.button("Add Note", key=f"note_{ticket['ticket_id']}"):
                    show_add_note(ticket['ticket_id'])
            
            st.markdown('</div>', unsafe_allow_html=True)

def show_ticket_details(ticket):
    """Show detailed ticket information"""
    st.sidebar.subheader("Ticket Details")
    st.sidebar.write(f"**ID:** {ticket['ticket_id']}")
    st.sidebar.write(f"**Title:** {ticket['title']}")
    st.sidebar.write(f"**Category:** {ticket['category']}")
    st.sidebar.write(f"**Department:** {ticket['department']}")
    st.sidebar.write(f"**Priority:** {ticket['priority']}")
    st.sidebar.write(f"**Status:** {ticket['status']}")
    st.sidebar.write(f"**Created:** {ticket['created_date'].strftime('%Y-%m-%d %H:%M')}")
    st.sidebar.write(f"**Assigned to:** {ticket['assigned_to']}")
    st.sidebar.write(f"**SLA Deadline:** {ticket['sla_deadline'].strftime('%Y-%m-%d')}")
    st.sidebar.write(f"**Customer Impact:** {ticket['customer_impact']}")
    st.sidebar.write(f"**Compliance Risk:** {ticket['compliance_risk']}")
    st.sidebar.write(f"**Description:** {ticket['description']}")

def show_ticket_actions(ticket):
    """Show actions for a ticket"""
    st.sidebar.subheader("Ticket Actions")
    
    new_status = st.sidebar.selectbox("Update Status", ['Open', 'In Progress', 'Resolved', 'Closed'])
    new_assignee = st.sidebar.selectbox("Reassign to", [f"agent{i}" for i in range(1, 21)])
    priority_update = st.sidebar.selectbox("Update Priority", ['Low', 'Medium', 'High', 'Critical'])
    
    if st.sidebar.button("Update Ticket"):
        st.sidebar.success(f"Ticket {ticket['ticket_id']} updated successfully!")

def show_add_note(ticket_id):
    """Add note to ticket"""
    st.sidebar.subheader("Add Note")
    note = st.sidebar.text_area("Add internal note or update")
    if st.sidebar.button("Save Note"):
        st.sidebar.success(f"Note added to {ticket_id}")

def show_my_assignments(complaints_df):
    st.markdown('<div class="section-header">👤 My Assignments</div>', unsafe_allow_html=True)
    
    # Simulate current user
    current_user = "agent5"
    my_tickets = complaints_df[complaints_df['assigned_to'] == current_user]
    
    st.subheader(f"📋 My Open Tickets ({len(my_tickets)})")
    
    if len(my_tickets) > 0:
        for _, ticket in my_tickets.iterrows():
            with st.container():
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.write(f"**{ticket['ticket_id']}** - {ticket['title']}")
                    st.write(f"Priority: {ticket['priority']} | Status: {ticket['status']}")
                    st.write(f"Created: {ticket['created_date'].strftime('%Y-%m-%d')}")
                
                with col2:
                    # SLA status
                    days_until_sla = (ticket['sla_deadline'] - datetime.now()).days
                    if days_until_sla < 0:
                        st.error("SLA Breached!")
                    elif days_until_sla <= 1:
                        st.warning(f"SLA due in {days_until_sla} day")
                    else:
                        st.info(f"SLA: {days_until_sla} days remaining")
                
                with col3:
                    if st.button("Work on Ticket", key=f"work_{ticket['ticket_id']}"):
                        st.success(f"Started working on {ticket['ticket_id']}")
                
                st.divider()
    else:
        st.info("No tickets assigned to you currently.")

def show_compliance_monitoring(complaints_df):
    st.markdown('<div class="section-header">🔒 Compliance Monitoring</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Compliance Metrics")
        
        # Compliance risk analysis
        risk_counts = complaints_df['compliance_risk'].value_counts()
        fig1 = px.pie(
            values=risk_counts.values,
            names=risk_counts.index,
            title="Compliance Risk Distribution"
        )
        st.plotly_chart(fig1, use_container_width=True)
        
        # High-risk tickets
        high_risk_tickets = complaints_df[complaints_df['compliance_risk'] == 'High']
        st.metric("High Compliance Risk Tickets", len(high_risk_tickets))
    
    with col2:
        st.subheader("Regulatory Compliance")
        
        # Generate compliance report
        if st.button("Generate Compliance Report"):
            with st.spinner("Generating compliance report..."):
                time.sleep(2)
                
                st.success("Compliance Report Generated!")
                
                # Sample report data
                report_data = {
                    'Metric': [
                        'Total Complaints',
                        'High Risk Complaints', 
                        'SLA Compliance Rate',
                        'Privacy Incidents',
                        'Regulatory Violations'
                    ],
                    'Count': [
                        len(complaints_df),
                        len(high_risk_tickets),
                        '92%',
                        '3',
                        '0'
                    ],
                    'Status': [
                        'Normal',
                        'Attention Required',
                        'Compliant',
                        'Under Investigation',
                        'Compliant'
                    ]
                }
                st.dataframe(pd.DataFrame(report_data), use_container_width=True)
        
        # Audit trail
        st.subheader("Recent Audit Activities")
        audit_logs = [
            {"timestamp": "2024-01-15 10:30", "action": "Ticket TKT00123 updated", "user": "agent5"},
            {"timestamp": "2024-01-15 09:15", "action": "New complaint submitted", "user": "customer123"},
            {"timestamp": "2024-01-14 16:45", "action": "SLA warning sent", "user": "system"}
        ]
        
        for log in audit_logs:
            st.write(f"**{log['timestamp']}** - {log['action']} by {log['user']}")

def show_analytics_reports(complaints_df):
    st.markdown('<div class="section-header">📈 Analytics & Reports</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Performance Analytics", "Trend Analysis", "Custom Reports"])
    
    with tab1:
        st.subheader("Performance Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Resolution time by department
            dept_performance = complaints_df.groupby('department').agg({
                'ticket_id': 'count',
                'feedback_score': 'mean'
            }).round(2)
            st.dataframe(dept_performance, use_container_width=True)
        
        with col2:
            # Category analysis
            category_analysis = complaints_df.groupby('category').size().sort_values(ascending=False)
            fig = px.bar(
                x=category_analysis.values,
                y=category_analysis.index,
                title="Complaints by Category",
                orientation='h'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.subheader("Trend Analysis")
        
        # Monthly trend
        complaints_df['month'] = complaints_df['created_date'].dt.to_period('M')
        monthly_trend = complaints_df.groupby('month').size()
        
        fig = px.line(
            x=monthly_trend.index.astype(str),
            y=monthly_trend.values,
            title="Monthly Complaint Trends"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.subheader("Custom Report Generator")
        
        col1, col2 = st.columns(2)
        
        with col1:
            report_type = st.selectbox("Report Type", [
                "Department Performance",
                "SLA Compliance Report",
                "Customer Satisfaction",
                "Compliance Risk Analysis",
                "Resolution Efficiency"
            ])
            
            date_range = st.date_input(
                "Report Period",
                [datetime.now() - timedelta(days=30), datetime.now()]
            )
        
        with col2:
            format_type = st.radio("Export Format", ["PDF", "Excel", "CSV"])
            include_charts = st.checkbox("Include Charts", value=True)
            
            if st.button("Generate Custom Report", type="primary"):
                st.success(f"Generating {report_type} report...")
                # Report generation logic would go here

def show_sla_monitoring(complaints_df):
    st.markdown('<div class="section-header">⏰ SLA Monitoring</div>', unsafe_allow_html=True)
    
    # SLA metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        sla_breached = len(complaints_df[complaints_df['sla_status'] == 'Breached'])
        st.metric("SLA Breaches", sla_breached)
    
    with col2:
        at_risk = len(complaints_df[
            (complaints_df['sla_deadline'] <= datetime.now() + timedelta(days=1)) &
            (complaints_df['status'].isin(['Open', 'In Progress']))
        ])
        st.metric("At Risk Tickets", at_risk)
    
    with col3:
        sla_compliance = f"{(len(complaints_df) - sla_breached) / len(complaints_df) * 100:.1f}%"
        st.metric("SLA Compliance Rate", sla_compliance)
    
    # SLA alerts
    st.subheader("🚨 SLA Alerts")
    
    # Tickets at risk of breaching SLA
    risk_tickets = complaints_df[
        (complaints_df['sla_deadline'] <= datetime.now() + timedelta(days=1)) &
        (complaints_df['status'].isin(['Open', 'In Progress']))
    ]
    
    if len(risk_tickets) > 0:
        for _, ticket in risk_tickets.head(5).iterrows():
            hours_remaining = (ticket['sla_deadline'] - datetime.now()).total_seconds() / 3600
            st.warning(f"**{ticket['ticket_id']}** - {ticket['title']} - {hours_remaining:.1f} hours remaining")
    
    # SLA performance by priority
    st.subheader("SLA Performance by Priority")
    sla_performance = complaints_df.groupby('priority').agg({
        'sla_status': lambda x: (x == 'Within SLA').mean() * 100
    }).round(1)
    st.dataframe(sla_performance, use_container_width=True)

def show_system_settings():
    st.markdown('<div class="section-header">⚙️ System Settings</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["SLA Configuration", "Notification Settings", "User Management"])
    
    with tab1:
        st.subheader("SLA Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.number_input("Critical Priority SLA (hours)", min_value=1, max_value=24, value=4)
            st.number_input("High Priority SLA (hours)", min_value=1, max_value=72, value=24)
        
        with col2:
            st.number_input("Medium Priority SLA (days)", min_value=1, max_value=14, value=3)
            st.number_input("Low Priority SLA (days)", min_value=1, max_value=30, value=7)
        
        if st.button("Save SLA Settings"):
            st.success("SLA settings updated!")
    
    with tab2:
        st.subheader("Notification Settings")
        
        st.checkbox("Email notifications for new tickets", value=True)
        st.checkbox("SMS alerts for critical tickets", value=True)
        st.checkbox("Daily summary reports", value=True)
        st.checkbox("SLA breach warnings", value=True)
        
        st.text_input("Notification Email")
        st.number_input("Reminder frequency (hours)", min_value=1, max_value=24, value=4)
    
    with tab3:
        st.subheader("User Management")
        
        # Sample user list
        users_data = {
            'Username': ['admin', 'manager1', 'agent1', 'agent2', 'agent3'],
            'Role': ['Administrator', 'Manager', 'Agent', 'Agent', 'Agent'],
            'Department': ['All', 'Customer Service', 'Technical', 'Billing', 'Medical'],
            'Status': ['Active', 'Active', 'Active', 'Inactive', 'Active']
        }
        st.dataframe(pd.DataFrame(users_data), use_container_width=True)
        
        if st.button("Add New User"):
            st.info("User management functionality would be implemented here")

if __name__ == "__main__":
    main()