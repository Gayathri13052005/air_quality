import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import folium
from sklearn.linear_model import LinearRegression
from alert import send_email

import base64

def get_base64(file_path):
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# ---------------- CONFIG ----------------
st.set_page_config(layout="wide")

# ---------------- SESSION ----------------
if "page" not in st.session_state:
    st.session_state.page = "dashboard"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------- STYLE ----------------
st.markdown("""
<style>
body {
    background-color: #0E1117;
}
h1 {
    font-size: 50px !important;
    text-align: center !important;
    color: #00C9A7 !important;
    font-weight: 700 !important;
}
.card {
    background: linear-gradient(135deg, #1E222A, #2C303A);
    padding:20px;
    border-radius:12px;
    text-align:center;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
}
</style>
""", unsafe_allow_html=True)
def login_page():

    # ---- LOAD IMAGE ----
    bg_image = get_base64("bg.jpg")

    # ---- STYLE ----
    st.markdown(f"""
    <style>
    .stApp {{
        background-image: url("data:image/jpg;base64,{bg_image}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    .login-box {{
        background: rgba(30, 34, 42, 0.85);
        padding: 35px;
        border-radius: 12px;
        border: 1px solid rgba(255,255,255,0.1);
        box-shadow: 0 6px 20px rgba(0,0,0,0.6);
    }}

    .title {{
        text-align: center;
        font-size: 24px;
        color: #00C9A7;
        margin-bottom: 20px;
        font-weight: 600;
    }}
    </style>
    """, unsafe_allow_html=True)

    # ---- LAYOUT ----
    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:
        # st.markdown('<div class="login-box">', unsafe_allow_html=True)

        st.markdown('<div class="title">🔐 Admin Login</div>', unsafe_allow_html=True)

        # ---- LOGIN FORM ----
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            login = st.form_submit_button("Login")

            if login:
                if username == "admin" and password == "1234":
                    st.session_state.logged_in = True
                    st.session_state.page = "dashboard"
                    st.success("Login successful")
                else:
                    st.error("Invalid credentials")

        # ---- FORGOT PASSWORD ----
        with st.expander("Forgot Password?"):
            st.write("📧 Contact admin at: admin@airquality.com")

        # ---- BACK BUTTON ----
        if st.button("⬅ Back", key="back_btn"):
            st.session_state.page = "dashboard"

        st.markdown('</div>', unsafe_allow_html=True)

# # ---------------- LOGIN PAGE ----------------
# def login_page():

#     st.markdown("""
#     <style>
#     # .stApp {
#     #     background: linear-gradient(135deg, #0E1117, #1E222A);
#     # }
#     bg_image = get_base64("bg.jpeg")

# st.markdown(f"""
# <style>
# .stApp {{
#     background-image: url("data:image/jpeg;base64,{bg_image}");
#     background-size: cover;
#     background-position: center;
#     background-repeat: no-repeat;
#     background-attachment: fixed;
# }}
# </style>
# """, unsafe_allow_html=True)
#     .login-box {
#         background: #1E222A;
#         padding: 35px;
#         border-radius: 12px;
#         border: 1px solid #2C303A;
#         box-shadow: 0 6px 20px rgba(0,0,0,0.6);
#     }
#     .title {
#         text-align: center;
#         font-size: 24px;
#         color: #00C9A7;
#         margin-bottom: 20px;
#         font-weight: 600;
#     }
#     </style>
#     """, unsafe_allow_html=True)

#     col1, col2, col3 = st.columns([1, 1.2, 1])

#     with col2:
#         # st.markdown('<div class="login-box">', unsafe_allow_html=True)
#         st.markdown('<div class="title">🔐 Admin Login</div>', unsafe_allow_html=True)

#         # ---- LOGIN FORM ----
#         with st.form("login_form"):
#             username = st.text_input("Username")
#             password = st.text_input("Password", type="password")

#             login = st.form_submit_button("Login")

#             if login:
#                 if username == "admin" and password == "1234":
#                     st.session_state.logged_in = True
#                     st.session_state.page = "dashboard"
#                     st.success("Login successful")
#                 else:
#                     st.error("Invalid credentials")

#         # ---- FORGOT PASSWORD ----
#         with st.expander("Forgot Password?"):
#             st.write("📧 Contact admin at: admin@airquality.com")

#         # ---- BACK BUTTON ----
#         if st.button("⬅ Back", key="back_btn"):
#             st.session_state.page = "dashboard"

#         st.markdown('</div>', unsafe_allow_html=True)

