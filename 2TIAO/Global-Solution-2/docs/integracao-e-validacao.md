# Integração e validação

## Da previsão ao painel

O integrador executa o modelo HistGradientBoosting versionado na pasta `previsao/` com as variáveis disponíveis nos cortes das 15h e 17h. Ele converte a saída para o contrato v1, limita cada previsão à quantidade disponível e envia os cenários ao agente. O painel identifica a origem da previsão e solicita confirmação para registrar a decisão. O recibo inclui cenário, produto, corte, quantidade, motivo, origem e versões.

O último lote começa às 16h e o fechamento é às 19h, conforme a base do modelo. [Guia de execução](../src/README.md) · [Relatório da regressão](../previsao/modelo/relatorio_gs08.md)

## Avaliação nas datas reservadas

| Indicador | Resultado |
| --- | ---: |
| Período sintético de teste | 27/06 a 30/09/2026 |
| Datas, produtos e cortes | 96 datas × 3 produtos × 2 cortes |
| MAE da referência histórica | 26,10 un. |
| MAE do modelo antes do limite de estoque | 4,03 un. |
| MAE da previsão usada no painel | 4,02 un. |
| Previsões limitadas ao estoque mais a produção planejada | 9 de 576 |

O MAE mede erro de previsão em unidades. O relatório do modelo também registra subestimação média de 10 unidades entre as grandes sobras analisadas. A base sintética tem uma operação mais regular que a de uma padaria real. As métricas descrevem esse teste e precisam de validação em piloto. [Métricas detalhadas da regressão](../previsao/modelo/metricas_teste.csv)

## Simulação de impacto

Foi usada a demanda horária da base nas 288 combinações de produto e dia. As alternativas partem do mesmo estoque às 15h, seguem a mesma trajetória de demanda e preservam a ordem das vendas e do lote das 16h. A operação habitual reproduziu as vendas, o estoque final e a demanda não atendida da base horária em todas as combinações.

A simulação presume adesão total à alternativa testada. Para redistribuição, a capacidade simulada é de 18 unidades por produto e dia, com reserva às 17h, confirmação até 17h35 e retirada da quantidade reservada. O estoque elegível foi assumido igual ao estoque disponível no corte. A elegibilidade e a retirada precisam ser verificadas num piloto.

| Alternativa | Descarte | Descarte evitado | Unidades redistribuídas | Demanda não atendida |
| --- | ---: | ---: | ---: | ---: |
| Operação habitual | 8.512 un. | — | 0 un. | 1.645 un. |
| Ajuste do lote | 4.702 un. | 3.810 un. (44,8%) | 0 un. | 1.701 un. |
| Redistribuição | 6.179 un. | 2.333 un. (27,4%) | 2.360 un. | 1.672 un. |

Os totais cobrem o período entre as 15h e o fechamento. O ajuste reduziu mais o descarte neste teste sintético, com 56 unidades adicionais de demanda não atendida. A redistribuição acrescentou 27 unidades de demanda não atendida. O balanço conta cada unidade com um único destino. A redução percentual é indefinida quando o descarte habitual é zero. [Totais por produto em JSON](resultados-simulados.json)

## Matriz de validação

Foram verificadas as 576 observações no esquema v1. A POC foi compilada localmente e aberta com as previsões do modelo. O pipeline completo rodou numa cópia separada com as dependências instaladas em uma nova venv. Ele reproduziu os hashes das duas bases sintéticas e o MAE do teste original. Foram usados Python 3.12, Node.js 24, contrato 1.0 e agente 1.1.

| Caso | Resultado esperado | Resultado observado |
| --- | --- | --- |
| Croissant em 27/06, 15h, previsão de 41,9 un. | Ajustar lote e usar prazo das 16h. | Recomendação de reduzir 16 un. e prazo até 16h. |
| Croissant em 27/06, 17h, previsão de 44,6 un. | Limitar a oferta pela capacidade. Registrar uma decisão confirmada. | Oferta de 18 un. e API HTTP 200 com recibo, motivo e origem do modelo. |
| Croissant em 30/06, 15h, previsão de 6,7 un. | Manter o plano. | API retornou a orientação de manter o plano. |
| Quantidade alterada ou corte às 18h | Bloquear a confirmação. | API retornou HTTP 400 nos dois casos. |
| Estoque ausente e cenário sem retirada | Revisar dados ou manter o plano com motivo. | Testes com os exemplos do contrato passaram. |
| Demanda às 15h superior ao estoque | Manter a ruptura anterior ao lote das 16h. | Teste de balanço registrou a ruptura mesmo com estoque reposto às 16h. |
| Descarte habitual igual a zero | Deixar a taxa percentual sem valor. | Teste confirmou denominador zero. |

Trecho da verificação:

```text
14 testes automatizados aprovados.
API: 96 datas, 576 previsões, 288 comparações, origem model.
Corte 15h: 41,9 un. -> redução 16 un., prazo 16h; caso baixo 6,7 un. -> manter.
Corte 17h: 44,6 un. -> oferta 18 un.; confirmação 200 e recibo v1.1.
Quantidade divergente e corte inválido rejeitados com 400.
```

A aprovação fica na sessão do navegador. A POC usa dados sintéticos da operação da padaria. A capacidade real, a elegibilidade, a demanda e o efeito das recomendações precisam ser verificados numa operação acompanhada.

## Reproduzir

Siga a instalação do [guia de execução](../src/README.md). Na raiz do repositório e com a venv ativa:

```sh
python -m unittest discover -s src -v
python src/integrar_previsao.py
python src/serve.py --model-run-dir src/gerados
```

O arquivo `src/gerados/resumo.json` reúne os indicadores. As trajetórias e as previsões usadas no painel são exportadas na mesma pasta.
