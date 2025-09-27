from flask_mail import Mail, Message
from flask import Flask
import pyotp
import os
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
# Mailtrap configuration for testing
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
mail = Mail(app)
# ================================
# Utility Functions
# ================================
def send_email(user_email, otp):
    """Sends an OTP email to the user."""
    try:
        msg = Message('OTP Verification for Keeo Wellness',
                      sender='zinannalakath15@gmail.com',
                      recipients=[user_email])
        msg.body = f"Your One-Time Password is: {otp}. It is valid for 5 minutes."
        mail.send(msg)
        print("Email Sent!")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

# if __name__ == "__main__":
#     with app.app_context():
#         send_email("zinannalakath15@gmail.com", "123456")