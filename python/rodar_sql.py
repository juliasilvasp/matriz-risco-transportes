"""
roda os arquivos da pasta sql/ em ordem no duckdb e salva os resultados
em resultados/.
"""

from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
PASTA_SQL = RAIZ / "sql"
PASTA_RESULTADOS = RAIZ / "resultados"


def main():
    PASTA_RESULTADOS.mkdir(exist_ok=True)
    con = duckdb.connect()
    con.execute(f"set file_search_path = '{RAIZ.as_posix()}'")

    # 01 a 03 criam tabelas e views
    for arquivo in sorted(PASTA_SQL.glob("0[1-3]_*.sql")):
        con.execute(arquivo.read_text(encoding="utf-8"))

    classificacao = con.execute(
        "select * from classificacao order by score desc"
    ).df()
    resumo = con.execute(
        (PASTA_SQL / "04_resumo_carteira.sql").read_text(encoding="utf-8")
    ).df()

    classificacao.to_csv(PASTA_RESULTADOS / "classificacao_sql.csv", index=False)
    resumo.to_csv(PASTA_RESULTADOS / "resumo_carteira_sql.csv", index=False)
    print(resumo.to_string(index=False))


if __name__ == "__main__":
    main()
