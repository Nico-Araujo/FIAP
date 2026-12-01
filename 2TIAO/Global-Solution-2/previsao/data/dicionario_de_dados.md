# Dicionário de dados — Base sintética da padaria (GS-05)

Gerador: `gerar_base.py` v1.0.0 · semente padrão **42** · período 2025-01-01 a 2026-09-30 · `metadata.json` guarda hash e contagens.
Regenerar: `python gerar_base.py --semente 42 --inicio 2025-01-01 --fim 2026-09-30 --saida data`

## Granularidade
- **base_horaria.csv**: 1 linha = data × produto × hora (6h–18h). Operação completa do dia.
- **base_decisao.csv**: 1 linha = data × produto × horário de corte (15h ou 17h). Só traz o que se sabe no corte; `sobra_final` é o alvo e as colunas `ref_*` são referência de fechamento (NÃO usar como entrada do modelo).

## base_horaria.csv
| coluna | unidade | descrição |
|---|---|---|
| data | AAAA-MM-DD | dia |
| dia_semana | 0–6 | 0 = segunda … 6 = domingo |
| produto | texto | pao_frances, pao_doce, croissant |
| hora | h | hora de venda (6 a 18; fecha às 19h) |
| produzido_hora | unidades | lote que entra no início da hora (lotes às 6h, 10h, 13h e 16h) |
| demanda_hora | unidades | demanda real da hora (inclui a que não foi atendida) |
| vendas_hora | unidades | min(estoque disponível, demanda) |
| demanda_nao_atendida_hora | unidades | ruptura da hora = demanda − vendas |
| estoque_inicio_hora | unidades | estoque anterior + lote da hora |
| estoque_fim_hora | unidades | estoque após vendas; às 18h = sobra final |
| temp_max, chuva_mm | °C, mm | contexto do dia |
| feriado, dia_pagamento | 0/1 | feriado nacional; dias 5, 6, 7 e 20 |
| cenario | texto | normal, pico (demanda ×1,4) ou baixa (×0,62) — rótulo da simulação, para análise |

## base_decisao.csv
| coluna | unidade | descrição |
|---|---|---|
| horario_corte | h | 15 (antes do último lote) ou 17 (antes do fechamento) |
| produzido_ate_corte, vendas_ate_corte, nao_atendida_ate_corte | unidades | acumulado das horas < corte |
| estoque_no_corte | unidades | estoque ao fim da hora corte−1 |
| vendas_ultima_hora, vendas_penultima_hora | unidades | ritmo recente de vendas |
| producao_planejada_restante | unidades | lotes que ainda entram (plano da rotina; 15h = lote das 16h, 17h = 0) |
| sobra_final | unidades | **ALVO**: estoque às 19h |
| ref_descarte_final | unidades | = sobra_final (hipótese: toda sobra é descartada) |
| ref_producao_total_dia, ref_vendas_total_dia, ref_nao_atendida_total_dia, ref_ruptura_dia | unid./0-1 | totais do dia, só para avaliação/análise |

## Hipóteses (documentar no relatório)
1. Demanda média por dia da semana e produto; sábado e domingo mais fortes.
2. Chuva forte (>10 mm) −12%, calor (>30 °C) −5%, feriado −20%, dia de pagamento +6%, ruído log-normal.
3. A padaria planeja a produção pela rotina do dia da semana com viés de +6% a +12% sobre a demanda média e ruído de 10–15%. Ela não enxerga chuva nem picos, o que gera sobras altas e rupturas.
4. Cenários injetados: ~6% dias de pico, ~7% de baixa; sobra zero ou ruptura ocorrem naturalmente.
5. Vendas por hora seguem perfil (picos de manhã, almoço e fim de tarde) com ruído de Poisson.
6. Sobra fica sem destino alternativo (descarte integral); doação entra como cenário na etapa de recomendação.
7. Dados sintéticos: não representam uma padaria real; limites de representatividade serão registrados no GS-06.
