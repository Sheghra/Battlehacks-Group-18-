import streamlit as st
import json
import pandas as pd
from datetime import datetime
import uuid

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Outsourced Test Integration Software", layout="wide")
st.title("🧪 Outsourced Test Integration Software")
st.caption("Simulated API-based system for integrating third-party diagnostic test results into EMR")

# ---------------- DARK MODE ----------------
st.markdown("""
<style>
:root { color-scheme: dark; }
body, .main, .block-container { background-color: #0f1724; color: #e6eef8; }
.stButton>button, .stDownloadButton>button { 
    background-color: #2563eb; 
    color: white; 
    border-radius: 8px;
    padding: 0.5rem 1rem;
    font-weight: 600;
}
.stTextInput>div>div>input, .stTextArea>div>textarea {
    background-color: #071126; 
    color: #e6eef8; 
    border-radius: 6px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATABASE INIT ----------------
if "emr_data" not in st.session_state:
    st.session_state.emr_data = pd.DataFrame(columns=[
        "PatientID", "TestName", "Value", "Unit", "Flag", "Timestamp", "Source"
    ])

# ---------------- STEP 1: UPLOAD FHIR JSON ----------------
st.header("📤 Step 1: Upload FHIR Observation Bundle")

uploaded_file = st.file_uploader("Upload FHIR Observation JSON file", type=["json"])

if uploaded_file is not None:
    try:
        # Safely read JSON content
        raw_data = uploaded_file.read().decode("utf-8")
        data = json.loads(raw_data)

        # Display compact JSON preview
        with st.expander("🔍 View Raw JSON Data"):
            st.json(data)

        # ---------------- PROCESSING ----------------
        st.header("⚙️ Step 2: Validation, Mapping & Critical Flagging")

        entries = data.get("entry", [])
        if not entries:
            st.warning("No 'entry' found in JSON. Please upload a valid FHIR Observation bundle.")
        else:
            processed = []
            for entry in entries:
                resource = entry.get("resource", {})
                patient_id = (
                    resource.get("subject", {}).get("reference", "Unknown").replace("Patient/", "")
                )
                test_name = resource.get("code", {}).get("text", "Unknown Test")
                val_info = resource.get("valueQuantity", {})
                value = val_info.get("value", None)
                unit = val_info.get("unit", "")
                timestamp = resource.get("effectiveDateTime", datetime.now().isoformat())

                # --- Simple flagging logic ---
                flag = "Normal"
                if test_name and isinstance(value, (int, float)):
                    if "glucose" in test_name.lower() and value > 180:
                        flag = "Critical High"
                    elif "hemoglobin" in test_name.lower() and value < 10:
                        flag = "Critical Low"

                processed.append({
                    "PatientID": patient_id,
                    "TestName": test_name,
                    "Value": value,
                    "Unit": unit,
                    "Flag": flag,
                    "Timestamp": timestamp,
                    "Source": "External Lab"
                })

            df = pd.DataFrame(processed)
            st.success(f"✅ Parsed {len(df)} observations successfully.")
            st.dataframe(df, use_container_width=True)

            # ---------------- STEP 3: INTEGRATE ----------------
            st.header("📥 Step 3: Integrate Results into EMR")
            if st.button("Integrate into EMR"):
                st.session_state.emr_data = pd.concat(
                    [st.session_state.emr_data, df], ignore_index=True
                )
                st.success("Results integrated successfully into EMR!")

    except Exception as e:
        st.error(f"Error loading file: {e}")

# ---------------- EMR DASHBOARD ----------------
st.header("📊 EMR Integrated Results")

if st.session_state.emr_data.empty:
    st.info("No integrated results yet. Upload and integrate FHIR data first.")
else:
    df = st.session_state.emr_data.sort_values(by="Timestamp", ascending=False)
    st.dataframe(df, use_container_width=True)

    # --- Clinician alerts for critical values ---
    criticals = df[df["Flag"].str.contains("Critical", na=False)]
    if not criticals.empty:
        st.warning("🚨 Critical Alerts Detected")
        st.table(criticals[["PatientID", "TestName", "Value", "Flag", "Timestamp"]])

    # --- Download button ---
    csv_data = df.to_csv(index=False)
    st.download_button("⬇️ Download Integrated EMR Data (CSV)", data=csv_data,
                       file_name="integrated_emr_data.csv", mime="text/csv")

# ---------------- AUDIT LOGS ----------------
st.header("🗒️ Audit Logs")

if not st.session_state.emr_data.empty:
    logs = st.session_state.emr_data[["PatientID", "TestName", "Timestamp", "Source"]].copy()
    logs["LogID"] = [str(uuid.uuid4())[:8] for _ in range(len(logs))]
    st.dataframe(logs, use_container_width=True)
else:
    st.info("No audit logs yet.")
