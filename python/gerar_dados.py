"""
gera a base fictícia usada no projeto.

nenhum dado aqui é real: os segurados, valores e sinistros são sorteados
com uma semente fixa, para que qualquer pessoa gere exatamente a mesma base.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEMENTE = 42
MESES = pd.period_range("2025-12", "2026-11", freq="M")
PASTA_DADOS = Path(__file__).resolve().parent.parent / "dados"

rng = np.random.default_rng(SEMENTE)

# nomes inventados: combinação de duas listas, sem relação com empresas reais
PREFIXOS = ["Alfa", "Beta", "Gama", "Delta", "Ômega", "Sigma", "Kappa", "Zeta",
            "Lambda", "Theta", "Épsilon", "Iota", "Rho", "Tau", "Psi", "Fi",
            "Eta", "Mi", "Ni", "Pi"]
SUFIXOS = ["Sabiá", "Jequitibá", "Ipê", "Cerrado", "Pampa"]

SEGMENTOS = ["carga geral", "alimentos", "eletrônicos", "farmacêuticos", "autopeças"]
UFS = ["SP", "MG", "PR", "RJ", "SC", "GO", "RS", "BA"]
CAUSAS = ["roubo", "acidente", "avaria", "extravio"]

# cada segurado recebe um "comportamento" que só serve para gerar dados
# variados. ele NÃO entra na base: a classificação precisa descobri-lo sozinha.
COMPORTAMENTOS = {
    "tranquilo": dict(peso=0.35, taxa_mil=0.15, grande=0.00),
    "frequente": dict(peso=0.25, taxa_mil=2.40, grande=0.00),
    "severo":    dict(peso=0.20, taxa_mil=0.40, grande=1.00),
    "misto":     dict(peso=0.10, taxa_mil=2.20, grande=1.00),
    "moderado":  dict(peso=0.10, taxa_mil=0.80, grande=0.00),
}


def gerar_segurados(n=40):
    nomes = set()
    while len(nomes) < n:
        nomes.add(f"Transportes {rng.choice(PREFIXOS)} {rng.choice(SUFIXOS)}")

    tipos = list(COMPORTAMENTOS)
    pesos = [COMPORTAMENTOS[t]["peso"] for t in tipos]

    segurados = pd.DataFrame({
        "id_segurado": [f"S{i:03d}" for i in range(1, n + 1)],
        "nome": sorted(nomes),
        "segmento": rng.choice(SEGMENTOS, size=n),
        "uf_base": rng.choice(UFS, size=n),
    })
    comportamento = rng.choice(tipos, size=n, p=pesos)
    return segurados, comportamento


def gerar_movimento(segurados, comportamento):
    premios, viagens, sinistros = [], [], []
    id_sinistro = 1

    for seg, tipo in zip(segurados.itertuples(), comportamento):
        regra = COMPORTAMENTOS[tipo]
        premio_mes_base = rng.uniform(15_000, 220_000)
        viagens_mes_base = int(premio_mes_base / rng.uniform(40, 90))

        for mes in MESES:
            premio = round(premio_mes_base * rng.uniform(0.9, 1.1), 2)
            qtd = int(viagens_mes_base * rng.uniform(0.85, 1.15))
            premios.append((seg.id_segurado, str(mes), premio))
            viagens.append((seg.id_segurado, str(mes), qtd))

            # sinistros "comuns": quantidade proporcional às viagens
            n_sin = rng.poisson(regra["taxa_mil"] * qtd / 1000)
            for _ in range(n_sin):
                valor = round(premio_mes_base * rng.uniform(0.02, 0.15), 2)
                dia = int(rng.integers(1, 28))
                sinistros.append((f"N{id_sinistro:05d}", seg.id_segurado,
                                  f"{mes}-{dia:02d}", rng.choice(CAUSAS), valor))
                id_sinistro += 1

        # um sinistro grande no ano para quem tem esse comportamento
        if rng.random() < regra["grande"]:
            mes = rng.choice(MESES)
            valor = round(premio_mes_base * 12 * rng.uniform(0.35, 0.9), 2)
            dia = int(rng.integers(1, 28))
            sinistros.append((f"N{id_sinistro:05d}", seg.id_segurado,
                              f"{mes}-{dia:02d}", rng.choice(["roubo", "acidente"]), valor))
            id_sinistro += 1

    premios = pd.DataFrame(premios, columns=["id_segurado", "mes", "premio"])
    viagens = pd.DataFrame(viagens, columns=["id_segurado", "mes", "qtd_viagens"])
    sinistros = pd.DataFrame(sinistros, columns=["id_sinistro", "id_segurado",
                                                 "data_sinistro", "causa", "valor_indenizado"])
    return premios, viagens, sinistros.sort_values("data_sinistro").reset_index(drop=True)


if __name__ == "__main__":
    PASTA_DADOS.mkdir(exist_ok=True)
    segurados, comportamento = gerar_segurados()
    premios, viagens, sinistros = gerar_movimento(segurados, comportamento)

    segurados.to_csv(PASTA_DADOS / "segurados.csv", index=False)
    premios.to_csv(PASTA_DADOS / "premios_mensais.csv", index=False)
    viagens.to_csv(PASTA_DADOS / "viagens_mensais.csv", index=False)
    sinistros.to_csv(PASTA_DADOS / "sinistros.csv", index=False)

    print(f"{len(segurados)} segurados, {len(sinistros)} sinistros, "
          f"{viagens.qtd_viagens.sum():,} viagens")
