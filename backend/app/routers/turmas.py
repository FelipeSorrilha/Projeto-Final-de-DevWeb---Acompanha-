from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, col, select

from app import models
from app.auth.dependencias import professor_atual
from app.database import get_session
from app.routers.acesso import turma_do_professor
from app.routers.ia_erros import tratar_erros_ia
from app.schemas.sugestao import SugestaoTurma
from app.schemas.turma import Turma, TurmaCriar
from app.services import ia
from app.services.analise_turma import analisar_turma, montar_linhas

router = APIRouter(prefix="/turmas", tags=["Turmas"])


@router.get("", response_model=list[Turma])
def listar_turmas(
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    consulta = (
        select(models.Turma)
        .where(models.Turma.professor_id == professor.id)
        .order_by(models.Turma.id)
    )
    return session.exec(consulta).all()


@router.get("/{turma_id}", response_model=Turma)
def buscar_turma(
    turma_id: int,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    return turma_do_professor(session, turma_id, professor)


@router.post("", response_model=Turma, status_code=status.HTTP_201_CREATED)
def criar_turma(
    dados: TurmaCriar,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    turma = models.Turma(**dados.model_dump(), professor_id=professor.id)
    session.add(turma)
    session.commit()
    session.refresh(turma)
    return turma


@router.post("/{turma_id}/sugestao", response_model=SugestaoTurma)
def gerar_sugestao_turma(
    turma_id: int,
    session: Session = Depends(get_session),
    professor: models.Professor = Depends(professor_atual),
):
    turma = turma_do_professor(session, turma_id, professor)

    alunos = session.exec(
        select(models.Aluno).where(models.Aluno.turma_id == turma.id)
    ).all()
    if not alunos:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Turma sem alunos")

    registros = session.exec(
        select(models.Registro).where(
            col(models.Registro.aluno_id).in_([a.id for a in alunos])
        )
    ).all()
    habilidades_banco = session.exec(select(models.Habilidade)).all()

    habilidades, observacoes = analisar_turma(alunos, registros, habilidades_banco)
    if not habilidades:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Turma sem registros para analisar"
        )

    linhas = montar_linhas(len(alunos), habilidades, observacoes)
    resumo, atividade = tratar_erros_ia(lambda: ia.gerar_texto_turma(linhas))
    return SugestaoTurma(resumo=resumo, atividade=atividade, habilidades=habilidades)