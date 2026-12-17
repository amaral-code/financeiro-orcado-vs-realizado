"""
Análise orçado vs realizado da Indústria Pampa (2025, com comparação a 2024).

1. DRE gerencial com subtotais (Receita Líquida, Lucro Bruto, EBITDA) e margens.
2. Indicadores mensais por unidade.
3. Ponte do EBITDA: do orçado ao realizado, explicando cada variação (gráfico de cascata).

Entrada: data/raw/dre_mensal.csv
Saída: data/processed/*.csv e reports/insights.md
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
OUT = BASE / "data" / "processed"
REP = BASE / "reports"
OUT.mkdir(parents=True, exist_ok=True)
REP.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW / "dre_mensal.csv", parse_dates=["data"])
CHAVE = ["ano", "mes", "data", "unidade"]

# ---------- 1. Subtotais por mês e unidade ----------
g = df.pivot_table(index=CHAVE, columns="grupo_dre", values=["orcado", "realizado"], aggfunc="sum")
kpis = []
for cenario in ["orcado", "realizado"]:
    t = g[cenario].copy()
    t["receita_bruta"] = t["Receita Bruta"]
    t["receita_liquida"] = t["Receita Bruta"] + t["Deduções"]
    t["cmv"] = t["CMV"]
    t["lucro_bruto"] = t["receita_liquida"] + t["CMV"]
    t["despesas_operacionais"] = t["Despesas Comerciais"] + t["Despesas Administrativas"]
    t["ebitda"] = t["lucro_bruto"] + t["despesas_operacionais"]
    t = t[["receita_bruta", "receita_liquida", "cmv", "lucro_bruto", "despesas_operacionais", "ebitda"]]
    t.columns = [f"{c}_{cenario}" for c in t.columns]
    kpis.append(t)
kpis = pd.concat(kpis, axis=1).reset_index()
kpis.to_csv(OUT / "kpis_mensais.csv", index=False, date_format="%Y-%m-%d")

# ---------- 2. DRE 2025 com subtotais (formato longo) ----------
d25 = df[df["ano"] == 2025]
d24 = df[df["ano"] == 2024]
contas = d25.groupby(["ordem_conta", "grupo_dre", "conta"])[["orcado", "realizado"]].sum().reset_index()
contas["realizado_2024"] = d24.groupby("ordem_conta")["realizado"].sum().values
contas["tipo_linha"] = "Conta"

def subtotal(nome, ordem, grupos):
    s = contas[contas["grupo_dre"].isin(grupos)][["orcado", "realizado", "realizado_2024"]].sum()
    return {"ordem_conta": ordem, "grupo_dre": nome, "conta": nome, "tipo_linha": "Subtotal", **s.to_dict()}

subs = [
    subtotal("Receita Líquida", 3.5, ["Receita Bruta", "Deduções"]),
    subtotal("Lucro Bruto", 6.5, ["Receita Bruta", "Deduções", "CMV"]),
    subtotal("EBITDA", 11.5, ["Receita Bruta", "Deduções", "CMV", "Despesas Comerciais", "Despesas Administrativas"]),
]
dre = pd.concat([contas, pd.DataFrame(subs)]).sort_values("ordem_conta").reset_index(drop=True)
dre["ordem_conta"] = range(1, len(dre) + 1)
dre["variacao"] = dre["realizado"] - dre["orcado"]
dre["variacao_pct"] = dre["variacao"] / dre["orcado"].abs()
dre["crescimento_vs_2024"] = dre["realizado"] / dre["realizado_2024"] - 1
rl_orc = dre.loc[dre["conta"] == "Receita Líquida", "orcado"].iloc[0]
rl_real = dre.loc[dre["conta"] == "Receita Líquida", "realizado"].iloc[0]
dre["pct_receita_liquida_orcado"] = dre["orcado"] / rl_orc
dre["pct_receita_liquida_realizado"] = dre["realizado"] / rl_real
dre.round(4).to_csv(OUT / "dre_2025.csv", index=False)

# ---------- 3. Ponte do EBITDA (cascata) ----------
eb_orc = dre.loc[dre["conta"] == "EBITDA", "orcado"].iloc[0]
eb_real = dre.loc[dre["conta"] == "EBITDA", "realizado"].iloc[0]
var_grupo = d25.groupby("grupo_dre")[["orcado", "realizado"]].sum()
var_grupo["variacao"] = var_grupo["realizado"] - var_grupo["orcado"]
ordem_grupos = ["Receita Bruta", "Deduções", "CMV", "Despesas Comerciais", "Despesas Administrativas"]

ponte = [{"etapa": "EBITDA orçado", "ordem": 1, "inicio": 0, "fim": eb_orc, "variacao": eb_orc, "tipo": "Total"}]
acum = eb_orc
for i, gname in enumerate(ordem_grupos, start=2):
    v = var_grupo.loc[gname, "variacao"]
    ponte.append({"etapa": gname, "ordem": i, "inicio": acum, "fim": acum + v, "variacao": v,
                  "tipo": "Favorável" if v >= 0 else "Desfavorável"})
    acum += v
ponte.append({"etapa": "EBITDA realizado", "ordem": len(ponte) + 1, "inicio": 0, "fim": eb_real,
              "variacao": eb_real, "tipo": "Total"})
ponte = pd.DataFrame(ponte)
ponte["tamanho"] = ponte["fim"] - ponte["inicio"]  # usado como "tamanho" da barra de Gantt no Tableau
ponte.round(2).to_csv(OUT / "ponte_ebitda.csv", index=False)
assert abs(acum - eb_real) < 1, "a ponte não fecha"

# ---------- 4. Insights ----------
k25 = kpis[kpis["ano"] == 2025]
por_un = k25.groupby("unidade")[["receita_liquida_orcado", "receita_liquida_realizado",
                                 "ebitda_orcado", "ebitda_realizado"]].sum()
por_un["var_receita_pct"] = por_un["receita_liquida_realizado"] / por_un["receita_liquida_orcado"] - 1
por_un["var_ebitda_pct"] = por_un["ebitda_realizado"] / por_un["ebitda_orcado"] - 1
mensal = k25.groupby("mes")[["lucro_bruto_realizado", "receita_liquida_realizado"]].sum()
mensal["margem_bruta"] = mensal["lucro_bruto_realizado"] / mensal["receita_liquida_realizado"]
lb = dre.set_index("conta")
fmt = lambda v: f"R$ {v/1e6:,.1f} mi"

out = [
    "# Insights — Indústria Pampa 2025 (dados fictícios)",
    "",
    f"- Receita líquida: {fmt(rl_real)} vs orçado {fmt(rl_orc)} ({rl_real/rl_orc-1:+.1%}); "
    f"vs 2024: {lb.loc['Receita Líquida','crescimento_vs_2024']:+.1%}",
    f"- EBITDA: {fmt(eb_real)} vs orçado {fmt(eb_orc)} ({eb_real/eb_orc-1:+.1%})",
    f"- Margem EBITDA: {eb_real/rl_real:.1%} realizada vs {eb_orc/rl_orc:.1%} orçada",
    f"- Margem bruta: {lb.loc['Lucro Bruto','realizado']/rl_real:.1%} realizada vs "
    f"{lb.loc['Lucro Bruto','orcado']/rl_orc:.1%} orçada",
    f"- Matéria-prima: custo {abs(lb.loc['Matéria-prima','variacao_pct']):.1%} acima do orçado "
    f"(choque de preço abr–set; margem bruta mínima de {mensal['margem_bruta'].min():.1%} em {mensal['margem_bruta'].idxmin()}/2025)",
    f"- Marketing: gasto {abs(lb.loc['Marketing','variacao_pct']):.1%} acima do orçado (campanha do 4º trimestre)",
    f"- Despesas administrativas: economia de "
    f"{fmt(dre[dre['grupo_dre']=='Despesas Administrativas']['variacao'].sum())}",
    "",
    "## Ponte do EBITDA (orçado → realizado)",
    "```", ponte[["etapa", "variacao"]].assign(variacao=lambda x: (x["variacao"]/1e6).round(2)).to_string(index=False), "```",
    "",
    "## Por unidade",
    "```", por_un[["var_receita_pct", "var_ebitda_pct"]].round(3).to_string(), "```",
]
(REP / "insights.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))

# ---------- 5. Formatos longos para gráficos de linha no Tableau ----------
nomes = {"receita_liquida": "Receita líquida", "lucro_bruto": "Lucro bruto", "ebitda": "EBITDA"}
longo = []
for base, nome in nomes.items():
    for cenario, rotulo in [("orcado", "Orçado"), ("realizado", "Realizado")]:
        t = kpis[CHAVE + [f"{base}_{cenario}"]].rename(columns={f"{base}_{cenario}": "valor"})
        longo.append(t.assign(indicador=nome, cenario=rotulo))
pd.concat(longo).to_csv(OUT / "kpis_longo.csv", index=False, date_format="%Y-%m-%d")

tot = kpis.groupby(["ano", "mes", "data"]).sum(numeric_only=True).reset_index()
margens = []
for cenario, rotulo in [("orcado", "Orçado"), ("realizado", "Realizado")]:
    margens.append(pd.DataFrame({
        "ano": tot["ano"], "mes": tot["mes"], "data": tot["data"], "cenario": rotulo,
        "margem_bruta": tot[f"lucro_bruto_{cenario}"] / tot[f"receita_liquida_{cenario}"],
        "margem_ebitda": tot[f"ebitda_{cenario}"] / tot[f"receita_liquida_{cenario}"],
    }))
pd.concat(margens).round(4).to_csv(OUT / "margens_mensais.csv", index=False, date_format="%Y-%m-%d")
