# -----------------------------------------------------------------------------------
# NCD PREVENTION CHATBOT KNOWLEDGE BASE (KNOWLEDGE_BASE)
# This dictionary holds structured questions, risk assessment thresholds, and advice 
# related to major NCD risk factors (Diabetes, Heart Disease, Cancer).
# -----------------------------------------------------------------------------------

KNOWLEDGE_BASE_NCD = {
    # ----------------------------------------------------------------
    # 1. SMOKING/TOBACCO USE
    # ----------------------------------------------------------------
    "tobacco": {
        "question": "Do you currently use tobacco products (cigarettes, cigars, chew, etc.)? (Yes/No)",
        "risk_threshold": ["yes", "daily", "frequently"],
        "high_risk_advice": {
            "title": "Immediate Smoking Cessation is Critical",
            "risk": "High Risk - Tobacco Use is the leading preventable cause of NCDs.",
            "advice": "Tobacco use dramatically increases your risk of heart disease, stroke, cancer, and COPD. **Quitting today** is the single most important step you can take. Seek professional cessation counseling or nicotine replacement therapy. Your risk starts dropping almost immediately after quitting. [Image of Lungs before and after smoking]"
        },
        "low_risk_advice": {
            "title": "Maintaining a Tobacco-Free Lifestyle",
            "risk": "Low Risk",
            "advice": "Congratulations on being tobacco-free! Continue to avoid all forms of tobacco and secondhand smoke to maintain your low risk for major NCDs."
        }
    },
    
    # ----------------------------------------------------------------
    # 2. PHYSICAL ACTIVITY
    # ----------------------------------------------------------------
    "activity": {
        "question": "How many days per week do you engage in at least 30 minutes of moderate-intensity physical activity (like brisk walking or swimming)? (Enter a number 0-7)",
        "risk_threshold": ["0", "1", "2"], # Below recommended 3-5 days
        "high_risk_advice": {
            "title": "Boost Your Physical Activity Level",
            "risk": "Moderate to High Risk - Insufficient Physical Activity",
            "advice": "Lack of physical activity is a major driver of obesity, type 2 diabetes, and heart disease. Aim for at least **150 minutes of moderate cardio per week** (e.g., 30 mins, 5 days a week). Start small with a 10-minute walk today, and gradually increase the duration. Even light activity is better than none."
        },
        "low_risk_advice": {
            "title": "Excellent Activity Level",
            "risk": "Low Risk",
            "advice": "Your activity level is great! Maintaining regular physical activity helps manage weight, blood pressure, and blood sugar, significantly reducing your NCD risk. Keep up the consistency!"
        }
    },
    
    # ----------------------------------------------------------------
    # 3. DIETARY HABITS (Fruit/Vegetable Intake)
    # ----------------------------------------------------------------
    "diet": {
        "question": "On average, how many servings of fruits and vegetables do you eat per day? (Enter a number 0-10)",
        "risk_threshold": ["0", "1", "2", "3", "4"], # Less than the recommended 5+ servings
        "high_risk_advice": {
            "title": "Increase Fruit and Vegetable Intake",
            "risk": "Moderate Risk - Insufficient Dietary Fiber/Nutrients",
            "advice": "A diet low in fruits and vegetables is linked to a higher risk of heart disease and certain cancers. Aim for **at least 5 servings per day**. Try adding one extra serving at each meal—perhaps a handful of berries in the morning or a side salad for lunch. "
        },
        "low_risk_advice": {
            "title": "Healthy Dietary Foundation",
            "risk": "Low Risk",
            "advice": "You are meeting the recommendation for fruit and vegetable intake, which provides essential fiber, vitamins, and antioxidants. This is a crucial defense against NCDs. Maintain this healthy eating habit!"
        }
    },
    
    # ----------------------------------------------------------------
    # 4. ALCOHOL CONSUMPTION
    # ----------------------------------------------------------------
    "alcohol": {
        "question": "Do you consume alcohol? If yes, how many standard drinks per week? (Enter 0 if none)",
        "risk_threshold": ["8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21"], # Above moderate guidelines (varies, using 7+ for women, 14+ for men as a general flag)
        "high_risk_advice": {
            "title": "Reviewing Alcohol Consumption",
            "risk": "Moderate to High Risk - Excessive Alcohol Intake",
            "advice": "Excessive alcohol use is a major risk factor for liver disease, hypertension, and several cancers. For low risk, men should aim for **no more than 1-2 drinks per day** (up to 14/week), and women **no more than 1 drink per day** (up to 7/week). Consider reducing your weekly total or incorporating alcohol-free days."
        },
        "low_risk_advice": {
            "title": "Responsible Alcohol Consumption",
            "risk": "Low Risk",
            "advice": "Your consumption is within low-risk guidelines. Continue to drink responsibly and be mindful of patterns that may increase over time. Remember, the safest amount of alcohol to consume is none."
        }
    },
    
    "summary": {
        "question": "Thank you for completing the assessment. I am now summarizing your lifestyle risks and providing actionable advice.",
        "risk_threshold": [],
        "high_risk_advice": {
            "title": "Final Summary",
            "risk": "Overall Assessment Complete",
            "advice": "" # This advice is generated dynamically
        },
        "low_risk_advice": {
            "title": "Final Summary",
            "risk": "Overall Assessment Complete",
            "advice": "" # This advice is generated dynamically
        }
    }
}
