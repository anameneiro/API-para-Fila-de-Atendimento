from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select, col
from typing import List
from datetime import datetime
from app.database import get_session
from app.models import Cliente, TipoAtendimento
from app.schemas import ClienteCreate, ClienteResponse

router = APIRouter(prefix="/fila", tags=["Fila"])

@router.get("/", response_model=List[ClienteResponse])
def listar_fila(session: Session = Depends(get_session)):
    """
    Retorna a lista de clientes não atendidos ordenados pela posição.
    """
    query = select(Cliente).where(Cliente.atendido == False).order_by(Cliente.posicao)
    resultados = session.exec(query).all()
    return resultados

@router.get("/{id}", response_model=ClienteResponse)
def obter_cliente(id: int, session: Session = Depends(get_session)):
    """
    Retorna os dados de um cliente específico pela sua posição atual ou ID.
    """
    cliente = session.get(Cliente, id)
    
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cliente com ID {id} não encontrado na fila."
        )
    
    return cliente

@router.post("/", response_model=ClienteResponse, status_code=status.HTTP_201_CREATED)
def entrar_na_fila(cliente_in: ClienteCreate, session: Session = Depends(get_session)):
    """
    Adiciona um cliente à fila.
    Lógica de Prioridade:
    - Se for 'N': Entra no final da fila geral.
    - Se for 'P': Entra após o último 'P', mas antes dos 'N', empurrando os 'N' para trás.
    """
    
    # Busca todos não atendidos ordenados
    fila_atual = session.exec(select(Cliente).where(Cliente.atendido == False).order_by(Cliente.posicao)).all()
    
    nova_posicao = 1
    
    if not fila_atual:
        nova_posicao = 1
    else:
        if cliente_in.tipo == TipoAtendimento.NORMAL:
            # Normal vai para o final de todos que estão na fila
            ultimo = fila_atual[-1]
            nova_posicao = ultimo.posicao + 1
        else:
            # É Prioritário, encontra a posição do último prioritário para inserir depois dele
            ultima_posicao_prioridade = 0
            for c in fila_atual:
                if c.tipo == TipoAtendimento.PRIORITARIO:
                    ultima_posicao_prioridade = c.posicao
            
            nova_posicao = ultima_posicao_prioridade + 1
            
            # Leva todos que estão desta posição para frente (+1), garantindo que o prioritário fure a fila dos normais, mas respeite a ordem de chegada dos prioritários
            clientes_para_mover = session.exec(
                select(Cliente).where(Cliente.atendido == False, Cliente.posicao >= nova_posicao)
            ).all()
            
            for c in clientes_para_mover:
                c.posicao += 1
                session.add(c)

    novo_cliente = Cliente(
        nome=cliente_in.nome,
        tipo=cliente_in.tipo,
        posicao=nova_posicao,
        data_chegada=datetime.now(),
        atendido=False
    )

    session.add(novo_cliente)
    session.commit()
    session.refresh(novo_cliente)
    return novo_cliente

@router.put("/", status_code=status.HTTP_200_OK)
def andar_fila(session: Session = Depends(get_session)):
    """
    Atualiza a fila:
    - Cliente na posição 1 vira atendido (posicao 0, atendido=True).
    - Todos os outros diminuem 1 na posição.
    """
    # Pega todos não atendidos ordenados
    clientes = session.exec(select(Cliente).where(Cliente.atendido == False).order_by(Cliente.posicao)).all()

    if not clientes:
        return {"message": "Fila vazia, nada para atualizar."}

    for cliente in clientes:
        if cliente.posicao == 1:
            cliente.atendido = True
            cliente.posicao = 0
        elif cliente.posicao > 1:
            cliente.posicao -= 1
        
        session.add(cliente)
    
    session.commit()
    return {"message": "Fila atualizada com sucesso."}

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def remover_cliente(id: int, session: Session = Depends(get_session)):
    """
    Remove um cliente e reajusta a posição de quem estava atrás dele.
    """
    cliente_removido = session.get(Cliente, id)
    
    if not cliente_removido:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    posicao_removida = cliente_removido.posicao
    e_atendido = cliente_removido.atendido

    session.delete(cliente_removido)
    
    # Se ele ainda estava na fila, precisamos ajustar os outros
    if not e_atendido and posicao_removida > 0:
        clientes_atras = session.exec(
            select(Cliente).where(Cliente.atendido == False, Cliente.posicao > posicao_removida)
        ).all()
        
        for c in clientes_atras:
            c.posicao -= 1
            session.add(c)

    session.commit()
    return {"message": f"Cliente {id} removido e fila reajustada."}