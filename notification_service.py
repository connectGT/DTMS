import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# --- CONFIGURATION ---
# Set to True: It will just PRINT the email to the console (Safe for Demo)
# Set to False: It will actually send real emails (Requires Gmail App Password)
SIMULATION_MODE = True 

# GMAIL CONFIG (Only needed if SIMULATION_MODE = False)
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password" 

# MAP BATCHES TO CR EMAILS
# Make sure these keys match the 'batch' names in your database!
CR_DIRECTORY = {
    'CSE-I-Sec-A': 'cr_cse1a@example.com',
    'CSE-I-Sec-B': 'cr_cse1b@example.com',
    'CSE-II-Sec-A': 'cr_cse2a@example.com',
    'CSE-II-Sec-B': 'cr_cse2b@example.com',
    'CSD-II-Sec-A': 'cr_csd2a@example.com',
    'CSD-II-Sec-B': 'cr_csd2b@example.com',
    'CSE-3rd-Year': 'cr_cse3@example.com',
}

def send_notification(faculty_name, subject, batch, old_day, old_time, new_day, new_time):
    """
    Sends an email alert to the Class Representative.
    """
    recipient_email = CR_DIRECTORY.get(batch, 'cr_generic@example.com')
    
    # 1. Prepare Email Content
    subject_line = f"📢 DTMS Alert: {subject} Rescheduled"
    body = f"""
    Dear Class Representative ({batch}),
    
    This is an automated alert from the DTMS Faculty Dashboard.
    
    The class '{subject}' by {faculty_name} has been rescheduled.
    
    ❌ PREVIOUS SLOT: {old_day} at {old_time}
    ✅ NEW SLOT:      {new_day} at {new_time}
    
    Please inform all students immediately.
    
    Regards,
    DTMS System
    """

    # 2. Send (or Simulate)
    try:
        if SIMULATION_MODE:
            print("\n" + "="*50)
            print(f"📧 [SIMULATION] Sending Email to: {recipient_email}")
            print(f"Subject: {subject_line}")
            print(f"Body: {body.strip()}")
            print("="*50 + "\n")
        else:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = recipient_email
            msg['Subject'] = subject_line
            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            server.quit()
            print(f"✅ Email sent to {recipient_email}")

    except Exception as e:
        print(f"❌ Email Failed: {e}")