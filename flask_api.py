from flask import Flask, request, jsonify
from send_mail import send_email
import mysql.connector
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'yourpassword',
    'database': 'mass_mail'
}

@app.route("/send-mails", methods=["POST"])
def send_mails():
    data = request.json
    subject = data.get("subject")
    message = data.get("message")
    recipients = data.get("recipients")

    if not subject or not message or not recipients:
        return jsonify({"error": "Missing data"}), 400

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    for recipient in recipients:
        try:
            send_email(recipient, subject, message)
            cursor.execute("INSERT INTO mail_log (email, status) VALUES (%s, %s)", (recipient, "sent"))
        except Exception as e:
            logging.error(f"Failed to send to {recipient}: {str(e)}")
            cursor.execute("INSERT INTO mail_log (email, status) VALUES (%s, %s)", (recipient, "failed"))

    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Mail job completed"}), 200

if __name__ == "__main__":
    app.run(port=5001)
