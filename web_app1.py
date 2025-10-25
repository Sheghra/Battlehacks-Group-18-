from flask import Flask, render_template, url_for, redirect, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError
from flask_bcrypt import Bcrypt
import subprocess
import socket
import time
import os
import sys # <-- NEW IMPORT

# --- App Setup and Configuration ---
app = Flask(__name__) 
bcrypt = Bcrypt(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'your_super_secret_key' 

db = SQLAlchemy(app) 
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info" 

# --- (Database Models and Forms remain the same as your file) ---
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), nullable=False, unique=True)
    password = db.Column(db.String(120), nullable=False) 

class RegisterForm(FlaskForm):
    username = StringField(validators=[InputRequired(), Length(min=4, max=20)], 
                           render_kw={"placeholder": "Username"})
    password = PasswordField(validators=[InputRequired(), Length(min=5, max=20)],
                             render_kw={"placeholder": "Password"})
    submit = SubmitField("Register")
    def validate_username(self, username):
        existing_user_username = User.query.filter_by(username=username.data).first()
        if existing_user_username:
            raise ValidationError("That username already exists. Please choose a different one.")

class LoginForm(FlaskForm):
    username = StringField(validators=[InputRequired(), Length(min=4, max=20)],
                           render_kw={"placeholder": "Username"})
    password = PasswordField(validators=[InputRequired(), Length(min=5, max=20)],
                             render_kw={"placeholder": "Password"})
    submit = SubmitField("Login")
# -----------------------------------------------------------------


# --- Streamlit App Configuration ---
# Map module names to their file and port
STREAMLIT_APPS = {
    "NCD Prevention Chatbot": {
        "file": "chatbot_main.py", # <-- CORRECTED FILENAME
        "port": 8550 # New dedicated port for the chatbot
    },
    "Unified Digital Registration & Appointment Scheduler": {
        "file": "1.py", # <-- THIS IS THE CHANGE (was "registration_app.py")
        "port": 8501
    },
    "Digital Vitals Logging Module": {
        "file": "3.py", 
        "port": 8502
    },
    "Complaint & Query Management Portal": {
        "file": "2.py", 
        "port": 8503
    },
    "Triage Management Software": {
        "file": "4.py", 
        "port": 8504
    },
    "Consultation & E-Prescription Platform": {
        "file": "5.py", 
        "port": 8505
    },
    "Pharmacy Information System (PIS)": {
        "file": "6.py", 
        "port": 8506
    },
    "Drug Interactions & ADR Reporting Module": {
        "file": "7.py", 
        "port": 8507
    },
    "Diagnostics & Laboratory Information System (LIS)": {
        "file": "8.py", 
        "port": 8508
    },
    "Diagnostics & Therapeutic Information System (DTIS)": {
        "file": "9.py", 
        "port": 8509
    },
    "Hospital Billing Management Software": {
        "file": "10.py", 
        "port": 8510
    },
    "Emergency Case Management Software": {
        "file": "11.py", 
        "port": 8511
    },
    "Medico-Legal Case (MLC) Documentation System": {
        "file": "12.py", 
        "port": 8512
    },
    "Medico-Legal Case (MLC) Documentation System": {
        "file": "mlc_manager12/main.py", 
        "port": 8512
    },
    "AMA (Against Medical Advice) Workflow Automation": {
        "file": "ama_discharge/main.py", 
        "port": 8513
    },
    "Brought Dead Record System": {
        "file": "14/main.py", 
        "port": 8514
    },
    "Admission and Bed Management System": {
        "file": "ambulance_dashboard15/main.py", 
        "port": 8515
    },
    "Digital Security Logging System": {
        "file": "security_portal16/main.py", 
        "port": 8516
    },
    "Diet & Nutrition Management Software": {
        "file": "17/main.py", 
        "port": 8517
    },
    "Food and Beverages Module: Kitchen Module": {
        "file": "18/main.py", 
        "port": 8518
    },
    "Food & Beverage (F&B) Order Management System": {
        "file": "19/main.py", 
        "port": 8519
    },
    "Physiotherapy Record & Scheduling System": {
        "file": "20_21/main.py", 
        "port": 8520
    },
    "Operation Theatre Scheduling & Workflow Software": {
        "file": "22/main.py", 
        "port": 8522
    },
    "ICU Digital Monitoring & Documentation Module ": {
        "file": "23/main.py", 
        "port": 8523
    },
    "Ward Management Software": {
        "file": "24/main.py", 
        "port": 8524
    },
    "Medical Health Check (MHC) Management System": {
        "file": "25/main.py", 
        "port": 8525
    },
    "Nursing Deployment & Workflow Management System": {
        "file": "26/main.py", 
        "port": 8526
    },
    "Doctors Deployment Management System": {
        "file": "27/main.py", 
        "port": 8527
    },
    "Biomedical Equipments Management System": {
        "file": "28/main.py", 
        "port": 8528
    },
    "Patient Porter System": {
        "file": "29/main.py", 
        "port": 8529
    },
    "Patient Feedback Management System": {
        "file": "30.py", 
        "port": 8530
    },
    "Outsourced Test Integration Software": {
        "file": "31.py", 
        "port": 8531
    },
    "Discharge Process and Medical Transcription Services Management System": {
        "file": "32.py", 
        "port": 8532
    },
    "Discharge Summary Management Module": {
        "file": "33.py", 
        "port": 8533
    },
    "Statutory and Regulatory Compliance Management System (License tracker)": {
        "file": "34.py", 
        "port": 8534
    },
    "AV Documentation and Retrieval System": {
        "file": "35.py", 
        "port": 8535
    },
    "Housekeeping Deployment & Waste Management System": {
        "file": "36.py", 
        "port": 8536
    },
    "Complaints and Issue Tracker Module": {
        "file": "37.py", 
        "port": 8537
    },
    "IT Management Module": { 
        "file": "38.py", 
        "port": 8538
    },
    "Mortuary Record Management System": {   #not found solution for it
        "file": "39.py", 
        "port": 8539
    },
    "Transplant Case Management System": {
        "file": "40.py", 
        "port": 8540
    },
    "CSSD Workflow Management System": {
        "file": "41.py", 
        "port": 8541
    },
    "Laundry and Linen Management Module": {
        "file": "42.py", 
        "port": 8542
    },
    "HR & Training Management Platform": {
        "file": "43_44.py", 
        "port": 8543
    },
    "Narcotics Medication Control & Record Management Software": {
        "file": "45.py", 
        "port": 8545
    },
    "Accounts & Finance Automation System": {
        "file": "46.py", 
        "port": 8546
    },
    "Digital Accreditation Management System": {
        "file": "47.py", 
        "port": 8547
    },
    "Quality & Compliance Management Dashboard": {
        "file": "48.py", 
        "port": 8548
    },
    "Operations Management Dashboard": {
        "file": "49.py", 
        "port": 8549
    },
    "Insurance & Claims Management Portal": {
        "file": "50.py", 
        "port": 8550
    },
    "Corporate Tieups Management Module": {
        "file": "51.py", 
        "port": 8551
    },
    "General Purchase and Store Module": {
        "file": "52.py", 
        "port": 8552
    },
    "Medication Error, ADR, Materiovigilance Monitoring Module": {
        "file": "53.py", 
        "port": 8553
    }
    # Add other apps here...
}

