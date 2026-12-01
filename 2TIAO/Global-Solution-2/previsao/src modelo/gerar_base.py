#!/usr/bin/env python3
"""GS-05 | Gerador reprodutível da base sintética de operação da padaria.

Uso:  python gerar_base.py --semente 42 --inicio 2025-01-01 --fim 2026-09-30 --saida data

Saídas:
  base_horaria.csv   -> 1 linha por data x produto x hora (operação completa)
  base_decisao.csv   -> 1 linha por data x produto x horário de corte (15h/17h),
                        só com informação disponível no corte + sobra_final (alvo/referência)
  metadata.json      -> semente, parâmetros, versão e contagens
"""
import argparse, json, hashlib
import numpy as np, pandas as pd

VERSAO = "1.0.0"
PRODUTOS = ["pao_frances", "pao_doce", "croissant"]
HORAS = list(range(6, 19))            # abre 6h, fecha 19h (última hora de venda = 18h)
LOTES = {6: .45, 10: .22, 13: .20, 16: .13}   # hora -> fração do plano diário
LOTES_PROD = {"croissant": {6: .50, 10: .20, 13: .18, 16: .12}}  # croissant: mais cedo
CORTES = [15, 17]                     # 15h: antes do último lote (16h); 17h: antes do fechamento

# perfil de demanda por hora (soma 1) — pico manhã, almoço e fim de tarde
PERFIL = {
 "pao_frances": [.07,.14,.13,.07,.05,.05,.09,.09,.06,.05,.08,.09,.03],
 "pao_doce":    [.04,.08,.10,.09,.07,.06,.07,.08,.09,.09,.09,.10,.04],
 "croissant":   [.08,.16,.15,.10,.07,.05,.06,.06,.06,.05,.06,.07,.03],
}
# demanda média diária por dia da semana (seg=0 ... dom=6)
DEM_BASE = {
 "pao_frances": [330,320,325,340,380,440,470],
 "pao_doce":    [90,85,88,95,110,150,160],
 "croissant":   [55,52,55,60,75,105,115],
}
# viés de produção (>1 produz acima da demanda média -> tende a sobrar)
VIES = {"pao_frances": 1.10, "pao_doce": 1.12, "croissant": 1.06}
SD_PLANO = {"pao_frances": .10, "pao_doce": .14, "croissant": .15}

FERIADOS = {"01-01","04-21","05-01","09-07","10-12","11-02","11-15","12-25"}

def contexto_diario(datas, rng):
    n = len(datas)
    mes = datas.month.values
    # temperatura sazonal (hemisfério sul) + ruído
    temp = 24 + 5*np.cos((mes-1)/12*2*np.pi) + rng.normal(0, 2.2, n)
    chuva_flag = rng.random(n) < np.where(np.isin(mes,[12,1,2,3]), .38, .20)
    chuva = np.where(chuva_flag, rng.gamma(2.0, 6.0, n), 0.0)
    feriado = np.array([d.strftime("%m-%d") in FERIADOS for d in datas])
    dia_pagto = np.isin(datas.day.values, [5,6,7,20])
    # cenários injetados: pico, baixa, normal
    u = rng.random(n)
    cenario = np.where(u < .06, "pico", np.where(u < .13, "baixa", "normal"))
    return pd.DataFrame({"data": datas, "temp_max": temp.round(1), "chuva_mm": chuva.round(1),
                         "feriado": feriado.astype(int), "dia_pagamento": dia_pagto.astype(int),
                         "cenario": cenario})

def simular(inicio, fim, semente):
    rng = np.random.default_rng(semente)
    datas = pd.date_range(inicio, fim, freq="D")
    ctx = contexto_diario(datas, rng)
    linhas = []
    for _, c in ctx.iterrows():
        dow = c.data.dayofweek
        fator = 1.0
        if c.chuva_mm > 10: fator *= 0.88
        if c.temp_max > 30: fator *= 0.95
        if c.feriado: fator *= 0.80
        if c.dia_pagamento: fator *= 1.06
        fator *= {"pico": 1.40, "baixa": 0.62, "normal": 1.0}[c.cenario]
        for p in PRODUTOS:
            dem_dia = DEM_BASE[p][dow] * fator * rng.lognormal(0, 0.07)
            # plano de produção definido pela rotina da padaria (não vê chuva nem cenário)
            plano = DEM_BASE[p][dow] * VIES[p] * max(rng.normal(1, SD_PLANO[p]), .6)
            estoque = 0.0
            for h, w in zip(HORAS, PERFIL[p]):
                lt = LOTES_PROD.get(p, LOTES)
                prod = round(plano * lt[h]) if h in lt else 0
                ini = estoque + prod
                dem_h = int(rng.poisson(max(dem_dia * w, 0.1)))
                venda = int(min(ini, dem_h))
                estoque = ini - venda
                linhas.append((c.data, dow, p, h, prod, dem_h, venda, dem_h - venda, int(ini), int(estoque)))
    h = pd.DataFrame(linhas, columns=["data","dia_semana","produto","hora","produzido_hora",
            "demanda_hora","vendas_hora","demanda_nao_atendida_hora","estoque_inicio_hora","estoque_fim_hora"])
    h = h.merge(ctx, on="data")
    h["data"] = h["data"].dt.strftime("%Y-%m-%d")
    return h

