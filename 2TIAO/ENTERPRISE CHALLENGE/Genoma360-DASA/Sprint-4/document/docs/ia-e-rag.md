# IA e RAG — versão Sprint 4

O pipeline preserva ChromaDB e TF-IDF, com nove chunks do relatório simulado. A recuperação é **lexical**, com normalização e um pequeno dicionário de equivalências em português (café/cafeína, laticínios/lactose, noite/cronotipo, entre outras). Não houve migração para embeddings neurais, treinamento ou fine-tuning.

O índice usa cosseno, top-k 3 e corte configurável, com baseline 0,86. A comparação usa a distância integral; arredondamento aparece somente em logs. O corte foi mantido como baseline e não é garantia de precisão ou confiança clínica. Aliases, stopwords e corpus têm influência nas pontuações; qualquer alteração exige reindexação e nova avaliação.

O pipeline valida marcação de simulação, campos, IDs e percentuais; cria uma coleção versionada; confere contagem/IDs; ativa um manifesto por substituição atômica. Há lock de escrita e reutilização sem duplicação. Build inválido não substitui a versão ativa. Artefatos são locais e não entram no Git. O vectorizer pickle só deve ser carregado de índices gerados pelo próprio projeto.

O chat filtra pedidos clínicos, de segredo e alguns padrões pessoais antes do modelo. Esse filtro é heurístico e tem cobertura limitada. Recupera contexto, envia prompt como instrução de sistema e exige saída estruturada com texto, estado e IDs de fontes. O backend valida IDs contra o contexto efetivamente enviado, coerência básica de estado/fontes, alguns padrões clínicos e suporte numérico. Fontes válidas não provam suporte semântico completo: a revisão humana continua necessária.

O resumo passa os nove chunks ao provedor sem identificação do perfil. Exige fontes de todo o documento, mas a presença dos IDs não garante que o texto cubra corretamente todos os fatos. O frontend mostra o modo do provedor e trata erro de resumo separadamente do carregamento do relatório.

MockLLM é um extrator determinístico para demonstração de fluxos. Ele não aprende com o prompt e não mede a qualidade da IA Generativa. A integração Gemini usa `google-genai`, instrução de sistema separada e `response_json_schema`. Foi verificada com clientes substitutos e com chamadas reais de chat/resumo no modelo Gemini 3.5 Flash-Lite (ver `document/evidencias/gemini-integracao.json`). [Bibliotecas oficiais](https://ai.google.dev/gemini-api/docs/libraries).

O relatório de `document/evidencias/avaliacao-mock.json` contém saídas reais do modo offline e checagens de estados/IDs. O conjunto foi consultado durante o desenvolvimento, portanto não é validação cega independente. As notas da rodada real foram preenchidas por Codex (IA) a partir das saídas existentes, em CSV/XLSX. A revisão assistida encontrou ressalvas e não foi atribuída aos integrantes como revisão humana. Ver [resultado](revisao-respostas.md).

A API pode ativar MockLLM após falha de disponibilidade ou rejeição na validação. A resposta informa `fallback`, `motivo_fallback`, `aviso` e o provedor efetivo; a interface mostra o aviso. A avaliação real injeta Gemini diretamente e não passa por essa alternativa.
