from sqlmodel import SQLModel, create_engine, Session
from dotenv import load_dotenv
import os

load_dotenv()

database_url = os.getenv("DATABASE_URL")

connect_args = {"check_same_thread": False} if "sqlite" in database_url else {}

engine = create_engine(database_url, connect_args=connect_args)

def get_session():
    """Dependência para injetar a sessão do banco de dados."""
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    """Cria as tabelas no banco de dados."""
    SQLModel.metadata.create_all(engine)