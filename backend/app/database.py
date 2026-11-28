from sqlmodel import Session, SQLModel, create_engine

from app.config import settings


def _normalizar(url: str) -> str:
    # O Neon entrega "postgresql://"; o SQLAlchemy precisa saber qual driver usar.
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


_url = _normalizar(settings.database_url)
_argumentos = {"check_same_thread": False} if _url.startswith("sqlite") else {}

engine = create_engine(
    _url,
    connect_args=_argumentos,
    pool_pre_ping=True,   # testa a conexão antes de usar (o Neon suspende quando fica parado)
    pool_recycle=300,     # renova conexões antigas
)


def criar_tabelas() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session