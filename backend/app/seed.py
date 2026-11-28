from datetime import date

from sqlmodel import Session, select

from app import models
from app.auth.senhas import gerar_hash

HABILIDADES = [
    ("Frações equivalentes", "Matemática"),
    ("Operações com números decimais", "Matemática"),
    ("Interpretação de texto", "Língua Portuguesa"),
    ("Acentuação gráfica", "Língua Portuguesa"),
    ("Leitura de gráficos e tabelas", "Matemática"),
]

TURMAS = [("6º Ano A", "6º ano"), ("7º Ano B", "7º ano")]

# (nome, índice da turma)
ALUNOS = [
    ("Ana Beatriz Souza", 0), ("Bruno Lima", 0), ("Carla Mendes", 0), ("Davi Oliveira", 0),
    ("Eduarda Ferreira", 1), ("Felipe Rocha", 1), ("Gabriela Santos", 1), ("Heitor Almeida", 1),
]

# (índice do aluno, índice da habilidade, observação, nível, data)
REGISTROS = [
    (0, 0, "Errou 4 de 5 questões de fração equivalente.", "precisa retomar", "2026-10-20"),
    (0, 2, "Identificou a ideia central do texto sem ajuda.", "dominado", "2026-10-22"),
    (1, 0, "Acertou 3 de 5, confunde ao simplificar frações.", "em desenvolvimento", "2026-10-20"),
    (1, 1, "Erra o alinhamento da vírgula na adição.", "precisa retomar", "2026-10-27"),
    (2, 0, "Acertou 5 de 5 questões de fração equivalente.", "dominado", "2026-10-20"),
    (2, 3, "Esquece o acento em palavras proparoxítonas.", "em desenvolvimento", "2026-10-23"),
    (3, 2, "Tem dificuldade em inferir informações que não estão explícitas.", "precisa retomar", "2026-10-22"),
    (3, 1, "Resolveu corretamente 4 de 5 problemas com decimais.", "dominado", "2026-10-27"),
    (4, 4, "Lê o gráfico de barras, mas erra ao comparar valores.", "em desenvolvimento", "2026-10-21"),
    (4, 2, "Responde bem às questões de interpretação.", "dominado", "2026-10-24"),
    (5, 4, "Não soube localizar dados em tabelas de dupla entrada.", "precisa retomar", "2026-10-21"),
    (5, 3, "Acentua corretamente oxítonas e paroxítonas.", "dominado", "2026-10-24"),
    (6, 1, "Erra a multiplicação de decimais por 10 e por 100.", "precisa retomar", "2026-10-28"),
    (6, 2, "Compreende o texto, mas tem dificuldade em justificar a resposta.", "em desenvolvimento", "2026-10-24"),
    (7, 0, "Domina a comparação e a simplificação de frações.", "dominado", "2026-10-28"),
    (7, 4, "Interpreta gráficos de linha sem dificuldade.", "dominado", "2026-10-28"),
]


def semear(session: Session) -> None:
    """Cria as habilidades padrão e a conta de demonstração, só se o banco estiver vazio."""
    if session.exec(select(models.Habilidade)).first() is None:
        session.add_all(
            [models.Habilidade(descricao=d, componente=c) for d, c in HABILIDADES]
        )
        session.commit()

    if session.exec(select(models.Professor)).first() is not None:
        return

    professor = models.Professor(
        nome="Professor Demo",
        email="professor@acompanha.com",
        senha_hash=gerar_hash("demo1234"),
    )
    session.add(professor)
    session.flush()  # gera o id, sem finalizar a transação

    turmas = [
        models.Turma(nome=n, serie=s, professor_id=professor.id) for n, s in TURMAS
    ]
    session.add_all(turmas)
    session.flush()

    alunos = [models.Aluno(nome=n, turma_id=turmas[t].id) for n, t in ALUNOS]
    session.add_all(alunos)
    session.flush()

    habilidades = {
        h.descricao: h.id for h in session.exec(select(models.Habilidade)).all()
    }
    session.add_all(
        [
            models.Registro(
                aluno_id=alunos[a].id,
                habilidade_id=habilidades[HABILIDADES[h][0]],
                observacao=obs,
                nivel=nivel,
                data=date.fromisoformat(data),
            )
            for a, h, obs, nivel, data in REGISTROS
        ]
    )
    session.commit()