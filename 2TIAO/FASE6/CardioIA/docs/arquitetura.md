# Arquitetura multiagente

```mermaid
flowchart TD
    I[JSON do caso sintético] --> V[Validação de entrada com Pydantic]
    V --> O[Agente Orquestrador]
    O -->|handoff| A[Agente Analista de Risco]
    A --> T1[tool prever_risco]
    T1 --> M[Pipeline ML salvo em models]
    M --> T1
    T1 --> A
    A -->|handoff após predição| P[Agente Especialista em Protocolos]
    P --> T2[tool consultar_protocolos]
    T2 --> B[Base simulada: data/protocolos.json]
    B --> T2
    T2 --> P
    P -->|handoff após consulta| R[Agente Planejador de Resposta]
    R --> T3[tool planejar_resposta]
    T3 --> R
    R --> G[Saída tipada e guardrail de coerência]
    G --> F[Probabilidade, classe, protocolos e ações]
```

O Orquestrador inicia e define o percurso; o Analista usa o modelo supervisionado salvo; o Especialista avalia as dez condições da base simulada; o Planejador consolida uma resposta estruturada. O contexto da execução guarda a entrada validada, a predição, os protocolos e o resultado consolidado. As tools são funções Python decoradas com `function_tool`; a transferência entre agentes usa `handoff` do OpenAI Agents SDK.

O histórico de mensagens, incluindo chamadas, resultados das tools e handoffs, acompanha uma execução do Runner. `PipelineExecution.history` expõe `result.to_input_list()`. Os hooks identificam o caminho percorrido. Cada caso inicia um contexto novo. Não há sessão persistente compartilhada entre pacientes.

Os callbacks bloqueiam transferência para Protocolos antes de uma predição e para Planejamento antes da consulta. O Planejador usa `FinalRecommendation` como `output_type`, e um output guardrail verifica a saída contra os dados realmente produzidos pelas tools. A probabilidade pode diferir apenas até 1e-6 por representação; classe, protocolos, ordem, valores e ações devem coincidir.

As chamadas de LLM usam `OpenAIChatCompletionsModel` do SDK com endpoint Ollama em loopback, modelo `qwen3:0.6b` e chave literal técnica `ollama`, ignorada pelo servidor. Nenhuma chave OpenAI é usada. A aplicação recusa destinos externos, modelos de nuvem e modelos sem tools; não há fallback pago. Tracing adicional está desativado.

O estado habilita somente a tool ou handoff válido na etapa atual. Prompts curtos indicam a função a chamar. O adaptador local envia o caso e os JSONs anteriores como texto, sem modificar os valores, e reforça a etapa corrente. Isso evita a confusão do modelo pequeno com envelopes antigos de handoff. O SDK preserva o histórico completo de chamadas e resultados para a documentação.

O Planejador encerra pela tool `planejar_resposta`, usando `tool_use_behavior` do SDK. Essa tool devolve `FinalRecommendation` tipado; o guardrail verifica o resultado antes da entrega. O LLM efetua a chamada à tool e não precisa reescrever probabilidades ou protocolos. O turno solicita uma função, enquanto o contrato do resultado final permanece no Pydantic e no guardrail.

## Dois modos de execução

- `python -m cardioia prever`: conferência local do ML e das regras, sem agentes ou API. É útil para verificar o artefato treinado, mas não comprova orquestração multiagente.
- `python -m cardioia agentes`: executa os quatro agentes pelo Runner, com seis chamadas reais ao modelo de linguagem local, sem chave de API.

`tests/sdk_double.py` existe apenas para testes. Ele fornece respostas simuladas do LLM, enquanto o SDK executa as tools, os handoffs, o histórico e os guardrails reais. As evidências `sdk_integracao_*.json` identificam explicitamente esse modo. As evidências `llm_local_*.json` registram o fluxo com LLM local real.

## Entrada e saída do exemplo

Entrada em `data/exemplos/novo_caso.json`. Saída esperada do modelo salvo: p = 0,9986424786256043 e risco alto. São sugeridos P02 (carga 92 > 85), P05 (recursos 25 < 30), P08 (densidade 7 > 6) e P10 (classificação alto). Não são acionados P01 com SPO2 89, P03 com FC 118 nem P04 com eventos_24h 5. Os protocolos são simulados para o exercício.

Documento final: [PDF da arquitetura multiagente](arquitetura_multiagente.pdf), com três páginas, diagrama, papéis, handoffs, tools e exemplo real de entrada/saída. A execução local está validada.

