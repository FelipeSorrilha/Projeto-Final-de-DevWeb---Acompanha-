from fastapi import HTTPException, status
from sqlmodel import Session

from app import models


def _nao_encontrado(texto: str) -> HTTPException:
    # 404 (e não 403) para não revelar que o item existe para outro professor
    return HTTPException(status.HTTP_404_NOT_FOUND, texto)


def turma_do_professor(
    session: Session, turma_id: int, professor: models.Professor
) -> models.Turma:
    turma = session.get(models.Turma, turma_id)
    if turma is None or turma.professor_id != professor.id:
        raise _nao_encontrado("Turma não encontrada")
    return turma


def aluno_do_professor(
    session: Session, aluno_id: int, professor: models.Professor
) -> models.Aluno:
    aluno = session.get(models.Aluno, aluno_id)
    if aluno is None or aluno.turma.professor_id != professor.id:
        raise _nao_encontrado("Aluno não encontrado")
    return aluno


def registro_do_professor(
    session: Session, registro_id: int, professor: models.Professor
) -> models.Registro:
    registro = session.get(models.Registro, registro_id)
    if registro is None or registro.aluno.turma.professor_id != professor.id:
        raise _nao_encontrado("Registro não encontrado")
    return registro