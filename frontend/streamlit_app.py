import streamlit as st
import requests
import datetime
import pandas as pd

#Session state buttons
if "show_logs" not in st.session_state:
    st.session_state.show_logs = False
if "show_analytics" not in st.session_state:
    st.session_state.show_analytics = False

# --------------------
# Streamlit UI
# --------------------

st.title("📧 Spam Detection App")

#For admin mode
st.sidebar.title("🔐 Mode")
is_admin = st.sidebar.checkbox("Admin Mode")
ADMIN_KEY = st.sidebar.text_input(
    "Admin Key",
    type="password"
) if is_admin else None

#For user mode
if not is_admin:
    USER_ID = st.text_input("Enter your User ID", value="user_001")
    message = st.text_area("Enter your message:")
    threshold = st.slider(
        "Spam Sensitivity (lower = more spam detection)",
        min_value=0.1,
        max_value=0.9,
        value=0.5,
        step=0.05
    )
    if st.button("Check Message"):
        if message.strip() == "":
            st.warning("Please enter a message")
        else:
            try:
                payload = {
                    "message": message,
                    "threshold": threshold,
                    "user_id":  USER_ID
                }
                response = requests.post(
                    "http://127.0.0.1:5000/predict",
                    json=payload
                )
                result = response.json()
                prediction = result["prediction"]
                if prediction == "spam":
                    st.error("🚨 SPAM")
                else:
                    st.success("✅ HAM")
                st.caption(f"Confidence: {result['confidence']}")    

            except Exception as e:
                st.error(f"Error: {e}")
    #Session state button activity
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Show Prediction Logs"):
            st.session_state.show_logs = True
    with col2:
        if st.button("Show Analytics"):
            st.session_state.show_analytics = True
    #Show prediction logs for user
    if st.session_state.show_logs:
        st.subheader("📊 Prediction Logs")
        try:
            logs_response = requests.get(f"http://127.0.0.1:5000/logs/{USER_ID}")
            if logs_response.status_code == 200:
                logs = logs_response.json()
                if len(logs) == 0:
                    st.info("No logs yet")
                else:
                    df = pd.DataFrame(logs)
                    st.dataframe(df)
            else:
                st.error("Failed to fetch logs from Flask")
        except Exception as e:
            st.error(f"Could not connect to Flask: {e}")
    #Show analytics for user
    if st.session_state.show_analytics:
        st.subheader("📈 Analytics")
        # --- Time range UI ---
        st.markdown("### ⏱️ Time Range Filter")
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input(
                "Start date",
                value=datetime.date.today()
            )
        with col2:
            end_date = st.date_input(
                "End date",
                value=datetime.date.today()
            )
        start_datetime = f"{start_date} 00:00:00"
        end_datetime   = f"{end_date} 23:59:59"
        try:
            response = requests.get(
                f"http://127.0.0.1:5000/analytics/{USER_ID}",
                params={
                    "start_time": start_datetime,
                    "end_time": end_datetime
                }
            )
            data = response.json()
            # --- Spam vs Ham ---
            st.markdown("### 📨 Spam vs Ham Prediction Count")
            spam_ham = data.get("spam_ham", {})
            df_counts = pd.DataFrame(
                spam_ham.items(),
                columns=["Prediction", "Count"]
            )
            if not df_counts.empty:
                st.bar_chart(df_counts.set_index("Prediction"))
            else:
                st.info("No data in selected time range")
            # --- Confidence distribution ---
            st.markdown("### 📊 Model Confidence Distribution")
            confidences = data.get("confidences", [])
            if confidences:
                df_conf = pd.DataFrame(confidences, columns=["Confidence"])
                st.line_chart(df_conf)
            else:
                st.info("No confidence data")
            # --- Time-based trend ---
            st.markdown("### 📆 Predictions Over Time")
            time_series = data.get("time_series", {})
            if time_series:
                df_time = pd.DataFrame(
                    time_series.items(),
                    columns=["Date", "Predictions"]
                )
                df_time["Date"] = pd.to_datetime(df_time["Date"])
                df_time = df_time.sort_values("Date")
                st.line_chart(df_time.set_index("Date"))
            else:
                st.info("No predictions in this time range")

        except Exception as e:
            st.error(f"Failed to load analytics: {e}")

#Prediction logs for admin
if is_admin and ADMIN_KEY.strip():
    st.subheader("🛡️ Admin Dashboard")
    if st.button("Load All Logs"):
        try:
            headers = {
                "X-Admin-Key": ADMIN_KEY
            }
            res = requests.get(
                "http://127.0.0.1:5000/admin/logs",
                headers=headers
            )
            if res.status_code != 200:
                st.error("Unauthorized admin access")
                st.stop()
            logs = res.json()
            if len(logs) == 0:
                st.info("No logs yet")    
            df = pd.DataFrame(res.json())
            st.dataframe(df)

        except Exception as e:
            st.error(e)

#Global Analytics for admin
if is_admin and ADMIN_KEY.strip():
    if st.button("Load Global Analytics"):
        try:
            headers = {
                "X-Admin-Key": ADMIN_KEY
            }
            res = requests.get(
                "http://127.0.0.1:5000/admin/analytics",
                headers=headers
            )
            if res.status_code != 200:
                st.error("Unauthorized admin access")
                st.stop()
            data = res.json()

            # Spam vs Ham
            st.markdown("### 📨 Global Spam vs Ham")
            df1 = pd.DataFrame(
                data["spam_ham"],
                columns=["Prediction", "Count"]
            )
            st.bar_chart(df1.set_index("Prediction"))
            # Confidence
            st.markdown("### 📊 Confidence Distribution")
            df2 = pd.DataFrame(
                data["confidences"],
                columns=["Confidence"]
            )
            st.line_chart(df2)
            # Time trend
            st.markdown("### ⏱️ Predictions Over Time")
            df3 = pd.DataFrame(
                data["time_trend"],
                columns=["Date", "Count"]
            )
            df3["Date"] = pd.to_datetime(df3["Date"])
            st.line_chart(df3.set_index("Date"))

        except Exception as e:
            st.error(e)