from pydantic import Field

from app.schemas.base import CamelModel

EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class LoginEntrada(CamelModel):
    email: str = Field(min_length=3)
    senha: str = Field(min_length=1)


class CadastroProfessor(CamelModel):
    nome: str = Field(min_length=1, max_length=80)
    email: str = Field(pattern=EMAIL, max_length=120)
    senha: str = Field(min_length=8, max_length=128)


class Token(CamelModel):
    access_token: str
    token_type: str = "bearer"


class Professor(CamelModel):
    id: int
    nome: str
    email: str