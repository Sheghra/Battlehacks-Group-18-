import streamlit as st
import pandas as pd
import json
from datetime import datetime

# -------------------- Page Config --------------------
st.set_page_config(
    page_title="Drug Safety & Information System",
    page_icon="💊",
    layout="wide"
)

# -------------------- Clean Professional Styling with Bright Colors --------------------
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: #F8F9FA;
        border-radius: 10px;
    }
    .section-header {
        color: #2E86AB;
        border-bottom: 2px solid #2E86AB;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }
    .safety-card {
        background: #FFFFFF;
        padding: 1.5rem;
        margin: 1rem 0;
        border-radius: 8px;
        border: 1px solid #E9ECEF;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .interaction-critical {
        border-left: 6px solid #FF0000;
        background: #FFE6E6;
    }
    .interaction-major {
        border-left: 6px solid #FFD700;
        background: #FFF9E6;
    }
    .interaction-minor {
        border-left: 6px solid #0066FF;
        background: #E6F0FF;
    }
    .adr-card {
        background: #FFFFFF;
        padding: 1rem;
        border-radius: 6px;
        border: 1px solid #E9ECEF;
        margin: 0.5rem 0;
    }
    .drug-info-card {
        background: #F8F9FA;
        padding: 1rem;
        border-radius: 6px;
        margin: 0.5rem 0;
        border-left: 3px solid #2E86AB;
    }
    .stSelectbox, .stMultiselect, .stTextInput, .stTextArea {
        background-color: white !important;
    }
    .stSelectbox > div > div {
        background-color: white !important;
    }
    .severity-critical {
        color: #FF0000;
        font-weight: bold;
    }
    .severity-major {
        color: #FF8C00;
        font-weight: bold;
    }
    .severity-minor {
        color: #0066FF;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- Drug Database --------------------
DRUG_DATABASE = {
    "Warfarin": {
        "category": "Anticoagulant",
        "interactions": {
            "drugs": {
                "Aspirin": {"severity": "critical", "effect": "Increased bleeding risk"},
                "Ibuprofen": {"severity": "critical", "effect": "Increased bleeding risk"},
                "Omeprazole": {"severity": "major", "effect": "Reduced anticoagulant effect"},
                "Simvastatin": {"severity": "major", "effect": "Increased bleeding risk"}
            },
            "foods": {
                "Leafy Greens": {"severity": "major", "effect": "Reduced anticoagulant effect"},
                "Alcohol": {"severity": "critical", "effect": "Increased bleeding risk"},
                "Cranberry": {"severity": "major", "effect": "Increased bleeding risk"}
            }
        },
        "incompatibilities": ["Heparin", "Enoxaparin"],
        "side_effects": ["Bleeding", "Bruising", "Hair loss"],
        "monitoring": ["INR", "CBC", "Liver function"],
        "contraindications": ["Pregnancy", "Active bleeding", "Severe hypertension"]
    },
    "Simvastatin": {
        "category": "Statin",
        "interactions": {
            "drugs": {
                "Clarithromycin": {"severity": "critical", "effect": "Increased myopathy risk"},
                "Amiodarone": {"severity": "critical", "effect": "Rhabdomyolysis risk"},
                "Warfarin": {"severity": "major", "effect": "Increased bleeding risk"}
            },
            "foods": {
                "Grapefruit": {"severity": "critical", "effect": "Increased toxicity"},
                "Alcohol": {"severity": "major", "effect": "Liver damage risk"}
            }
        },
        "incompatibilities": ["Cyclosporine", "Gemfibrozil"],
        "side_effects": ["Muscle pain", "Liver damage", "Headache"],
        "monitoring": ["Liver enzymes", "CPK", "Lipid profile"],
        "contraindications": ["Liver disease", "Pregnancy"]
    },
    "Metformin": {
        "category": "Anti-diabetic",
        "interactions": {
            "drugs": {
                "Contrast dye": {"severity": "critical", "effect": "Lactic acidosis risk"},
                "Furosemide": {"severity": "major", "effect": "Altered glucose control"}
            },
            "foods": {
                "Alcohol": {"severity": "critical", "effect": "Lactic acidosis risk"}
            }
        },
        "incompatibilities": [],
        "side_effects": ["GI upset", "Lactic acidosis", "Vitamin B12 deficiency"],
        "monitoring": ["Renal function", "Blood glucose", "Vitamin B12"],
        "contraindications": ["Renal impairment", "Metabolic acidosis"]
    },
    "Amiodarone": {
        "category": "Anti-arrhythmic",
        "interactions": {
            "drugs": {
                "Simvastatin": {"severity": "critical", "effect": "Rhabdomyolysis risk"},
                "Warfarin": {"severity": "major", "effect": "Increased anticoagulant effect"}
            },
            "foods": {
                "Grapefruit": {"severity": "major", "effect": "Increased toxicity"}
            }
        },
        "incompatibilities": [],
        "side_effects": ["Pulmonary toxicity", "Thyroid dysfunction", "Vision changes"],
        "monitoring": ["LFT", "TFT", "Chest X-ray"],
        "contraindications": ["Severe sinus node dysfunction", "Pregnancy"]
    },
    "Levothyroxine": {
        "category": "Thyroid Hormone",
        "interactions": {
            "drugs": {
                "Calcium Carbonate": {"severity": "major", "effect": "Reduced absorption"},
                "Iron Supplements": {"severity": "major", "effect": "Reduced absorption"}
            },
            "foods": {
                "Soy Products": {"severity": "major", "effect": "Reduced absorption"},
                "High-fiber foods": {"severity": "minor", "effect": "Reduced absorption"}
            }
        },
        "incompatibilities": [],
        "side_effects": ["Palpitations", "Weight loss", "Insomnia"],
        "monitoring": ["TSH levels", "Heart rate"],
        "contraindications": ["Thyrotoxicosis", "Acute MI"]
    }
}

# -------------------- ADR Database --------------------
ADR_DATABASE = {
    "Severe": ["Anaphylaxis", "Stevens-Johnson syndrome", "Toxic epidermal necrolysis", "Hepatotoxicity"],
    "Moderate": ["Rash", "Diarrhea", "Headache", "Nausea"],
    "Mild": ["Drowsiness", "Dry mouth", "Mild nausea", "Dizziness"]
}

# -------------------- Initialize Session State --------------------
if "adr_reports" not in st.session_state:
    st.session_state.adr_reports = []

if "search_history" not in st.session_state:
    st.session_state.search_history = []

# -------------------- Helper Functions --------------------
def check_drug_interactions(drug_list):
    """Check for drug-drug and drug-food interactions"""
    interactions = []
    
    for i, drug1 in enumerate(drug_list):
        for drug2 in drug_list[i+1:]:
            if drug1 in DRUG_DATABASE and drug2 in DRUG_DATABASE[drug1]["interactions"]["drugs"]:
                interaction = DRUG_DATABASE[drug1]["interactions"]["drugs"][drug2]
                interactions.append({
                    "type": "drug-drug",
                    "drugs": [drug1, drug2],
                    "severity": interaction["severity"],
                    "effect": interaction["effect"]
                })
    
    return interactions

def check_food_interactions(drug_list, foods):
    """Check for drug-food interactions"""
    interactions = []
    
    for drug in drug_list:
        if drug in DRUG_DATABASE:
            for food in foods:
                if food in DRUG_DATABASE[drug]["interactions"]["foods"]:
                    interaction = DRUG_DATABASE[drug]["interactions"]["foods"][food]
                    interactions.append({
                        "type": "drug-food",
                        "drug": drug,
                        "food": food,
                        "severity": interaction["severity"],
                        "effect": interaction["effect"]
                    })
    
    return interactions

def check_incompatibilities(drug_list):
    """Check for drug incompatibilities"""
    incompatibilities = []
    
    for drug in drug_list:
        if drug in DRUG_DATABASE:
            for incompatible in DRUG_DATABASE[drug]["incompatibilities"]:
                if incompatible in drug_list:
                    incompatibilities.append({
                        "drug": drug,
                        "incompatible_with": incompatible
                    })
    
    return incompatibilities

def submit_adr_report(patient_id, drug_name, reaction, severity, description, reporter):
    """Submit ADR report"""
    report = {
        "report_id": f"ADR{datetime.now().strftime('%Y%m%d')}{len(st.session_state.adr_reports) + 1:03d}",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "patient_id": patient_id,
        "drug_name": drug_name,
        "reaction": reaction,
        "severity": severity,
        "description": description,
        "reporter": reporter,
        "status": "New"
    }
    st.session_state.adr_reports.append(report)
    return report["report_id"]

def add_to_search_history(drug_name):
    """Add drug to search history"""
    if drug_name not in st.session_state.search_history:
        st.session_state.search_history.append(drug_name)
    if len(st.session_state.search_history) > 10:
        st.session_state.search_history.pop(0)

# -------------------- Main Application --------------------
st.markdown('<div class="main-header">💊 Drug Safety & Information System</div>', unsafe_allow_html=True)

# Tabs for different modules
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔍 Drug Interactions", "🍎 Food-Drug Interactions", "⚠️ Incompatibilities", 
    "📚 Drug Information", "📋 ADR Reporting"
])

