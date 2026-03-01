import streamlit as st
import pandas as pd
import numpy as np

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="Retail Crisis Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- LANGUAGE DICTIONARY ---------------- #

translations = {
    "English": {
        "title": "Retail Crisis Intelligence Dashboard",
        "subtitle": "AI-Based 3 Week Sales Monitoring",
        "shop": "Shop Name",
        "password": "Password",
        "login": "Login",
        "dashboard": "Dashboard",
        "update": "Update Stock",
        "logout": "Logout",
        "past": "Past Week Sales",
        "current": "Current Week Sales",
        "forecast": "Predicted Upcoming Week Sales",
        "inventory": "Inventory Overview",
        "recommend": "Crisis Analysis & Recommendation",
        "low_alert": "Low Stock Alert"
    },
    "Hindi": {
        "title": "रिटेल संकट विश्लेषण डैशबोर्ड",
        "subtitle": "एआई आधारित 3 सप्ताह बिक्री निगरानी",
        "shop": "दुकान का नाम",
        "password": "पासवर्ड",
        "login": "लॉगिन",
        "dashboard": "डैशबोर्ड",
        "update": "स्टॉक अपडेट करें",
        "logout": "लॉगआउट",
        "past": "पिछले सप्ताह की बिक्री",
        "current": "वर्तमान सप्ताह की बिक्री",
        "forecast": "आगामी सप्ताह की पूर्वानुमानित बिक्री",
        "inventory": "इन्वेंटरी अवलोकन",
        "recommend": "संकट विश्लेषण और सुझाव",
        "low_alert": "कम स्टॉक चेतावनी"
    },
    "Tamil": {
        "title": "சில்லறை நெருக்கடி பகுப்பாய்வு டாஷ்போர்டு",
        "subtitle": "ஏஐ அடிப்படையிலான 3 வார விற்பனை கண்காணிப்பு",
        "shop": "கடை பெயர்",
        "password": "கடவுச்சொல்",
        "login": "உள்நுழைவு",
        "dashboard": "டாஷ்போர்டு",
        "update": "பங்கு புதுப்பிக்க",
        "logout": "வெளியேறு",
        "past": "கடந்த வார விற்பனை",
        "current": "இந்த வார விற்பனை",
        "forecast": "அடுத்த வார கணிக்கப்பட்ட விற்பனை",
        "inventory": "பங்கு நிலை",
        "recommend": "நெருக்கடி பகுப்பாய்வு & பரிந்துரை",
        "low_alert": "குறைந்த பங்கு எச்சரிக்கை"
    }
}

# ---------------- THEME ---------------- #

