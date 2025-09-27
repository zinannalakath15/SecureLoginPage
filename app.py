import os
from flask import Flask, flash, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Email, EqualTo
from flask_wtf.csrf import CSRFProtect
from flask_wtf import FlaskForm
from database import check_email_exists,add_user,activate_user_email,get_user_by_email,check_user_credentials
from create_table import UserDetails, Session
import os
import pyotp

app = Flask(__name__)
app.secret_key = "SuperSecretKey"
# Form Validators
class RegistrationForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm = PasswordField('Confirm', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])     


#=================
# SMTP Setup
# ===================
mail = Mail()
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
mail = Mail(app)

def send_email(user_email, otp):
    """Sends an OTP email to the user."""
    try:
        msg = Message('OTP Verification for Keeo Wellness',
                      sender='zinannalakath15@gmail.com',
                      recipients=[user_email])
        msg.body = f"Your One-Time Password is: {otp}. It is valid for 5 minutes."
        with app.app_context():
         mail.send(msg)
        print("Email Sent!")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

# ================================
# Routes
# ================================
# Index.html
@app.route('/')
def index():
    return render_template('index.html')


# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if request.method == 'POST':
        name = form.full_name.data
        email = form.email.data.strip().lower()
        password = form.password.data
        confirm_password = form.confirm.data

        if not all([name, email, password, confirm_password]):
            flash("All fields are required!", "danger")
            return redirect(url_for('register'))

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for('register'))

        if not form.validate_on_submit():
            flash("Form validation failed.", "danger")
            return redirect(url_for('register'))

        if check_email_exists(email):
            flash("Email already registered. Please log in.", "danger")
            return redirect(url_for('login'))

        try:
            session['user_email'] = email
            add_user(name, email, password)
            flash("Registration successful! verify your account.", "success")
            return redirect(url_for('verification'))
        except Exception as e:
            print("Exception: ", e)
            flash("Registration failed due to a database error. Please try again.", "danger")
            return redirect(url_for('register'))
    
    return render_template('register.html', form=form)



@app.route('/verification', methods=['GET', 'POST'])
def verification():
    email = session.get('user_email')
    if not email:
        flash('register first.', 'warning')
        return redirect(url_for('register'))

    if request.method == 'GET':
        # Generate OTP secret and store in session
        secret = pyotp.random_base32()
        session['otp_secret'] = secret
        totp = pyotp.TOTP(secret, interval=120)
        current_otp = totp.now()
        with app.app_context():
            send_email(email, current_otp)
        return render_template('verification.html', email=email)

    if request.method == 'POST':
        otp_entered = request.form.get('otp')
        user = get_user_by_email(email)
        secret = session.get('otp_secret')
        if not user or not secret:
            flash('Please verify in again.', 'danger')
            return redirect(url_for('login'))
        totp = pyotp.TOTP(secret, interval=120)
        if totp.verify(otp_entered):
            activate_user_email(email)
            session['name'] = user.full_name
            session['email'] = user.email
            flash('Account verified successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid or expired OTP. Please try again.', 'danger')
            return redirect(url_for('verification'))

    return render_template('verification.html', email=email)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if request.method == 'POST':
        email = request.form.get('email').strip().lower()
        password = request.form.get('password')

      
        # check if password and email exists or not
        if not email or not password:
            flash('Email and Password is required!')
            return render_template('login.html')
        
        user_match=check_user_credentials( email , password )
        
        if user_match:
            if user_match.email_verified==1:
                session['full_name']=user_match.full_name
                session['user_email']=user_match.email
                return redirect(url_for('dashboard'))
                
            else:
                session["pending_verification_email"]=user_match.email
                flash('Please verify your email address before logging in.','danger')
                return redirect(url_for('verification'))
       
        else:
            flash('Invalid email or password.', 'danger')
            return render_template('login.html',form=form)
  
    return render_template('login.html', form=form)

@app.route('/dashboard', methods=['GET'])
def dashboard():
    user_email = session.get('user_email')
    # Redirect non-logged in users to login
    if not user_email:
        return redirect(url_for('login'))

    user = get_user_by_email(user_email)
    if not user:
        # This case should ideally not happen if the user_email in session is valid
        flash('User not found.', 'danger')
        return redirect(url_for('login'))

    return render_template('dashboard.html', user=user)


# @app.route('/dashboard')
# def dashboard():
#     if not session.get('full_name') or not session.get('email'):
#         flash('Please log in to access the dashboard.', 'warning')
#         return redirect(url_for('login'))
    
#     user = user.query.filter_by(email=session['user_email']).first()
#     if not user or not user.activate_user_email:
#         session.clear()
#         flash('Please verify your account to access the dashboard.', 'warning')
#         return redirect(url_for('login'))
    
#     return render_template('dashboard.html', user=user)

@app.route('/logout', methods=['GET'])
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-Content-Type-Options'] = 'nosniff'  
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

if __name__ == '__main__':
    app.run(debug=True)