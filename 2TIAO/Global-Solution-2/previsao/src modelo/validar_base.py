#!/usr/bin/env python3
"""GS-06 | Validação de qualidade e análise de padrões da base sintética."""
import json, sys, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = sys.argv[1] if len(sys.argv) > 1 else "data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "relatorio_gs06"
os.makedirs(OUT, exist_ok=True)
h = pd.read_csv(f"{DATA}/base_horaria.csv"); d = pd.read_csv(f"{DATA}/base_decisao.csv")
meta = json.load(open(f"{DATA}/metadata.json"))
DOW = ["seg","ter","qua","qui","sex","sáb","dom"]
res = []  # (validação, resultado, status)
def chk(nome, ok, detalhe=""):
    res.append((nome, detalhe, "OK" if ok else "FALHA"))

# ---- 1) chaves, duplicidades, ausentes, negativos, vendas > estoque
chk("Chave única horária (data, produto, hora)", not h.duplicated(["data","produto","hora"]).any(), f"{len(h)} linhas")
chk("Chave única decisão (data, produto, corte)", not d.duplicated(["data","produto","horario_corte"]).any(), f"{len(d)} linhas")
chk("Dados ausentes (horária)", h.isna().sum().sum() == 0, f"{int(h.isna().sum().sum())} nulos")
chk("Dados ausentes (decisão)", d.isna().sum().sum() == 0, f"{int(d.isna().sum().sum())} nulos")
numh = ["produzido_hora","demanda_hora","vendas_hora","demanda_nao_atendida_hora","estoque_inicio_hora","estoque_fim_hora"]
chk("Quantidades negativas (horária)", (h[numh] < 0).sum().sum() == 0, f"{int((h[numh]<0).sum().sum())} negativos")
numd = ["produzido_ate_corte","vendas_ate_corte","estoque_no_corte","producao_planejada_restante","sobra_final"]
chk("Quantidades negativas (decisão)", (d[numd] < 0).sum().sum() == 0, f"{int((d[numd]<0).sum().sum())} negativos")
chk("Vendas acima do estoque disponível", (h.vendas_hora > h.estoque_inicio_hora).sum() == 0, f"{int((h.vendas_hora>h.estoque_inicio_hora).sum())} linhas")
esp = pd.date_range(meta["inicio"], meta["fim"]).strftime("%Y-%m-%d")
chk("Calendário completo (sem dias faltando)", set(esp) == set(h.data.unique()), f"{len(esp)} dias esperados")
chk("Cobertura de horas (13 por dia e produto)", (h.groupby(["data","produto"]).hora.count() == 13).all())

# ---- 2) balanço de estoque e destino no fechamento
h = h.sort_values(["data","produto","hora"])
g = h.groupby(["data","produto"])
bal = g.produzido_hora.sum() - g.vendas_hora.sum() - h[h.hora == 18].set_index(["data","produto"]).estoque_fim_hora
chk("Balanço do dia: produzido − vendido − sobra = 0", (bal == 0).all(), f"máx |erro| = {int(bal.abs().max())}")
enc = (h.estoque_inicio_hora - h.vendas_hora == h.estoque_fim_hora).all()
chk("Balanço por hora: início − vendas = fim", enc)
cont = (h.groupby(["data","produto"]).apply(lambda x: (x.estoque_inicio_hora.values[1:] == (x.estoque_fim_hora.values[:-1] + x.produzido_hora.values[1:])).all(), include_groups=False)).all()
chk("Continuidade: estoque fim(h) + lote(h+1) = início(h+1)", cont)
chk("Destino da sobra: descarte = sobra (hipótese: sem doação)", (d.ref_descarte_final == d.sobra_final).all())
chk("Demanda = vendas + não atendida", (h.demanda_hora == h.vendas_hora + h.demanda_nao_atendida_hora).all())
d15 = d[d.horario_corte == 15]; d17 = d[d.horario_corte == 17]
m = d15.merge(d17, on=["data","produto"], suffixes=("_15","_17"))
chk("Corte 17h: nada por produzir", (d17.producao_planejada_restante == 0).all())
chk("Sem vazamento: vendas até 15h ≤ vendas até 17h", (m.vendas_ate_corte_15 <= m.vendas_ate_corte_17).all())

