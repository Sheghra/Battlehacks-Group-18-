import streamlit as st
import sqlite3
import datetime
from PIL import Image
from docx import Document
from docx.shared import Inches
import os

# Connect to database
conn = sqlite3.connect('ama_discharge/data/ama.db', check_same_thread=False)
cursor = conn.cursor()

# Create tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS ama_cases (
    case_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT,
    name TEXT,
    age INTEGER,
    reason TEXT,
    witness TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    discharge_status TEXT DEFAULT 'AMA',
    notes TEXT
)
''')

# Save AMA case
def save_ama_case(pid, name, age, reason, witness, notes):
    cursor.execute('''
        INSERT INTO ama_cases (patient_id, name, age, reason, witness, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (pid, name, age, reason, witness, notes))
    conn.commit()

#generate the ama document
def generate_ama_docx(pid, name, age, reason, witness, notes, patient_sig_path, witness_sig_path):
    doc = Document()
    doc.add_heading('AGAINST MEDICAL ADVICE (AMA FORM)', level=1)

    doc.add_paragraph(f"This is to certify that I, {name} (Patient ID: {pid}), at [Hospital Name], am refusing at my own insistence and without the authority of and against the advice of my attending physician(s) to leave against medical advice.")

    doc.add_paragraph("I acknowledge that the risks have been explained to me and I understand those risks.")

    doc.add_paragraph("Medical Risks:")
    risks = ["Death", "Additional pain and/or suffering", "Risks to unborn fetus", "Permanent disability/disfigurement", "Other: " + notes]
    for risk in risks:
        doc.add_paragraph(f"☐ {risk}")

    doc.add_paragraph("Medical Benefits of staying include:")
    benefits = [
        "Further physical examination",
        "Additional testing and treatment",
        "Medical observation",
        "Diagnostic tests such as CAT scan, X-rays, ultrasound",
        "Laboratory testing",
        "Potential admission and/or follow-up",
        "Administration of intravenous fluids, blood pressure monitoring"
    ]
    for benefit in benefits:
        doc.add_paragraph(f"• {benefit}")

    doc.add_paragraph("\nSignatures:")
    doc.add_paragraph(f"Patient Name: {name} | Age: {age}")
    doc.add_paragraph(f"Witness: {witness}")
    doc.add_paragraph(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")

    if patient_sig_path:
        doc.add_paragraph("Patient Signature:")
        doc.add_picture(patient_sig_path, width=Inches(2))

    if witness_sig_path:
        doc.add_paragraph("Witness Signature:")
        doc.add_picture(witness_sig_path, width=Inches(2))

    filename = f"AMA_{pid}.docx"
    filepath = os.path.join("data", filename)
    doc.save(filepath)
    return filepath

# Streamlit UI
st.title("📄 AMA Discharge Management System")

menu = st.sidebar.radio("Choose Action", ["Record AMA Case", "View AMA Records"])

if menu == "Record AMA Case":
    st.subheader("Record AMA Discharge")
    pid = st.text_input("Patient ID")
    name = st.text_input("Patient Name")
    age = st.number_input("Age", min_value=0)
    reason = st.text_area("Reason for AMA Discharge")
    witness = st.text_input("Witness Name")
    notes = st.text_area("Additional Notes (optional)")
    
    st.markdown("### Upload Patient Signature")
    patient_sig = st.file_uploader("Patient Signature (Image)", type=["png", "jpg", "jpeg"])
    
    st.markdown("### Upload Witness Signature")
    witness_sig = st.file_uploader("Witness Signature (Image)", type=["png", "jpg", "jpeg"])
    
    if st.button("Submit AMA Case"):
        if patient_sig and witness_sig:
            save_ama_case(pid, name, age, reason, witness, notes)
            patient_path = f"data/patient_sig_{pid}.png"
            witness_path = f"data/witness_sig_{pid}.png"
            with open(patient_path, "wb") as f:
                f.write(patient_sig.getbuffer())
            with open(witness_path, "wb") as f:
                f.write(witness_sig.getbuffer())
            doc_path = generate_ama_docx(pid, name, age, reason, witness, notes, patient_path, witness_path)
            st.success("AMA case recorded and document generated.")
            with open(doc_path, "rb") as f:
                st.download_button("Download AMA Form", f, file_name=os.path.basename(doc_path))


elif menu == "View AMA Records":
    st.subheader("All AMA Discharge Records")
    cursor.execute('SELECT * FROM ama_cases ORDER BY timestamp DESC')
    cases = cursor.fetchall()
    for case in cases:
        st.markdown(f"**Case ID:** {case[0]} | **Patient:** {case[2]} | **Status:** {case[7]}")
        st.write(f"Reason: {case[4]} | Witness: {case[5]}")
        st.write(f"Notes: {case[8]} | Timestamp: {case[6]}")
        st.markdown("---")
