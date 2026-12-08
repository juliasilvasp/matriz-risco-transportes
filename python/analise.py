"""
mesma classificação do sql, agora em pandas, mais os gráficos do readme.

no final o script compara o resultado com o do sql (resultados/classificacao_sql.csv)
para garantir que as duas versões dão o mesmo número.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"
IMAGENS = RAIZ / "imagens"

# critérios (os mesmos do sql/03_classificacao.sql)
LIMITE_FREQ = 1.5        # sinistros a cada 1.000 viagens
LIMITE_SEVERIDADE = 0.30  # maior sinistro / prêmio do período


def calcular_indicadores():
    segurados = pd.read_csv(DADOS / "segurados.csv")
    premios = pd.read_csv(DADOS / "premios_mensais.csv")
    viagens = pd.read_csv(DADOS / "viagens_mensais.csv")
    sinistros = pd.read_csv(DADOS / "sinistros.csv")

    base = (
        segurados
        .merge(premios.groupby("id_segurado").premio.sum().rename("premio_total"),
               on="id_segurado")
        .merge(viagens.groupby("id_segurado").qtd_viagens.sum().rename("viagens_total"),
               on="id_segurado")
        .merge(sinistros.groupby("id_segurado").valor_indenizado
               .agg(qtd_sinistros="count", valor_sinistros="sum", maior_sinistro="max"),
               on="id_segurado", how="left")
        .fillna({"qtd_sinistros": 0, "valor_sinistros": 0, "maior_sinistro": 0})
    )

    base["sinistralidade"] = base.valor_sinistros / base.premio_total
    base["freq_por_mil"] = base.qtd_sinistros * 1000 / base.viagens_total
    base["peso_maior"] = base.maior_sinistro / base.premio_total
    return base


def classificar(base):
    df = base.copy()
    freq_alta = df.freq_por_mil >= LIMITE_FREQ
    sev_alta = df.peso_maior >= LIMITE_SEVERIDADE

    df["perfil"] = np.select(
        [df.qtd_sinistros == 0, freq_alta & sev_alta, freq_alta, sev_alta],
        ["sem sinistro", "misto", "frequência", "severidade"],
        default="regular",
    )
    df["score"] = (
        np.minimum(df.sinistralidade / 1.5, 1) * 50
        + np.minimum(df.freq_por_mil / 3.0, 1) * 30
        + np.minimum(df.peso_maior, 1) * 20
    )
    df["faixa"] = pd.cut(df.score, [-np.inf, 25, 50, 75, np.inf],
                         labels=list("abcd"), right=False).astype(str)
    return df.sort_values("score", ascending=False).reset_index(drop=True)


def conferir_com_sql(df):
    sql = pd.read_csv(RESULTADOS / "classificacao_sql.csv")
    junto = df.merge(sql, on="id_segurado", suffixes=("_py", "_sql"))
    assert len(junto) == len(df), "quantidade de segurados diferente"
    assert (junto.perfil_py == junto.perfil_sql).all(), "perfil diferente"
    assert (junto.faixa_py == junto.faixa_sql).all(), "faixa diferente"
    assert np.allclose(junto.score_py, junto.score_sql), "score diferente"
    print("python e sql batem: mesmo perfil, faixa e score para todos os segurados")


# ---------- gráficos ----------

TINTA = "#191919"
TINTA_2 = "#666666"
GRADE = "#e6e6e6"
# escala sequencial de um tom só (azul), do claro ao escuro: faixa a -> d
CORES_FAIXA = {"a": "#a9cdf4", "b": "#5c9fe8", "c": "#257de0", "d": "#14427a"}


def estilo(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(GRADE)
    ax.tick_params(colors=TINTA_2, labelsize=9)
    ax.grid(color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)


def grafico_matriz(df):
    fig, ax = plt.subplots(figsize=(8, 5.5), dpi=150)
    estilo(ax)

    # áreas dos perfis
    xmax = max(df.freq_por_mil.max() * 1.1, 3.5)
    ymax = max(df.peso_maior.max() * 1.1, 0.9)
    ax.axvline(LIMITE_FREQ, color=TINTA_2, linestyle="--", linewidth=1)

    for faixa in "abcd":
        parte = df[df.faixa == faixa]
        if parte.empty:
            continue
        ax.scatter(parte.freq_por_mil, parte.peso_maior * 100,
                   s=60, color=CORES_FAIXA[faixa], edgecolor="white", linewidth=1.5,
                   label=f"faixa {faixa.upper()}", zorder=3)

    ax.axhline(LIMITE_SEVERIDADE * 100, color=TINTA_2, linestyle="--", linewidth=1)
    rotulos = [
        (0.05, 4, "regular"),
        (LIMITE_FREQ + 0.05, 4, "frequência"),
        (0.05, ymax * 100 * 0.93, "severidade"),
        (LIMITE_FREQ + 0.05, ymax * 100 * 0.93, "misto"),
    ]
    for x, y, texto in rotulos:
        ax.text(x, y, texto, color=TINTA_2, fontsize=10, style="italic")

    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax * 100)
    ax.set_xlabel("sinistros a cada 1.000 viagens", color=TINTA, fontsize=10)
    ax.set_ylabel("maior sinistro (% do prêmio do período)", color=TINTA, fontsize=10)
    ax.set_title("Cada ponto é um segurado: onde ele cai diz como ele dá prejuízo",
                 loc="left", color=TINTA, fontsize=12)
    ax.legend(frameon=False, fontsize=9, labelcolor=TINTA, loc="center right")
    fig.tight_layout()
    fig.savefig(IMAGENS / "matriz_perfis.png")
    plt.close(fig)


def grafico_sinistralidade(df):
    ordem = ["misto", "severidade", "frequência", "regular", "sem sinistro"]
    resumo = (df.groupby("perfil")
                .agg(premio=("premio_total", "sum"), sinistros=("valor_sinistros", "sum"),
                     segurados=("id_segurado", "count"))
                .reindex(ordem).dropna())
    resumo["sinistralidade"] = resumo.sinistros / resumo.premio

    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=150)
    estilo(ax)
    ax.grid(axis="y", visible=False)
    y = np.arange(len(resumo))[::-1]
    ax.barh(y, resumo.sinistralidade * 100, height=0.55, color="#257de0")
    for yi, (perfil, linha) in zip(y, resumo.iterrows()):
        ax.text(linha.sinistralidade * 100 + 2, yi,
                f"{linha.sinistralidade:.0%}".replace(".", ",")
                + f"  ·  {int(linha.segurados)} segurado{'s' if linha.segurados > 1 else ''}",
                va="center", fontsize=9, color=TINTA)
    ax.set_yticks(y, resumo.index)
    ax.tick_params(axis="y", labelsize=10, colors=TINTA, length=0)
    ax.set_xlim(0, resumo.sinistralidade.max() * 100 * 1.45)
    ax.set_xlabel("sinistralidade (sinistros ÷ prêmio, %)", color=TINTA, fontsize=10)
    ax.set_title("Sinistralidade por perfil", loc="left", color=TINTA, fontsize=12)
    fig.tight_layout()
    fig.savefig(IMAGENS / "sinistralidade_perfil.png")
    plt.close(fig)


if __name__ == "__main__":
    IMAGENS.mkdir(exist_ok=True)
    resultado = classificar(calcular_indicadores())
    conferir_com_sql(resultado)
    resultado.to_csv(RESULTADOS / "classificacao.csv", index=False)
    grafico_matriz(resultado)
    grafico_sinistralidade(resultado)

    colunas = ["nome", "perfil", "faixa", "score", "sinistralidade", "freq_por_mil", "peso_maior"]
    print(resultado[colunas].head(10).round(3).to_string(index=False))
