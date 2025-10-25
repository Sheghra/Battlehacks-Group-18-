import sqlalchemy
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, Boolean, Float, JSON, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, date
import pandas as pd
import uuid
import bcrypt

Base = declarative_base()

class Patient(Base):
    __tablename__ = 'patients'
    
    id = Column(String(50), primary_key=True)  # Unique patient ID generated at birth
    name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    age = Column(Integer)
    gender = Column(String(10))
    blood_group = Column(String(5))
    contact_number = Column(String(15))
    emergency_contact = Column(String(15))
    address = Column(Text)
    medical_history = Column(Text)
    allergies = Column(Text)
    current_medications = Column(Text)
    family_history = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class Consultation(Base):
    __tablename__ = 'consultations'
    
    id = Column(String(50), primary_key=True)
    patient_id = Column(String(50), nullable=False)
    doctor_id = Column(String(50), nullable=False)
    doctor_name = Column(String(100))
    consultation_date = Column(DateTime, default=datetime.now)
    chief_complaint = Column(Text)
    history_of_present_illness = Column(Text)
    examination_findings = Column(Text)
    diagnosis = Column(Text)
    assessment = Column(Text)
    treatment_plan = Column(Text)
    notes = Column(Text)
    follow_up_date = Column(DateTime)
    vital_signs = Column(JSON)  # Store as JSON: {bp: '120/80', temp: 98.6, etc.}

class Prescription(Base):
    __tablename__ = 'prescriptions'
    
    id = Column(String(50), primary_key=True)
    consultation_id = Column(String(50), nullable=False)
    patient_id = Column(String(50), nullable=False)
    drug_id = Column(String(50))
    drug_name = Column(String(200), nullable=False)
    generic_name = Column(String(200))
    formulation = Column(String(100))
    strength = Column(String(50))
    dosage = Column(String(200))
    frequency = Column(String(100))
    duration = Column(String(100))
    quantity = Column(String(100))
    brand_preference = Column(String(200))
    refill_requests = Column(Integer, default=0)
    instructions = Column(Text)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime)
    status = Column(String(50), default='Active')  # Active, Completed, Discontinued

class Investigation(Base):
    __tablename__ = 'investigations'
    
    id = Column(String(50), primary_key=True)
    consultation_id = Column(String(50), nullable=False)
    patient_id = Column(String(50), nullable=False)
    test_name = Column(String(200), nullable=False)
    test_type = Column(String(100))
    test_code = Column(String(50))
    instructions = Column(Text)
    urgency = Column(String(50))  # Routine, Urgent, STAT
    status = Column(String(50), default='Requested')  # Requested, Completed, Cancelled
    results = Column(Text)
    result_date = Column(DateTime)

