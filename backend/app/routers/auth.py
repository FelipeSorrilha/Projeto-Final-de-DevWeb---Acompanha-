from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app import models
from app.auth.dependencias import professor_atual
from app.auth.senhas import gerar_hash, verificar_senha
from app.auth.tokens import criar_token
from app.database import get_session
from app.schemas.auth import CadastroProfessor, LoginEntrada, Professor, Token

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=Token)
def login(dados: LoginEntrada, session: Session = Depends(get_session)):
    email = dados.email.strip().lower()
    professor = session.exec(
        select(models.Professor).where(models.Professor.email == email)
    ).first()
    if professor is None or not verificar_senha(dados.senha, professor.senha_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "E-mail ou senha incorretos")
    return Token(access_token=criar_token(professor.id))


@router.post("/registro", response_model=Token, status_code=status.HTTP_201_CREATED)
def criar_conta(dados: CadastroProfessor, session: Session = Depends(get_session)):
    professor = models.Professor(
        nome=dados.nome.strip(),
        email=dados.email.strip().lower(),
        senha_hash=gerar_hash(dados.senha),
    )
    session.add(professor)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Já existe uma conta com esse e-mail")
    session.refresh(professor)
    return Token(access_token=criar_token(professor.id))


@router.get("/eu", response_model=Professor)
def quem_sou_eu(professor: models.Professor = Depends(professor_atual)):
    return professor