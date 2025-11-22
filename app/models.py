from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class TipoAtendimento(str, Enum):
    NORMAL = "N"
    PRIORITARIO = "P"

class Cliente(SQLModel, table=True):
    """
    Representa um cliente na fila de atendimento.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(max_length=20, index=True)
    tipo: TipoAtendimento
    posicao: int = Field(default=0)
    data_chegada: datetime = Field(default_factory=datetime.now)
    atendido: bool = Field(default=False)

    class Config:
        table_name = "clientes"