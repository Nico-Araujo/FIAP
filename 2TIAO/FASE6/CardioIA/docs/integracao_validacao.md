# Integração e validação — Fase 6, sem cobrança de API

O pipeline foi executado com **LLM local real (Qwen3 0.6B no Ollama)**, mantendo o OpenAI Agents SDK. Os dois cenários completaram quatro agentes, três handoffs, três tools e seis chamadas ao LLM. Não foi usado substituto de teste nessas execuções, nem uma chave OpenAI.

| Cenário | Probabilidade do ML salvo | Classe | Protocolos | Tempo no ambiente limpo |
| --- | ---: | --- | --- | ---: |
| Caso do enunciado | 0.9986424786256043 | alto | P02, P05, P08, P10 | 18,87 s |
| Exemplo de baixo risco | 0.00045448698882650043 | baixo | nenhum | 14,67 s |

Os tempos são observações desta máquina, em CPU, e podem variar com memória disponível e carregamento inicial. A probabilidade vem do classificador salvo, e os protocolos vêm de `data/protocolos.json`. O número 0,91 do enunciado é ilustrativo.

## Ambiente e resultados

- Python 3.12, dependências declaradas no repositório e instalação `pip install -e .`.
- Ollama 0.32.3 ativo em `http://127.0.0.1:11434`, Qwen3 0.6B, pesos Q4_K_M com cerca de 522 MB, contexto de 4.096 tokens.
- Fonte atual em venv separado, sem `.env` e sem variável `OPENAI_API_KEY`.
- `pip check`, **73 testes**, treinamento e os dois fluxos com LLM real terminaram com código 0.
- O aplicativo recusa URLs externas, nomes de modelos de nuvem, modelos remotos identificados pelo Ollama e modelos sem suporte a tools. O cliente não usa proxies do ambiente nem segue redirecionamentos. Não existe fallback pago.

O download inicial de dependências e pesos exige internet. A execução posterior usa o computador e o servidor Ollama local, sem cobrança por tokens de uma API.

## Escopo dos testes automatizados

- Modelo recarregado, separação treino/teste e scaler sem vazamento.
- Runner do SDK, quatro agentes, três tools e três handoffs, com histórico isolado por caso.
- Limites dos nove protocolos numéricos: igualdade e ambos os lados; P10 condicionado à classe de risco.
- Campos ausentes, nomes incorretos, valores inválidos e alias `disponibilidade recursos`.
- Preservação do score, classe, protocolos e ações; guardrail rejeitando saída final corrompida.
- CLI salvando entrada normalizada e resultado, recusando entradas inválidas antes do Runner.
- Bloqueio de destinos externos/modelos remotos e confirmação de que uma chave OpenAI não é encaminhada.
- Adaptador local preservando os JSONs anteriores, mantendo a entrada original e delegando a resposta ao modelo.

Os testes automatizados usam `tests/sdk_double.py`, um substituto explícito do LLM. As execuções reais locais são verificações separadas.

## Evidências

- [Testes no ambiente limpo](evidencias/testes_integracao.txt) e [comandos, duração e resultados](evidencias/ambiente_limpo.json).
- LLM local real: [risco alto](evidencias/llm_local_alto.json) e [risco baixo](evidencias/llm_local_baixo.json), com entrada, resposta, agente, handoffs, tools, uso de tokens e histórico.
- LLM simulado apenas para teste: [alto](evidencias/sdk_integracao_alto.json) e [baixo](evidencias/sdk_integracao_baixo.json).
- Inferência sem agentes: [alto](evidencias/integracao_local_alto.json) e [baixo](evidencias/integracao_local_baixo.json).

O marcador `__fake_id__` em certos itens do histórico é acrescentado pelo adaptador Chat Completions do SDK ao converter o formato da API. Os `call_id`, o modelo e os `response_id` registram as respostas do servidor local. Esse marcador não significa que foi usado o substituto de testes.

Os arquivos são evidências desta verificação acadêmica. Não foi implementada a auditoria persistente opcional do Ir Além.

## Reproduzir

Siga a instalação Python do README, instale o [Ollama](https://ollama.com/download) e deixe o servidor ativo. Se necessário, execute `ollama serve` em outro terminal. Baixe os pesos uma vez:

```bash
ollama pull qwen3:0.6b
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m cardioia treinar
python -m cardioia agentes --caso data/exemplos/novo_caso.json --saida resultado_alto.json
python -m cardioia agentes --caso data/exemplos/baixo_risco.json --saida resultado_baixo.json
```

Não é necessário criar uma chave OpenAI. O `.env.example` contém apenas configuração opcional do modelo/endereço local. Os padrões funcionam sem `.env`.

`models/pico_risco.joblib` é o binário com o pipeline treinado e metadados. `prever` e a tool `prever_risco` carregam esse arquivo usando Joblib. Para estudar o treinamento, abra o notebook; o binário não é editável como texto no VS Code.

## Decisões para compatibilidade

O capítulo 06 da Fase 6 discute provedores alternativos, limitações de tools/JSON e controle de contexto nas seções 10.2 e 10.3. O SDK continua coordenando a execução. O estado habilita somente a função ou transferência válida; o adaptador envia o caso e os resultados anteriores em texto, sem alterar seus JSONs, e reforça a instrução corrente. O histórico completo permanece no SDK.

O LLM gera as chamadas de função. A tool do Planejador consolida a resposta tipada, e o guardrail verifica os resultados. O SDK encerra por essa tool, evitando que o modelo pequeno reescreva a probabilidade ou os protocolos. O Qwen3 não substitui o classificador ML nem deve ser tratado como avaliador clínico.

Referências: [modelos e provedores do Agents SDK](https://developers.openai.com/api/docs/guides/agents/models), [compatibilidade OpenAI do Ollama](https://docs.ollama.com/api/openai-compatibility) e [Qwen3 0.6B](https://ollama.com/library/qwen3:0.6b).

## Registro anterior

A [tentativa histórica com a API OpenAI](evidencias/api_real_status.json) retornou `429 / credit_balance_exhausted`. O grupo decidiu manter custo zero; a solução atual foi migrada e validada com o LLM local. Adicionar saldo à OpenAI não faz parte dos requisitos de execução atuais.
