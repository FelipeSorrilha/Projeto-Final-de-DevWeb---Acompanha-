import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.auth.tokens import ler_token
from app.database import get_session
from app.models import Professor

_esquema = HTTPBearer(auto_error=False)


def professor_atual(
    credenciais: HTTPAuthorizationCredentials | None = Depends(_esquema),
    session: Session = Depends(get_session),
) -> Professor:
    nao_autenticado = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Não autenticado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credenciais is None:
        raise nao_autenticado
    try:
        professor_id = ler_token(credenciais.credentials)
    except (jwt.PyJWTError, KeyError, ValueError):
        raise nao_autenticado
    professor = session.get(Professor, professor_id)
    if professor is None:
        raise nao_autenticado
    return professor