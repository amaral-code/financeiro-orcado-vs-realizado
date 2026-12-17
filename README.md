# 💰 Orçado x Realizado: por que o EBITDA ficou 21% abaixo da meta?

> **Pergunta de negócio:** a Indústria Pampa bateu a meta de receita em 2025, mas o lucro operacional (EBITDA) ficou bem abaixo do orçado. Onde o dinheiro se perdeu?

🔗 **Dashboard interativo no Tableau Public:** https://public.tableau.com/app/profile/miguel.amaral4501/viz/IndstriaPampaOradoxRealizado2025/OradoxRealizado

![Dashboard](images/dashboard.png)

## Contexto
A Indústria Pampa é uma fabricante de alimentos **fictícia** com 3 unidades (Sudeste, Sul e Nordeste). O time de FP&A precisa explicar à diretoria a diferença entre o orçamento e o resultado de 2025, conta por conta, e apontar o que corrigir no próximo ano.

## Perguntas respondidas
1. Como ficou a receita e o EBITDA em relação ao orçado e a 2024?
2. Quais contas da DRE explicam a diferença no EBITDA (**ponte / gráfico de cascata**)?
3. Em que meses a margem caiu e por quê?
4. Quais unidades ficaram mais longe da meta?

## Principais insights
| Indicador | Realizado 2025 | Orçado | Diferença |
|---|---|---|---|
| Receita líquida | R$ 110,4 mi | R$ 110,6 mi | **-0,3%** (e +7,3% vs 2024) |
| EBITDA | R$ 14,9 mi | R$ 18,9 mi | **-21,4%** |
| Margem EBITDA | 13,5% | 17,1% | -3,6 p.p. |
| Margem bruta | 38,3% | 41,8% | -3,5 p.p. |

- **A receita não foi o problema**: ficou praticamente no orçado. O EBITDA caiu por causa de **custos**.
- **Matéria-prima foi o maior vilão:** custo **8,1% acima do orçado** por causa da alta de preços entre abril e setembro, que derrubou a margem bruta para 34% nesse período e tirou **R$ 3,7 mi** do EBITDA.
- **Marketing estourou 26%** com a campanha do 4º trimestre (-R$ 1,3 mi).
- **Despesas administrativas compensaram em parte:** o projeto de eficiência economizou **R$ 1,2 mi**.
- **Unidade Sul** teve o pior resultado (EBITDA -33% vs orçado) após perder um cliente grande no 2º semestre. A **Nordeste** superou a meta de receita em 6%.

## Recomendações
1. Fazer **hedge ou contratos de preço fixo** para as principais matérias-primas e incluir cenários de preço no orçamento de 2026.
2. Exigir **business case com meta de retorno** para campanhas de marketing acima do orçado.
3. Plano comercial para a **Unidade Sul** reduzir a dependência de poucos clientes.
4. Expandir o projeto de eficiência administrativa para as unidades.

## Metodologia
- DRE gerencial com subtotais: Receita Líquida → Lucro Bruto → EBITDA.
- **Ponte do EBITDA:** variação (realizado − orçado) de cada grupo de contas, acumulada do EBITDA orçado até o realizado. No Tableau, foi feita com um gráfico de Gantt.
- Sinal: valores positivos são **favoráveis** ao resultado e negativos são **desfavoráveis** (custos acima do orçado aparecem como negativos).

## Ferramentas
Python (pandas) · Tableau.

## Estrutura
```
├── src/
│   ├── 01_gerar_dados.py   # gera a DRE mensal fictícia (orçado e realizado, 2024–2025)
│   └── 02_analise.py       # subtotais, ponte do EBITDA, margens, formatos para o Tableau
├── data/raw | data/processed
├── reports/insights.md
├── tableau/pampa_orcamento.twbx
└── images/dashboard.png
```

## Como reproduzir
```bash
pip install -r requirements.txt
python src/01_gerar_dados.py
python src/02_analise.py
```

> ⚠️ **Os dados são fictícios**, gerados por código. Não representam nenhuma empresa real.
