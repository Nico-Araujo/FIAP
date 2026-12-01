# Planejamento - CardioIA Fase 6

## Escopo acordado

Executar as listas **Fase 6 | Planejamento**, **Fase 6 | Dados e Modelo ML**, **Fase 6 | Agentes e Orquestração**, **Fase 6 | Integração e Validação**, **Fase 6 | Documentação** e preparação de **Fase 6 | Vídeo e Entrega** do [Trello FIAP](https://trello.com/b/xOYTjFR3/fiap). Organizar a atividade obrigatória no repositório privado `lab-ia-shared/CARDIO-IA-6`. O grupo decidiu não realizar os dois desafios Ir Além; não existe pasta para eles neste projeto.

A implementação utiliza regressão logística, inferência probabilística e persistência com joblib, apresentadas no capítulo 02 da Fase 6; divisão estratificada e matriz de confusão, discutidas no capítulo 08; e os conceitos de agentes, tools, handoffs, contexto e guardrails do capítulo 06. O capítulo 06 também discute provedores alternativos, compatibilidade de tools/JSON e controle de contexto (seções 10.2 e 10.3). O SDK foi mantido, com provedor local para respeitar a restrição de custo. O gerador e os dez protocolos são os do enunciado. Os PDFs das aulas não são redistribuídos no repositório.

## Decisões técnicas

- 5.000 linhas sintéticas, seed 42, dez features originais, alvo binário `pico_risco`.
- Treino/teste 70/30, estratificado, sem uso do teste no ajuste das transformações.
- StandardScaler + LogisticRegression: referência simples e interpretável baseada em algoritmo apresentado nas aulas. A padronização adapta os atributos numéricos em escalas diferentes.
- Limiar operacional 0,5: risco alto quando a probabilidade é maior ou igual ao limiar; baixo caso contrário. Não há categoria intermediária.
- Protocolos avaliados pelas condições estritas originais. Risco sistêmico alto equivale à classificação `alto` do modelo; essa ligação é uma decisão de implementação documentada.
- Quatro agentes: Orquestrador, Analista de Risco, Especialista em Protocolos e Planejador de Resposta.
- Tools leem o caso validado do contexto, em vez de aceitar atributos substituídos pelo LLM. Handoffs só avançam depois da etapa necessária.
- Pydantic e guardrail final verificam probabilidade, classe, protocolos e ações. Uma resposta incoerente é rejeitada.
- Histórico compartilhado dentro da execução de um caso, sem misturar pacientes ou persistir memória entre casos.
- Módulos independentes para dados, treino, inferência, protocolos e agentes; execução por terminal, sem acrescentar interface web ou mobile ao escopo.

## Equipe e divisão a alinhar

Integrantes mantidos conforme o README fornecido:

| Integrante | RM |
| --- | --- |
| Nicolas Antonio Silva Araujo | 566307 |
| Vitória Pereira Bagatin | 566519 |

O grupo informado tem duas pessoas. A recomendação de 4 a 5 integrantes e o ponto extra correspondente não estão atendidos com essa composição. Não foram inventados novos membros.

Proposta para alinhamento entre os integrantes: Nicolas pode revisar implementação/treinamento e Vitória pode revisar métricas/documentação; ambos devem reproduzir a execução e preparar a demonstração. Essa proposta não representa uma atribuição aceita pela equipe nem altera os responsáveis no Trello.

## Pendências humanas e de entrega

- Confirmar o prazo no Portal do Aluno: nenhuma data foi fornecida no enunciado.
- Confirmar distribuição dos responsáveis e revisão entre os integrantes.
- Garantir acesso de `fiap-tutoria` ao repositório privado, acompanhar o aceite em até sete dias e não convidar terceiros fora do grupo/tutoria.
- Custo zero de API acordado com a equipe. O fluxo utiliza OpenAI Agents SDK e Qwen3 0.6B no Ollama local, sem chave OpenAI. Os dois cenários foram executados com LLM real; 73 testes e reprodução em ambiente limpo documentados em [integração e validação](integracao_validacao.md).
- Relatórios técnicos concluídos: [modelo, duas páginas](relatorio_tecnico_modelo.pdf) e [arquitetura, três páginas](arquitetura_multiagente.pdf). Roteiro de 3min20s e prévia local preparados para revisão. Faltam publicação do vídeo como não listado, link no README/TXT, conferência do tutor e prazo, e submissão no Portal. Ver [conferência de entrega](conferencia_entrega.md).

