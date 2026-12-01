# Governança e Riscos — Genoma360

Este documento descreve os princípios de governança adotados no
desenvolvimento do Genoma360, os riscos identificados e as medidas de
mitigação implementadas. É um documento de caráter acadêmico — o projeto
não é, e não pretende ser, um produto médico real.

---

## 1. Natureza dos dados

O Genoma360 **não utiliza, em nenhuma hipótese, dados genéticos ou de
saúde reais de qualquer pessoa**. Todo o relatório genético usado no
projeto é **inteiramente fictício**, gerado especificamente para fins de
demonstração acadêmica (Challenge Dasa / FIAP).

Mesmo sendo fictícios, tratamos os dados do projeto com o mesmo cuidado
conceitual que dados genéticos reais exigiriam, pois:
- Dados genéticos são, por natureza, dados sensíveis (no Brasil,
  enquadrados como dados sensíveis pela LGPD, art. 5º, II).
- O objetivo pedagógico do projeto é justamente demonstrar como uma
  solução desse tipo *deveria* lidar com informações sensíveis, caso viesse
  a operar com dados reais no futuro.

O PDF fictício e o JSON estruturado contêm um aviso explícito de que os
dados são simulados, tanto na capa do relatório quanto na seção final de
disclaimer.

---

## 2. Privacidade

Como não há dados reais envolvidos, não há risco de exposição de
informação pessoal real neste MVP. Ainda assim, a arquitetura foi pensada
considerando boas práticas que se aplicariam a um cenário real:

- Nenhuma chave de API é versionada no repositório (`.env` está no
  `.gitignore`).
- A base vetorial (ChromaDB) e os artefatos de embedding (`.pkl`) são
  gerados localmente e não versionados — em um cenário real, isso evitaria
  vazar dados sensíveis indexados para o histórico do Git.
- O repositório do projeto é privado, com acesso restrito ao tutor da
  turma correspondente.

---

## 3. Limitações da IA

O Genoma360 usa duas camadas de IA (RAG + LLM), e ambas têm limitações
conhecidas que precisam ser comunicadas com transparência:

### 3.1. Limitações do RAG (busca semântica)
A implementação atual usa embeddings TF-IDF (ver `docs/ia-e-rag.md` para
justificativa técnica completa), que captura similaridade lexical, não
semântica profunda. Isso significa que:
- Perguntas fraseadas de forma muito diferente do vocabulário do relatório
  podem não recuperar o chunk correto.
- Termos parecidos mas com sentidos diferentes (ex.: "tipo sanguíneo" vs.
  "tipo de cabelo") podem gerar falsos positivos ocasionais.

Essas limitações foram identificadas durante os testes (ver
`docs/ia-e-rag.md`, seção 6) e mitigadas com um threshold calibrado
empiricamente, mas não são eliminadas por completo.

### 3.2. Limitações do LLM
Mesmo com contexto correto, um LLM pode, em tese, "alucinar" — completar
uma resposta com informação não presente no contexto fornecido. Por isso,
o System Prompt do GeneGuide (`system_prompt.txt`) proíbe explicitamente
essa prática, e o comportamento é validado por testes automatizados
(`test_guardrails.py`).

### 3.3. Mitigação em camadas (defesa em profundidade)
O projeto não depende de uma única camada de segurança:

1. **Threshold de distância** — bloqueia contexto irrelevante antes mesmo
   de chamar o LLM.
2. **System Prompt com guardrails** — instrui o LLM a nunca diagnosticar,
   nunca inventar, e sempre admitir quando não sabe.
3. **Testes automatizados** — validam continuamente que os guardrails
   funcionam mesmo quando a busca semântica falha (ex.: mesmo que o RAG
   recupere um chunk relacionado a "metabolismo" para uma pergunta sobre
   "diabetes", o guardrail de recusa de diagnóstico ainda impede uma
   resposta inadequada).

---

## 4. Limites do agente (GeneGuide)

O GeneGuide foi projetado com limites claros e intransponíveis:

- **Não realiza diagnósticos.** Nunca afirma, sugere ou insinua que o
  usuário possui, terá, ou está livre de qualquer doença ou condição.
- **Não prescreve tratamentos.** Não recomenda medicamentos, suplementos,
  dietas ou qualquer conduta médica.
- **Não responde além do relatório.** Quando a informação não está no
  contexto recuperado, o sistema informa isso explicitamente, em vez de
  complementar com conhecimento externo.
- **Não trata resultados simulados como verdade clínica.** Toda resposta
  reforça o caráter estimado/simulado da informação genética apresentada.

Esses limites são testados automaticamente (`test_guardrails.py`, casos 3
e 4) e documentados no próprio System Prompt.

---

## 5. Comunicação responsável

Princípios de comunicação adotados em toda a interface e nas respostas do
GeneGuide:

- Linguagem simples, evitando jargão técnico sem explicação.
- Tom calmo e informativo, evitando linguagem alarmista mesmo diante de
  classificações como "baixa tolerância" ou "absorção reduzida".
- Transparência sobre a origem da informação (rastreabilidade — toda
  resposta indica de qual resultado/característica do relatório ela veio).
- Transparência sobre os limites da IA (o sistema nunca finge ter mais
  certeza do que realmente tem).

---

## 6. Ausência de diagnóstico e de prescrição

Reforçando os pontos 3 e 4: o Genoma360, em nenhuma circunstância,
funciona como ferramenta de diagnóstico médico ou de prescrição de
tratamentos. Isso é:
- Declarado explicitamente no System Prompt do GeneGuide.
- Declarado explicitamente no prompt de resumo automático.
- Testado automaticamente (perguntas com "potencial diagnóstico" devem ser
  recusadas, ver `test_guardrails.py`).
- Comunicado ao usuário via disclaimer fixo na interface.

---

## 7. Necessidade de avaliação profissional

Todas as respostas do GeneGuide e o resumo automático reforçam que as
informações apresentadas:
- Têm caráter exclusivamente informativo/educacional.
- Não substituem avaliação, diagnóstico ou orientação de um profissional
  de saúde qualificado (médico, geneticista, nutricionista, conforme o
  caso).

Esse texto também está disponível como disclaimer fixo na interface do
Genoma360:

> **Aviso:** as informações apresentadas possuem caráter exclusivamente
> informativo e não substituem avaliação ou orientação de um profissional
> de saúde.

---

## 8. Riscos técnicos e mitigação (visão consolidada)

| Risco | Mitigação |
|---|---|
| LLM alucinar informação fora do relatório | Threshold de similaridade + System Prompt restritivo + testes automatizados de guardrail |
| RAG recuperar chunk errado por limitação do TF-IDF | Threshold calibrado empiricamente; guardrails do LLM como segunda camada de defesa |
| Exposição acidental de chave de API | `.env` no `.gitignore`; nenhuma chave hardcoded no código |
| Vazamento de artefatos de indexação no Git | `chroma_db/` e `*.pkl` no `.gitignore`, recriados localmente |
| Uso indevido do sistema para obter diagnóstico real | Guardrails explícitos de recusa + disclaimer + dados fictícios (não há diagnóstico real possível) |
| Projeto crescer além do escopo do MVP acadêmico | Escopo definido e revisado a cada fase (ver checklist de Sprints no README) |

---

## 9. Escopo e limitações do projeto como um todo

Reforçando o que já foi definido no planejamento geral: o Genoma360 é um
**projeto acadêmico com dados fictícios**, que **não** deve ser confundido
com uma plataforma médica real. Não há integração real com sistemas da
Dasa, não há dados genéticos reais, e o sistema não deve ser usado para
qualquer tomada de decisão de saúde real.
