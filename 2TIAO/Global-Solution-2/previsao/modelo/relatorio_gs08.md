# GS-08 — Regressão de sobra vs média histórica

**Teste:** 2026-06-27 a 2026-09-30 (576 registros = 96 dias × 3 produtos × 2 cortes), nunca usado para escolher modelo.
**Referência:** média histórica de sobra por produto × dia da semana, calculada só no treino.
**Modelo:** HistGradientBoostingRegressor (escolhido na validação; MAE val. 3,98 vs ridge 4,77 vs referência 25,87), refit em treino+validação, previsões limitadas a ≥ 0.

| Grupo | Sobra média | MAE histórico | MAE modelo | Ganho |
|---|---|---|---|---|
| Geral | 29,6 | 26,10 | 4,03 | 84,5% |
| Pão francês | 55,6 | 49,66 | 6,82 | 86,3% |
| Pão doce | 22,4 | 18,35 | 3,35 | 81,8% |
| Croissant | 10,6 | 10,28 | 1,94 | 81,1% |
| Corte 15h | 29,6 | 26,10 | 4,58 | 82,4% |
| Corte 17h | 29,6 | 26,10 | 3,49 | 86,6% |

(detalhe por produto × horário em `metricas_teste.csv`)

## Leitura honesta
- O ganho é grande porque os dados são sintéticos e o estoque no corte + produção planejada já explicam quase toda a sobra. Com dados reais o MAE será maior; **não vender 84% como resultado esperado**, e sim como prova de método.
- A média histórica é uma referência fraca: ignora o estoque do dia.
- Grandes sobras (top 10%) são subestimadas em média 10,0 un. (lista em `casos_subestimados.csv`): são dias extremos com estoque no corte acima do que o modelo viu no treino (ex.: 13/09 pão francês, estoque 318 e sobra real 335, previsto 263). Modelos de árvore não extrapolam além do treino; a chuva não explica esses casos.
- Previsão às 17h é melhor que às 15h, pois restam só 2 horas de incerteza.

## Contrato de inferência
`python prever.py exemplo_entrada.json` → `exemplo_saida.json` (campos descritos no topo de `prever.py`). Semente 42; base v1.0.0.
