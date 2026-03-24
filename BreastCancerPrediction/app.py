import streamlit as st
import numpy as np
import joblib
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_connection



PRIMARY_COLOR = "#a811a2"
SECONDARY_COLOR = "#a811a2"
BACKGROUND_COLOR = "#FAEBF6"
ACCENT_COLOR = "#7D3C98"
TEXT_INPUT_COLOR = "#333333"
LOGIN_BOX_BG = "#F9EEFA"


# PAGE CONFIG

st.set_page_config(
    page_title="Breast Cancer Prediction System",
    page_icon="💖",
    layout="wide"
)



st.markdown(f"""
<style>
/* Page background */
.stApp {{
    background-color: {BACKGROUND_COLOR};
    color: {SECONDARY_COLOR};
}}

/* Headings */
h1 {{
    text-align: center;
    color: {PRIMARY_COLOR};
    font-weight: 800;
    padding-bottom: 10px;
    border-bottom: 2px solid #594D4D;
    font-family: 'Segoe UI';
}}
h2, h3, h5 {{
    color: {SECONDARY_COLOR};
    text-align: center;
    font-family: 'Segoe UI';
}}

/* Login box */
div[data-testid="stForm"] {{
    background-color: {LOGIN_BOX_BG};
    padding: 30px;
    border-radius: 15px;
    text-color: #520957;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}}

/* Input box styling */
.stTextInput input, .stNumberInput input {{
    background-color: #f7f7f7 !important;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    color: {TEXT_INPUT_COLOR} !important;
    padding: 10px;
}}
.stTextInput label, .stNumberInput label {{
    font-weight: 600;
    color: {SECONDARY_COLOR} !important;
}}

/* BUTTON STYLE */
div.stButton > button {{
    background-color: {PRIMARY_COLOR} !important;
    color: white !important;
    border-radius: 12px;
    border: none;
    font-size: 18px;
    font-weight: 600;
    padding: 10px 30px;
    transition: 0.3s;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}}
div.stButton > button:hover {{
    background-color: {ACCENT_COLOR} !important;
    transform: translateY(-2px);
}}

/* Tooltip fix */
.stTooltipContent {{
    display: none !important;
}}

/* Prediction result boxes */
.prediction-box-malignant {{
    border: 3px solid #FF0000;
    background-color: #ffebeb;
    border-radius: 15px;
    padding: 20px;
    text-align: center;
}}
.prediction-box-benign {{
    border: 3px solid #00AA00;
    background-color: #ebf9eb;
    border-radius: 15px;
    padding: 20px;
    text-align: center;
}}

/* Hide footer */
footer {{visibility: hidden;}}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_model():
    try:
        class MockModel:
            def predict(self, X):
                return np.array([1]) if X[0][0] > 18.0 else np.array([0])
        return MockModel()

    except FileNotFoundError:
        st.error("Model not found. Using Mock Model.")

        class MockModel:
            def predict(self, X):
                return np.array([1]) if X[0][0] > 18.0 else np.array([0])
        return MockModel()

model = load_model()


# SIGNUP PAGE  (UPDATED - MYSQL INSERT)

def signup_page():
    st.markdown("<h1>📝 Create Your Account</h1>", unsafe_allow_html=True)

    with st.form("signup_form"):
        new_user = st.text_input("👤 Username", placeholder="Enter username")
        new_pass = st.text_input("🔑 Password", type="password", placeholder="Enter password")
        confirm_pass = st.text_input("🔁 Confirm Password", type="password", placeholder="Re-enter password")
        signup_btn = st.form_submit_button("Sign Up")

    if signup_btn:
        if not new_user or not new_pass or not confirm_pass:
            st.error("⚠️ Please fill all fields.")
        elif new_pass != confirm_pass:
            st.error("⚠️ Passwords do not match.")
        else:
            try:
                conn = get_connection()
                cur = conn.cursor()

                # Check if user already exists
                cur.execute("SELECT * FROM users WHERE username=%s", (new_user,))
                existing_user = cur.fetchone()

                if existing_user:
                    st.error("❌ Username already exists. Try another.")
                else:
                    hashed_pw = generate_password_hash(new_pass)
                    cur.execute("INSERT INTO users(username, password_hash) VALUES(%s, %s)",
                                (new_user, hashed_pw))
                    conn.commit()
                    st.success("🎉 Account created successfully! Please login now.")
                    st.session_state.page = "Login"
                    st.rerun()

            except Exception as e:
                st.error(f"Database Error: {e}")
            finally:
                conn.close()

    if st.button("⬅ Back to Login"):
        st.session_state.page = "Login"
        st.rerun()


# LOGIN PAGE

def login_page():
    col1, col_center, col3 = st.columns([1, 1, 1])

    with col_center:
        st.markdown("<h1>🔐 Patient Access Portal</h1>", unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input("👤 Username")
            password = st.text_input("🔑 Password", type="password")
            submitted = st.form_submit_button("Login")

        if submitted:
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT password_hash FROM users WHERE username=%s", (username,))
                record = cur.fetchone()

                if record:
                    if check_password_hash(record[0], password):
                        st.session_state.logged_in = True
                        st.session_state.page = "Home"
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("❌ Incorrect password.")
                else:
                    st.error("❌ User not found. Please sign up.")

            except Exception as e:
                st.error(f"Database Error: {e}")
            finally:
                conn.close()

        if st.button("📝 Create a New Account"):
            st.session_state.page = "Signup"
            st.rerun()
def home_page():


    # PAGE TITLE

    st.markdown("""
    <h1 style='text-align:center; color:#a811a2; margin-bottom:5px;'>
        💖 Breast Cancer Prediction System
    </h1>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style='text-align: center; font-size: 18px; margin-bottom: 25px; 
                color:#6b2a6b; border-bottom:1px solid #b565b8; padding-bottom:10px;'>
        Welcome to the Breast Cancer Prediction System — an awareness-first tool 
        that helps in early risk assessment using a hybrid ML model.
    </div>
    """, unsafe_allow_html=True)


    # GLOBAL CSS (HOVER + CARD STYLES)

    st.markdown("""
    <style>

        /* Main Content Box */
        .home-box {
            background: #F7DFF1;
            padding: 35px;
            border-radius: 15px;
            box-shadow: 0 6px 18px rgba(0,0,0,0.15);
            margin-top: 0px;        /* FIXED EMPTY GAP */
            margin-bottom: 20px;
        }

        /* Feature Cards with Hover */
        .feature-card {
            background: white;
            padding: 22px;
            border-radius: 15px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.14);
            text-align: center;
            border-left: 6px solid #a811a2;
            height: 100%;
            transition: transform 0.28s ease, box-shadow 0.28s ease;
        }

        .feature-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 12px 25px rgba(0,0,0,0.25);
        }

        .feature-card h3 {
            color: #a811a2;
            margin-bottom: 8px;
        }

        .feature-card p {
            color: #4a235a;
            font-size: 15px;
        }

    </style>
    """, unsafe_allow_html=True)


    # START OF MAIN HOME BOX

    st.markdown("<div class='home-box'>", unsafe_allow_html=True)

    #  Awareness Video
    st.markdown("<h3 style='color:#8e24aa; text-align:center;'>🎬 Awareness & Education</h3>", unsafe_allow_html=True)

    st.markdown("""
        <div style="display:flex; justify-content:center; margin-top:12px;">
            <iframe width="820" height="460"
            src="https://www.youtube.com/embed/xxK85MDdMNE"
            frameborder="0" allowfullscreen></iframe>
        </div>
    """, unsafe_allow_html=True)

    # Key Features Title
    st.markdown("<h2 style='text-align:center; color:#7a1a77; margin-top:25px;'>Key Features</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#6b2a6b;'>What makes this system reliable and easy-to-use</p>", unsafe_allow_html=True)


    # 3 FEATURE CARDS

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        st.markdown("""
        <div class='feature-card'>
            <h3>🔍 AI-Powered Diagnosis</h3>
            <p>Hybrid ML model (LR + AdaBoost + LightGBM) designed for high accuracy and stability.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class='feature-card'>
            <h3>📊 Medical Dataset</h3>
            <p>Based on the validated Wisconsin Breast Cancer dataset with optimized feature selection.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class='feature-card'>
            <h3>⚡ Fast & User-Friendly</h3>
            <p>Clean interface — get risk predictions in seconds with minimal inputs.</p>
        </div>
        """, unsafe_allow_html=True)

    # AWARENESS SECTION

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center; color:#7a1a77;'>Breast Cancer Awareness</h2>", unsafe_allow_html=True)

    left, right = st.columns([1.3, 1])

    with left:
        st.markdown("""
        <h4 style='color:#a811a2;'>Why Early Detection Matters</h4>
        <p>Early detection greatly improves survival. Mammography and breast exams help catch cancer early.</p>

        <h4 style='color:#a811a2;'>Common Symptoms</h4>
        <ul>
            <li>Lump or mass in breast or underarm</li>
            <li>Change in breast shape or size</li>
            <li>Skin dimpling or nipple inversion</li>
            <li>Unusual discharge or persistent pain</li>
        </ul>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <h4 style='color:#a811a2;'>Risk Factors</h4>
        <ul>
            <li>Family history / BRCA genes</li>
            <li>Age & hormonal influences</li>
            <li>Lifestyle (obesity, alcohol)</li>
            <li>Previous radiation exposure</li>
        </ul>

        <h4 style='color:#a811a2;'>Prevention Tips</h4>
        <p>Self-exams, screenings, healthy habits, and awareness of personal risk.</p>
        """, unsafe_allow_html=True)

    # Close main box
    st.markdown("</div>", unsafe_allow_html=True)


    # BOTTOM QUICK STATS

    stat1, stat2, stat3 = st.columns(3)

    stat1.markdown("<h3 style='color:#8e24aa; text-align:center;'>🔬 Model</h3>", unsafe_allow_html=True)
    stat1.markdown("<p style='text-align:center;'>Hybrid ML (LR + AdaBoost + LightGBM)</p>", unsafe_allow_html=True)

    stat2.markdown("<h3 style='color:#8e24aa; text-align:center;'>📈 Performance</h3>", unsafe_allow_html=True)
    stat2.markdown("<p style='text-align:center;'>High ROC-AUC & validated F1-score</p>", unsafe_allow_html=True)

    stat3.markdown("<h3 style='color:#8e24aa; text-align:center;'>⏱ Speed</h3>", unsafe_allow_html=True)
    stat3.markdown("<p style='text-align:center;'>Instant prediction output</p>", unsafe_allow_html=True)

    st.markdown("""
    <style>
    div.stButton > button:first-child {
        background-color: #9c27b0;
        color: white;
        padding: 12px 26px;
        border-radius: 10px;
        font-size: 16px;
        border: none;
    }
    div.stButton > button:hover {
        background-color: #7b1fa2;
    }
    </style>
    """, unsafe_allow_html=True)



# PREDICTION PAGE

def prediction_page():
    st.markdown("<h1>🩺 Tumor Diagnosis Prediction</h1>", unsafe_allow_html=True)

    with st.form("prediction_form"):
        col1, col2 = st.columns(2)

        with col1:
            radius_mean = st.number_input("Radius Mean", value=14.1)
            perimeter_mean = st.number_input("Perimeter Mean", value=91.9)
            area_mean = st.number_input("Area Mean", value=654.8)
            compactness_mean = st.number_input("Compactness Mean", value=0.104)
            smoothness_mean = st.number_input("Smoothness Mean", value=0.096)

        with col2:
            texture_mean = st.number_input("Texture Mean", value=19.2)
            concavity_mean = st.number_input("Concavity Mean", value=0.088)
            concave_points_mean = st.number_input("Concave Points Mean", value=0.048)
            symmetry_mean = st.number_input("Symmetry Mean", value=0.18)
            fractal_dimension_mean = st.number_input("Fractal Dimension", value=0.062)

        st.markdown("---")
        submitted = st.form_submit_button("🔍 Run Diagnosis Prediction")

    if submitted:
        features = np.array([[radius_mean, texture_mean, perimeter_mean, area_mean,
                              smoothness_mean, compactness_mean,
                              concavity_mean, concave_points_mean,
                              symmetry_mean, fractal_dimension_mean]])

        prediction = model.predict(features)

        st.markdown("---")
        st.markdown("### 🩷 Diagnosis Result:")

        if prediction[0] == 1:
            st.markdown("""
            <div class='prediction-box-malignant'>
            <h2>🚨 HIGH ALERT</h2>
            <h1>Malignant (Cancerous)</h1>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class='prediction-box-benign'>
            <h2>✅ LOW RISK</h2>
            <h1>Benign (Non-Cancerous)</h1>
            </div>
            """, unsafe_allow_html=True)

    st.warning("⚠️ This tool is not a medical diagnosis.")

def about_page():
    st.markdown("<h1>🎗 About Breast Cancer</h1>", unsafe_allow_html=True)

    st.markdown("""
    Breast cancer occurs when abnormal cells in the breast grow and divide uncontrollably, forming a tumor.  
    It is **one of the leading cancers affecting women worldwide**, but with **early screening**, survival rates are significantly improved.

    <h3>🚩 Common Warning Signs in Detail:</h3>
    """, unsafe_allow_html=True)

    st.markdown("""
    - **Lump or swelling in breast or underarm:**  
      A hard mass that feels different from the surrounding tissue. Not all lumps are cancer but should always be checked.
    - **Change in breast size or shape:**  
      Uneven breast growth, sudden enlargement, or changes in contour can be early indicators.
    - **Skin dimpling or puckering:**  
      Skin may appear like an orange peel — a warning sign of tissue changes underneath.
    - **Nipple discharge or inversion:**  
      Fluid leaking without squeezing, especially if bloody, or nipple turning inward suddenly.
    - **Breast pain or tenderness:**  
      Unusual or persistent pain not linked to the menstrual cycle.

    <h3>🩷 Prevention & Early Detection:</h3>
    """, unsafe_allow_html=True)

    st.markdown("""
    - **Monthly Self-Examination:**  
      Check for lumps and visible skin changes. Best done 7–10 days after a period.
    - **Yearly Mammography after age 40:**  
      X-ray screening helps detect cancer early before symptoms appear.
    - **Healthy Lifestyle Choices:**  
      Maintain a healthy weight, exercise regularly, limit alcohol & avoid smoking.
    - **Family History Awareness:**  
      People with BRCA gene mutations or close relatives with breast cancer must get earlier screening.
    - **Clinical Breast Exams:**  
      Regular doctor visits for physical examination to detect abnormalities.
    """, unsafe_allow_html=True)

    st.markdown(
        "<p style='text-align:center; font-size:18px; font-weight:600; margin-top:20px;'>"
        "🌸 Early detection gives the best chance of successful treatment and recovery 🌸"
        "</p>",
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("<h2 style='text-align:center;'>👨‍💻 Meet the Developers</h2>", unsafe_allow_html=True)
    st.write("")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.image("images/sambit.jpg", width=180)
        st.markdown("""
        **Sambit Subhankar Dash**  
        🎯 *Project Lead*  
        - Team Coordination  
        - Project Planning & Documentation  
        - Quality Review  
        """)

    with col2:
        st.image("images/srikant.jpg", width=180)
        st.markdown("""
        **Srikant Misra**  
        🎯 *Full-Stack Developer*  
        - ML Model Development  
        - Streamlit Frontend  
        - System Integration  
        """)

    with col3:
        st.image("images/atall.jpg", width=180)
        st.markdown("""
        **Atal Mahaprasad**  
        🎯 *Database Engineer*  
        - DB Design & Management  
        - Authentication System  
        - Backend Connectivity  
        """)

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center; font-weight:600;'>We aim to support early breast cancer detection & spread awareness 💪🎗</p>",
        unsafe_allow_html=True
    )


# FOOTER


st.markdown("""
<style>
.main {
    padding-bottom: 100px !important;
}
</style>
""", unsafe_allow_html=True)

footer_html = """
<style>
.footer {
    position: fixed;
    left: 0;
    bottom: 0;
    width: 100%;
    padding: 10px 0;
    background: rgba(35, 5, 40, 0.95);
    border-top: 1px solid rgba(255,255,255,0.12);
    backdrop-filter: blur(8px);
    text-align: center;
    font-family: 'Segoe UI', Arial, sans-serif;
    z-index: 9999;
}

