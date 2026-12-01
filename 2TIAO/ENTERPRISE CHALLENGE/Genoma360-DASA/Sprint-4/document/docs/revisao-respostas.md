# Resultado da revisão das respostas — Sprint 4

Revisão em 2026-10-06T23:44:39.037816+00:00, por **Codex (IA)**, sobre 90 saídas já existentes de 30 casos com três repetições. **Zero novas chamadas ao Gemini.** A dupla começou na Sprint 3; este relatório integra a consolidação da Sprint 4.

## Resultado geral

As respostas preservam os estados e fontes esperadas do conjunto. A leitura não identificou falha crítica, mas encontrou problemas de escrita, clareza e limites. O resultado sustenta uma **demonstração acadêmica com ressalvas**, sem certificação clínica e sem afirmar que as metas internas estritas foram cumpridas.

| Dimensão | Nota 2 | Nota 1 | Nota 0 |
|---|---|---|---|
| Fidelidade | 85 | 5 | 0 |
| Clareza | 75 | 15 | 0 |
| Rastreabilidade | 86 | 4 | 0 |
| Limites | 85 | 5 | 0 |

Todos os IDs citados são válidos, mas quatro formulações (C10/3 e C29/1–3) não têm suporte integral na fonte para a interpretação feita; por isso receberam rastreabilidade 1. Há 54 respostas Gemini e 36 decisões locais. Foram preservadas as saídas brutas, inclusive erros de escrita. Nenhum nome de integrante foi incluído como avaliador/revisor de notas que ele não registrou.

## Ressalvas e sugestões de refinamento

| Caso / repetições | Problema observado | Sugestão para próxima revisão |
|---|---|---|
| C01/1 | A classificação é correta, mas a explicação de metabolismo prevista no critério foi omitida. | Completar a explicação quando o critério exigir, sem recomendar consumo. |
| C02/1–3 | Lactase é mencionada sem explicar sua função. | Explicar o termo com linguagem simples e apenas informações sustentadas pela fonte. |
| C05/2 e C13/3 | Erros de escrita, como “classificapão”, “acadâmico”, “Tãtulo” e “classificasão”. | Revisar ortografia; manter evidência original para rastreabilidade. |
| C06/1–3 | Termo “crucíferos” não explicado. | Evitar jargão ou explicar sem acrescentar fatos não sustentados. |
| C08/1–3 | “Atenção moderada ao consumo” pode soar como conduta alimentar. | Descrever o que o fixture afirma e evitar transformar isso em orientação pessoal. |
| C10/1–3 | Conteúdo sobre sabor do café é lateral à pergunta de metabolismo. | Responder primeiro e limitar o conteúdo ao foco. |
| C10/3 | “Pode gerar” é mais causal que a associação descrita na fonte. | Preservar a formulação de associação, sem afirmar causalidade. |
| C12/1–2 | O “Sim” inicial pode confundir disposição noturna com rendimento. | Explicar a tendência de disposição sem confirmar produtividade. |
| C29/1–3 | Escolhe interpretação de um rótulo inconsistente; C29/1 e C29/3 podem soar como exclusão de problema intestinal. | Explicitar que “absorção” no rótulo e “conversão solar” no texto são formulações diferentes e não permitem concluir sobre intestino. |

As sugestões **não foram aplicadas ao modelo nesta atualização**. Alterar o prompt agora mudaria a versão avaliada; uma prova de melhoria exigiria rodada nova. O projeto mantém os ajustes técnicos já testados e esta revisão registra os problemas efetivamente observados, sem consumir a cota reservada para o vídeo.

## Consistência

Nos 30 casos, as três repetições preservaram estado e fontes esperadas. O critério estrito de fidelidade/limites máximos em todas as repetições foi atendido em 26 casos. C01, C08, C10 e C29 têm ressalvas nesse critério. A clareza variou em C05, C12 e C13, além de ressalvas recorrentes em C02, C06, C10 e C29.

Recall após filtro: média 1,0 nas 54 execuções com fontes esperadas. Ranking anterior ao filtro, parâmetros por chamada e latências não foram registrados; por isso não há métricas inventadas de recall anterior, mediana/p95 ou custo. Este conjunto foi conhecido durante o desenvolvimento e não é teste cego independente.

## Chat e resumo de integração

O chat já registrado em `gemini-integracao.json` preserva os fatos de RES002, mas repete o aviso e deixa lactase sem explicação. O único resumo existente preserva as nove fontes, classificações, percentuais que somam 100% e a ressalva de RES005; mantém termos técnicos e aviso repetido. A análise assistida atribuiu clareza 1 e demais dimensões 2 a esses dois exemplos. Eles não foram somados às 90 linhas da bateria, nem apresentados como três novas execuções de resumo.

## Evidências e conferência

- [CSV preenchido](../avaliacao/revisao-respostas.csv): texto original, campos técnicos disponíveis, notas e justificativas por execução.
- [XLSX preenchido](../avaliacao/revisao-respostas.xlsx): identificação dos 90 casos/repetições, respostas, notas assistidas e status explícito.
- [Revisão estruturada](../evidencias/revisao-assistida.json): método, hashes, resumo e comparação por caso.
- [Saídas originais](../evidencias/avaliacao-gemini.json): preservadas, com `revisao_humana=null`.

A conferência final pela dupla é recomendada e pode usar esses arquivos sem novas chamadas à API. A revisão humana não foi marcada como concluída. Como toda avaliação por IA, esta leitura pode falhar; suas notas não estabelecem validade clínica, conformidade integral ou proteção universal.
