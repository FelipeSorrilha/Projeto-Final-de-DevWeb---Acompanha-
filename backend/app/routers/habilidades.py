from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app import models
from app.database import get_session
from app.schemas.habilidade import Habilidade, HabilidadeCriar

router = APIRouter(prefix="/habilidades", tags=["Habilidades"])


@router.get("", response_model=list[Habilidade])
def listar_habilidades(session: Session = Depends(get_session)):
    return session.exec(select(models.Habilidade).order_by(models.Habilidade.id)).all()


@router.post("", response_model=Habilidade, status_code=status.HTTP_201_CREATED)
def criar_habilidade(dados: HabilidadeCriar, session: Session = Depends(get_session)):
    for existente in session.exec(select(models.Habilidade)).all():
        if (
            existente.descricao.casefold() == dados.descricao.casefold()
            and existente.componente.casefold() == dados.componente.casefold()
        ):
            raise HTTPException(status.HTTP_409_CONFLICT, "Essa habilidade já existe")
    habilidade = models.Habilidade(**dados.model_dump())
    session.add(habilidade)
    session.commit()
    session.refresh(habilidade)
    return habilidade