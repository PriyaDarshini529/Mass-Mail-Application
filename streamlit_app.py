import streamlit as st
import pandas as pd
import requests
import mysql.connector
import matplotlib.pyplot as plt

st.set_page_config(page_title="📧 Mass Mail App")

st.title("📧 Mass Mailer via Gmail API")

subject = st.text_input("Subject")
message = st.text_area("Message (use {name} to personalize)")

file = st.file_uploader("Upload CSV with 'email' and optionally 'name'", type=["csv"])

if st.button("🚀 Send Emails"):
    if not all([subject, message, file]):
        st.warning("Please fill in all fields.")
    else:
        df = pd.read_csv(file)
        if "email" not in df.columns:
            st.error("CSV must have an 'email' column.")
        else:
            df["name"] = df.get("name", "Friend")
            for _, row in df.iterrows():
                payload = {
                    "subject": subject,
                    "message": message.replace("{name}", row["name"]),
                    "recipients": [row["email"]]
                }
                response = requests.post("http://localhost:5001/send-mails", json=payload)
                if response.status_code == 200:
                    st.success(f"Sent to {row['email']}")
                else:
                    st.error(f"Failed to send to {row['email']}")

# ==== Analytics ====
st.subheader("📈 Email Campaign Statistics")

def load_email_logs():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="yourpassword",
        database="mass_mail"
    )
    query = "SELECT email, status, timestamp FROM mail_log"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

try:
    logs_df = load_email_logs()

    if not logs_df.empty:
        status_counts = logs_df['status'].value_counts()
        fig1, ax1 = plt.subplots()
        ax1.pie(status_counts, labels=status_counts.index, autopct='%1.1f%%', startangle=90, colors=['#28a745', '#dc3545'])
        ax1.axis('equal')
        st.pyplot(fig1)

        logs_df['date'] = pd.to_datetime(logs_df['timestamp']).dt.date
        daily_counts = logs_df.groupby(['date', 'status']).size().unstack(fill_value=0)

        fig2, ax2 = plt.subplots()
        daily_counts.plot(kind='bar', stacked=True, ax=ax2, color={'sent': '#28a745', 'failed': '#dc3545'})
        plt.xlabel("Date")
        plt.ylabel("Number of Emails")
        plt.title("Emails Sent per Day")
        st.pyplot(fig2)
    else:
        st.info("No email logs found.")
except Exception as e:
    st.error(f"Failed to load graphs: {e}")
