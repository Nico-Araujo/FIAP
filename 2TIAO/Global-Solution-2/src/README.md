# Agente e painel de sobras

O agente em Python aplica as regras do [contrato v1](../docs/escopo-e-contrato.md). O painel em React carrega os cenários, apresenta a recomendação por produto e permite aprovar ou dispensar uma sugestão.

## Executar com o modelo treinado

Com Node.js 20 ou superior e Python 3.12 ou superior, execute na raiz do repositório:

```sh
python3 -m venv previsao/.venv
source previsao/.venv/bin/activate
python -m pip install -r previsao/requirements.txt
npm --prefix src ci
npm --prefix src run build
python src/integrar_previsao.py
python src/serve.py --model-run-dir src/gerados
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000). O painel identifica a origem como “Previsões do modelo treinado”. Os cortes são às 15h e às 17h. O último lote começa às 16h e o fechamento é às 19h. Para usar outra porta, passe `--port 8001` ao servidor.

## Usar os exemplos do contrato

Após compilar, execute `python src/serve.py` para abrir os exemplos de 7 e 8 de novembro. Eles incluem sobra alta, baixa, dados incompletos e retirada indisponível. O painel pede confirmação e guarda o recibo da decisão na sessão do navegador.

## Comparar as alternativas

A execução integrada recalcula as previsões nas datas reservadas do modelo. A demanda vem da base horária sintética. Para cada produto com os dois cortes completos, o painel compara operação habitual, ajuste do lote e redistribuição. As alternativas partem do mesmo estoque e da mesma demanda. A confirmação registra uma decisão demonstrativa sem alterar as fotografias da operação habitual.

O integrador gera `src/gerados/cenarios.json`, `demanda.json` e `resumo.json`. A capacidade padrão é de 18 unidades por produto e dia. Use `--pickup-capacity` no integrador para avaliar outra capacidade. Para exportar a comparação por produto e data, rode:

```sh
python src/simulation.py --scenario-file src/gerados/cenarios.json --demand-file src/gerados/demanda.json
```

## Usar outro arquivo de previsões

```sh
python src/serve.py --scenario-file caminho/cenarios.json --demand-file caminho/demanda.json
```

`--scenario-file` recebe uma lista de cenários v1 com `forecast` por observação. A entrada pode omitir `recommendation`, pois o agente a calcula. A comparação recebe a demanda entre 15h e 17h e entre 17h e 19h no formato de [demanda-demonstracao.json](demanda-demonstracao.json). Para representar a ordem do lote das 16h, inclua `demand_15_to_16_units` dentro do total do primeiro período. A simulação confere se a operação habitual reproduz o estoque das 17h.

## Módulos

| Arquivo | Função |
| --- | --- |
| `agent.py` | Avalia uma observação v1 e valida a confirmação humana. |
| `integrar_previsao.py` | Executa o modelo e exporta cenários, demanda e métricas do teste. |
| `scenarios.py` | Carrega os exemplos ou um arquivo v1 e valida as entradas. |
| `simulation.py` | Aplica as três alternativas à mesma trajetória de demanda. |
| `serve.py` | Serve o painel e os endpoints `GET /api/scenarios` e `POST /api/decisions`. |
| `panel.jsx` | Seleção de cenários, recomendações, decisões e comparação. |
| `test_agent.py`, `test_integration.py` | Verificam agente, entrada e simulação. |

Os cenários retornados em `GET /api/scenarios` mantêm o contrato v1. A resposta traz a comparação em uma coleção separada. Para rodar os testes da raiz:

```sh
python -m unittest discover -s src -v
```
