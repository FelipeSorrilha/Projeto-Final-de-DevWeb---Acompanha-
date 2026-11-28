from datetime import date
from typing import Literal

from pydantic import Field

from app.schemas.base import CamelModel

Nivel = Literal["dominado", "em desenvolvimento", "precisa retomar"]


class RegistroCriar(CamelModel):
    aluno_id: int
    habilidade_id: int
    nivel: Nivel
    observacao: str = Field(default="", max_length=500)
    data: date


class RegistroAtualizar(CamelModel):
    habilidade_id: int | None = None
    nivel: Nivel | None = None
    observacao: str | None = Field(default=None, max_length=500)


class Registro(RegistroCriar):
    id: int