from sqlalchemy import create_engine, Column, Integer, String, Boolean, TIMESTAMP, ForeignKey, Table, MetaData, inspect
from sqlalchemy.orm import sessionmaker, declarative_base

# =============================
# Flask App + Database Config
# =============================

DB_USERNAME = "flask"
DB_PASSWORD = "flaskpassword"
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "mydatabase"

DATABASE_URL = f"mysql+pymysql://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL, echo=False)
Base = declarative_base()

# =============================
# Table Schema
# =============================
class UserDetails(Base):
    __tablename__ = 'userdetails'
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)

# =============================
# Functions
# =============================
# Drop Table Function
# =============================

# ...existing code...

Session = sessionmaker(bind=engine)

def create_table():
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()

    if 'userdetails' in existing_tables:
        print("Table 'userdetails' already exists")
    else:
        Base.metadata.tables['userdetails'].create(bind=engine)
        print("Table 'userdetails' created!")
# create_table()
