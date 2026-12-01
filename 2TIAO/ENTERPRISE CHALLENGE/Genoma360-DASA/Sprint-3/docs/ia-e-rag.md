# IA e RAG — Genoma360

Este documento descreve a arquitetura de Retrieval-Augmented Generation
(RAG) implementada no Genoma360, as escolhas técnicas feitas, as
justificativas para cada uma, e as limitações conhecidas encontradas
durante o desenvolvimento e os testes.

---

## 1. Visão geral do fluxo de RAG

```text
pergunta do usuário
        ↓
embedding da pergunta
        ↓
busca semântica (top-k) na base vetorial
        ↓
filtro por threshold de distância
        ↓
contexto relevante  OU  "não encontrado"
        ↓
System Prompt + contexto (se encontrado)
        ↓
LLM (plugável: MockLLM ou GeminiLLM)
        ↓
resposta + fontes (rastreabilidade)
```

O RAG foi implementado de forma explícita, sem frameworks de orquestração
(como LangChain), para que cada etapa pudesse ser demonstrada e explicada
individualmente na apresentação — não basta afirmar que "usamos RAG", o
funcionamento precisa ser visível e testável.

---

## 2. Estratégia de chunking

Cada **resultado genético** e cada **característica** do relatório
estruturado já é uma unidade semântica coesa e autocontida (título,
categoria, classificação e descrição). Por isso, optamos por **chunking
por unidade lógica**, em vez de chunking por tamanho fixo de caracteres.

Vantagens dessa escolha:
- Nunca corta uma explicação no meio de uma frase.
- Cada chunk sempre tem contexto suficiente para ser compreendido isoladamente.
- Facilita a rastreabilidade: um chunk = um `id` = uma fonte citável.

O relatório fictício atual gera **9 chunks**:
- 5 chunks de resultados genéticos (`RES001`–`RES005`)
- 3 chunks de características (`CAR001`–`CAR003`)
- 1 chunk de ancestralidade (`ANC001`, resumindo a tabela de regiões)

---

## 3. Função de embedding

### Escolha original (planejada)
O plano inicial era usar `sentence-transformers` (modelo `all-MiniLM-L6-v2`)
ou a função de embedding padrão do ChromaDB (que também usa esse modelo,
via ONNX Runtime).

### Adaptação necessária
No ambiente de desenvolvimento assistido usado para prototipar o projeto,
o download do modelo ONNX foi bloqueado por restrições de rede do sandbox
(acesso limitado a poucos domínios). Isso não é uma limitação do projeto
em si, mas do ambiente onde parte do código foi inicialmente escrito e
testado.

Para não travar o desenvolvimento incremental, implementamos uma função de
embedding baseada em **TF-IDF** (`scikit-learn`), 100% local, sem nenhuma
dependência de download:

- `TfidfVectorizer` com `ngram_range=(1, 2)` (unigramas + bigramas, para
  capturar termos compostos como "sensibilidade cafeína").
- O vectorizer é ajustado (`fit`) uma única vez sobre todo o corpus de
  chunks durante a indexação, e persistido em `tfidf_vectorizer.pkl` para
  ser reutilizado nas buscas.

**Para rodar com embeddings semânticos reais** (recomendado se a máquina
de vocês tiver acesso normal à internet), basta substituir a classe
`TfidfEmbeddingFunction` em `embeddings.py` por:

```python
from chromadb.utils import embedding_functions
embedding_fn = embedding_functions.DefaultEmbeddingFunction()
```

ou por uma implementação usando `sentence-transformers` diretamente. A
arquitetura do RAG (chunking, indexação, busca, threshold) permanece
exatamente a mesma — só a função de embedding muda, já que ela está
isolada em um único módulo.

### Trade-off documentado
TF-IDF captura **similaridade lexical** (sobreposição de palavras), não
similaridade semântica profunda como um embedding neural. Isso é uma
limitação conhecida e aceita para o escopo deste MVP acadêmico, já que o
relatório é pequeno e as perguntas de teste reutilizam vocabulário
presente no próprio relatório.

---

## 4. Base vetorial

**ChromaDB**, em modo persistente local (`PersistentClient`), sem
necessidade de infraestrutura externa (servidor, nuvem, etc.). A coleção
`genoma360_relatorio` é recriada do zero a cada execução de
`indexar.py --reset`, o que facilita testes reprodutíveis.

Justificativa: zero configuração, roda em arquivo local, gratuito, e tem
suporte nativo a funções de embedding customizadas (o que permitiu plugar
o TF-IDF sem atrito).

---

## 5. Busca semântica e threshold anti-alucinação

Parâmetros atuais (em `buscar.py`):

```python
TOP_K = 3
DISTANCIA_MAXIMA = 0.86
```

A métrica usada é **distância de cosseno** (0 = idêntico, 2 = oposto). Se
nenhum dos `top_k` chunks recuperados tiver distância menor ou igual ao
threshold, o sistema retorna `"encontrado": False` — e a camada do
GeneGuide **nem chega a chamar o LLM**. Essa é a primeira camada de defesa
contra alucinações: um contexto fraco/irrelevante nunca é enviado ao
modelo de linguagem.

### Como o threshold foi calibrado

O valor `0.86` não foi escolhido arbitrariamente — foi ajustado
empiricamente rodando perguntas de teste reais e observando os resultados:

