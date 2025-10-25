import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, time
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="HR Management & Performance Review System",
    page_icon="👥",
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
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
        margin-bottom: 1rem;
    }
    .status-present { background-color: #d4edda; border-left: 4px solid #28a745; }
    .status-absent { background-color: #f8d7da; border-left: 4px solid #dc3545; }
    .status-training { background-color: #d1ecf1; border-left: 4px solid #17a2b8; }
    .status-completed { background-color: #e2e3e5; border-left: 4px solid #6c757d; }
    .urgent { background-color: #fff3cd; border-left: 4px solid #ffc107; }
    .goal-on-track { background-color: #d4edda; border-left: 4px solid #28a745; }
    .goal-at-risk { background-color: #fff3cd; border-left: 4px solid #ffc107; }
    .goal-off-track { background-color: #f8d7da; border-left: 4px solid #dc3545; }
</style>
""", unsafe_allow_html=True)

class HRManagementSystem:
    def __init__(self):
        self.initialize_data()
    
    def initialize_data(self):
        """Initialize sample data for the HR system"""
        if 'employees' not in st.session_state:
            departments = ['IT', 'HR', 'Finance', 'Operations', 'Marketing', 'Sales', 'R&D']
            positions = ['Manager', 'Senior', 'Junior', 'Intern', 'Director']
            
            st.session_state.employees = pd.DataFrame({
                'employee_id': [f'EMP{1000+i}' for i in range(50)],
                'name': [f'Employee {i}' for i in range(50)],
                'department': np.random.choice(departments, 50),
                'position': np.random.choice(positions, 50),
                'hire_date': [datetime.now() - timedelta(days=np.random.randint(30, 1000)) for _ in range(50)],
                'email': [f'employee{i}@company.com' for i in range(50)],
                'status': np.random.choice(['Active', 'Probation', 'Leave'], 50, p=[0.8, 0.15, 0.05])
            })
        
        if 'attendance' not in st.session_state:
            attendance_data = []
            for emp_id in st.session_state.employees['employee_id']:
                for day in range(30):  # Last 30 days
                    date = datetime.now() - timedelta(days=30-day)
                    if np.random.random() > 0.1:  # 90% attendance rate
                        clock_in = datetime.combine(date, time(8, np.random.randint(0, 30)))
                        clock_out = datetime.combine(date, time(17, np.random.randint(0, 30)))
                        attendance_data.append({
                            'employee_id': emp_id,
                            'date': date.date(),
                            'clock_in': clock_in,
                            'clock_out': clock_out,
                            'status': 'Present'
                        })
                    else:
                        attendance_data.append({
                            'employee_id': emp_id,
                            'date': date.date(),
                            'clock_in': None,
                            'clock_out': None,
                            'status': np.random.choice(['Absent', 'Sick Leave', 'Vacation'])
                        })
            st.session_state.attendance = pd.DataFrame(attendance_data)
        
        if 'training' not in st.session_state:
            training_courses = [
                'Leadership Skills', 'Python Programming', 'Project Management',
                'Communication Skills', 'Data Analysis', 'Cybersecurity',
                'Financial Literacy', 'Team Building', 'Time Management'
            ]
            
            st.session_state.training = pd.DataFrame({
                'training_id': [f'TRN{2000+i}' for i in range(25)],
                'course_name': np.random.choice(training_courses, 25),
                'instructor': [f'Instructor {i}' for i in range(25)],
                'start_date': [datetime.now() + timedelta(days=np.random.randint(1, 60)) for _ in range(25)],
                'duration_hours': np.random.randint(2, 16, 25),
                'max_participants': np.random.randint(10, 30, 25),
                'status': np.random.choice(['Upcoming', 'Ongoing', 'Completed'], 25),
                'department': np.random.choice(departments, 25)
            })
        
        # Performance Review Module Data
        if 'performance_reviews' not in st.session_state:
            st.session_state.performance_reviews = pd.DataFrame({
                'review_id': [f'REV{3000+i}' for i in range(30)],
                'employee_id': np.random.choice(st.session_state.employees['employee_id'].tolist(), 30),
                'review_cycle': np.random.choice(['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024'], 30),
                'reviewer_id': np.random.choice(st.session_state.employees['employee_id'].tolist(), 30),
                'status': np.random.choice(['Draft', 'In Progress', 'Completed', 'Approved'], 30),
                'overall_rating': np.random.uniform(2.5, 5.0, 30),
                'submission_date': [datetime.now() - timedelta(days=np.random.randint(1, 90)) for _ in range(30)]
            })
        
        if 'employee_goals' not in st.session_state:
            goal_templates = [
                'Increase sales by 15%', 'Complete professional certification',
                'Improve customer satisfaction scores', 'Lead team training sessions',
                'Reduce operational costs by 10%', 'Implement new software system',
                'Mentor junior team members', 'Complete project deliverables on time'
            ]
            
            goals_data = []
            for i in range(50):
                progress = np.random.randint(0, 100)
                if progress < 30:
                    status = 'Off Track'
                elif progress < 70:
                    status = 'At Risk'
                else:
                    status = 'On Track'
                
                goals_data.append({
                    'goal_id': f'GL{i+4000}',
                    'employee_id': np.random.choice(st.session_state.employees['employee_id'].tolist()),
                    'goal_description': np.random.choice(goal_templates),
                    'target_date': datetime.now() + timedelta(days=np.random.randint(30, 365)),
                    'progress': progress,
                    'status': status,
                    'weightage': np.random.randint(10, 40),
                    'created_date': datetime.now() - timedelta(days=np.random.randint(1, 180))
                })
            st.session_state.employee_goals = pd.DataFrame(goals_data)
        
        if 'feedback_360' not in st.session_state:
            feedback_types = ['Manager', 'Peer', 'Self', 'Subordinate', 'Customer']
            feedback_data = []
            for i in range(100):
                feedback_data.append({
                    'feedback_id': f'FB{i+5000}',
                    'employee_id': np.random.choice(st.session_state.employees['employee_id'].tolist()),
                    'reviewer_id': np.random.choice(st.session_state.employees['employee_id'].tolist()),
                    'feedback_type': np.random.choice(feedback_types),
                    'rating': np.random.randint(1, 6),
                    'comments': f"Sample feedback comment for employee {i}",
                    'submission_date': datetime.now() - timedelta(days=np.random.randint(1, 60)),
                    'review_cycle': np.random.choice(['Q1 2024', 'Q2 2024', 'Q3 2024'])
                })
            st.session_state.feedback_360 = pd.DataFrame(feedback_data)
        
        if 'development_plans' not in st.session_state:
            development_areas = [
                'Technical Skills', 'Leadership', 'Communication',
                'Project Management', 'Strategic Thinking', 'Team Collaboration'
            ]
            st.session_state.development_plans = pd.DataFrame({
                'plan_id': [f'DP{i+6000}' for i in range(20)],
                'employee_id': np.random.choice(st.session_state.employees['employee_id'].tolist(), 20),
                'development_area': np.random.choice(development_areas, 20),
                'action_plan': [f"Action plan for {area}" for area in np.random.choice(development_areas, 20)],
                'target_completion': [datetime.now() + timedelta(days=np.random.randint(30, 180)) for _ in range(20)],
                'status': np.random.choice(['Not Started', 'In Progress', 'Completed'], 20),
                'manager_approval': np.random.choice(['Pending', 'Approved', 'Rejected'], 20)
            })
    
    def display_dashboard(self):
        """Display the main HR dashboard"""
        st.markdown('<div class="main-header">👥 HR Management & Performance Review System</div>', unsafe_allow_html=True)
        
        # Key metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            total_employees = len(st.session_state.employees)
            active_employees = len(st.session_state.employees[st.session_state.employees['status'] == 'Active'])
            st.metric("Total Employees", total_employees, f"{active_employees} Active")
        
        with col2:
            today_attendance = len(st.session_state.attendance[
                st.session_state.attendance['date'] == datetime.now().date()
            ])
            st.metric("Today's Attendance", today_attendance)
        
        with col3:
            upcoming_trainings = len(st.session_state.training[
                st.session_state.training['status'] == 'Upcoming'
            ])
            st.metric("Upcoming Trainings", upcoming_trainings)
        
        with col4:
            avg_rating = st.session_state.performance_reviews['overall_rating'].mean()
            st.metric("Avg Performance", f"{avg_rating:.1f}/5")
        
        with col5:
            pending_reviews = len(st.session_state.performance_reviews[
                st.session_state.performance_reviews['status'].isin(['Draft', 'In Progress'])
            ])
            st.metric("Pending Reviews", pending_reviews)
        
        # Main sections
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
            "📊 Dashboard", 
            "⏰ Attendance", 
            "🎓 Training", 
            "🎯 Performance Reviews",
            "🎯 Goal Management",
            "🔄 360° Feedback",
            "📈 Development Plans",
            "👥 Employee Directory"
        ])
        
        with tab1:
            self.analytics_dashboard()
        
        with tab2:
            self.attendance_management()
        
        with tab3:
            self.training_management()
        
        with tab4:
            self.performance_review_module()
        
        with tab5:
            self.goal_management()
        
        with tab6:
            self.feedback_360_module()
        
        with tab7:
            self.development_plans_module()
        
        with tab8:
            self.employee_directory()
    
    def analytics_dashboard(self):
        """Display comprehensive analytics dashboard"""
        st.markdown('<div class="section-header">HR Analytics Dashboard</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Department distribution
            st.subheader("Department Distribution")
            dept_counts = st.session_state.employees['department'].value_counts()
            fig_dept = px.pie(values=dept_counts.values, names=dept_counts.index,
                             title="Employees by Department")
            st.plotly_chart(fig_dept, use_container_width=True)
            
            # Performance rating distribution
            st.subheader("Performance Rating Distribution")
            fig_performance = px.histogram(st.session_state.performance_reviews, x='overall_rating',
                                         title="Performance Ratings Distribution",
                                         nbins=10)
            st.plotly_chart(fig_performance, use_container_width=True)
        
        with col2:
            # Goal status distribution
            st.subheader("Goal Status Overview")
            goal_status = st.session_state.employee_goals['status'].value_counts()
            fig_goals = px.bar(x=goal_status.index, y=goal_status.values,
                              labels={'x': 'Status', 'y': 'Number of Goals'},
                              title="Goal Status Distribution")
            st.plotly_chart(fig_goals, use_container_width=True)
            
            # 360 Feedback by type
            st.subheader("360° Feedback by Type")
            feedback_counts = st.session_state.feedback_360['feedback_type'].value_counts()
            fig_feedback = px.pie(values=feedback_counts.values, names=feedback_counts.index,
                                 title="Feedback Distribution by Type")
            st.plotly_chart(fig_feedback, use_container_width=True)
        
        # Quick alerts
        st.subheader("🔔 Performance Alerts & Notifications")
        col_alert1, col_alert2, col_alert3, col_alert4 = st.columns(4)
        
        with col_alert1:
            overdue_reviews = len(st.session_state.performance_reviews[
                st.session_state.performance_reviews['status'] == 'Draft'
            ])
            if overdue_reviews > 0:
                st.error(f"{overdue_reviews} draft reviews pending")
        
        with col_alert2:
            off_track_goals = len(st.session_state.employee_goals[
                st.session_state.employee_goals['status'] == 'Off Track'
            ])
            if off_track_goals > 0:
                st.warning(f"{off_track_goals} goals off track")
        
        with col_alert3:
            low_performers = len(st.session_state.performance_reviews[
                st.session_state.performance_reviews['overall_rating'] < 3.0
            ])
            if low_performers > 0:
                st.error(f"{low_performers} low performers need attention")
        
        with col_alert4:
            pending_development = len(st.session_state.development_plans[
                st.session_state.development_plans['status'] == 'Not Started'
            ])
            if pending_development > 0:
                st.warning(f"{pending_development} development plans pending")
    
    def performance_review_module(self):
        """Performance Review Module - Core functionality"""
        st.markdown('<div class="section-header">🎯 Performance Review Management</div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3, tab4 = st.tabs(["📋 Review Dashboard", "➕ New Review", "📊 Analytics", "⚙️ Settings"])
        
        with tab1:
            self.performance_review_dashboard()
        
        with tab2:
            self.create_performance_review()
        
        with tab3:
            self.performance_analytics()
        
        with tab4:
            self.review_settings()
    
    def performance_review_dashboard(self):
        """Performance review dashboard"""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Recent Performance Reviews")
            
            # Merge with employee data for display
            reviews_display = st.session_state.performance_reviews.merge(
                st.session_state.employees[['employee_id', 'name', 'department']],
                on='employee_id'
            ).merge(
                st.session_state.employees[['employee_id', 'name']],
                left_on='reviewer_id', right_on='employee_id',
                suffixes=('', '_reviewer')
            )
            
            # Filter options
            col_filter1, col_filter2 = st.columns(2)
            with col_filter1:
                status_filter = st.multiselect("Filter by Status", 
                                             options=reviews_display['status'].unique(),
                                             default=reviews_display['status'].unique())
            with col_filter2:
                cycle_filter = st.multiselect("Filter by Review Cycle", 
                                            options=reviews_display['review_cycle'].unique(),
                                            default=reviews_display['review_cycle'].unique())
            
            filtered_reviews = reviews_display[
                (reviews_display['status'].isin(status_filter)) &
                (reviews_display['review_cycle'].isin(cycle_filter))
            ]
            
            st.dataframe(filtered_reviews[['name', 'department', 'review_cycle', 'name_reviewer', 'overall_rating', 'status']], 
                       use_container_width=True)
        
        with col2:
            st.subheader("Quick Actions")
            
            if st.button("🔄 Start New Review Cycle"):
                st.success("New review cycle initiated!")
            
            if st.button("📧 Send Reminders"):
                st.info("Reminders sent to pending reviewers")
            
            if st.button("📊 Generate Summary Report"):
                st.success("Performance summary report generated!")
            
            # Review statistics
            st.subheader("Review Statistics")
            completed_reviews = len(st.session_state.performance_reviews[
                st.session_state.performance_reviews['status'] == 'Completed'
            ])
            total_reviews = len(st.session_state.performance_reviews)
            completion_rate = (completed_reviews / total_reviews) * 100 if total_reviews > 0 else 0
            
            st.metric("Completion Rate", f"{completion_rate:.1f}%")
            st.metric("Average Rating", f"{st.session_state.performance_reviews['overall_rating'].mean():.1f}/5")
    
    def create_performance_review(self):
        """Create new performance review"""
        st.subheader("Create New Performance Review")
        
        with st.form("new_performance_review"):
            col1, col2 = st.columns(2)
            
            with col1:
                employee_id = st.selectbox("Select Employee", st.session_state.employees['employee_id'])
                review_cycle = st.selectbox("Review Cycle", ["Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024", "Annual 2024"])
                reviewer_id = st.selectbox("Select Reviewer", st.session_state.employees['employee_id'])
            
            with col2:
                overall_rating = st.slider("Overall Rating", 1.0, 5.0, 3.5, 0.5)
                status = st.selectbox("Review Status", ["Draft", "In Progress", "Completed", "Approved"])
            
            # Competency ratings
            st.subheader("Competency Assessment")
            col_comp1, col_comp2 = st.columns(2)
            
            with col_comp1:
                technical_skills = st.slider("Technical Skills", 1, 5, 3)
                communication = st.slider("Communication", 1, 5, 3)
                problem_solving = st.slider("Problem Solving", 1, 5, 3)
            
            with col_comp2:
                leadership = st.slider("Leadership", 1, 5, 3)
                teamwork = st.slider("Teamwork", 1, 5, 3)
                adaptability = st.slider("Adaptability", 1, 5, 3)
            
            # Comments and feedback
            strengths = st.text_area("Strengths")
            areas_improvement = st.text_area("Areas for Improvement")
            development_recommendations = st.text_area("Development Recommendations")
            
            if st.form_submit_button("Submit Performance Review"):
                new_review = {
                    'review_id': f'REV{3000 + len(st.session_state.performance_reviews)}',
                    'employee_id': employee_id,
                    'review_cycle': review_cycle,
                    'reviewer_id': reviewer_id,
                    'status': status,
                    'overall_rating': overall_rating,
                    'technical_skills': technical_skills,
                    'communication': communication,
                    'problem_solving': problem_solving,
                    'leadership': leadership,
                    'teamwork': teamwork,
                    'adaptability': adaptability,
                    'strengths': strengths,
                    'areas_improvement': areas_improvement,
                    'development_recommendations': development_recommendations,
                    'submission_date': datetime.now()
                }
                
                st.session_state.performance_reviews = pd.concat([
                    st.session_state.performance_reviews,
                    pd.DataFrame([new_review])
                ], ignore_index=True)
                
                st.success("Performance review submitted successfully!")
    
    def goal_management(self):
        """Goal setting and tracking module"""
        st.markdown('<div class="section-header">🎯 Goal Management</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Employee Goals")
            
            # Merge with employee data
            goals_display = st.session_state.employee_goals.merge(
                st.session_state.employees[['employee_id', 'name', 'department']],
                on='employee_id'
            )
            
            # Progress bars for goals
            for _, goal in goals_display.iterrows():
                progress_color = "green" if goal['status'] == 'On Track' else "orange" if goal['status'] == 'At Risk' else "red"
                
                col_g1, col_g2 = st.columns([3, 1])
                with col_g1:
                    st.write(f"**{goal['goal_description']}**")
                    st.progress(goal['progress']/100, text=f"Progress: {goal['progress']}%")
                with col_g2:
                    st.write(f"Status: {goal['status']}")
                    st.write(f"Target: {goal['target_date'].strftime('%Y-%m-%d')}")
            
            st.dataframe(goals_display[['name', 'department', 'goal_description', 'progress', 'status']], 
                       use_container_width=True)
        
        with col2:
            st.subheader("Set New Goal")
            
            with st.form("new_goal"):
                employee_id = st.selectbox("Employee", st.session_state.employees['employee_id'])
                goal_description = st.text_area("Goal Description")
                target_date = st.date_input("Target Date", min_value=datetime.now().date())
                weightage = st.slider("Weightage (%)", 1, 100, 25)
                
                if st.form_submit_button("Create Goal"):
                    new_goal = {
                        'goal_id': f'GL{4000 + len(st.session_state.employee_goals)}',
                        'employee_id': employee_id,
                        'goal_description': goal_description,
                        'target_date': target_date,
                        'progress': 0,
                        'status': 'Off Track',
                        'weightage': weightage,
                        'created_date': datetime.now()
                    }
                    
                    st.session_state.employee_goals = pd.concat([
                        st.session_state.employee_goals,
                        pd.DataFrame([new_goal])
                    ], ignore_index=True)
                    
                    st.success("New goal created successfully!")
            
            # Goal statistics
            st.subheader("Goal Analytics")
            avg_progress = st.session_state.employee_goals['progress'].mean()
            on_track_goals = len(st.session_state.employee_goals[
                st.session_state.employee_goals['status'] == 'On Track'
            ])
            
            st.metric("Average Progress", f"{avg_progress:.1f}%")
            st.metric("Goals On Track", on_track_goals)
    
    def feedback_360_module(self):
        """360-degree feedback module"""
        st.markdown('<div class="section-header">🔄 360° Feedback System</div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["📋 Feedback Dashboard", "➕ Submit Feedback", "📊 Feedback Analytics"])
        
        with tab1:
            st.subheader("Recent Feedback")
            
            feedback_display = st.session_state.feedback_360.merge(
                st.session_state.employees[['employee_id', 'name']],
                on='employee_id'
            ).merge(
                st.session_state.employees[['employee_id', 'name']],
                left_on='reviewer_id', right_on='employee_id',
                suffixes=('', '_reviewer')
            )
            
            st.dataframe(feedback_display[['name', 'name_reviewer', 'feedback_type', 'rating', 'submission_date']], 
                       use_container_width=True)
        
        with tab2:
            st.subheader("Submit 360° Feedback")
            
            with st.form("submit_feedback"):
                col1, col2 = st.columns(2)
                
                with col1:
                    employee_id = st.selectbox("Employee Being Reviewed", st.session_state.employees['employee_id'])
                    reviewer_id = st.selectbox("Reviewer", st.session_state.employees['employee_id'])
                    feedback_type = st.selectbox("Feedback Type", ['Manager', 'Peer', 'Self', 'Subordinate', 'Customer'])
                
                with col2:
                    rating = st.slider("Overall Rating", 1, 5, 4)
                    review_cycle = st.selectbox("Review Cycle", ['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024'])
                
                comments = st.text_area("Feedback Comments", placeholder="Provide specific, constructive feedback...")
                
                if st.form_submit_button("Submit Feedback"):
                    new_feedback = {
                        'feedback_id': f'FB{5000 + len(st.session_state.feedback_360)}',
                        'employee_id': employee_id,
                        'reviewer_id': reviewer_id,
                        'feedback_type': feedback_type,
                        'rating': rating,
                        'comments': comments,
                        'submission_date': datetime.now(),
                        'review_cycle': review_cycle
                    }
                    
                    st.session_state.feedback_360 = pd.concat([
                        st.session_state.feedback_360,
                        pd.DataFrame([new_feedback])
                    ], ignore_index=True)
                    
                    st.success("360° feedback submitted successfully!")
        
        with tab3:
            st.subheader("Feedback Analytics")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Average rating by feedback type
                avg_rating_by_type = st.session_state.feedback_360.groupby('feedback_type')['rating'].mean().reset_index()
                fig_feedback_avg = px.bar(avg_rating_by_type, x='feedback_type', y='rating',
                                        title="Average Rating by Feedback Type")
                st.plotly_chart(fig_feedback_avg, use_container_width=True)
            
            with col2:
                # Feedback distribution
                feedback_dist = st.session_state.feedback_360['feedback_type'].value_counts()
                fig_feedback_dist = px.pie(values=feedback_dist.values, names=feedback_dist.index,
                                          title="Feedback Distribution by Type")
                st.plotly_chart(fig_feedback_dist, use_container_width=True)
    
    def development_plans_module(self):
        """Employee development plans module"""
        st.markdown('<div class="section-header">📈 Development Plans</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Current Development Plans")
            
            plans_display = st.session_state.development_plans.merge(
                st.session_state.employees[['employee_id', 'name', 'department']],
                on='employee_id'
            )
            
            for _, plan in plans_display.iterrows():
                with st.expander(f"{plan['name']} - {plan['development_area']}"):
                    st.write(f"**Action Plan:** {plan['action_plan']}")
                    st.write(f"**Target Completion:** {plan['target_completion'].strftime('%Y-%m-%d')}")
                    st.write(f"**Status:** {plan['status']}")
                    st.write(f"**Manager Approval:** {plan['manager_approval']}")
            
            st.dataframe(plans_display[['name', 'department', 'development_area', 'status', 'manager_approval']], 
                       use_container_width=True)
        
        with col2:
            st.subheader("Create Development Plan")
            
            with st.form("development_plan"):
                employee_id = st.selectbox("Select Employee", st.session_state.employees['employee_id'], key="dev_emp")
                development_area = st.selectbox("Development Area", 
                                              ['Technical Skills', 'Leadership', 'Communication', 
                                               'Project Management', 'Strategic Thinking', 'Team Collaboration'])
                action_plan = st.text_area("Action Plan")
                target_completion = st.date_input("Target Completion Date")
                
                if st.form_submit_button("Create Development Plan"):
                    new_plan = {
                        'plan_id': f'DP{6000 + len(st.session_state.development_plans)}',
                        'employee_id': employee_id,
                        'development_area': development_area,
                        'action_plan': action_plan,
                        'target_completion': target_completion,
                        'status': 'Not Started',
                        'manager_approval': 'Pending'
                    }
                    
                    st.session_state.development_plans = pd.concat([
                        st.session_state.development_plans,
                        pd.DataFrame([new_plan])
                    ], ignore_index=True)
                    
                    st.success("Development plan created successfully!")
    
    def performance_analytics(self):
        """Performance analytics and reporting"""
        st.markdown('<div class="section-header">📊 Performance Analytics</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Department performance comparison
            st.subheader("Department Performance Comparison")
            dept_performance = st.session_state.performance_reviews.merge(
                st.session_state.employees[['employee_id', 'department']],
                on='employee_id'
            ).groupby('department')['overall_rating'].mean().reset_index()
            
            fig_dept_perf = px.bar(dept_performance, x='department', y='overall_rating',
                                  title="Average Performance by Department")
            st.plotly_chart(fig_dept_perf, use_container_width=True)
        
        with col2:
            # Rating trend over time
            st.subheader("Performance Trend")
            monthly_trend = st.session_state.performance_reviews.copy()
            monthly_trend['month'] = monthly_trend['submission_date'].dt.to_period('M')
            trend_data = monthly_trend.groupby('month')['overall_rating'].mean().reset_index()
            trend_data['month'] = trend_data['month'].astype(str)
            
            fig_trend = px.line(trend_data, x='month', y='overall_rating',
                               title="Average Performance Rating Trend")
            st.plotly_chart(fig_trend, use_container_width=True)
        
        # Compensation recommendations (simplified)
        st.subheader("Compensation Recommendations")
        comp_data = st.session_state.performance_reviews.merge(
            st.session_state.employees[['employee_id', 'name', 'department']],
            on='employee_id'
        )
        comp_data['recommended_increase'] = comp_data['overall_rating'] * 2  # Simplified calculation
        
        st.dataframe(comp_data[['name', 'department', 'overall_rating', 'recommended_increase']].nlargest(10, 'overall_rating'), 
                   use_container_width=True)
    
    def review_settings(self):
        """Performance review settings and configuration"""
        st.markdown('<div class="section-header">⚙️ Performance Review Settings</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Review Cycle Configuration")
            
            with st.form("cycle_config"):
                cycle_name = st.text_input("Cycle Name", "Q1 2024")
                start_date = st.date_input("Start Date")
                end_date = st.date_input("End Date")
                auto_reminder = st.checkbox("Enable Auto-reminders")
                reminder_frequency = st.selectbox("Reminder Frequency", ["Weekly", "Bi-weekly", "Monthly"])
                
                if st.form_submit_button("Save Cycle Configuration"):
                    st.success("Review cycle configuration saved!")
        
        with col2:
            st.subheader("Rating Scale Configuration")
            
            with st.form("rating_config"):
                rating_scale = st.selectbox("Rating Scale", ["1-5", "1-10", "Percentage"])
                competencies = st.text_area("Competencies (one per line)", 
                                          "Technical Skills\nCommunication\nProblem Solving\nLeadership\nTeamwork")
                weightages = st.text_area("Competency Weightages (%)", "20\n20\n20\n20\n20")
                
                if st.form_submit_button("Save Rating Configuration"):
                    st.success("Rating configuration saved!")
    
    # Existing methods from previous HR system (simplified for brevity)
    def attendance_management(self):
        st.markdown('<div class="section-header">Attendance Management</div>', unsafe_allow_html=True)
        st.info("Attendance management module - Refer to previous implementation")
    
    def training_management(self):
        st.markdown('<div class="section-header">Training Management</div>', unsafe_allow_html=True)
        st.info("Training management module - Refer to previous implementation")
    
    def employee_directory(self):
        st.markdown('<div class="section-header">Employee Directory</div>', unsafe_allow_html=True)
        st.info("Employee directory module - Refer to previous implementation")

def main():
    """Main application function"""
    system = HRManagementSystem()
    system.display_dashboard()

if __name__ == "__main__":
    main()