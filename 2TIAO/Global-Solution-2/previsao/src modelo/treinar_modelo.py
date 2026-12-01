#!/usr/bin/env python3
"""GS-08 | Regressão de sobra vs média histórica. Mesmo teste, mesmas condições de previsão.
Saídas em modelo/: modelo_sobra.joblib, metricas_teste.csv, metricas_validacao.csv, previsoes_teste.csv,
casos_subestimados.csv, grafico_previsto_vs_real.png, modelo_info.json"""
import json, sys, joblib
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error as mae
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

M = sys.argv[1] if len(sys.argv) > 1 else "modelo"
tr, va, te = (pd.read_csv(f"{M}/{k}.csv") for k in ("treino","validacao","teste"))
ALVO = "sobra_final"
CAT = ["produto"]
NUM = ["horario_corte","dia_semana","mes","feriado","dia_pagamento","temp_max","chuva_mm","produzido_ate_corte",
       "vendas_ate_corte","nao_atendida_ate_corte","estoque_no_corte","vendas_ultima_hora","vendas_penultima_hora",
       "producao_planejada_restante","estoque_projetado_sem_venda","ritmo_vendas_2h","giro_ate_corte","hist_sobra_prod_dow"]
FEATS = CAT + NUM

# ---- referência histórica: média de sobra por produto × dia da semana (calculada no treino)
hist = tr.groupby(["produto","dia_semana"])[ALVO].mean().rename("prev_hist").reset_index()
def prev_hist(df): return df.merge(hist, on=["produto","dia_semana"], how="left")["prev_hist"].fillna(tr[ALVO].mean()).values

def ct(scale):
    return ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore"), CAT),
                              ("n", StandardScaler() if scale else "passthrough", NUM)])
candidatos = {
  "ridge": Pipeline([("p", ct(True)), ("m", Ridge(alpha=1.0))]),
  "hist_gradient_boosting": Pipeline([("p", ct(False)), ("m", HistGradientBoostingRegressor(
        max_depth=4, learning_rate=0.06, max_iter=300, l2_regularization=1.0, random_state=42))]),
}
def prever(m, df): return np.clip(m.predict(df[FEATS]), 0, None)   # contrato: previsões não negativas

# ---- seleção na validação (o teste só é usado uma vez, no final)
val = {"referencia_historica": mae(va[ALVO], prev_hist(va))}
for n, m in candidatos.items():
    m.fit(tr[FEATS], tr[ALVO]); val[n] = mae(va[ALVO], prever(m, va))
pd.Series(val, name="MAE_validacao").round(3).to_csv(f"{M}/metricas_validacao.csv")
melhor = min(candidatos, key=lambda n: val[n])
# refit com treino+validação preservando a ordem temporal
modelo = candidatos[melhor]
full = pd.concat([tr, va]); modelo.fit(full[FEATS], full[ALVO])

# ---- teste: ambas as previsões nas mesmas condições
te = te.copy()
te["prev_historica"] = prev_hist(te).round(1)
te["prev_modelo"] = prever(modelo, te).round(1)
te["erro_modelo"] = te.prev_modelo - te[ALVO]      # negativo = subestimou
te["erro_hist"] = te.prev_historica - te[ALVO]

def tabela(df, chaves):
    g = df.groupby(chaves) if chaves else [("geral", df)]
    linhas = []
    for k, x in g:
        linhas.append({**({c: v for c, v in zip(chaves, k if isinstance(k, tuple) else (k,))} if chaves else {"grupo": "geral"}),
            "n": len(x), "sobra_media": round(x[ALVO].mean(),1),
            "MAE_historico": round(x.erro_hist.abs().mean(),2), "MAE_modelo": round(x.erro_modelo.abs().mean(),2),
            "ganho_%": round((1 - x.erro_modelo.abs().mean()/x.erro_hist.abs().mean())*100,1)})
    return pd.DataFrame(linhas)
met = pd.concat([tabela(te, []), tabela(te, ["produto"]), tabela(te, ["horario_corte"]), tabela(te, ["produto","horario_corte"])], ignore_index=True)
met.to_csv(f"{M}/metricas_teste.csv", index=False)
te.drop(columns=["particao"]).to_csv(f"{M}/previsoes_teste.csv", index=False)

# grandes sobras subestimadas
sub = te[(te[ALVO] >= te[ALVO].quantile(.9))].assign(subestimado=lambda x: x[ALVO] - x.prev_modelo).sort_values("subestimado", ascending=False)
sub[["data","produto","horario_corte","chuva_mm","estoque_no_corte",ALVO,"prev_modelo","prev_historica","subestimado"]].head(25).to_csv(f"{M}/casos_subestimados.csv", index=False)
rel = (sub.subestimado.clip(lower=0)).mean()

fig, axs = plt.subplots(1, 2, figsize=(9,4), sharex=True, sharey=True)
for ax, col, t in zip(axs, ["prev_historica","prev_modelo"], ["Média histórica","Regressão"]):
    for c, g in te.groupby("horario_corte"): ax.scatter(g[ALVO], g[col], s=6, alpha=.4, label=f"{c}h")
    ax.plot([0,te[ALVO].max()],[0,te[ALVO].max()],"k--",lw=.8); ax.set_title(t); ax.set_xlabel("sobra real")
axs[0].set_ylabel("sobra prevista"); axs[0].legend(frameon=False); fig.tight_layout(); fig.savefig(f"{M}/grafico_previsto_vs_real.png", dpi=130)

joblib.dump({"modelo": modelo, "features": FEATS, "hist": hist, "media_treino": float(tr[ALVO].mean())}, f"{M}/modelo_sobra.joblib")
info = {"modelo_escolhido": melhor, "MAE_validacao": {k: round(v,3) for k,v in val.items()}, "features": FEATS,
        "versao_base_treino": "treino 2025-01-01..2026-03-22 + validação 2026-03-23..2026-06-26 (refit)",
        "teste": "2026-06-27..2026-09-30", "subestimacao_media_top10pct_sobras": round(float(rel),1), "semente": 42,
        "inferencia": "python prever.py entrada.json"}
json.dump(info, open(f"{M}/modelo_info.json","w"), indent=2, ensure_ascii=False)
print(met.to_string(index=False)); print(json.dumps(info, indent=1, ensure_ascii=False))
