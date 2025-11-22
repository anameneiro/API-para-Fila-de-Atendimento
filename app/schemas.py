from pydantic import BaseModel, Field, validator
from datetime import datetime
from app.models import TipoAtendimento

class ClienteCreate(BaseModel):
    """Schema para receber dados de criação de cliente."""
    nome: str = Field(..., max_length=20, description="Nome do cliente (maximo 20 caracteres)")
    tipo: TipoAtendimento = Field(..., description="Tipo de atendimento: 'N' ou 'P'")

    @validator('nome')
    def nome_nao_vazio(cls, v):
        if not v or not v.strip():
            raise ValueError('O nome não pode estar vazio')
        return v

class ClienteResponse(BaseModel):
    """Schema para retorno de dados do cliente."""
    id: int
    posicao: int
    nome: str
    tipo: TipoAtendimento
    data_chegada: datetime
    atendido: bool

    class Config:
        from_attributes = True