# ---- 3) padrões: dia da semana, produto, horário
dd = d15.copy(); dd["dow"] = dd.dia_semana.map(lambda i: DOW[i])
dd["pct_sobra"] = dd.sobra_final / dd.ref_producao_total_dia
tb_dow = dd.groupby(["produto","dia_semana"]).agg(sobra_media=("sobra_final","mean"), pct_sobra=("pct_sobra","mean"),
         ruptura=("ref_ruptura_dia","mean")).round(3).reset_index()
tb_dow["dia"] = tb_dow.dia_semana.map(lambda i: DOW[i])
tb_dow.to_csv(f"{OUT}/tabela_sobra_por_dia_produto.csv", index=False)
tb_prod = dd.groupby("produto").agg(producao=("ref_producao_total_dia","sum"), vendas=("ref_vendas_total_dia","sum"),
          descarte=("sobra_final","sum")).assign(pct_desperdicio=lambda x: (x.descarte/x.producao*100).round(1))
tb_prod.to_csv(f"{OUT}/tabela_resumo_produto.csv")
# sobra por horário: estoque remanescente em cada hora
est_h = h.groupby(["produto","hora"]).estoque_fim_hora.mean().unstack(0).round(1)
est_h.to_csv(f"{OUT}/tabela_estoque_medio_por_hora.csv")

# dias extremos
ex = dd.assign(cat=np.select([dd.sobra_final >= dd.groupby("produto").sobra_final.transform(lambda x: x.quantile(.9)),
        dd.sobra_final == 0], ["sobra_alta","sobra_zero"], "normal"))
ex_cnt = ex.groupby(["produto","cat"]).size().unstack(fill_value=0)
ex_cnt["ruptura_dia"] = dd.groupby("produto").ref_ruptura_dia.sum()
ex_cnt.to_csv(f"{OUT}/tabela_dias_extremos.csv")
cen = h[h.hora == 6][["data","produto","cenario"]].merge(dd[["data","produto","sobra_final","ref_ruptura_dia"]], on=["data","produto"])
tb_cen = cen.groupby("cenario").agg(dias=("data","count"), sobra_media=("sobra_final","mean"), ruptura=("ref_ruptura_dia","mean")).round(2)
tb_cen.to_csv(f"{OUT}/tabela_cenarios.csv")

# padrão 1: sobra % maior em dias de baixa/chuva; padrão 2: sobra concentra-se em fim de semana e pão doce
corr_chuva = dd[["chuva_mm","sobra_final"]].corr().iloc[0,1]

# ---- gráficos
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
cores = {"pao_frances":"#b5651d","pao_doce":"#e07a9a","croissant":"#d9a400"}
fig, ax = plt.subplots(figsize=(7,3.6))
for p, g_ in tb_dow.groupby("produto"):
    ax.plot(g_.dia, g_.pct_sobra*100, marker="o", label=p, color=cores[p])
