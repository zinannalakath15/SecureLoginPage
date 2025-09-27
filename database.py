from sqlalchemy import create_engine, Column, Integer, String, Boolean, TIMESTAMP, ForeignKey, Table, MetaData, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
from create_table import UserDetails, Session



def add_user(name, email, password):
    """Adds a new sample user to the database."""
    session = Session()
    try:
        hashed_password=generate_password_hash(password)
        user = UserDetails(full_name=name, email=email, password=hashed_password, email_verified=0)
        session.add(user)
        session.commit()
        print(f"user '{name}' added.")
    except Exception as e:
        session.rollback()
        print(f"❌ Error adding user: {e}")
    finally:
        session.close()

# add_user("zeee", "zezeee@example.com", "password")

def show_all_users():
    """Displays all users in the database."""
    session = Session()
    users = session.query(UserDetails).all()
    if users:
        print("\n📜 All users:")
        for user in users:
            print(f"ID: {user.user_id}, Name: {user.full_name}, Email: {user.email}")
    else:
        print("⚠ No users found.")
    session.close()

# show_all_users()    


def check_user_credentials(email,password):
    session=Session()
    try:
        user=session.query(UserDetails).filter_by(email=email).first()
        if user and check_password_hash(user.password,password):
            print(f"Credentials match for user{email}")
            return user
        else:
            print(f"credentials do not match for user {email} or user not found.")
            return None
    except Exception as e:
        print(f"error checking user credentials:{e}")
        return None
    finally:
        session.close()       


def check_email_exists(email):
    """
    Check if the email exists in the database
    Return true if email exists, otherwise false.
    """
    session = Session()
    try:
        user = session.query(UserDetails).filter_by(email=email).first()
        if user:
            print(f"Email {email} already exists")
            return True
        else:
            print(f"Email {email} does not exist")
            return False
    except IntegrityError as e:
        print("Integrity error", e)
    finally:
        session.close()

def activate_user_email(email):
    """
    Set email verifed = True for the user with the given email
    """
    session = Session()
    try:
        user = session.query(UserDetails).filter_by(email=email).first()
        if user:
            user.email_verified = 1
            session.commit()
            print(f"✅ Email verified for {email}")
        else:
            print(f"No user found with email {email}")
    except Exception as e:
        session.rollback()
        print(f"error updating email verification: {e}")
    finally:
        session.close()

def get_user_by_email(email):
    """Retrieve users data using email"""
    session = Session()
    try:
        user = session.query(UserDetails).filter_by(email=email).first()
        return user
    except Exception as e:
        print(f"Error Retrieving user: {e}")
        return None
    finally:
        session.close()