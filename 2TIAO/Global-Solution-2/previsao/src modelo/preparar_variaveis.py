#!/usr/bin/env python3
"""GS-07 | Variáveis, alvo e partições cronológicas (sem vazamento).
Saídas em modelo/: treino.csv, validacao.csv, teste.csv, particoes.json, variaveis.csv, historico_treino.csv"""
import json, os, sys
import pandas as pd

DATA = sys.argv[1] if len(sys.argv) > 1 else "data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "modelo"
os.makedirs(OUT, exist_ok=True)
d = pd.read_csv(f"{DATA}/base_decisao.csv")

ALVO = "sobra_final"
VARIAVEIS = [  # (nome, disponível em, descrição)
 ("produto", "início do dia", "produto (categoria)"),
 ("horario_corte", "momento da decisão", "15 ou 17"),
 ("dia_semana", "início do dia", "0=seg … 6=dom"),
 ("mes", "início do dia", "mês do ano"),
 ("feriado", "início do dia", "0/1"),
 ("dia_pagamento", "início do dia", "dias 5, 6, 7 e 20"),
 ("temp_max", "início do dia", "previsão de temperatura máxima"),
 ("chuva_mm", "início do dia", "previsão de chuva"),
 ("produzido_ate_corte", "no corte", "unidades já produzidas"),
 ("vendas_ate_corte", "no corte", "vendas acumuladas até o corte"),
 ("nao_atendida_ate_corte", "no corte", "demanda perdida até o corte"),
 ("estoque_no_corte", "no corte", "estoque ao fim da hora anterior ao corte"),
 ("vendas_ultima_hora", "no corte", "vendas na hora corte−1"),
 ("vendas_penultima_hora", "no corte", "vendas na hora corte−2"),
 ("producao_planejada_restante", "no corte", "lotes ainda planejados (plano da rotina)"),
 ("estoque_projetado_sem_venda", "derivada no corte", "estoque_no_corte + producao_planejada_restante"),
 ("ritmo_vendas_2h", "derivada no corte", "média de vendas das duas últimas horas"),
 ("giro_ate_corte", "derivada no corte", "vendas_ate_corte / (produzido_ate_corte)"),
 ("hist_sobra_prod_dow", "estatística do treino", "média histórica de sobra por produto × dia da semana (só do treino)"),
]
EXCLUIDAS = ["ref_descarte_final","ref_producao_total_dia","ref_vendas_total_dia","ref_nao_atendida_total_dia","ref_ruptura_dia"]

# partição cronológica por data inteira (todos os cortes e produtos do mesmo dia ficam juntos)
datas = sorted(d.data.unique()); n = len(datas)
i1, i2 = int(n*.70), int(n*.85)
part = {"treino": datas[:i1], "validacao": datas[i1:i2], "teste": datas[i2:]}
d["particao"] = d.data.map({x: k for k, v in part.items() for x in v})

# transformações derivadas (só usam informação do próprio registro)
d["estoque_projetado_sem_venda"] = d.estoque_no_corte + d.producao_planejada_restante
d["ritmo_vendas_2h"] = (d.vendas_ultima_hora + d.vendas_penultima_hora) / 2
d["giro_ate_corte"] = d.vendas_ate_corte / d.produzido_ate_corte.clip(lower=1)

# estatísticas históricas: ajustadas SOMENTE no treino
tr = d[d.particao == "treino"]
hist = tr.groupby(["produto","dia_semana"])[ALVO].mean().rename("hist_sobra_prod_dow").reset_index()
hist.to_csv(f"{OUT}/historico_treino.csv", index=False)
d = d.merge(hist, on=["produto","dia_semana"], how="left")

cols = ["data","particao"] + [v[0] for v in VARIAVEIS] + [ALVO]
d = d[cols]
for k in part:
    d[d.particao == k].to_csv(f"{OUT}/{k}.csv", index=False)

info = {k: {"inicio": v[0], "fim": v[-1], "dias": len(v), "registros": int((d.particao == k).sum())} for k, v in part.items()}
info["alvo"] = ALVO + " (unidades de sobra no fechamento, 19h)"
info["excluidas_por_vazamento"] = EXCLUIDAS
info["ajustes_no_treino"] = ["hist_sobra_prod_dow (média por produto × dia da semana)"]
json.dump(info, open(f"{OUT}/particoes.json","w"), indent=2, ensure_ascii=False)
pd.DataFrame(VARIAVEIS, columns=["variavel","disponivel_em","descricao"]).to_csv(f"{OUT}/variaveis.csv", index=False)
# checagens
assert max(part["treino"]) < min(part["validacao"]) and max(part["validacao"]) < min(part["teste"])
assert not set(d.columns) & set(EXCLUIDAS)
print(json.dumps(info, indent=2, ensure_ascii=False))
