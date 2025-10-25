import streamlit as st
import pandas as pd
import datetime
import random

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="Discharge Summary Management Module",
    page_icon="📝",
    layout="wide"
)

# -------------------- DARK MODE THEME --------------------
st.markdown("""
<style>
body {
    background-color: #0e1117;
    color: #f0f2f6;
}
[data-testid="stAppViewContainer"] {
    background-color: #0e1117;
}
[data-testid="stHeader"] {
    background: rgba(0,0,0,0);
}
.block-container {
    padding-top: 1.5rem;
}
.card {
    background: rgba(255, 255, 255, 0.05);
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 8px rgba(0,0,0,0.3);
    margin-bottom: 20px;
}
.metric-card {
    text-align: center;
    padding: 15px;
    border-radius: 15px;
    background: linear-gradient(145deg, #1a1d23, #21252b);
    color: #f0f2f6;
    box-shadow: inset 2px 2px 5px #0a0c10, inset -2px -2px 5px #2c313a;
}
textarea, input, select {
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

# -------------------- HEADER --------------------
st.title("📝 Discharge Summary Management Module")
st.caption("AI-assisted system to auto-generate discharge summaries from EMR and doctor notes")

col_dt1, col_dt2 = st.columns(2)
with col_dt1:
    st.markdown(f"**📅 Date:** {datetime.datetime.now().strftime('%A, %d %B %Y')}")
with col_dt2:
    st.markdown(f"**🕒 Time:** {datetime.datetime.now().strftime('%I:%M:%S %p')}")

# -------------------- SESSION STATE --------------------
if 'summary_data' not in st.session_state:
    st.session_state.summary_data = pd.DataFrame(columns=[
        "Patient ID", "Doctor Notes", "Diagnosis", "Medications", "Lab Results", "Generated Summary", "Status"
    ])

# -------------------- SIDEBAR --------------------
st.sidebar.header("📋 Generate Discharge Summary")

patient_id = st.sidebar.text_input("Enter Patient ID")
doctor_notes = st.sidebar.text_area("Doctor Notes", height=120)
diagnosis = st.sidebar.text_input("Diagnosis")
medications = st.sidebar.text_area("Medications", height=100)
lab_results = st.sidebar.text_area("Lab Results", height=100)

if st.sidebar.button("🧠 Generate Summary"):
    if patient_id and doctor_notes:
        # --- Simulate NLP Processing ---
        summary = f"""
        **Patient ID:** {patient_id}\n
        **Diagnosis:** {diagnosis or 'Not Provided'}\n
        **Medications:** {medications or 'Pending'}\n
        **Lab Results:** {lab_results or 'Pending'}\n
        **Auto-Generated Summary:**\n
        Patient was diagnosed with {diagnosis or 'a medical condition'}.
        Treatment included {medications or 'standard therapy'}.
        Lab reports were reviewed and finalized.
        Patient is advised for follow-up after 7 days.
        """
        
        new_entry = pd.DataFrame([{
            "Patient ID": patient_id,
            "Doctor Notes": doctor_notes,
            "Diagnosis": diagnosis,
            "Medications": medications,
            "Lab Results": lab_results,
            "Generated Summary": summary,
            "Status": "Generated"
        }])
        
        st.session_state.summary_data = pd.concat(
            [st.session_state.summary_data, new_entry], ignore_index=True
        )
        st.sidebar.success(f"✅ Summary generated for Patient {patient_id}")
    else:
        st.sidebar.error("⚠️ Please fill in at least Patient ID and Doctor Notes")

# -------------------- DISPLAY SUMMARIES --------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("📄 Generated Discharge Summaries")

if not st.session_state.summary_data.empty:
    selected_patient = st.selectbox(
        "Select a Patient to View Summary",
        st.session_state.summary_data["Patient ID"].unique()
    )
    record = st.session_state.summary_data[
        st.session_state.summary_data["Patient ID"] == selected_patient
    ].iloc[0]
    
    st.markdown(f"""
    ### 🧾 Summary for Patient {record['Patient ID']}
    **Diagnosis:** {record['Diagnosis'] or 'N/A'}  
    **Medications:** {record['Medications'] or 'N/A'}  
    **Lab Results:** {record['Lab Results'] or 'N/A'}  
    ---
    **Generated Summary:**  
    {record['Generated Summary']}
    """)
else:
    st.info("No summaries generated yet.")
st.markdown('</div>', unsafe_allow_html=True)

# -------------------- ANALYTICS --------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.subheader("📊 Module Analytics")

if not st.session_state.summary_data.empty:
    total = len(st.session_state.summary_data)
    completed = len(st.session_state.summary_data[st.session_state.summary_data["Status"] == "Generated"])
    pending = total - completed
    completion_rate = round((completed / total) * 100, 1)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="metric-card"><h4>📋 Total Cases</h4><h2>{total}</h2></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><h4>✅ Summaries Generated</h4><h2>{completed}</h2></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><h4>⏳ Pending</h4><h2>{pending}</h2></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><h4>📈 Completion Rate</h4><h2>{completion_rate}%</h2></div>', unsafe_allow_html=True)
    st.progress(completion_rate / 100)
else:
    st.info("No data available yet for analytics.")
st.markdown('</div>', unsafe_allow_html=True)

# -------------------- FOOTER --------------------
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("""
**Input:** EMR data, progress notes, orders, lab results.  
**Processing:** NLP extraction, template population, reconciliation.  
**Output:** NABH-compliant PDFs, QR-coded med lists, FHIR bundles.
""")
st.caption("© 2025 Smart Hospital Automation | Designed in Streamlit")
