from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL de la base de datos (ejemplo con SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql.app.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}  # "False" con F mayúscula
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)  # "SessionLocal" con S mayúscula

Base = declarative_base()  # "Base" con B mayúscula