class Referral(Base):
    __tablename__ = 'referrals'
    
    id = Column(String(50), primary_key=True)
    consultation_id = Column(String(50), nullable=False)
    patient_id = Column(String(50), nullable=False)
    referred_from = Column(String(100))
    referred_to_specialty = Column(String(100))
    referred_to_doctor = Column(String(100))
    referred_to_facility = Column(String(200))
    reason = Column(Text)
    clinical_summary = Column(Text)
    urgency = Column(String(50))
    status = Column(String(50), default='Pending')  # Pending, Accepted, Completed
    feedback = Column(Text)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(String(50), primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # doctor, nurse, admin
    name = Column(String(100), nullable=False)
    specialization = Column(String(100))
    contact_info = Column(String(100))
    is_active = Column(Boolean, default=True)

class DatabaseManager:
    def __init__(self, db_url="sqlite:///emr_consultation.db"):
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        self.initialize_default_data()
    
    def initialize_default_data(self):
        # Create default admin user if not exists
        if not self.session.query(User).filter(User.username == 'admin').first():
            admin_user = User(
                id='USR001',
                username='admin',
                password_hash=bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
                role='admin',
                name='System Administrator',
                specialization='Administration'
            )
            self.session.add(admin_user)
            self.session.commit()
    
    def generate_patient_id(self):
        """Generate unique patient ID with format: PID_YYYY_XXXXX"""
        year = datetime.now().year
        last_patient = self.session.query(Patient).order_by(Patient.id.desc()).first()
        if last_patient and last_patient.id.startswith(f'PID_{year}'):
            last_num = int(last_patient.id.split('_')[-1])
            new_num = last_num + 1
        else:
            new_num = 1
        return f"PID_{year}_{new_num:05d}"
    
    def add_patient(self, patient_data):
        patient_id = self.generate_patient_id()
        patient_data['id'] = patient_id
        patient = Patient(**patient_data)
        self.session.add(patient)
        self.session.commit()
        return patient_id
    
    def get_patient(self, patient_id):
        return self.session.query(Patient).filter(Patient.id == patient_id).first()
    
    def search_patients(self, search_term):
        """Search patients by ID, name, or contact number"""
        return self.session.query(Patient).filter(
            (Patient.id.contains(search_term)) |
            (Patient.name.contains(search_term)) |
            (Patient.contact_number.contains(search_term))
        ).all()
    
    def update_patient(self, patient_id, updates):
        patient = self.session.query(Patient).filter(Patient.id == patient_id).first()
        if patient:
            for key, value in updates.items():
                setattr(patient, key, value)
            patient.updated_at = datetime.now()
            self.session.commit()
            return True
        return False
    
    def add_consultation(self, consultation_data):
        consultation_id = f"CONS_{uuid.uuid4().hex[:8].upper()}"
        consultation_data['id'] = consultation_id
        consultation = Consultation(**consultation_data)
        self.session.add(consultation)
        self.session.commit()
        return consultation_id
    
    def add_prescription(self, prescription_data):
        prescription_id = f"RX_{uuid.uuid4().hex[:8].upper()}"
        prescription_data['id'] = prescription_id
        prescription = Prescription(**prescription_data)
        self.session.add(prescription)
        self.session.commit()
        return prescription_id
    
    def add_investigation(self, investigation_data):
        investigation_id = f"INV_{uuid.uuid4().hex[:8].upper()}"
        investigation_data['id'] = investigation_id
        investigation = Investigation(**investigation_data)
        self.session.add(investigation)
        self.session.commit()
        return investigation_id
    
    def add_referral(self, referral_data):
        referral_id = f"REF_{uuid.uuid4().hex[:8].upper()}"
        referral_data['id'] = referral_id
        referral = Referral(**referral_data)
        self.session.add(referral)
        self.session.commit()
        return referral_id
    
    def get_patient_consultations(self, patient_id):
        return self.session.query(Consultation).filter(
            Consultation.patient_id == patient_id
        ).order_by(Consultation.consultation_date.desc()).all()
    
    def get_patient_prescriptions(self, patient_id, active_only=True):
        query = self.session.query(Prescription).filter(
            Prescription.patient_id == patient_id
        )
        if active_only:
            query = query.filter(Prescription.status == 'Active')
        return query.order_by(Prescription.start_date.desc()).all()
    
    def get_patient_investigations(self, patient_id):
        return self.session.query(Investigation).filter(
            Investigation.patient_id == patient_id
        ).order_by(Investigation.id.desc()).all()
    
    def get_patient_referrals(self, patient_id):
        return self.session.query(Referral).filter(
            Referral.patient_id == patient_id
        ).order_by(Referral.id.desc()).all()
    
    def get_consultation_details(self, consultation_id):
        consultation = self.session.query(Consultation).filter(
            Consultation.id == consultation_id
        ).first()
        
        if consultation:
            prescriptions = self.session.query(Prescription).filter(
                Prescription.consultation_id == consultation_id
            ).all()
            
            investigations = self.session.query(Investigation).filter(
                Investigation.consultation_id == consultation_id
            ).all()
            
            referrals = self.session.query(Referral).filter(
                Referral.consultation_id == consultation_id
            ).all()
            
            return {
                'consultation': consultation,
                'prescriptions': prescriptions,
                'investigations': investigations,
                'referrals': referrals
            }
        return None
    
    def authenticate_user(self, username, password):
        user = self.session.query(User).filter(User.username == username).first()
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            return user
        return None

# Initialize database
db = DatabaseManager()