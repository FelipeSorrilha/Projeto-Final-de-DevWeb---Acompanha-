from datetime import date

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel


class Professor(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str
    email: str = Field(unique=True, index=True)
    senha_hash: str

    turmas: list["Turma"] = Relationship(back_populates="professor")


class Turma(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str
    serie: str
    professor_id: int = Field(foreign_key="professor.id", index=True)

    professor: Professor = Relationship(back_populates="turmas")
    alunos: list["Aluno"] = Relationship(back_populates="turma")


class Aluno(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str
    turma_id: int = Field(foreign_key="turma.id", index=True)

    turma: Turma = Relationship(back_populates="alunos")
    registros: list["Registro"] = Relationship(
        back_populates="aluno",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class Habilidade(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    descricao: str
    componente: str

    registros: list["Registro"] = Relationship(back_populates="habilidade")


class Registro(SQLModel, table=True):
    __table_args__ = (
        CheckConstraint(
            "nivel IN ('dominado', 'em desenvolvimento', 'precisa retomar')",
            name="ck_registro_nivel",
        ),
    )

    id: int | None = Field(default=None, primary_key=True)
    aluno_id: int = Field(foreign_key="aluno.id", index=True)
    habilidade_id: int = Field(foreign_key="habilidade.id", index=True)
    nivel: str
    observacao: str = ""
    data: date

    aluno: Aluno = Relationship(back_populates="registros")
    habilidade: Habilidade = Relationship(back_populates="registros")