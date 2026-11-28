from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app import models
from app.auth.dependencias import professor_atual
from app.database import get_session
from app.routers.acesso import aluno_do_professor, turma_do_professor
from app.routers.ia_erros import tratar_erros_ia
from app.schemas.aluno import Aluno, AlunoAtualizar, AlunoCriar
from app.schemas.sugestao import SugestaoIA
from app.services import ia
from app.services.registros import registros_atuais

router = APIRouter(prefix="/alunos", tags=["Alunos"])


@router.get("", response_model=list[Aluno])
def listar_alunos(
    turma_id: int | None = Query(default=None, alias="turmaId"),
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    consulta = (
        select(models.Aluno)
        .join(models.Turma, models.Aluno.turma_id == models.Turma.id)
        .where(models.Turma.professor_id == professor.id)
    )
    if turma_id is not None:
        consulta = consulta.where(models.Aluno.turma_id == turma_id)
    return session.exec(consulta.order_by(models.Aluno.id)).all()


@router.get("/{aluno_id}", response_model=Aluno)
def buscar_aluno(
    aluno_id: int,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    return aluno_do_professor(session, aluno_id, professor)


@router.post("", response_model=Aluno, status_code=status.HTTP_201_CREATED)
def criar_aluno(
    dados: AlunoCriar,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    turma_do_professor(session, dados.turma_id, professor)  # 404 se não for dele
    aluno = models.Aluno(**dados.model_dump())
    session.add(aluno)
    session.commit()
    session.refresh(aluno)
    return aluno


@router.put("/{aluno_id}", response_model=Aluno)
def editar_aluno(
    aluno_id: int,
    dados: AlunoAtualizar,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    aluno = aluno_do_professor(session, aluno_id, professor)
    aluno.nome = dados.nome
    session.add(aluno)
    session.commit()
    session.refresh(aluno)
    return aluno


@router.delete("/{aluno_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_aluno(
    aluno_id: int,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    aluno = aluno_do_professor(session, aluno_id, professor)
    session.delete(aluno)  # os registros do aluno saem junto (cascade)
    session.commit()


@router.post("/{aluno_id}/sugestao", response_model=SugestaoIA)
def gerar_sugestao_ia(
    aluno_id: int,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    aluno_do_professor(session, aluno_id, professor)

    registros = session.exec(
        select(models.Registro)
        .where(models.Registro.aluno_id == aluno_id)
        .order_by(models.Registro.data, models.Registro.id)
    ).all()
    if not registros:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Aluno sem registros para analisar"
        )

    habilidades = {h.id: h for h in session.exec(select(models.Habilidade)).all()}
    atuais = {r.id for r in registros_atuais(registros)}

    linhas = []
    for r in registros:
        hab = habilidades[r.habilidade_id]
        marca = " [NÍVEL ATUAL]" if r.id in atuais else ""
        linhas.append(
            f"{r.data.isoformat()} | {hab.descricao} ({hab.componente}) | "
            f"{r.nivel}{marca} | {r.observacao or 'sem observação'}"
        )

    return tratar_erros_ia(lambda: ia.gerar_sugestao(linhas))