st.markdown("""
<style>
.stApp { background-color: #eef6ff; }
h1, h2, h3, p, label { color: black !important; }

section[data-testid="stSidebar"] {
    background-color: #dbeafe;
}

.stButton>button {
    background-color: #1e3a8a;
    color: white !important;
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOGIN DETAILS ---------------- #

SHOP_NAME = "Chennai Retail Mart"
PASSWORD = "shop@2026"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "inventory_data" not in st.session_state:
    st.session_state.inventory_data = {}

# ---------------- LOGIN FUNCTION ---------------- #

def login():
    language = st.sidebar.selectbox("🌐 Language", ["English", "Hindi", "Tamil"])
    t = translations[language]

    st.title("📊 " + t["title"])
    st.subheader(t["subtitle"])

    username = st.text_input(t["shop"])
    password = st.text_input(t["password"], type="password")

    if st.button(t["login"]):
        if username == SHOP_NAME and password == PASSWORD:
            st.session_state.logged_in = True
            st.session_state.language = language
            st.rerun()
        else:
            st.error("Invalid Credentials")

# ---------------- DASHBOARD FUNCTION ---------------- #

def dashboard():

    t = translations[st.session_state.language]

    page = st.sidebar.radio("Menu", [t["dashboard"], t["update"]], key="menu")

    if st.sidebar.button(t["logout"]):
        st.session_state.logged_in = False
        st.rerun()

    # ---------------- DASHBOARD ---------------- #

    if page == t["dashboard"]:

        st.title("📊 " + t["dashboard"])

        past_sales = st.number_input(t["past"], min_value=0.0)
        current_sales = st.number_input(t["current"], min_value=0.0)

        prediction = 0

        # -------- SMART TREND-BASED PREDICTION -------- #

        if past_sales > 0:

            growth_rate = (current_sales - past_sales) / past_sales
            adjustment = growth_rate * 0.8
            prediction = current_sales * (1 + adjustment)

            if prediction < 0:
                prediction = 0

            st.metric(t["forecast"], f"{prediction:.2f}")

        # -------- INVENTORY -------- #

        st.subheader("📦 " + t["inventory"])

        data = []
        low_items = []

        for product, details in st.session_state.inventory_data.items():
            qty = details["quantity"]
            unit = details["unit"]

            if qty < 5:
                low_items.append(product)

            data.append([product, qty, unit])

        if data:
            df = pd.DataFrame(data, columns=["Product", "Quantity", "Unit"])
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No inventory added yet.")

        # -------- CRISIS SCORING -------- #

        inventory_health = 100 - (len(low_items) / len(data) * 100) if len(data) > 0 else 100
        sales_drop = ((past_sales - current_sales) / past_sales * 100) if past_sales > 0 else 0
        predicted_drop = ((current_sales - prediction) / current_sales * 100) if current_sales > 0 else 0

        risk_score = 0

        if sales_drop > 25:
            risk_score += 2
        elif sales_drop > 10:
            risk_score += 1

        if predicted_drop > 20:
            risk_score += 2
        elif predicted_drop > 10:
            risk_score += 1

        if inventory_health < 50:
            risk_score += 2
        elif inventory_health < 70:
            risk_score += 1

        if risk_score >= 4:
            risk = "🔴 CRITICAL"
        elif risk_score >= 2:
            risk = "🟡 WARNING"
        else:
            risk = "🟢 STABLE"

        col1, col2, col3 = st.columns(3)
        col1.metric("Past → Current Drop %", f"{sales_drop:.2f}%")
        col2.metric("Current → Predicted Drop %", f"{predicted_drop:.2f}%")
        col3.metric("Risk Level", risk)

        st.subheader("🤖 " + t["recommend"])

        if risk == "🔴 CRITICAL":
            st.error("""
Severe Financial Instability Detected

Sales trend shows major decline and projections indicate further downturn.
Inventory health may also be compromised.

Recommended Actions:
• Immediate promotional campaign  
• Restock critical low items  
• Negotiate supplier terms  
• Review pricing strategy  
""")

        elif risk == "🟡 WARNING":
            st.warning("""
Moderate Business Risk Identified

Sales momentum is weakening and forecast indicates potential slowdown.

Recommended Actions:
• Monitor weekly trends closely  
• Optimize stock levels  
• Improve marketing outreach  
""")

        else:
            st.success("""
Business Performance Stable

Sales and inventory remain within healthy range.

Recommended Actions:
• Maintain current strategy  
• Continue monitoring trends  
• Explore growth opportunities  
""")

        if low_items:
            st.warning(f"{t['low_alert']}: {', '.join(low_items)}")

    # ---------------- UPDATE STOCK ---------------- #

    else:

        st.title("📦 " + t["update"])

        product = st.text_input("Product Name")
        quantity = st.number_input("Quantity", min_value=0.0)

        unit = st.selectbox(
            "Unit",
            ["kilogram (kg)", "gram (g)", "litre (L)", "millilitre (mL)",
             "packet", "piece", "dozen", "box", "bottle", "can", "bag"]
        )

        if st.button("Save Stock"):
            st.session_state.inventory_data[product] = {
                "quantity": quantity,
                "unit": unit
            }
            st.success(f"{product} updated successfully!")

# ---------------- MAIN ---------------- #

if not st.session_state.logged_in:
    login()
else:
    dashboard()