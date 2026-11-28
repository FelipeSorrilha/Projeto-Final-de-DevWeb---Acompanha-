from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app import models
from app.auth.dependencias import professor_atual
from app.database import get_session
from app.routers.acesso import aluno_do_professor, registro_do_professor
from app.schemas.registro import Registro, RegistroAtualizar, RegistroCriar

router = APIRouter(prefix="/registros", tags=["Registros"])


def _habilidade_existe(session: Session, habilidade_id: int) -> None:
    if session.get(models.Habilidade, habilidade_id) is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, f"Habilidade {habilidade_id} não encontrada"
        )


@router.get("", response_model=list[Registro])
def listar_registros(
    aluno_id: int | None = Query(default=None, alias="alunoId"),
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    consulta = (
        select(models.Registro)
        .join(models.Aluno, models.Registro.aluno_id == models.Aluno.id)
        .join(models.Turma, models.Aluno.turma_id == models.Turma.id)
        .where(models.Turma.professor_id == professor.id)
    )
    if aluno_id is not None:
        consulta = consulta.where(models.Registro.aluno_id == aluno_id)
    return session.exec(consulta.order_by(models.Registro.id)).all()


@router.post("", response_model=list[Registro], status_code=status.HTTP_201_CREATED)
def criar_registros(
    lista: list[RegistroCriar],
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    """Cria um ou vários registros de uma vez (o registro em massa da turma)."""
    for item in lista:
        aluno_do_professor(session, item.aluno_id, professor)
        _habilidade_existe(session, item.habilidade_id)

    novos = [models.Registro(**item.model_dump()) for item in lista]
    session.add_all(novos)
    session.commit()  # tudo ou nada: se algo falhar, nenhum registro é salvo
    for registro in novos:
        session.refresh(registro)
    return novos


@router.put("/{registro_id}", response_model=Registro)
def editar_registro(
    registro_id: int,
    dados: RegistroAtualizar,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    registro = registro_do_professor(session, registro_id, professor)
    mudancas = dados.model_dump(exclude_unset=True)
    if mudancas.get("habilidade_id") is not None:
        _habilidade_existe(session, mudancas["habilidade_id"])
    for campo, valor in mudancas.items():
        if valor is not None:
            setattr(registro, campo, valor)
    session.add(registro)
    session.commit()
    session.refresh(registro)
    return registro


@router.delete("/{registro_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_registro(
    registro_id: int,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    registro = registro_do_professor(session, registro_id, professor)
    session.delete(registro)
    session.commit()