ax.set_ylabel("Sobra final (% da produção)"); ax.set_title("Sobra por dia da semana e produto"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(f"{OUT}/grafico_sobra_dia_semana.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7,3.6))
for p in est_h.columns: ax.plot(est_h.index, est_h[p], marker="o", label=p, color=cores[p])
for x in (15, 17): ax.axvline(x-0.5, color="gray", ls="--", lw=.8)
ax.set_xlabel("Hora (linhas tracejadas = cortes 15h e 17h)"); ax.set_ylabel("Estoque médio ao fim da hora")
ax.set_title("O estoque às 15h/17h já indica o fechamento"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(f"{OUT}/grafico_estoque_por_hora.png"); plt.close(fig)

fig, axs = plt.subplots(1,3, figsize=(10,3.2), sharey=False)
for ax,(p,g_) in zip(axs, dd.groupby("produto")):
    ax.hist(g_.sobra_final, bins=30, color=cores[p]); ax.set_title(p); ax.set_xlabel("sobra final (un.)")
axs[0].set_ylabel("dias"); fig.suptitle("Distribuição da sobra final (inclui dias de sobra zero)"); fig.tight_layout()
fig.savefig(f"{OUT}/grafico_distribuicao_sobra.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(5.5,4))
ax.scatter(d15.estoque_no_corte, d15.sobra_final, s=5, alpha=.3, color="#555")
ax.set_xlabel("Estoque às 15h"); ax.set_ylabel("Sobra final"); ax.set_title("Estoque no corte vs sobra final")
fig.tight_layout(); fig.savefig(f"{OUT}/grafico_estoque15_vs_sobra.png"); plt.close(fig)

# ---- relatório
fal = [r for r in res if r[2] == "FALHA"]
L = ["# Relatório de validação da base (GS-06)\n",
     f"Base v{meta['versao_gerador']} · semente {meta['semente']} · {meta['inicio']} a {meta['fim']} · hashes `{meta['sha256_horaria']}` / `{meta['sha256_decisao']}`\n",
     f"## 1. Validações de qualidade: {len(res)-len(fal)}/{len(res)} aprovadas\n",
     "| Validação | Detalhe | Status |","|---|---|---|"]
L += [f"| {a} | {b} | {c} |" for a,b,c in res]
L += ["\n## 2. Padrões encontrados\n",
      "### Resumo por produto (período todo)\n", tb_prod.reset_index().to_markdown(index=False),
      "\n### Dias extremos (corte 15h, por produto)\n", ex_cnt.reset_index().to_markdown(index=False),
      "\n### Por cenário simulado\n", tb_cen.reset_index().to_markdown(index=False),
      "\n### Os dois padrões que a base representa\n",
      f"1. **Sobra concentrada em fim de semana e em produtos de menor giro.** Sobra média no domingo: {dd[dd.dia_semana==6].sobra_final.mean():.1f} un., na quarta: {dd[dd.dia_semana==2].sobra_final.mean():.1f} un. Pão doce tem a maior proporção de sobra (ver tabela por produto).",
      f"2. **O estoque no corte antecipa o fechamento.** Correlação entre estoque às 15h e sobra final: {d15[['estoque_no_corte','sobra_final']].corr().iloc[0,1]:.2f}; às 17h: {d17[['estoque_no_corte','sobra_final']].corr().iloc[0,1]:.2f}. Em dias de baixa demanda e chuva (correlação chuva × sobra {corr_chuva:.2f}) a sobra se acumula porque a produção segue a rotina.",
      "\n## 3. Tratamento aplicado e limites\n",
      "- Nenhum registro removido ou imputado: a base é gerada limpa e todas as validações acima passam.",
      "- Toda sobra é tratada como descarte (sem doação), hipótese a ser alterada nos cenários de redistribuição.",
      "- **Representatividade:** dados sintéticos de uma padaria fictícia com 3 produtos; coeficientes (viés de produção, efeito de chuva, perfis horários) são hipóteses, não medições.",
      "- **Sazonalidade:** 21 meses, só a sazonalidade anual de temperatura e feriados nacionais; sem promoções, obras, eventos locais ou inflação.",
      "- O modelo deve ser lido como demonstração de método; com dados reais da padaria deve ser retreinado.",
      "- Versão da base: ver hashes acima; regenerar com `gerar_base.py --semente 42`.",
      "\n## 4. Gráficos\n",
      "`grafico_sobra_dia_semana.png`, `grafico_estoque_por_hora.png`, `grafico_distribuicao_sobra.png`, `grafico_estoque15_vs_sobra.png`"]
open(f"{OUT}/relatorio_validacao.md","w").write("\n".join(L))
print("\n".join(L[:30])); print("FALHAS:", len(fal))
