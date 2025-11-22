from fastapi import FastAPI
from app.database import create_db_and_tables
from app.routers import filas

app = FastAPI(
    title="API de Gerenciamento de Fila",
    description="API para totem de atendimento.",
    version="1.0.0"
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

app.include_router(filas.router)

@app.get("/")
def root():
    return {"message": "API de Fila Online. "}