def montar_decisao(h):
    g = h.sort_values(["data","produto","hora"])
    fech = g[g.hora == 18].set_index(["data","produto"])["estoque_fim_hora"].rename("sobra_final")
    prod_dia = g.groupby(["data","produto"])["produzido_hora"].sum().rename("producao_total_dia")
    vend_dia = g.groupby(["data","produto"])["vendas_hora"].sum().rename("vendas_total_dia")
    nao_at = g.groupby(["data","produto"])["demanda_nao_atendida_hora"].sum().rename("nao_atendida_total_dia")
    out = []
    for corte in CORTES:
        a = g[g.hora < corte].groupby(["data","produto"]).agg(
            produzido_ate_corte=("produzido_hora","sum"), vendas_ate_corte=("vendas_hora","sum"),
            nao_atendida_ate_corte=("demanda_nao_atendida_hora","sum"))
        ult = g[g.hora == corte-1].set_index(["data","produto"])
        a["estoque_no_corte"] = ult["estoque_fim_hora"]
        a["vendas_ultima_hora"] = ult["vendas_hora"]
        pen = g[g.hora == corte-2].set_index(["data","produto"])
        a["vendas_penultima_hora"] = pen["vendas_hora"]
        # plano de produção ainda por vir (conhecido da rotina da padaria no corte)
        a["producao_planejada_restante"] = g[g.hora >= corte].groupby(["data","produto"])["produzido_hora"].sum()
        a["horario_corte"] = corte
        a = a.reset_index()
        ctx = g[g.hora == 6][["data","produto","dia_semana","temp_max","chuva_mm","feriado","dia_pagamento"]]
        a = a.merge(ctx, on=["data","produto"])
        out.append(a)
    d = pd.concat(out).merge(fech.reset_index(), on=["data","produto"])
    d = d.merge(prod_dia.reset_index(), on=["data","produto"]).merge(vend_dia.reset_index(), on=["data","produto"])
    d = d.merge(nao_at.reset_index(), on=["data","produto"])
    d["mes"] = pd.to_datetime(d["data"]).dt.month
    d["descarte_final"] = d["sobra_final"]       # hipótese: toda sobra é descartada
    d["ruptura_dia"] = (d["nao_atendida_total_dia"] > 0).astype(int)
    d = d.rename(columns={"producao_total_dia":"ref_producao_total_dia","vendas_total_dia":"ref_vendas_total_dia",
                          "nao_atendida_total_dia":"ref_nao_atendida_total_dia","descarte_final":"ref_descarte_final",
                          "ruptura_dia":"ref_ruptura_dia"})
    cols = ["data","produto","horario_corte","dia_semana","mes","feriado","dia_pagamento","temp_max","chuva_mm",
            "produzido_ate_corte","vendas_ate_corte","nao_atendida_ate_corte","estoque_no_corte",
            "vendas_ultima_hora","vendas_penultima_hora","producao_planejada_restante",
            "sobra_final","ref_descarte_final","ref_producao_total_dia","ref_vendas_total_dia",
            "ref_nao_atendida_total_dia","ref_ruptura_dia"]
    return d[cols].sort_values(["data","produto","horario_corte"]).reset_index(drop=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--semente", type=int, default=42)
    ap.add_argument("--inicio", default="2025-01-01")
    ap.add_argument("--fim", default="2026-09-30")
    ap.add_argument("--saida", default="data")
    a = ap.parse_args()
    import os; os.makedirs(a.saida, exist_ok=True)
    h = simular(a.inicio, a.fim, a.semente)
    d = montar_decisao(h)
    ph, pd_ = f"{a.saida}/base_horaria.csv", f"{a.saida}/base_decisao.csv"
    h.to_csv(ph, index=False); d.to_csv(pd_, index=False)
    sha = lambda p: hashlib.sha256(open(p,"rb").read()).hexdigest()[:16]
    meta = {"versao_gerador": VERSAO, "semente": a.semente, "inicio": a.inicio, "fim": a.fim,
            "produtos": PRODUTOS, "horarios_corte": CORTES, "linhas_horaria": len(h), "linhas_decisao": len(d),
            "sha256_horaria": sha(ph), "sha256_decisao": sha(pd_)}
    json.dump(meta, open(f"{a.saida}/metadata.json","w"), indent=2, ensure_ascii=False)
    print(json.dumps(meta, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
