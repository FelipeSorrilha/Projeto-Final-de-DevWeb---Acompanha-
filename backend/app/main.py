from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session

from app import models  # noqa: F401  (registra as tabelas)
from app.auth.dependencias import professor_atual
from app.config import settings
from app.database import criar_tabelas, engine
from app.routers import alunos, auth, habilidades, registros, turmas
from app.seed import semear


@asynccontextmanager
async def lifespan(app: FastAPI):
    criar_tabelas()
    with Session(engine) as session:
        semear(session)
    yield


app = FastAPI(title="Acompanha+ API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)  # público: login e criação de conta

protegido = [Depends(professor_atual)]
app.include_router(turmas.router, dependencies=protegido)
app.include_router(alunos.router, dependencies=protegido)
app.include_router(habilidades.router, dependencies=protegido)
app.include_router(registros.router, dependencies=protegido)


@app.get("/")
def raiz():
    return {"mensagem": "API do Acompanha+", "docs": "/docs"}


@app.get("/saude")
def saude():
    return {"status": "ok", "ia_configurada": bool(settings.gemini_api_key)}