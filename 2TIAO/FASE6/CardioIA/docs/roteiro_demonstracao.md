# Demonstração principal - Fase 6

Duração planejada: **3min20s**, abaixo do limite de quatro minutos. A prévia usa legendas em português, código do projeto e resultados de comandos reais executados em cópia isolada, sem `.env`, chave OpenAI ou API paga. As telas apresentam uma reprodução visual desses resultados; o tempo de exibição é editorial, não representa a latência do pipeline.

## Roteiro e legendas

| Tempo | Tela | Explicação |
| --- | --- | --- |
| 00:00-00:15 | Projeto e equipe | CardioIA, Coração Sob Controle. Nicolas, RM 566307; Vitória, RM 566519. Atividade obrigatória da Fase 6, sem desafios opcionais. |
| 00:15-00:35 | Base e alvo | Gerador oficial: 5.000 linhas sintéticas, seed 42, dez features. Duas ou mais das seis condições geram pico_risco. O contador não entra no modelo. |
| 00:35-00:55 | Código e treinamento | Separação estratificada 70/30. StandardScaler aprende apenas no treino; regressão logística calcula a probabilidade. Mostrar comando treinar e resultado real. |
| 00:55-01:15 | Métricas e matriz | Acurácia 81,93%, recall 54,14%, 183 falsos negativos. O desempenho é acadêmico, sem validação clínica. |
| 01:15-01:35 | Modelo salvo e arquitetura | Joblib guarda o pipeline; quatro agentes, três handoffs e três tools coordenados pelo OpenAI Agents SDK. Qwen3/Ollama é o LLM local. |
| 01:35-01:55 | Caso do enunciado | Mostrar os dez atributos e executar agentes --caso data/exemplos/novo_caso.json. A entrada validada fica no contexto. |
| 01:55-02:20 | Caminho real dos agentes | Mostrar os eventos retornados: Orquestrador, Analista, Especialista e Planejador; tools e handoffs. Seis chamadas reais ao LLM local. |
| 02:20-02:45 | Resultado alto | Probabilidade real 0.9986424786256043; classe alto; P02/P05/P08/P10. SPO2 89 não satisfaz <88, e eventos_24h=5 não satisfaz >5. |
| 02:45-03:05 | Contraste baixo | Segundo caso: probabilidade 0.00045448698882650043; baixo; sem protocolos. Histórico isolado por execução; guardrail confere a saída. |
| 03:05-03:20 | Entregáveis e encerramento | Notebook, modelo, código, dois relatórios e instruções no GitHub privado. Dados e protocolos simulados; sem uso clínico e sem cobrança de API. |

## Como reproduzir a demonstração

Siga a instalação do README. Com o Ollama local ativo e qwen3:0.6b já baixado:

```bash
python -m cardioia treinar
python -m cardioia agentes --caso data/exemplos/novo_caso.json --saida resultado_alto.json
python -m cardioia agentes --caso data/exemplos/baixo_risco.json --saida resultado_baixo.json
```

O comando `prever` serve para conferir ML e regras sem agentes. Na demonstração multiagente, usar `agentes`. Não usar os arquivos `sdk_integracao_*.json` como comprovação de chamadas reais ao LLM: esses arquivos são testes com substituto explícito. A evidência da nova execução da demonstração está em `docs/evidencias/demonstracao_comandos.json`.

## Revisão e publicação

1. Assistir à prévia local e conferir nomes, legibilidade, métricas, sequência e duração.
2. Se desejar apresentação pessoal, o grupo pode gravar este roteiro no terminal/Colab com voz; manter o limite de quatro minutos.
3. Publicar o vídeo escolhido no YouTube como **não listado**. A prévia local ainda não é um link do YouTube.
4. Inserir a URL real no README e no único TXT de entrega. Abrir a URL para conferir o acesso antes de enviar no Portal.
5. Conferir prazo e acesso de `fiap-tutoria`. Depois da submissão, não alterar o repositório.

A publicação no YouTube e a submissão no Portal não foram realizadas automaticamente. Os materiais estão preparados para revisão do grupo.
