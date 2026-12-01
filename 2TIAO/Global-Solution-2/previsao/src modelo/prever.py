#!/usr/bin/env python3
"""Inferência a partir de previsao/: python "src modelo/prever.py" entrada.json [modelo/modelo_sobra.joblib]
Entrada: JSON com um objeto ou lista de objetos (contrato abaixo). Saída: JSON no stdout.

Entrada (por registro):
 data, produto (pao_frances|pao_doce|croissant), horario_corte (15|17), feriado, dia_pagamento (0/1),
 temp_max, chuva_mm, produzido_ate_corte, vendas_ate_corte, nao_atendida_ate_corte, estoque_no_corte,
 vendas_ultima_hora, vendas_penultima_hora, producao_planejada_restante
Saída (por registro): data, produto, horario_corte, sobra_prevista (unidades, >= 0), sobra_historica_referencia
"""
import sys, json
import joblib, numpy as np, pandas as pd

def main():
    ent = json.load(open(sys.argv[1]))
    reg = ent if isinstance(ent, list) else [ent]
    cam = sys.argv[2] if len(sys.argv) > 2 else "modelo/modelo_sobra.joblib"
    a = joblib.load(cam)
    df = pd.DataFrame(reg)
    dt = pd.to_datetime(df["data"])
    df["dia_semana"], df["mes"] = dt.dt.dayofweek, dt.dt.month
    df["estoque_projetado_sem_venda"] = df.estoque_no_corte + df.producao_planejada_restante
    df["ritmo_vendas_2h"] = (df.vendas_ultima_hora + df.vendas_penultima_hora) / 2
    df["giro_ate_corte"] = df.vendas_ate_corte / df.produzido_ate_corte.clip(lower=1)
    h = a["hist"].rename(columns={"sobra_final": "hist_sobra_prod_dow", "prev_hist": "hist_sobra_prod_dow"})
    df = df.merge(h, on=["produto","dia_semana"], how="left")
    df["hist_sobra_prod_dow"] = df["hist_sobra_prod_dow"].fillna(a["media_treino"])
    y = np.clip(a["modelo"].predict(df[a["features"]]), 0, None)
    out = [{"data": r.data, "produto": r.produto, "horario_corte": int(r.horario_corte),
            "sobra_prevista": round(float(v), 1), "sobra_historica_referencia": round(float(r.hist_sobra_prod_dow), 1)}
           for r, v in zip(df.itertuples(), y)]
    print(json.dumps(out if isinstance(ent, list) else out[0], ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
