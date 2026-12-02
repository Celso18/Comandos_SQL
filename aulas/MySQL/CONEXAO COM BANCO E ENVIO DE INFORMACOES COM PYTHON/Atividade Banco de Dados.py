import os
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


PASTA_ATIVIDADE = Path(__file__).parent
ARQUIVO_ALUNOS = PASTA_ATIVIDADE / "alunos_turma_b.csv"

ALUNOS = [
    {
        "nome": "Ana Souza",
        "idade": 19,
        "turma": "B",
        "matriculado": True,
        "data_final": "2027-06-30",
    },
    {
        "nome": "Bruno Lima",
        "idade": 21,
        "turma": "B",
        "matriculado": True,
        "data_final": "2027-06-30",
    },
    {
        "nome": "Carla Mendes",
        "idade": 18,
        "turma": "B",
        "matriculado": True,
        "data_final": "2027-06-30",
    },
]


def criar_conexao():
    usuario = os.getenv("MYSQL_USER", "alunos_app")
    senha = os.getenv("MYSQL_PASSWORD")

    if not senha:
        raise ValueError(
            "Configure MYSQL_PASSWORD em Run > Edit Configurations > "
            "Environment variables."
        )

    url = URL.create(
        drivername="mysql+pymysql",
        username=usuario,
        password=senha,
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database=os.getenv("MYSQL_DATABASE", "new_schema"),
    )
    return create_engine(url, pool_pre_ping=True)


def inserir_alunos(conexao):
    comando = text(
        """
        INSERT INTO tb_turma_b (nome, idade, turma, matriculado, data_final)
        VALUES (:nome, :idade, :turma, :matriculado, :data_final)
        ON DUPLICATE KEY UPDATE
            idade = :idade,
            turma = :turma,
            matriculado = :matriculado,
            data_final = :data_final
        """
    )

    with conexao.begin() as transacao:
        for aluno in ALUNOS:
            transacao.execute(comando, aluno)


def exportar_alunos(conexao):
    import pandas as pd

    consulta = text(
        """
        SELECT id, nome, idade, turma, matriculado, data_final
        FROM tb_turma_b
        WHERE turma = :turma
        ORDER BY id
        """
    )

    with conexao.connect() as sessao:
        alunos = pd.read_sql_query(
            consulta,
            sessao,
            params={"turma": "B"},
        )

    alunos.to_csv(ARQUIVO_ALUNOS, index=False, encoding="utf-8-sig")
    print(f"{len(alunos)} aluno(s) exportado(s) para: {ARQUIVO_ALUNOS}")
    print(alunos.to_string(index=False))


if __name__ == "__main__":
    engine = criar_conexao()

    try:
        with engine.connect() as sessao:
            sessao.execute(text("SELECT 1"))

        print("Conexão com o MySQL estabelecida.")
        inserir_alunos(engine)
        exportar_alunos(engine)
    finally:
        engine.dispose()