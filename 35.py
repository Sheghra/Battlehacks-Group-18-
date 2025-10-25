import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import io
import base64
import time

# Page configuration
st.set_page_config(
    page_title="AV Documentation & Retrieval System",
    page_icon="🎬",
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
    .video-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
        margin-bottom: 1rem;
    }
    .search-highlight {
        background-color: #fff3cd;
        padding: 2px 4px;
        border-radius: 3px;
    }
    .status-approved { color: #28a745; font-weight: bold; }
    .status-pending { color: #ffc107; font-weight: bold; }
    .status-rejected { color: #dc3545; font-weight: bold; }
    .access-granted { background-color: #d4edda; padding: 0.5rem; border-radius: 5px; }
    .access-denied { background-color: #f8d7da; padding: 0.5rem; border-radius: 5px; }
</style>
""", unsafe_allow_html=True)

class AVManagementSystem:
    def __init__(self):
        self.content_categories = [
            'Training Videos', 'Clinical Recordings', 'Surgical Procedures',
            'Patient Education', 'Research Documentation', 'Compliance Training',
            'Medical Conferences', 'Case Studies', 'Treatment Protocols'
        ]
        self.departments = [
            'Cardiology', 'Oncology', 'Neurology', 'Pediatrics', 'Surgery',
            'Emergency', 'Radiology', 'Pharmacy', 'Administration'
        ]
        self.compliance_levels = ['Low', 'Medium', 'High', 'Critical']
        self.access_levels = ['Public', 'Internal', 'Restricted', 'Confidential']
        
    def generate_sample_data(self, num_records=100):
        """Generate sample AV content data"""
        np.random.seed(42)
        
        av_content = []
        current_date = datetime.now()
        
        for i in range(num_records):
            content_id = f"AV{str(i+1).zfill(5)}"
            upload_date = current_date - timedelta(days=np.random.randint(1, 365))
            
            # Generate sample metadata
            content_data = {
                'content_id': content_id,
                'title': f"{np.random.choice(self.content_categories)} - Session {i+1}",
                'category': np.random.choice(self.content_categories),
                'department': np.random.choice(self.departments),
                'upload_date': upload_date,
                'duration_minutes': np.random.randint(5, 180),
                'file_size_mb': np.random.uniform(50, 2000),
                'file_format': np.random.choice(['MP4', 'AVI', 'MOV', 'WMV', 'MKV']),
                'compliance_level': np.random.choice(self.compliance_levels, p=[0.4, 0.3, 0.2, 0.1]),
                'access_level': np.random.choice(self.access_levels, p=[0.2, 0.4, 0.3, 0.1]),
                'uploaded_by': f"user{np.random.randint(1, 20)}",
                'tags': ', '.join(np.random.choice([
                    'training', 'clinical', 'surgery', 'education', 'research',
                    'compliance', 'patient', 'medical', 'procedure', 'treatment'
                ], size=np.random.randint(2, 6), replace=False)),
                'view_count': np.random.randint(0, 1000),
                'download_count': np.random.randint(0, 100),
                'retention_days': np.random.choice([30, 90, 365, 730, 1825]),
                'status': np.random.choice(['Approved', 'Pending Review', 'Rejected'], p=[0.7, 0.2, 0.1]),
                'last_accessed': upload_date + timedelta(days=np.random.randint(1, 300)),
                'description': f"Sample description for {content_id}. This content contains important medical information and training materials."
            }
            av_content.append(content_data)
        
        return pd.DataFrame(av_content)

def main():
    # Initialize AV management system
    av_system = AVManagementSystem()
    
    # Header
    st.markdown('<div class="main-header">🎬 AV Documentation & Retrieval System</div>', unsafe_allow_html=True)
    st.markdown("### Centralized Audio-Visual Content Management with Compliance Tracking")
    
    # Sidebar
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2936/2936735.png", width=80)
    st.sidebar.title("Navigation")
    
    menu_options = [
        "Dashboard Overview",
        "Content Browser",
        "Upload New Content",
        "Advanced Search",
        "Access Management",
        "Compliance Reports",
        "Usage Analytics",
        "System Settings"
    ]
    
    selected_menu = st.sidebar.selectbox("Select Module", menu_options)
    
    # Generate sample data
    av_df = av_system.generate_sample_data(150)
    
    if selected_menu == "Dashboard Overview":
        show_dashboard(av_df, av_system)
    elif selected_menu == "Content Browser":
        show_content_browser(av_df)
    elif selected_menu == "Upload New Content":
        show_upload_content(av_system)
    elif selected_menu == "Advanced Search":
        show_advanced_search(av_df)
    elif selected_menu == "Access Management":
        show_access_management(av_df)
    elif selected_menu == "Compliance Reports":
        show_compliance_reports(av_df)
    elif selected_menu == "Usage Analytics":
        show_usage_analytics(av_df)
    elif selected_menu == "System Settings":
        show_system_settings()

def show_dashboard(av_df, av_system):
    st.markdown('<div class="section-header">📊 AV Content Dashboard</div>', unsafe_allow_html=True)
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_content = len(av_df)
        st.metric("Total AV Files", total_content)
    
    with col2:
        total_duration = f"{av_df['duration_minutes'].sum() // 60}h {av_df['duration_minutes'].sum() % 60}m"
        st.metric("Total Duration", total_duration)
    
    with col3:
        total_storage = f"{av_df['file_size_mb'].sum() / 1024:.1f} GB"
        st.metric("Total Storage", total_storage)
    
    with col4:
        pending_review = len(av_df[av_df['status'] == 'Pending Review'])
        st.metric("Pending Review", pending_review)
    
    # Recent Activity and Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Content by category
        category_counts = av_df['category'].value_counts()
        fig1 = px.pie(
            values=category_counts.values,
            names=category_counts.index,
            title="Content Distribution by Category"
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Compliance level distribution
        compliance_counts = av_df['compliance_level'].value_counts()
        fig2 = px.bar(
            x=compliance_counts.index,
            y=compliance_counts.values,
            title="Content by Compliance Level",
            color=compliance_counts.index,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Recent uploads and alerts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Recent Uploads")
        recent_uploads = av_df.nlargest(5, 'upload_date')[['content_id', 'title', 'upload_date', 'category']]
        for _, item in recent_uploads.iterrows():
            with st.container():
                st.write(f"**{item['content_id']}** - {item['title']}")
                st.caption(f"Category: {item['category']} | Uploaded: {item['upload_date'].strftime('%Y-%m-%d')}")
                st.divider()
    
    with col2:
        st.subheader("⚠️ Compliance Alerts")
        high_risk_content = av_df[av_df['compliance_level'].isin(['High', 'Critical'])]
        for _, item in high_risk_content.head(3).iterrows():
            with st.container():
                st.error(f"**{item['content_id']}** - {item['title']}")
                st.caption(f"Compliance: {item['compliance_level']} | Access: {item['access_level']}")
                st.divider()

def show_content_browser(av_df):
    st.markdown('<div class="section-header">🔍 Content Browser</div>', unsafe_allow_html=True)
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        category_filter = st.multiselect("Category", av_df['category'].unique())
    with col2:
        department_filter = st.multiselect("Department", av_df['department'].unique())
    with col3:
        compliance_filter = st.multiselect("Compliance Level", av_df['compliance_level'].unique())
    with col4:
        status_filter = st.multiselect("Status", av_df['status'].unique())
    
    # Apply filters
    filtered_df = av_df.copy()
    if category_filter:
        filtered_df = filtered_df[filtered_df['category'].isin(category_filter)]
    if department_filter:
        filtered_df = filtered_df[filtered_df['department'].isin(department_filter)]
    if compliance_filter:
        filtered_df = filtered_df[filtered_df['compliance_level'].isin(compliance_filter)]
    if status_filter:
        filtered_df = filtered_df[filtered_df['status'].isin(status_filter)]
    
    # Display content
    st.subheader(f"Found {len(filtered_df)} AV Files")
    
    for _, content in filtered_df.iterrows():
        with st.container():
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                st.write(f"### {content['title']}")
                st.write(f"**ID:** {content['content_id']} | **Category:** {content['category']}")
                st.write(f"**Department:** {content['department']} | **Duration:** {content['duration_minutes']} min")
                st.write(f"**Tags:** {content['tags']}")
                st.write(f"*{content['description']}*")
            
            with col2:
                st.write(f"**Compliance:** <span class='status-{content['compliance_level'].lower()}'>{content['compliance_level']}</span>", unsafe_allow_html=True)
                st.write(f"**Access:** {content['access_level']}")
                st.write(f"**Status:** <span class='status-{content['status'].lower().replace(' ', '-')}'>{content['status']}</span>", unsafe_allow_html=True)
                st.write(f"**Views:** {content['view_count']} | **Downloads:** {content['download_count']}")
            
            with col3:
                if st.button("🎥 View", key=f"view_{content['content_id']}"):
                    st.session_state.selected_content = content
                if st.button("📥 Download", key=f"download_{content['content_id']}"):
                    # Simulate download
                    st.success(f"Downloading {content['title']}...")
                if st.button("ℹ️ Details", key=f"details_{content['content_id']}"):
                    show_content_details(content)
            
            st.divider()

def show_content_details(content):
    """Show detailed information about selected content"""
    st.sidebar.subheader("Content Details")
    st.sidebar.write(f"**ID:** {content['content_id']}")
    st.sidebar.write(f"**Title:** {content['title']}")
    st.sidebar.write(f"**Category:** {content['category']}")
    st.sidebar.write(f"**Department:** {content['department']}")
    st.sidebar.write(f"**Duration:** {content['duration_minutes']} minutes")
    st.sidebar.write(f"**File Size:** {content['file_size_mb']:.1f} MB")
    st.sidebar.write(f"**Format:** {content['file_format']}")
    st.sidebar.write(f"**Compliance Level:** {content['compliance_level']}")
    st.sidebar.write(f"**Access Level:** {content['access_level']}")
    st.sidebar.write(f"**Uploaded By:** {content['uploaded_by']}")
    st.sidebar.write(f"**Upload Date:** {content['upload_date'].strftime('%Y-%m-%d')}")
    st.sidebar.write(f"**Last Accessed:** {content['last_accessed'].strftime('%Y-%m-%d')}")
    st.sidebar.write(f"**Retention Period:** {content['retention_days']} days")
    st.sidebar.write(f"**Tags:** {content['tags']}")
    st.sidebar.write(f"**Description:** {content['description']}")

def show_upload_content(av_system):
    st.markdown('<div class="section-header">📤 Upload New AV Content</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.form("upload_form"):
            st.subheader("Content Information")
            
            col1, col2 = st.columns(2)
            with col1:
                title = st.text_input("Content Title*")
                category = st.selectbox("Category*", av_system.content_categories)
                department = st.selectbox("Department*", av_system.departments)
                compliance_level = st.selectbox("Compliance Level*", av_system.compliance_levels)
            
            with col2:
                access_level = st.selectbox("Access Level*", av_system.access_levels)
                duration = st.number_input("Duration (minutes)*", min_value=1, max_value=480)
                retention_days = st.selectbox("Retention Period*", [30, 90, 365, 730, 1825])
                tags = st.text_input("Tags (comma-separated)")
            
            description = st.text_area("Description*")
            
            st.subheader("File Upload")
            uploaded_file = st.file_uploader(
                "Choose AV file*",
                type=['mp4', 'avi', 'mov', 'wmv', 'mkv', 'mp3', 'wav'],
                help="Supported formats: MP4, AVI, MOV, WMV, MKV, MP3, WAV"
            )
            
            # Metadata extraction simulation
            if uploaded_file is not None:
                file_size = uploaded_file.size / (1024 * 1024)  # Convert to MB
                st.info(f"File: {uploaded_file.name} | Size: {file_size:.1f} MB")
                
                # Auto-extract some metadata
                if st.checkbox("Auto-extract metadata"):
                    st.success("Metadata extraction in progress...")
                    time.sleep(1)
                    st.success("Basic metadata extracted successfully!")
            
            # Compliance check
            st.subheader("Compliance Check")
            if st.checkbox("I confirm this content complies with organizational policies"):
                compliance_status = "Compliant"
                st.success("✓ Compliance check passed")
            else:
                compliance_status = "Needs Review"
                st.warning("⚠ Compliance check required")
            
            submitted = st.form_submit_button("Upload Content")
            if submitted:
                if all([title, uploaded_file, description]):
                    # Simulate upload process
                    with st.spinner("Uploading and processing content..."):
                        time.sleep(2)
                        st.success("✅ Content uploaded successfully!")
                        st.balloons()
                else:
                    st.error("Please fill all required fields (*)")

def show_advanced_search(av_df):
    st.markdown('<div class="section-header">🔎 Advanced Search</div>', unsafe_allow_html=True)
    
    # Search interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input("Search across all content", placeholder="Enter keywords, tags, or phrases...")
    
    with col2:
        search_type = st.selectbox("Search in", ["All Fields", "Title", "Description", "Tags", "Content ID"])
    
    # Advanced filters
    with st.expander("🔧 Advanced Filters"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            date_range = st.date_input(
                "Upload Date Range",
                [datetime.now() - timedelta(days=365), datetime.now()]
            )
            duration_range = st.slider(
                "Duration Range (minutes)",
                0, 180, (0, 180)
            )
        
        with col2:
            size_range = st.slider(
                "File Size Range (MB)",
                0, 2000, (0, 2000)
            )
            view_range = st.slider(
                "View Count Range",
                0, 1000, (0, 1000)
            )
        
        with col3:
            department_filter = st.multiselect("Department", av_df['department'].unique())
            compliance_filter = st.multiselect("Compliance Level", av_df['compliance_level'].unique())
    
    # Perform search
    if st.button("Search", type="primary"):
        results_df = av_df.copy()
        
        # Text search
        if search_query:
            if search_type == "All Fields":
                mask = (
                    results_df['title'].str.contains(search_query, case=False) |
                    results_df['description'].str.contains(search_query, case=False) |
                    results_df['tags'].str.contains(search_query, case=False) |
                    results_df['content_id'].str.contains(search_query, case=False)
                )
            else:
                column_map = {
                    "Title": "title",
                    "Description": "description", 
                    "Tags": "tags",
                    "Content ID": "content_id"
                }
                mask = results_df[column_map[search_type]].str.contains(search_query, case=False)
            results_df = results_df[mask]
        
        # Apply advanced filters
        if len(date_range) == 2:
            results_df = results_df[
                (results_df['upload_date'] >= pd.to_datetime(date_range[0])) &
                (results_df['upload_date'] <= pd.to_datetime(date_range[1]))
            ]
        
        results_df = results_df[
            (results_df['duration_minutes'] >= duration_range[0]) &
            (results_df['duration_minutes'] <= duration_range[1]) &
            (results_df['file_size_mb'] >= size_range[0]) &
            (results_df['file_size_mb'] <= size_range[1]) &
            (results_df['view_count'] >= view_range[0]) &
            (results_df['view_count'] <= view_range[1])
        ]
        
        if department_filter:
            results_df = results_df[results_df['department'].isin(department_filter)]
        if compliance_filter:
            results_df = results_df[results_df['compliance_level'].isin(compliance_filter)]
        
        # Display results
        st.subheader(f"🔍 Search Results: {len(results_df)} items found")
        
        for _, content in results_df.iterrows():
            # Highlight search terms
            highlighted_title = content['title']
            highlighted_desc = content['description']
            
            if search_query and search_query in content['title'].lower():
                highlighted_title = content['title'].replace(
                    search_query, 
                    f"<span class='search-highlight'>{search_query}</span>"
                )
            
            with st.container():
                st.markdown(f"### {highlighted_title}", unsafe_allow_html=True)
                st.write(f"**ID:** {content['content_id']} | **Category:** {content['category']}")
                st.write(f"**Department:** {content['department']} | **Uploaded:** {content['upload_date'].strftime('%Y-%m-%d')}")
                st.markdown(f"*{highlighted_desc}*", unsafe_allow_html=True)
                
                col1, col2 = st.columns([4, 1])
                with col2:
                    if st.button("View Details", key=f"search_{content['content_id']}"):
                        show_content_details(content)
                
                st.divider()

def show_access_management(av_df):
    st.markdown('<div class="section-header">🔐 Access Management</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Access Requests", "Permission Settings", "Access Logs"])
    
    with tab1:
        st.subheader("Pending Access Requests")
        
        # Simulate access requests
        access_requests = [
            {
                'request_id': 'REQ001',
                'user_id': 'user123',
                'content_id': 'AV00023',
                'content_title': 'Surgical Procedure - Advanced Technique',
                'request_date': '2024-01-15',
                'reason': 'Research for upcoming surgery',
                'status': 'Pending'
            },
            {
                'request_id': 'REQ002', 
                'user_id': 'user456',
                'content_id': 'AV00045',
                'content_title': 'Patient Confidential - Case Study 45',
                'request_date': '2024-01-14',
                'reason': 'Medical board review',
                'status': 'Pending'
            }
        ]
        
        for request in access_requests:
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                st.write(f"**{request['content_title']}**")
                st.write(f"Requested by: {request['user_id']} on {request['request_date']}")
                st.write(f"Reason: {request['reason']}")
            
            with col2:
                st.write(f"Status: **{request['status']}**")
            
            with col3:
                col_approve, col_deny = st.columns(2)
                with col_approve:
                    if st.button("✅ Approve", key=f"approve_{request['request_id']}"):
                        st.success(f"Access approved for {request['content_title']}")
                with col_deny:
                    if st.button("❌ Deny", key=f"deny_{request['request_id']}"):
                        st.error(f"Access denied for {request['content_title']}")
            
            st.divider()
    
    with tab2:
        st.subheader("Content Access Permissions")
        
        # Display content with access controls
        for _, content in av_df[av_df['access_level'].isin(['Restricted', 'Confidential'])].head(5).iterrows():
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                st.write(f"**{content['title']}**")
                st.write(f"ID: {content['content_id']} | Current Access: {content['access_level']}")
            
            with col2:
                new_access = st.selectbox(
                    "Access Level",
                    av_system.access_levels,
                    index=av_system.access_levels.index(content['access_level']),
                    key=f"access_{content['content_id']}"
                )
            
            with col3:
                if st.button("Update", key=f"update_{content['content_id']}"):
                    st.success(f"Access level updated to {new_access}")
            
            st.divider()
    
    with tab3:
        st.subheader("Access Logs")
        
        # Simulate access logs
        access_logs = pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01', periods=50, freq='H'),
            'user_id': np.random.choice(['user123', 'user456', 'user789', 'user101'], 50),
            'content_id': np.random.choice(av_df['content_id'].head(10).tolist(), 50),
            'action': np.random.choice(['view', 'download', 'stream'], 50),
            'ip_address': [f"192.168.1.{np.random.randint(1, 255)}" for _ in range(50)]
        })
        
        st.dataframe(access_logs, use_container_width=True)

def show_compliance_reports(av_df):
    st.markdown('<div class="section-header">📋 Compliance Reports</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Compliance Overview")
        
        # Compliance metrics
        compliance_summary = av_df.groupby('compliance_level').agg({
            'content_id': 'count',
            'file_size_mb': 'sum',
            'view_count': 'sum'
        }).rename(columns={'content_id': 'file_count'})
        
        st.dataframe(compliance_summary, use_container_width=True)
        
        # Retention compliance
        st.subheader("Retention Compliance")
        expired_content = av_df[
            av_df['upload_date'] < (datetime.now() - timedelta(days=365))
        ]
        st.metric("Content Older Than 1 Year", len(expired_content))
    
    with col2:
        st.subheader("Generate Compliance Report")
        
        report_type = st.selectbox("Report Type", [
            "Compliance Audit Summary",
            "Access Violation Report",
            "Retention Policy Compliance", 
            "Content Review Status",
            "Department Compliance Overview"
        ])
        
        date_range = st.date_input(
            "Report Period",
            [datetime.now() - timedelta(days=30), datetime.now()]
        )
        
        if st.button("Generate Report", type="primary"):
            with st.spinner("Generating compliance report..."):
                time.sleep(2)
                
                # Display sample report
                st.success("Compliance Report Generated!")
                st.subheader(f"Report: {report_type}")
                st.write(f"Period: {date_range[0]} to {date_range[1]}")
                
                # Sample report data
                report_data = {
                    'Metric': ['Total Files', 'High Compliance Risk', 'Pending Reviews', 'Access Violations'],
                    'Count': [len(av_df), len(av_df[av_df['compliance_level'].isin(['High', 'Critical'])]),
                             len(av_df[av_df['status'] == 'Pending Review']), 5],
                    'Status': ['Normal', 'Attention Required', 'Action Needed', 'Critical']
                }
                st.dataframe(pd.DataFrame(report_data), use_container_width=True)

def show_usage_analytics(av_df):
    st.markdown('<div class="section-header">📈 Usage Analytics</div>', unsafe_allow_html=True)
    
    # Usage metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_views = av_df['view_count'].sum()
        st.metric("Total Views", f"{total_views:,}")
    
    with col2:
        total_downloads = av_df['download_count'].sum()
        st.metric("Total Downloads", f"{total_downloads:,}")
    
    with col3:
        avg_views = av_df['view_count'].mean()
        st.metric("Average Views per File", f"{avg_views:.1f}")
    
    with col4:
        most_viewed = av_df.loc[av_df['view_count'].idxmax(), 'title'][:20] + "..."
        st.metric("Most Popular", most_viewed)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Views by category
        views_by_category = av_df.groupby('category')['view_count'].sum().sort_values(ascending=True)
        fig1 = px.bar(
            y=views_by_category.index,
            x=views_by_category.values,
            title="Total Views by Category",
            orientation='h'
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Upload trend
        monthly_uploads = av_df.groupby(av_df['upload_date'].dt.to_period('M')).size()
        fig2 = px.line(
            x=monthly_uploads.index.astype(str),
            y=monthly_uploads.values,
            title="Monthly Upload Trend"
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Department usage
    st.subheader("Department Usage Analysis")
    dept_usage = av_df.groupby('department').agg({
        'view_count': 'sum',
        'download_count': 'sum',
        'content_id': 'count'
    }).rename(columns={'content_id': 'file_count'})
    
    st.dataframe(dept_usage, use_container_width=True)

def show_system_settings():
    st.markdown('<div class="section-header">⚙️ System Settings</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Storage Settings", "User Management", "System Configuration"])
    
    with tab1:
        st.subheader("Storage Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.number_input("Max File Size (MB)", min_value=10, max_value=5000, value=1000)
            st.number_input("Storage Quota per User (GB)", min_value=1, max_value=1000, value=100)
            st.selectbox("Default Retention Period", [30, 90, 365, 730])
        
        with col2:
            st.text_input("Storage Path", value="/av_content/")
            st.text_input("Backup Location", value="/backup/av_content/")
            st.selectbox("Auto-backup Frequency", ["Daily", "Weekly", "Monthly"])
        
        if st.button("Save Storage Settings"):
            st.success("Storage settings updated!")
    
    with tab2:
        st.subheader("User Roles and Permissions")
        
        roles_data = {
            'Role': ['Administrator', 'Content Manager', 'Viewer', 'Auditor'],
            'Upload': ['✓', '✓', '✗', '✗'],
            'Delete': ['✓', '✓', '✗', '✗'],
            'Manage Users': ['✓', '✗', '✗', '✗'],
            'View Reports': ['✓', '✓', '✗', '✓']
        }
        st.dataframe(pd.DataFrame(roles_data), use_container_width=True)
    
    with tab3:
        st.subheader("System Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text_input("System Name", value="AV Documentation System")
            st.text_area("Welcome Message", value="Welcome to the AV Documentation and Retrieval System")
            st.number_input("Session Timeout (minutes)", min_value=5, max_value=120, value=30)
        
        with col2:
            st.checkbox("Enable Two-Factor Authentication", value=True)
            st.checkbox("Auto-generate Thumbnails", value=True)
            st.checkbox("Enable Watermarking", value=False)
            st.checkbox("Log All Access Attempts", value=True)
        
        if st.button("Save Configuration"):
            st.success("System configuration saved!")

if __name__ == "__main__":
    main()