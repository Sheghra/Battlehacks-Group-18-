from flask import Flask, render_template, url_for, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError
from flask_bcrypt import Bcrypt, check_password_hash


# --- App Setup and Configuration ---
# Use __name__ instead of "__main__" for proper application context handling
app = Flask(__name__) 
bcrypt = Bcrypt(app)

# Database configuration: SQLite relative path
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'your_super_secret_key' # IMPORTANT: Change this in production!

# Initialize Database and Login Manager
db = SQLAlchemy(app) 

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info" # Flash category for unauthenticated users

# --- Flask-Login User Loader ---
# Required: Tells Flask-Login how to load a User given their ID
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Database Model ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), nullable=False, unique=True)
    # Bcrypt hashes are long, must use a large String length (e.g., 120)
    password = db.Column(db.String(120), nullable=False) 

# --- Forms (WTForms) ---
class RegisterForm(FlaskForm):
    username = StringField(validators=[InputRequired(), Length(min=4, max=20)], 
                           render_kw={"placeholder": "Username"})

    password = PasswordField(validators=[InputRequired(), Length(min=5, max=20)],
                             render_kw={"placeholder": "Password"})

    submit = SubmitField("Register")

    # Custom validator to prevent duplicate usernames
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

# --- Routes ---

# Home Route (Index Page)
@app.route('/')
def home():
    # Renders your hospital front page
    return render_template("index.html")

# Register Route
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        # Hash the password and decode to save as a string
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        new_user = User(username=form.username.data, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template("login.html", form=form)

# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            # Redirect to the dashboard after successful login
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')

    return render_template("login.html", form=form)

# Dashboard (Protected Route)
@app.route('/dashboard')
@login_required # Only authenticated users can access this page
def dashboard():
    # Pass the current user's username to the dashboard template
    return render_template("dashboard.html")

# Logout Route
@app.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

# --- Application Entry Point ---
if __name__ == "__main__":
    # Ensure the database tables are created before running the app
    with app.app_context():
        db.create_all()
    app.run(debug=True)