def launch_streamlit_app(app_config):
    port = app_config['port']
    file_path = app_config['file']
    
    # Construct the full, absolute path to the Streamlit app file.
    absolute_file_path = os.path.join(app.root_path, file_path)

    # 1. Check if the app is already running on its port
    try:
        with socket.create_connection(("localhost", port), timeout=0.1):
            print(f"Streamlit app on port {port} is already running.")
            return f"http://localhost:{port}"
    except (socket.timeout, ConnectionRefusedError):
        pass # Not running, proceed to launch

    # 2. Command to run Streamlit headless (no auto-open)
    # Using sys.executable for robustness
    command = [
        sys.executable, "-m", # <-- Use sys.executable for reliable launch
        "streamlit", "run", absolute_file_path,
        "--server.port", str(port), 
        "--server.headless", "true"
    ]

    try:
        # Popen runs the command asynchronously
        # We capture stdout/stderr to files in case of errors
        subprocess.Popen(command, close_fds=True, 
                         stdout=subprocess.DEVNULL, # Suppress normal output
                         stderr=subprocess.DEVNULL) # Suppress normal errors
        
        print(f"Attempting to launch Streamlit app '{file_path}' on port {port}")
        time.sleep(5) # <-- INCREASED TIMEOUT to 5 seconds
        
        # Check connection again after the delay
        try:
            with socket.create_connection(("localhost", port), timeout=1):
                 print(f"Successfully connected to Streamlit app on port {port}.")
                 return f"http://localhost:{port}"
        except Exception as e:
            print(f"Streamlit launched but failed connection check after 5s delay: {e}")
            return None
            
    except Exception as e:
        print(f"Failed to launch Streamlit subprocess for '{file_path}': {e}")
        return None

# --- Routes ---

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        new_user = User(username=form.username.data, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template("login.html", form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    return render_template("login.html", form=form)

@app.route('/dashboard')
@login_required 
def dashboard():
    return render_template("dashboard.html")

@app.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))
    
# --- ROUTE FOR CHATBOT (Launches and Renders) ---
@app.route('/chatbot')
def chatbot():
    """Launches the Streamlit NCD chatbot and renders the full-screen HTML page."""
    app_config = STREAMLIT_APPS.get("NCD Prevention Chatbot")
    if not app_config:
        # Fallback if the chatbot config is somehow missing
        flash("Chatbot service configuration error.", 'error')
        return redirect(url_for('home'))

    # Launch the Streamlit process and get the URL
    streamlit_url = launch_streamlit_app(app_config)

    if streamlit_url:
        # Pass the dynamic URL to the template
        return render_template("chatbot.html", streamlit_url=streamlit_url)
    else:
        # Handle launch failure
        flash("Failed to start the Chatbot service. Please try again later.", 'error')
        return redirect(url_for('home'))

# --- NEW ROUTE TO LAUNCH APPS ---
@app.route('/launch-app', methods=['POST'])
@login_required
def launch_app():
    app_name = request.json.get('appName')
    if not app_name:
        return jsonify({"error": "No app name provided"}), 400

    app_config = STREAMLIT_APPS.get(app_name)
    if not app_config:
        return jsonify({"error": "App configuration not found"}), 404

    url = launch_streamlit_app(app_config)
    
    if url:
        return jsonify({"url": url})
    else:
        return jsonify({"error": "Failed to launch Streamlit app"}), 500

# --- Application Entry Point ---
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000) # Run Flask on port 5000
