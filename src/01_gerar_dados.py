"""
Gera a DRE mensal (fictícia) da Indústria Pampa — fabricante de alimentos com 3 unidades —
com orçamento (orçado) e resultado (realizado) de 2024 e 2025.

Histórias embutidas para a análise encontrar em 2025:
- receita da Unidade Sul abaixo do orçado no 2º semestre (perda de um cliente grande);
- alta no preço da matéria-prima entre abril e setembro, pressionando o CMV e a margem bruta;
- campanha de marketing no 4º trimestre que estourou as despesas comerciais;
- despesas administrativas abaixo do orçado (projeto de eficiência).

Saída: data/raw/dre_mensal.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 2025
rng = np.random.default_rng(SEED)
BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

UNIDADES = {"Unidade Sudeste": 5.2e6, "Unidade Sul": 3.4e6, "Unidade Nordeste": 2.1e6}  # receita bruta/mês
SAZONAL = np.array([0.88, 0.86, 0.95, 0.97, 1.00, 1.02, 1.00, 1.03, 1.04, 1.07, 1.12, 1.18])

# contas: (grupo, ordem, % da receita bruta no orçamento)
CONTAS = [
    ("Receita Bruta", "Receita Bruta", 1, 1.0),
    ("Deduções", "Impostos sobre vendas", 2, -0.18),
    ("Deduções", "Devoluções e descontos", 3, -0.03),
    ("CMV", "Matéria-prima", 4, -0.31),
    ("CMV", "Mão de obra direta", 5, -0.09),
    ("CMV", "Custos indiretos de fabricação", 6, -0.06),
    ("Despesas Comerciais", "Marketing", 7, -0.035),
    ("Despesas Comerciais", "Comissões e frete", 8, -0.06),
    ("Despesas Administrativas", "Pessoal administrativo", 9, -0.055),
    ("Despesas Administrativas", "Serviços e sistemas", 10, -0.025),
    ("Despesas Administrativas", "Ocupação (aluguel, energia)", 11, -0.02),
]

linhas = []
for ano, cresc_orc in [(2024, 1.00), (2025, 1.08)]:
    for m in range(1, 13):
        for un, base in UNIDADES.items():
            rb_orc = base * cresc_orc * SAZONAL[m - 1]
            # realizado da receita
            fator_rec = rng.normal(1.01, 0.025)
            if ano == 2025 and un == "Unidade Sul" and m >= 7:
                fator_rec -= 0.14  # perda de cliente
            if ano == 2025 and un == "Unidade Nordeste":
                fator_rec += 0.05  # nordeste acima da meta
            rb_real = rb_orc * fator_rec
            for grupo, conta, ordem, pct in CONTAS:
                orcado = rb_orc * pct
                if conta == "Receita Bruta":
                    realizado = rb_real
                elif grupo == "Deduções" or conta == "Comissões e frete":
                    realizado = rb_real * pct * rng.normal(1.0, 0.02)  # variam com a receita
                elif conta == "Matéria-prima":
                    choque = 1.0
                    if ano == 2025 and 4 <= m <= 9:
                        choque = 1.16
                    realizado = rb_real * pct * choque * rng.normal(1.0, 0.02)
                elif grupo == "CMV":
                    realizado = rb_real * pct * rng.normal(1.01, 0.02)
                elif conta == "Marketing":
                    extra = 1.9 if (ano == 2025 and m >= 10) else 1.0
                    realizado = orcado * extra * rng.normal(1.0, 0.08)
                else:  # administrativas: fixas
                    efic = 0.90 if (ano == 2025 and m >= 3) else 1.0
                    realizado = orcado * efic * rng.normal(1.0, 0.03)
                linhas.append({
                    "ano": ano, "mes": m, "data": pd.Timestamp(ano, m, 1),
                    "unidade": un, "grupo_dre": grupo, "conta": conta, "ordem_conta": ordem,
                    "orcado": round(orcado, 2), "realizado": round(realizado, 2),
                })

df = pd.DataFrame(linhas)
df.to_csv(RAW / "dre_mensal.csv", index=False, date_format="%Y-%m-%d")
print(f"Linhas: {len(df):,}")
