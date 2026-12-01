# Relatório de validação da base (GS-06)

Base v1.0.0 · semente 42 · 2025-01-01 a 2026-09-30 · hashes `dd61ea6ebcd45191` / `36821463db8a39ea`

## 1. Validações de qualidade: 16/16 aprovadas

| Validação | Detalhe | Status |
|---|---|---|
| Chave única horária (data, produto, hora) | 24882 linhas | OK |
| Chave única decisão (data, produto, corte) | 3828 linhas | OK |
| Dados ausentes (horária) | 0 nulos | OK |
| Dados ausentes (decisão) | 0 nulos | OK |
| Quantidades negativas (horária) | 0 negativos | OK |
| Quantidades negativas (decisão) | 0 negativos | OK |
| Vendas acima do estoque disponível | 0 linhas | OK |
| Calendário completo (sem dias faltando) | 638 dias esperados | OK |
| Cobertura de horas (13 por dia e produto) |  | OK |
| Balanço do dia: produzido − vendido − sobra = 0 | máx |erro| = 0 | OK |
| Balanço por hora: início − vendas = fim |  | OK |
| Continuidade: estoque fim(h) + lote(h+1) = início(h+1) |  | OK |
| Destino da sobra: descarte = sobra (hipótese: sem doação) |  | OK |
| Demanda = vendas + não atendida |  | OK |
| Corte 17h: nada por produzir |  | OK |
| Sem vazamento: vendas até 15h ≤ vendas até 17h |  | OK |

## 2. Padrões encontrados

### Resumo por produto (período todo)

| produto     |   producao |   vendas |   descarte |   pct_desperdicio |
|:------------|-----------:|---------:|-----------:|------------------:|
| croissant   |      49603 |    42872 |       6731 |              13.6 |
| pao_doce    |      79848 |    66410 |      13438 |              16.8 |
| pao_frances |     260019 |   224893 |      35126 |              13.5 |

### Dias extremos (corte 15h, por produto)

| produto     |   normal |   sobra_alta |   sobra_zero |   ruptura_dia |
|:------------|---------:|-------------:|-------------:|--------------:|
| croissant   |      368 |           66 |          204 |           268 |
| pao_doce    |      401 |           67 |          170 |           161 |
| pao_frances |      403 |           64 |          171 |           167 |

### Por cenário simulado

| cenario   |   dias |   sobra_media |   ruptura |
|:----------|-------:|--------------:|----------:|
| baixa     |    156 |         90.76 |      0.01 |
| normal    |   1653 |         24.81 |      0.3  |
| pico      |    105 |          1.27 |      0.94 |

### Os dois padrões que a base representa

1. **Sobra concentrada em fim de semana e em produtos de menor giro.** Sobra média no domingo: 40.6 un., na quarta: 20.5 un. Pão doce tem a maior proporção de sobra (ver tabela por produto).
2. **O estoque no corte antecipa o fechamento.** Correlação entre estoque às 15h e sobra final: 0.94; às 17h: 0.96. Em dias de baixa demanda e chuva (correlação chuva × sobra 0.10) a sobra se acumula porque a produção segue a rotina.

## 3. Tratamento aplicado e limites

- Nenhum registro removido ou imputado: a base é gerada limpa e todas as validações acima passam.
- Toda sobra é tratada como descarte (sem doação), hipótese a ser alterada nos cenários de redistribuição.
- **Representatividade:** dados sintéticos de uma padaria fictícia com 3 produtos; coeficientes (viés de produção, efeito de chuva, perfis horários) são hipóteses, não medições.
- **Sazonalidade:** 21 meses, só a sazonalidade anual de temperatura e feriados nacionais; sem promoções, obras, eventos locais ou inflação.
- O modelo deve ser lido como demonstração de método; com dados reais da padaria deve ser retreinado.
- Versão da base: ver hashes acima; regenerar com `gerar_base.py --semente 42`.

## 4. Gráficos

`grafico_sobra_dia_semana.png`, `grafico_estoque_por_hora.png`, `grafico_distribuicao_sobra.png`, `grafico_estoque15_vs_sobra.png`