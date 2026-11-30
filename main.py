from typing import Optional
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
from models import EpiModel, UsuarioModel
from schemas import Epi, EpiCreate, UsuarioCreate, UsuarioOut, Token
from auth import gerar_hash, verificar_senha, criar_token, usuario_atual

app = FastAPI(
    title="API de Controle de EPIs",
    description="Controle de estoque de EPIs com SQLite e login JWT.",
    version="1.0.0",
)


@app.get("/", tags=["Raiz"], summary="Verifica se a API está no ar")
def raiz():
    """Retorna uma mensagem simples para testar o servidor."""
    return {"mensagem": "API de EPIs no ar!"}


# usuarios e login

@app.post(
    "/usuarios",
    response_model=UsuarioOut,
    status_code=201,
    tags=["Auth"],
    summary="Cadastra um usuário",
    responses={400: {"description": "E-mail já cadastrado"}},
)
def criar_usuario(dados: UsuarioCreate, db: Session = Depends(get_db)):
    """Cria um usuário com e-mail e senha. A senha é salva com hash."""
    existe = db.query(UsuarioModel).filter(UsuarioModel.email == dados.email).first()
    if existe:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")

    novo = UsuarioModel(email=dados.email, senha_hash=gerar_hash(dados.senha))
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return novo


@app.post(
    "/login",
    response_model=Token,
    tags=["Auth"],
    summary="Faz login e devolve o token",
    responses={401: {"description": "E-mail ou senha incorretos"}},
)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Recebe e-mail (no campo username) e senha e devolve um token JWT."""
    usuario = db.query(UsuarioModel).filter(UsuarioModel.email == form.username).first()
    if usuario is None or not verificar_senha(form.password, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")

    token = criar_token(usuario.email)
    return {"access_token": token, "token_type": "bearer"}


# epis: GET publico

@app.get(
    "/epis",
    response_model=list[Epi],
    tags=["EPIs"],
    summary="Lista os EPIs",
)
def listar_epis(estoque_baixo: Optional[bool] = None, db: Session = Depends(get_db)):
    """Lista todos os EPIs. Use ?estoque_baixo=true para ver só os que estão no mínimo ou abaixo."""
    query = db.query(EpiModel)
    if estoque_baixo:
        query = query.filter(EpiModel.quantidade <= EpiModel.quantidade_minima)
    return query.all()


@app.get(
    "/epis/{epi_id}",
    response_model=Epi,
    tags=["EPIs"],
    summary="Busca um EPI pelo ID",
    responses={404: {"description": "EPI não encontrado"}},
)
def buscar_epi(epi_id: int, db: Session = Depends(get_db)):
    """Retorna um EPI pelo ID."""
    epi = db.query(EpiModel).filter(EpiModel.id == epi_id).first()
    if epi is None:
        raise HTTPException(status_code=404, detail="EPI não encontrado")
    return epi


# epis: POST, PUT e DELETE precisam de token

@app.post(
    "/epis",
    response_model=Epi,
    status_code=201,
    tags=["EPIs"],
    summary="Cadastra um EPI",
    responses={401: {"description": "Token ausente ou inválido"}},
)
def criar_epi(
    dados: EpiCreate,
    db: Session = Depends(get_db),
    usuario: UsuarioModel = Depends(usuario_atual),
):
    """Cadastra um EPI novo. Precisa de token."""
    novo = EpiModel(
        nome=dados.nome,
        tipo=dados.tipo,
        quantidade=dados.quantidade,
        quantidade_minima=dados.quantidade_minima,
    )
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return novo


@app.put(
    "/epis/{epi_id}",
    response_model=Epi,
    tags=["EPIs"],
    summary="Atualiza um EPI",
    responses={
        401: {"description": "Token ausente ou inválido"},
        404: {"description": "EPI não encontrado"},
    },
)
def atualizar_epi(
    epi_id: int,
    dados: EpiCreate,
    db: Session = Depends(get_db),
    usuario: UsuarioModel = Depends(usuario_atual),
):
    """Atualiza os dados de um EPI, como a quantidade em estoque. Precisa de token."""
    epi = db.query(EpiModel).filter(EpiModel.id == epi_id).first()
    if epi is None:
        raise HTTPException(status_code=404, detail="EPI não encontrado")

    epi.nome = dados.nome
    epi.tipo = dados.tipo
    epi.quantidade = dados.quantidade
    epi.quantidade_minima = dados.quantidade_minima

    db.commit()
    db.refresh(epi)
    return epi


@app.delete(
    "/epis/{epi_id}",
    status_code=204,
    tags=["EPIs"],
    summary="Remove um EPI",
    responses={
        401: {"description": "Token ausente ou inválido"},
        404: {"description": "EPI não encontrado"},
    },
)
def remover_epi(
    epi_id: int,
    db: Session = Depends(get_db),
    usuario: UsuarioModel = Depends(usuario_atual),
):
    """Apaga um EPI pelo ID. Precisa de token."""
    epi = db.query(EpiModel).filter(EpiModel.id == epi_id).first()
    if epi is None:
        raise HTTPException(status_code=404, detail="EPI não encontrado")

    db.delete(epi)
    db.commit()