# Matriz de requisitos e evidências — Sprint 4

Atualização documental em 06/10/2026. A dupla realizou as Sprints 3 e 4; não realizou as Sprints 1 e 2. Os estados abaixo distinguem a execução técnica, a revisão assistida e o vídeo ainda não produzido.

| Requisito do enunciado | Evidência | Estado e limite |
|---|---|---|
| Governança de IA, LGPD, explicabilidade e logging | [Política](governanca.md), [arquitetura](ia-e-rag.md), [eventos](../evidencias/eventos-operacao.json) | Documentados para fixture fictício; não declara conformidade integral ou adequação clínica. |
| Monitoramento e automações | [Monitoramento](../evidencias/monitoramento-local.json), `src/scripts/monitorar.py`, pipeline e CI | Execuções e falha controlada registradas; índices válidos preservados; disco Free efêmero. |
| Modelo avaliado e refinado | [Rodada real](../evidencias/avaliacao-gemini.json), [integração](../evidencias/gemini-integracao.json), [testes](../evidencias/testes.xml) | Ajustes técnicos aplicados; 90 contratos, com 54 gerações e 36 decisões locais. Não afirma 90 gerações Gemini. |
| Clareza, coerência, contexto e consistência | [Revisão](revisao-respostas.md), [CSV](../avaliacao/revisao-respostas.csv), [XLSX](../avaliacao/revisao-respostas.xlsx) | Revisão assistida concluída com ressalvas e autoria explícita; sem conferência humana independente. Metas internas estritas não atingidas. |
| Aplicação em deploy e interface | [Aplicação](https://genoma360-sprint4.onrender.com), [HTTP](../evidencias/deploy-gemini.json), [validação da interface](../evidencias/validacao-local.md) | Web responsiva publicada; não há aplicativo nativo adicional. Evidências anteriores incluem viewport mobile. |
| Visão Computacional, quando utilizada | [Arquitetura](ia-e-rag.md) | Não utilizada. Extração textual de PDF não é apresentada como OCR/visão computacional. |
| Organização, execução e deploy | [README](../../README.md), Dockerfile, `render.yaml` e `config/compose.yaml` | Instruções e estrutura organizadas, com reprodução via Docker/Render. |
| Evolução das quatro Sprints | [README](../../README.md) | Quatro etapas identificadas com honestidade: 1/2 não realizadas; evolução efetiva 3→4. Não substitui entregas ausentes. |
| Responsabilidades dos integrantes | [README](../../README.md) | Divisão atual definida entre Nicolas e Vitória, com validação comum. |
| GitHub privado e fiap-tutoria | [Conferência](../evidencias/conferencia-entrega.json) | Privado e tutoria com `write`. Convite da colega informado; aceitação não verificada. |
| Vídeo até cinco minutos, narração humana, YouTube não listado e link | [Roteiro](roteiro-video.md), [README](../../README.md) | **Pendente**, sob responsabilidade de Vitória. Não há vídeo fictício ou link inventado. |

## Limitações que permanecem explícitas

Vídeo/link ainda pendentes. Recomenda-se a conferência das notas assistidas pela dupla e verificar a aceitação do convite da colega. A demonstração Free pode suspender por inatividade. Retenção e políticas completas de infraestrutura/provedor, disponibilidade contínua e uso clínico não foram validados. Esses limites não foram escondidos por uma classificação genérica de “100% concluído”.

A revisão documental e do XLSX não fez novas chamadas ao Gemini. A CI executa a bateria offline, com o provedor configurado como mock e testes substitutos. Para o vídeo, usar poucas interações reais e mostrar os resultados já registrados da avaliação.

## CI após a atualização

A [rodada da revisão](https://github.com/Nico-Araujo/Enterprise-Challenge-Sprint-4-DASA/actions/runs/37548876904) foi concluída com sucesso no commit `3b9bf840e1e506c81c4d38a803d55f077b78d6d3`: 40 testes, 90 contratos mock, build React/Docker e seis checagens HTTP no container. Ver [registro da CI](../evidencias/ci-revisao-documental.json). Essa rodada não fez chamadas ao Gemini.