# ---------------- DASHBOARD ----------------
def dashboard():

    st.markdown("<h1>🌍 Smart Air Quality Dashboard</h1>", unsafe_allow_html=True)

    def get_status(pm):
        if pm <= 50:
            return "Good"
        elif pm <= 100:
            return "Moderate"
        else:
            return "Poor"

    def card(title, value):
        st.markdown(f"""
        <div class="card">
            <h4 style="color:#aaa;">{title}</h4>
            <h2 style="color:#00C9A7;">{value}</h2>
        </div>
        """, unsafe_allow_html=True)

    # ---- DATA ----
    df = pd.read_csv("air_quality_clean.csv")
    df.columns = df.columns.str.strip().str.lower()
    df["datetime"] = pd.to_datetime(df["datetime"], dayfirst=True)

    # ---- SIDEBAR ----
    st.sidebar.header("🔍 Filter")
    city = st.sidebar.selectbox("Select City", df["city"].unique())

    if st.session_state.logged_in:
        st.sidebar.success("👨‍💼 Admin Mode")
        if st.sidebar.button("Logout"):
            st.session_state.logged_in = False
    else:
        st.sidebar.info("👀 Guest Mode")
        if st.sidebar.button("🔐 Admin Login"):
            st.session_state.page = "login"

    # ---- FILTER ----
    filtered = df[df["city"] == city]

    # ---- EMAIL MAP ----
    city_emails = {
        "Bangalore": ["akshayaamaniakshayaamani@gmail.com"],
        "Trivandrum": ["s.kanchana001@gmail.com"],
        "Chennai": ["arthithandavarayan@gmail.com"],
        "Madurai": ["gayathri.infinity13@gmail.com"],
        "Coimbatore": ["gaya3rao.be@gmail.com"]
    }

    # ---- TABS ----
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Overview",
        "📊 Pollution Source",
        "🗺️ Map",
        "🔮 Prediction"
    ])

    # ===== TAB 1 =====
    with tab1:
        st.subheader("📊 Key Metrics")

        avg_pm = filtered["pm2.5"].mean()
        max_pm = filtered["pm2.5"].max()

        col1, col2 = st.columns(2)
        with col1:
            card("Average PM2.5", round(avg_pm, 2))
        with col2:
            card("Max PM2.5", round(max_pm, 2))

        st.markdown("---")

        latest = filtered.sort_values("datetime").iloc[-1]
        today_pm = latest["pm2.5"]

        col1, col2 = st.columns(2)
        with col1:
            card("Today PM2.5", round(today_pm, 2))
        with col2:
            card("Status", get_status(today_pm))

    # ===== TAB 2 =====
    with tab2:
        st.subheader("📊 Pollution Source Analysis")

        source = filtered["pollution_source"].value_counts()

        fig, ax = plt.subplots(figsize=(3,3))
        ax.pie(source, labels=source.index, autopct='%1.1f%%')
        ax.set_facecolor("#0E1117")

        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            st.pyplot(fig)

    # ===== TAB 3 =====
    with tab3:
        st.subheader("🗺️ City Pollution Map")

        m = folium.Map(
            location=[filtered["latitude"].mean(), filtered["longitude"].mean()],
            zoom_start=10
        )

        for i in range(len(filtered)):
            pm = filtered.iloc[i]["pm2.5"]
            color = "green" if pm <= 50 else "orange" if pm <= 100 else "red"

            folium.CircleMarker(
                location=[filtered.iloc[i]["latitude"], filtered.iloc[i]["longitude"]],
                radius=8,
                color=color,
                fill=True,
                popup=f"PM2.5: {pm}"
            ).add_to(m)

        st.components.v1.html(m._repr_html_(), height=500)

    # ===== TAB 4 =====
    with tab4:
        st.subheader("📈 Tomorrow Air Quality Prediction")

        filtered = filtered.sort_values("datetime")
        filtered["time_index"] = filtered["datetime"].map(pd.Timestamp.timestamp)

        X = filtered[["time_index", "temperature", "humidity", "wind_speed"]]
        y = filtered["pm2.5"]

        model = LinearRegression()
        model.fit(X, y)

        future_time = filtered["time_index"].iloc[-1] + 86400

        future_data = [[
            future_time,
            filtered["temperature"].mean(),
            filtered["humidity"].mean(),
            filtered["wind_speed"].mean()
        ]]

        prediction = model.predict(pd.DataFrame(future_data, columns=X.columns))[0]

        col1, col2 = st.columns(2)
        with col1:
            card("Predicted PM2.5", round(prediction, 2))
        with col2:
            card("Expected Status", get_status(prediction))

        st.markdown("---")

        if prediction > 100:
            st.error("High Pollution Expected")

            send_btn = st.button("📧 Send Alert Email")

            if send_btn:
                if st.session_state.get("logged_in", False):

                    receivers = city_emails.get(city.strip(), [])

                    if not receivers:
                        st.warning("No email configured")
                    else:
                        success = send_email(round(prediction, 2), receivers)

                        if success:
                            st.success("Email sent successfully!")
                        else:
                            st.error("Failed to send email")
                else:
                    st.warning("🔐 Login required to send alert")

        elif prediction > 50:
            st.warning("Moderate Pollution")
        else:
            st.success("Safe Air Quality")

# ---------------- RUN ----------------
if st.session_state.page == "login":
    login_page()
else:
    dashboard()