with tab1:
    st.markdown('<div class="section-header">Drug-Drug Interaction Checker</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_drugs = st.multiselect(
            "Select medications to check for interactions:",
            options=list(DRUG_DATABASE.keys()),
            placeholder="Choose multiple drugs...",
            key="ddi_drugs"
        )
        
        if selected_drugs:
            st.info(f"**Selected medications:** {', '.join(selected_drugs)}")
            
            interactions = check_drug_interactions(selected_drugs)
            
            if interactions:
                st.error("**🚨 Interaction Alerts Found**")
                for interaction in interactions:
                    severity_class = f"interaction-{interaction['severity']}"
                    severity_icon = "🔴" if interaction['severity'] == 'critical' else "🟡" if interaction['severity'] == 'major' else "🔵"
                    
                    st.markdown(f"""
                    <div class="safety-card {severity_class}">
                        <h4>{severity_icon} {interaction['drugs'][0]} + {interaction['drugs'][1]}</h4>
                        <p><strong>Severity:</strong> <span class="severity-{interaction['severity']}">{interaction['severity'].upper()}</span></p>
                        <p><strong>Effect:</strong> {interaction['effect']}</p>
                        <p><strong>Action:</strong> { '🚫 AVOID COMBINATION' if interaction['severity'] == 'critical' else '⚠️ Use with caution and monitoring' if interaction['severity'] == 'major' else '👀 Monitor patient' }</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("✅ No significant drug-drug interactions found among selected medications")
    
    with col2:
        st.markdown("**Severity Guide**")
        st.markdown("""
        <div class="safety-card interaction-critical">
            <h4>🔴 CRITICAL</h4>
            <p><strong>BRIGHT RED</strong><br>Potentially life-threatening. Avoid combination.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="safety-card interaction-major">
            <h4>🟡 MAJOR</h4>
            <p><strong>BRIGHT YELLOW</strong><br>Significant risk. Requires dose adjustment.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="safety-card interaction-minor">
            <h4>🔵 MINOR</h4>
            <p><strong>BRIGHT BLUE</strong><br>Minor effect. Monitor patient.</p>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="section-header">Food-Drug Interaction Checker</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fd_drugs = st.multiselect(
            "Select medications:",
            options=list(DRUG_DATABASE.keys()),
            key="fd_drugs",
            placeholder="Choose medications..."
        )
        
        common_foods = ["Alcohol", "Grapefruit", "Leafy Greens", "Dairy", "Caffeine", "Cranberry", "High-fat meals", "Soy Products"]
        selected_foods = st.multiselect(
            "Select foods/substances:",
            options=common_foods,
            key="fd_foods",
            placeholder="Choose foods..."
        )
        
        if fd_drugs and selected_foods:
            food_interactions = check_food_interactions(fd_drugs, selected_foods)
            
            if food_interactions:
                st.warning("**🍽️ Food-Drug Interactions Found**")
                for interaction in food_interactions:
                    severity_class = f"interaction-{interaction['severity']}"
                    severity_icon = "🔴" if interaction['severity'] == 'critical' else "🟡" if interaction['severity'] == 'major' else "🔵"
                    
                    st.markdown(f"""
                    <div class="safety-card {severity_class}">
                        <h4>{severity_icon} {interaction['drug']} + {interaction['food']}</h4>
                        <p><strong>Effect:</strong> {interaction['effect']}</p>
                        <p><strong>Recommendation:</strong> <span class="severity-{interaction['severity']}">Avoid {interaction['food'].lower()} while taking {interaction['drug']}</span></p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("✅ No significant food-drug interactions found")
    
    with col2:
        st.markdown("**Common Interactions**")
        st.markdown("""
        <div style="background: #FFE6E6; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;">
        <strong>🔴 CRITICAL:</strong>
        - 🍇 Grapefruit + Statins
        - 🍷 Alcohol + Metformin
        - 🍷 Alcohol + Warfarin
        </div>
        
        <div style="background: #FFF9E6; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;">
        <strong>🟡 MAJOR:</strong>
        - 🥬 Leafy Greens + Warfarin
        - 🥛 Dairy + Levothyroxine
        - 🫘 Soy + Levothyroxine
        </div>
        
        <div style="background: #E6F0FF; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;">
        <strong>Take on empty stomach:</strong>
        - Levothyroxine
        - Alendronate
        - Some antibiotics
        </div>
        """)

with tab3:
    st.markdown('<div class="section-header">Drug Incompatibility Checker</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        inc_drugs = st.multiselect(
            "Select medications to check for incompatibilities:",
            options=list(DRUG_DATABASE.keys()),
            key="inc_drugs",
            placeholder="Choose medications..."
        )
        
        if inc_drugs:
            incompatibilities = check_incompatibilities(inc_drugs)
            
            if incompatibilities:
                st.error("**❌ Incompatibility Alerts**")
                for inc in incompatibilities:
                    st.markdown(f"""
                    <div class="safety-card interaction-critical">
                        <h4>🚫 INCOMPATIBLE COMBINATION</h4>
                        <p><strong style="color: #FF0000;">{inc['drug']}</strong> is incompatible with <strong style="color: #FF0000;">{inc['incompatible_with']}</strong></p>
                        <p><strong>Action:</strong> <span style="color: #FF0000; font-weight: bold;">DO NOT ADMINISTER THESE MEDICATIONS TOGETHER</span></p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("✅ No drug incompatibilities found")
    
    with col2:
        st.markdown("**IV Compatibility**")
        st.markdown("""
        <div style="background: #FFE6E6; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;">
        <strong>🔴 Critical Incompatibilities:</strong>
        - Heparin + Penicillins
        - Amphotericin B + Saline
        - Phenytoin + Dextrose
        </div>
        
        <div style="background: #E6F0FF; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;">
        <strong>🔵 Best Practices:</strong>
        - Flush IV lines between drugs
        - Check compatibility charts
        - Use separate lines when unsure
        </div>
        """)

with tab4:
    st.markdown('<div class="section-header">Drug Information Module</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        search_drug = st.selectbox(
            "Search drug information:",
            options=[""] + list(DRUG_DATABASE.keys()),
            key="drug_search"
        )
        
        if st.session_state.search_history:
            st.markdown("**Recent Searches**")
            for drug in reversed(st.session_state.search_history[-5:]):
                if st.button(f"🔍 {drug}", key=f"hist_{drug}", use_container_width=True):
                    st.session_state.drug_search = drug
                    st.rerun()
    
    with col2:
        if search_drug and search_drug in DRUG_DATABASE:
            add_to_search_history(search_drug)
            drug_info = DRUG_DATABASE[search_drug]
            
            st.subheader(f"💊 {search_drug}")
            st.caption(f"**Category:** {drug_info['category']}")
            
            # Information Cards
            col_a, col_b = st.columns(2)
            
            with col_a:
                with st.expander("📋 Side Effects", expanded=True):
                    for se in drug_info["side_effects"]:
                        st.write(f"• {se}")
                
                with st.expander("🔬 Monitoring Parameters"):
                    for monitor in drug_info["monitoring"]:
                        st.write(f"• {monitor}")
            
            with col_b:
                with st.expander("🚫 Contraindications"):
                    for contra in drug_info["contraindications"]:
                        st.write(f"• {contra}")
                
                with st.expander("💊 Drug Interactions"):
                    if drug_info["interactions"]["drugs"]:
                        for other_drug, interaction in drug_info["interactions"]["drugs"].items():
                            severity_icon = "🔴" if interaction["severity"] == "critical" else "🟡" if interaction["severity"] == "major" else "🔵"
                            severity_color = "severity-critical" if interaction["severity"] == "critical" else "severity-major" if interaction["severity"] == "major" else "severity-minor"
                            st.write(f"{severity_icon} <span class='{severity_color}'>**{other_drug}**</span>: {interaction['effect']}", unsafe_allow_html=True)
                    else:
                        st.info("No significant drug interactions")
                
                with st.expander("🍎 Food Interactions"):
                    if drug_info["interactions"]["foods"]:
                        for food, interaction in drug_info["interactions"]["foods"].items():
                            severity_icon = "🔴" if interaction["severity"] == "critical" else "🟡" if interaction["severity"] == "major" else "🔵"
                            severity_color = "severity-critical" if interaction["severity"] == "critical" else "severity-major" if interaction["severity"] == "major" else "severity-minor"
                            st.write(f"{severity_icon} <span class='{severity_color}'>**{food}**</span>: {interaction['effect']}", unsafe_allow_html=True)
                    else:
                        st.info("No significant food interactions")

with tab5:
    st.markdown('<div class="section-header">Adverse Drug Reaction Reporting</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.form("adr_form", clear_on_submit=True):
            st.subheader("Report New ADR")
            
            patient_id = st.text_input("Patient ID*", placeholder="Enter patient identifier")
            drug_name = st.selectbox("Suspected Drug*", [""] + list(DRUG_DATABASE.keys()))
            reaction_severity = st.selectbox("Reaction Severity*", ["", "Mild", "Moderate", "Severe"])
            
            if reaction_severity:
                reaction_type = st.selectbox("Reaction Type*", [""] + ADR_DATABASE[reaction_severity])
            else:
                reaction_type = st.selectbox("Reaction Type*", [""])
                
            description = st.text_area("Description of Reaction*", 
                                     placeholder="Provide detailed description of symptoms, timing, and severity...",
                                     height=100)
            reporter_info = st.text_input("Reporter Name/ID*", placeholder="Your name or identifier")
            
            submitted = st.form_submit_button("📤 Submit ADR Report", use_container_width=True)
            
            if submitted:
                if all([patient_id, drug_name, reaction_severity, reaction_type, description, reporter_info]):
                    report_id = submit_adr_report(patient_id, drug_name, reaction_type, reaction_severity, description, reporter_info)
                    st.success(f"✅ ADR Report **{report_id}** submitted successfully!")
                    st.balloons()
                else:
                    st.error("❌ Please fill all required fields (*)")
    
    with col2:
        st.subheader("Recent Reports")
        
        if st.session_state.adr_reports:
            for report in reversed(st.session_state.adr_reports[-3:]):
                severity_color = "🔴" if report["severity"] == "Severe" else "🟡" if report["severity"] == "Moderate" else "🟢"
                background_color = "#FFE6E6" if report["severity"] == "Severe" else "#FFF9E6" if report["severity"] == "Moderate" else "#E6FFE6"
                st.markdown(f"""
                <div style="background: {background_color}; padding: 1rem; border-radius: 6px; border-left: 4px solid {'#FF0000' if report['severity'] == 'Severe' else '#FFD700' if report['severity'] == 'Moderate' else '#00FF00'}; margin: 0.5rem 0;">
                    <strong>{severity_color} {report['drug_name']}</strong><br>
                    <small>Patient: {report['patient_id']}</small><br>
                    <small>Reaction: {report['reaction']}</small><br>
                    <small>Status: {report['status']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No ADR reports yet")
        
        # Statistics
        if st.session_state.adr_reports:
            total = len(st.session_state.adr_reports)
            severe = len([r for r in st.session_state.adr_reports if r["severity"] == "Severe"])
            
            st.metric("Total Reports", total)
            st.metric("Severe Reports", severe)

# -------------------- Footer --------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; font-size: 0.9rem;'>"
    "💊 Drug Safety System | Ensuring Patient Medication Safety"
    "</div>",
    unsafe_allow_html=True
)