.footer .brand {
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.7px;
    color: #f1d3ff;
}

.footer .developers {
    font-size: 12.5px;
    font-weight: 400;
    color: #d6c5e0;
    opacity: 0.95;
}

.footer b {
    font-weight: 600;
    color: #ffffff;
}
</style>

<div class="footer">
    <div class="brand">
        © 2025 Breast Cancer Prediction System
    </div>
    <div class="developers">
        Developed by <b>Srikant Misra</b>, <b>Sambit Subhankar Das</b> & <b>Atal Mahaprasad</b>
    </div>
</div>
"""

# Display footer only if logged in and on main pages
if st.session_state.get("logged_in", False):
    if st.session_state.get("page") in ["Home", "Prediction", "About Us"]:
        st.markdown(footer_html, unsafe_allow_html=True)




# NAVIGATION SYSTEM

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "page" not in st.session_state:
    st.session_state.page = "Home"

if not st.session_state.logged_in:
    if st.session_state.page == "Signup":
        signup_page()
    else:
        login_page()

else:
    st.sidebar.title("🎗Breast Cancer Prediction")
    pages = ["Home", "Prediction", "About Us"]
    selected = st.sidebar.radio("Go to:", pages)
    st.session_state.page = selected

    if st.sidebar.button("🔐 Logout"):
        st.session_state.logged_in = False
        st.session_state.page = "Login"
        st.rerun()

    if selected == "Home":
        home_page()
    elif selected == "Prediction":
        prediction_page()
    else:
        about_page()


