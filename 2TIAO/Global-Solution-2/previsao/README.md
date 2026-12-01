# Padaria — Previsão de sobra no fechamento (GS 2026.2)

POC que prevê a **sobra de produtos no fechamento** da padaria a partir do que se sabe
no horário de decisão (**15h**, antes do último lote das 16h, e **17h**, antes do fechamento às 19h).

Produtos simulados: pão francês, pão doce e croissant.

## Estrutura

```
src modelo/
  gerar_base.py          GS-05  gera a base sintética (reprodutível por semente)
  validar_base.py        GS-06  validações de qualidade + análise de padrões
  preparar_variaveis.py  GS-07  variáveis, alvo e partições treino/validação/teste (cronológicas)
  treinar_modelo.py      GS-08  regressão vs. média histórica, métricas (MAE)
  prever.py                     inferência: JSON de entrada -> JSON de saída
data/                    base_horaria.csv, base_decisao.csv, metadata.json, dicionario_de_dados.md
modelo/                  partições, modelo_sobra.joblib, métricas, relatório GS-08
relatorios/gs06/         relatório de validação, tabelas e gráficos
exemplos/                exemplo_entrada.json / exemplo_saida.json (contrato dos módulos)
```

## Como rodar

Execute os comandos na pasta `previsao/`, com Python 3.12 ou superior e as dependências nas versões indicadas.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Pipeline completo (regenera tudo com a semente 42):

```bash
bash rodar_tudo.sh               # Windows: rode os comandos a seguir um a um
```

Ou etapa por etapa:

```bash
python "src modelo/gerar_base.py" --semente 42 --inicio 2025-01-01 --fim 2026-09-30 --saida data
python "src modelo/validar_base.py" data relatorios/gs06
python "src modelo/preparar_variaveis.py" data modelo
python "src modelo/treinar_modelo.py" modelo
```

## Fazer uma previsão

```bash
python "src modelo/prever.py" exemplos/exemplo_entrada.json
```

Aceita um objeto ou uma lista de objetos. O formato de inferência está em `exemplos/` e no cabeçalho de `src modelo/prever.py`. O integrador converte a saída para o contrato do painel. [Executar a POC integrada](../src/README.md)

## Resultados (GS-08)

MAE de validação (unidades): referência histórica 25,87 · Ridge 4,77 · **HistGradientBoosting 3,98** (modelo escolhido).
Detalhes em `modelo/relatorio_gs08.md`.

## Reprodutibilidade

Mesma semente + mesmas datas = mesma base (hash em `data/metadata.json`).
Teste cronológico: 2026-06-27 a 2026-09-30.
