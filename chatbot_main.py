import streamlit as st
import re
from ncd_kb import KNOWLEDGE_BASE_NCD

# -----------------------------------------------------------------------------------
# CONFIGURATION AND INITIALIZATION
# -----------------------------------------------------------------------------------

st.set_page_config(
    page_title="NCD Prevention Chatbot", 
    layout="centered"
)
st.title("🛡️ NCD Risk Assessment Bot")
st.caption("A proactive tool for identifying Non-Communicable Disease (NCD) risk factors. **Not a diagnostic tool.**")

# Define the order of assessment steps
ASSESSMENT_STEPS = ["tobacco", "activity", "diet", "alcohol", "summary"]

# Initialize session state for conversation history, risk data, and dialogue state
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": "Welcome! I will guide you through four key lifestyle areas to assess your risk for NCDs (Heart Disease, Diabetes, etc.). Please answer truthfully to get the most accurate advice. Let's start with your first question: **Do you want to begin the risk assessment?** (Yes/No)"}
    ]

if "chat_state" not in st.session_state:
    st.session_state["chat_state"] = {
        "current_step_index": 0,      # Index into ASSESSMENT_STEPS
        "is_active": False,           # Has the user started the assessment?
        "complete": False,            # Is the assessment finished?
        "risk_data": {}               # Stores user answers and calculated risk
    }

# -----------------------------------------------------------------------------------
# CHATBOT LOGIC FUNCTIONS
# -----------------------------------------------------------------------------------

def clean_text(text):
    """Cleans text for keyword matching."""
    return re.sub(r'[^\w\s]', '', text).lower()

def check_risk(step_key, user_input):
    """Determines if the user input for a given step meets the high-risk threshold."""
    data = KNOWLEDGE_BASE_NCD[step_key]
    cleaned_input = clean_text(user_input)

    # Risk logic for specific steps
    if step_key == "tobacco":
        # Any 'yes' answer is High Risk
        return "yes" in cleaned_input
    
    elif step_key == "activity" or step_key == "diet":
        # Numeric answer comparison (High Risk if less than threshold)
        try:
            value = int(re.findall(r'\d+', cleaned_input)[0]) if re.findall(r'\d+', cleaned_input) else 0
            # Activity risk threshold is <= 2 days
            if step_key == "activity":
                return value <= 2 
            # Diet risk threshold is <= 4 servings
            elif step_key == "diet":
                return value <= 4
        except:
            # Assume high risk if input is unreadable/non-numeric for these steps
            return True 
            
    elif step_key == "alcohol":
        # High risk if standard drinks per week is >= 8
        try:
            value = int(re.findall(r'\d+', cleaned_input)[0]) if re.findall(r'\d+', cleaned_input) else 0
            return value >= 8
        except:
            return False # Assume 0 if unreadable
            
    return False


def get_summary_advice(risk_data):
    """Dynamically generates the final summary advice."""
    high_risk_factors = [
        KNOWLEDGE_BASE_NCD[key]["high_risk_advice"]["title"]
        for key, risk in risk_data.items()
        if risk and key != "summary"
    ]
    
    summary_text = "**Personalized Risk Summary:**\n"
    
    if not high_risk_factors:
        summary_text += "Based on your responses, you are successfully managing the key NCD risk factors. Keep monitoring your health and maintain your positive lifestyle choices!"
    else:
        summary_text += "It looks like we identified a few areas where intervention is highly recommended to lower your NCD risk:\n\n"
        for factor in high_risk_factors:
            summary_text += f"• **{factor}**\n"
        
        summary_text += "\n\n**Action Plan:** Focus on addressing these high-risk areas first. Small, consistent changes in tobacco use, diet, and physical activity can yield major, life-saving benefits against NCDs."
        summary_text += "\n\n*Please consult a doctor or healthcare provider to discuss these risks and form a detailed action plan.*"
        
    return summary_text, len(high_risk_factors)

def chatbot_response(user_input):
    """Generates the chatbot's response based on the current state and user input."""
    state = st.session_state["chat_state"]
    step_key = ASSESSMENT_STEPS[state["current_step_index"]]

    if state["complete"]:
        return "The assessment is complete. Please refresh the page to start a new session."

    # 1. Check if assessment has started
    if not state["is_active"]:
        if "yes" in clean_text(user_input):
            state["is_active"] = True
            # Move to the first question
            step_key = ASSESSMENT_STEPS[state["current_step_index"]]
            return KNOWLEDGE_BASE_NCD[step_key]["question"]
        else:
            return "No problem! Feel free to start the assessment any time by saying 'Yes' or 'Start'."

    # 2. Process Answer for Current Step
    if state["is_active"] and step_key != "summary":
        
        # Determine risk based on user answer
        is_high_risk = check_risk(step_key, user_input)
        state["risk_data"][step_key] = is_high_risk

        # Get the appropriate advice for the just-completed step
        advice_key = "high_risk_advice" if is_high_risk else "low_risk_advice"
        advice = KNOWLEDGE_BASE_NCD[step_key][advice_key]
        
        # Format the step response
        response = f"**{advice['title']}**\n\n"
        response += f"**Risk Identified:** {advice['risk']}\n\n"
        response += f"**Advice:** {advice['advice']}\n"
        
        # Advance to the next step
        state["current_step_index"] += 1
        
        # Check if we reached the end
        if state["current_step_index"] < len(ASSESSMENT_STEPS) - 1:
            next_step_key = ASSESSMENT_STEPS[state["current_step_index"]]
            response += f"\n\n--- \n\nNext question on **{next_step_key.upper()}**:\n{KNOWLEDGE_BASE_NCD[next_step_key]['question']}"
            return response
        else:
            # This is the summary step
            state["complete"] = True
            
            summary_text, risk_count = get_summary_advice(state["risk_data"])
            
            final_response = "**ASSESSMENT COMPLETE: Final NCD Risk Summary**\n\n---\n\n"
            final_response += summary_text
            final_response += "\n\n***Disclaimer:*** *This is a screening tool only. Please consult a doctor for a professional risk assessment and personalized advice.*"
            return final_response

    # Fallback response
    return "Please refresh the page to start the NCD risk assessment."

# -----------------------------------------------------------------------------------
# STREAMLIT UI DISPLAY
# -----------------------------------------------------------------------------------

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if not st.session_state["chat_state"]["complete"]:
    if prompt := st.chat_input("Enter your answer..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get assistant response
        response = chatbot_response(prompt)
        
        # Display assistant response
        with st.chat_message("assistant"):
            st.markdown(response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})

else:
    st.info("Assessment Complete. Refresh the page to start a new session.")

# Sidebar for debug/session tracking
current_step_key = ASSESSMENT_STEPS[st.session_state["chat_state"]["current_step_index"]]
st.sidebar.markdown(
    """
    ### Assessment Progress
    **Status:** {}
    **Current Step:** {}
    **Risk Factors Found:** {}
    
    *Refresh the page to reset the chat and assessment.*
    """.format(
        "Complete" if st.session_state["chat_state"]["complete"] else "Active",
        current_step_key.capitalize(),
        len([v for k, v in st.session_state["chat_state"]["risk_data"].items() if v])
    )
)