| Threshold testado | Problema encontrado |
|---|---|
| 0.85 | Chunks corretos (ex: ancestralidade, a 0.8502) eram excluídos por estarem ligeiramente acima do corte |
| 0.93 | Falsos positivos passavam (ex: pergunta sobre "tipo sanguíneo" retornava o chunk de "tipo de cabelo", por coincidência da palavra "tipo") |
| **0.86** | Equilíbrio: mantém chunks corretos (ancestralidade 0.85, vitamina D 0.856) e exclui o falso positivo de "tipo sanguíneo" (0.8708) |

---

## 6. Limitações conhecidas do TF-IDF (documentadas via testes)

Durante o desenvolvimento, três problemas reais foram encontrados e
corrigidos rodando a suíte de testes — vale mencionar isso na apresentação
como evidência de que o RAG foi de fato testado, não apenas declarado:

1. **Threshold cortando respostas corretas.** Perguntas com frases mais
   longas/verbosas diluíam o TF-IDF, fazendo até o chunk correto ficar
   acima do threshold. Corrigido recalibrando o valor (ver seção 5).

2. **Falso positivo por "colisão de stopwords".** Ao escolher qual chunk
   usar para montar a resposta (na camada de simulação de LLM, `MockLLM`),
   palavras genéricas como "de", "forma", "isso" (presentes tanto na
   pergunta quanto em um chunk irrelevante) inflavam artificialmente a
   pontuação de sobreposição. Corrigido filtrando stopwords em português
   antes de calcular a sobreposição.

3. **Falso positivo por palavra genérica isolada.** A pergunta "tipo
   sanguíneo" recuperava o chunk "tipo de cabelo" pela coincidência da
   palavra "tipo". Corrigido ajustando o threshold de distância (seção 5).

4. **Sensibilidade à formulação exata da pergunta.** O TF-IDF não entende
   sinônimos ou reformulações — perguntas testadas com frases diferentes
   das usadas nos testes automatizados podem produzir distâncias
   diferentes e, ocasionalmente, cruzar o threshold em um ou outro
   sentido. Isso é esperado e é a principal razão pela qual recomendamos
   migrar para embeddings semânticos reais fora do ambiente de sandbox.

**Importante:** mesmo diante dessas limitações do RAG, o **System Prompt
do GeneGuide** (guardrails) atua como uma segunda camada de defesa — ele
proíbe diagnósticos e afirmações não suportadas independentemente de o
contexto recuperado ser perfeito ou não. Isso é uma decisão de arquitetura
deliberada: não depender de uma única camada para garantir segurança.

---

## 7. LLM

Arquitetura plugável (`llm_client.py`), com uma interface comum
(`LLMClient`) e duas implementações:

- **`GeminiLLM`** — implementação real, usando a API do Google Gemini
  (`gemini-1.5-flash`), gratuita para o volume de uso deste projeto.
  Requer a variável de ambiente `GEMINI_API_KEY`.
- **`MockLLM`** — implementação determinística usada para testes offline,
  sem custo e sem dependência de rede. Aplica as mesmas regras de
  guardrail (recusa de diagnóstico, resposta de "não encontrado") de forma
  simplificada, permitindo validar toda a orquestração do GeneGuide sem
  chamar uma API externa.

Justificativa para o Gemini: API gratuita para o volume do projeto, boa
qualidade de resposta em português, e fácil de integrar via
`google-generativeai`.

A troca entre implementações não exige nenhuma mudança na lógica do
GeneGuide ou do resumo automático — ambos recebem o LLM como parâmetro
(`perguntar(pergunta, llm=...)`, `gerar_resumo(dados, llm=...)`), seguindo
o princípio de inversão de dependência.

---

## 8. Resumo automático (Fase 5)

O módulo de resumo (`resumo.py`) reutiliza a mesma arquitetura de LLM
plugável, mas **não passa pela busca semântica** — como o objetivo é dar
uma visão geral de todo o relatório (não responder a uma pergunta
específica), o JSON estruturado completo é formatado como texto e enviado
integralmente ao LLM, junto com um System Prompt específico
(`summary_prompt.txt`) com suas próprias regras de simplicidade e
não-alarmismo.

Guardrails específicos do resumo:
- Baseado somente nos dados estruturados fornecidos.
- Proibido fazer diagnósticos ou afirmações de causa/efeito além do que
  está descrito.
- Linguagem simples, tom calmo, sem sensacionalismo.
- Sempre finaliza reforçando que é um resumo automático de um relatório
  simulado, sem substituir avaliação profissional.

---

## 9. Resumo das justificativas técnicas (para o README/apresentação)

| Componente | Escolha | Justificativa |
|---|---|---|
| Chunking | Por unidade lógica (resultado/característica) | Preserva contexto completo, facilita rastreabilidade |
| Embedding | TF-IDF (scikit-learn) | Roda 100% local, sem downloads; documentado trade-off vs. embeddings semânticos |
| Base vetorial | ChromaDB (persistente local) | Zero infraestrutura, gratuito, fácil de resetar/reindexar |
| Top-k | 3 | Suficiente para relatório pequeno, sem diluir o contexto enviado ao LLM |
| Threshold | 0.86 (distância de cosseno) | Calibrado empiricamente via testes, equilibra recall e precisão |
| LLM | Gemini (real) / Mock (testes) | Gratuito, boa qualidade em português, plugável sem custo de troca |
