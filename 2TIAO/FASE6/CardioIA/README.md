# 💓 CardioIA - Coração Sob Controle

## 📋 Descrição do Projeto

O **CardioIA** evolui, na **Fase 6**, para um **Sistema Preditivo Multiagente para Eventos Cardíacos**. A solução treina um classificador supervisionado sobre uma base sintética, estima a probabilidade de `pico_risco` e integra esse resultado a agentes especializados que consultam protocolos simulados e organizam ações operacionais.

Esta etapa dá continuidade à [Fase 5](https://github.com/lab-ia-shared/Cardio-IA-5), que utilizava IBM Watson Assistant e Flask para interação conversacional. A Fase 6 utiliza **OpenAI Agents SDK**, com modelo ML persistido, tools, handoffs, histórico de mensagens e saída validada.

> Demonstração acadêmica com dados exclusivamente sintéticos. A probabilidade calculada e os protocolos não constituem diagnóstico, prescrição ou recomendação para uso clínico.

## 👨‍⚕️ Integrantes da Equipe

- [Nicolas Antonio Silva Araujo](https://www.linkedin.com/in/nicolas--araujo/) — RM **566307**
- [Vitória Pereira Bagatin](https://www.linkedin.com/in/vitoria-bagatin-31ba88266/) — RM **566519**

## 📂 Estrutura de Arquivos

```text
CARDIO-IA-6/
├── src/cardioia/
│   ├── dataset.py          # Geração oficial da base sintética
│   ├── training.py         # Split, treino, métricas e persistência
│   ├── inference.py        # Inferência a partir do modelo salvo
│   ├── schemas.py          # Contratos e validação tipada
│   ├── protocols.py        # Consulta das regras simuladas
│   ├── planning.py         # Consolidação e conferência da resposta
│   ├── agents.py           # Quatro agentes e suas tools/handoffs
│   ├── orchestrator.py     # Runner, contexto, hooks e histórico
│   ├── local_llm.py        # Ollama local, sem chave ou API paga
│   └── cli.py              # Comandos de execução
├── data/
│   ├── base_sintetica.csv
│   ├── protocolos.json
│   └── exemplos/
├── models/
│   ├── pico_risco.joblib   # Classificador e padronização salvos
│   └── metadata.json       # Features, versões, limiar e split
├── notebooks/
│   └── CardioIA_Fase6_Modelo_Preditivo.ipynb
├── docs/
│   ├── planejamento.md
│   ├── decisoes_modelo.md
│   ├── arquitetura.md
│   ├── relatorio_tecnico_modelo.pdf # Relatório final: 2 páginas
│   ├── arquitetura_multiagente.pdf # Arquitetura final: 3 páginas
│   ├── roteiro_demonstracao.md
│   ├── conferencia_entrega.md
│   ├── metricas/
│   └── evidencias/
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

A atividade obrigatória foi organizada em `src`, `data` e `docs`, conforme o modelo de organização da coordenação, com pastas específicas para modelo e notebook. Os desafios opcionais não serão realizados; não foi criada pasta de Ir Além.

## 🧠 1. Dados e Modelo Preditivo

O gerador do enunciado produz **5.000 registros**, com **seed 42**, e dez variáveis: idade média, carga do sistema, tempo de espera, FC média, SPO2 média, PA sistólica, temperatura, densidade de eventos, eventos em 24 horas e disponibilidade de recursos.

O alvo **`pico_risco`** vale 1 quando ao menos duas das seis condições de sua fórmula são verdadeiras. O contador usado para construir o alvo não é incluído nas features. O projeto combina contexto operacional e variáveis fisiológicas; não usa dados clínicos reais ou séries temporais.

O modelo é um pipeline **StandardScaler + LogisticRegression**, adaptando o algoritmo apresentado na Fase 6, capítulo 02. Usamos divisão **70% treino / 30% teste**, estratificada, seguindo os conceitos do capítulo 08. O scaler aprende apenas sobre os dados de treino. A tool de inferência carrega o pipeline salvo e seleciona a probabilidade da classe 1.

Classificação operacional: **alto** se p ≥ 0,5 e **baixo** se p < 0,5. Esse limiar também define o gatilho simulado de risco sistêmico alto. Não é um limiar validado clinicamente.

### Avaliação reproduzível

| Resultado no teste (1.500 casos) | Valor |
| --- | ---: |
| Acurácia | **81,93%** |
| Verdadeiros negativos | 1.013 |
| Falsos positivos | 88 |
| Falsos negativos | **183** |
| Verdadeiros positivos | 216 |
| Recall da classe pico | **54,14%** |

![Matriz de confusão](docs/metricas/matriz_confusao.png)

A classe sem pico é majoritária (73,42%). A acurácia deve ser interpretada junto à matriz e ao recall: a regressão logística sobre as variáveis contínuas não reproduz perfeitamente os limiares discretos que geram o alvo. As probabilidades não foram calibradas para uso clínico. As [decisões e limitações](docs/decisoes_modelo.md) detalham esses resultados.

### Notebook Google Colab

**Preparação do ambiente:** execute primeiro a célula de dependências. Se ela instalar/trocar bibliotecas, use **Ambiente de execução (Runtime) → Reiniciar sessão (Restart session)** e execute novamente desde o início. A interrupção com essa orientação é intencional e evita misturar versões antigas do NumPy em memória com arquivos recém-instalados. Não é necessário excluir o ambiente. Aguarde **Ambiente verificado** antes de gravar o treinamento.

O [notebook completo](https://github.com/lab-ia-shared/CARDIO-IA-6/blob/359712405587845315cf3e0ce65a70a11dd37d2c/notebooks/CardioIA_Fase6_Modelo_Preditivo.ipynb) inclui código e saídas de uma execução: geração, preparação, split, treino, avaliação, gráfico, salvamento e previsão após recarregar o modelo.

[Abrir no Colab](https://colab.research.google.com/github/lab-ia-shared/CARDIO-IA-6/blob/main/notebooks/CardioIA_Fase6_Modelo_Preditivo.ipynb). Como o GitHub é privado, o acesso depende da autorização da conta no Colab. Também é possível baixar o `.ipynb` e usar **Arquivo → Fazer upload de notebook** no Colab. O notebook é independente e não precisa clonar o repositório privado para treinar o modelo.

## ⚙️ 2. Arquitetura Multiagente

| Agente | Responsabilidade | Recurso |
| --- | --- | --- |
| Orquestrador | Inicia e define o caminho da análise | Handoff para o Analista |
| Analista de Risco | Consulta o modelo salvo e calcula score/classe | Tool `prever_risco` |
| Especialista em Protocolos | Cruza a entrada original e a classe com as regras | Tool `consultar_protocolos` |
| Planejador de Resposta | Consolida protocolos e ações, preservando os resultados | Tool `planejar_resposta`, saída Pydantic e guardrail |

O fluxo é **entrada validada → Orquestrador → Analista → Especialista → Planejador → resposta estruturada**. As transferências usam handoffs reais do SDK, bloqueados quando faltam os resultados necessários. O histórico de mensagens acompanha a execução e é exposto no resultado do Runner.

As tools consultam os dados validados do contexto; não dependem de valores numéricos reescritos pelo LLM. O guardrail final rejeita score alterado, classificação incoerente, protocolos inventados, omitidos ou duplicados e ações fora da base. Veja o [diagrama e o funcionamento](docs/arquitetura.md).

## 🚀 3. Instalação e Execução

**Pré-requisito:** Python 3.12 ou superior; ambiente validado com Python 3.12. As versões fixadas de NumPy exigem essa versão mínima. As dependências de treinamento e SDK estão em `requirements.txt`. Testes e execução automatizada do notebook usam `requirements-dev.txt`.

Na raiz do repositório:

```bash
python -m venv .venv
source .venv/bin/activate
# No Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

### Gerar, treinar, avaliar e salvar

```bash
python -m cardioia treinar
```

O comando atualiza CSV, artefato, metadados, métricas e figura. O modelo e as transformações já estão salvos no repositório; o treinamento pode ser repetido para reproduzir o experimento.

### Conferir o modelo e as regras localmente

```bash
python -m cardioia prever --caso data/exemplos/novo_caso.json
python -m cardioia prever --caso data/exemplos/baixo_risco.json
```

Esse modo não chama LLM nem executa agentes. Sua saída identifica `conferencia_local_sem_agentes` para distinguir a validação do modelo da execução do SDK.

### Executar os quatro agentes sem cobrança de API

Os agentes usam **OpenAI Agents SDK + Qwen3 0.6B no Ollama local**. Não é necessário criar uma conta de API, comprar créditos ou configurar `OPENAI_API_KEY`. O aplicativo aceita somente um servidor em loopback e recusa modelos de nuvem; não existe fallback para um serviço pago.

Instale o [Ollama](https://ollama.com/download) e deixe o servidor local ativo. Na máquina de desenvolvimento, ele já estava instalado. Baixe o modelo uma vez:

```bash
ollama pull qwen3:0.6b
python -m cardioia agentes --caso data/exemplos/novo_caso.json --saida resultado_agentes.json
```

Se o servidor não estiver iniciado, execute `ollama serve` em outro terminal. Depois do download de dependências e pesos, os agentes podem executar sem internet. O modelo ocupa cerca de 522 MB em disco; RAM e tempo de execução dependem do computador. O teste utilizou CPU, Ollama 0.32.3 e contexto de 4.096 tokens.

Os padrões são `http://127.0.0.1:11434/v1` e `qwen3:0.6b`. A configuração opcional em `.env.example` usa `CARDIOIA_OLLAMA_URL` e `CARDIOIA_OLLAMA_MODEL`; `.env` não é obrigatório. A chave OpenAI criada anteriormente não é usada por este caminho.

O comando retorna probabilidade, classificação, protocolos, ações, caminho dos agentes, histórico e identificação do LLM local. A probabilidade vem do ML salvo. As chamadas e transferências são geradas pelo LLM; a tool do Planejador entrega a resposta Pydantic final, validada por guardrail. O modelo não reescreve os números.

Quando o pacote estiver instalado fora do checkout, configure `CARDIOIA_ROOT` com o caminho que contém `data` e `models`. Tracing adicional permanece desativado.

### Validação automatizada e execução real local

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m cardioia agentes --caso data/exemplos/baixo_risco.json --saida resultado_baixo.json
```

**73 testes aprovados**, incluindo contrato de entrada/saída, limites dos protocolos, isolamento do histórico, guardrails e bloqueio de destinos externos/modelos de nuvem. Os testes automatizados usam um substituto explícito do LLM e não exigem Ollama ativo.

**Execução com LLM local real concluída nos dois cenários:** quatro agentes, três handoffs, três tools e seis chamadas ao Qwen3 por caso, sem chave OpenAI. Consulte a [validação e reprodução](docs/integracao_validacao.md), as evidências de [alto risco](docs/evidencias/llm_local_alto.json) e [baixo risco](docs/evidencias/llm_local_baixo.json).

A tentativa anterior com a API paga retornou saldo esgotado. Esse registro é histórico e não bloqueia a solução atual com Ollama.

## 🧪 4. Caso Simulado e Resultado

O caso do enunciado está em `data/exemplos/novo_caso.json`. Seu resultado no modelo recarregado é:

```text
PROBABILIDADE DE PICO: 0.9986424786256043
CLASSIFICAÇÃO: alto

PROTOCOLOS SIMULADOS:
- Carga do sistema 92 > 85: abrir unidades temporárias
- Recursos 25 < 30: redistribuir insumos
- Densidade de eventos 7 > 6: ativar plano de contingência
- Risco sistêmico alto: ativar estado de emergência
```

O 0,91 do enunciado é apenas exemplo. SPO2 89 não satisfaz a regra `< 88`; FC 118 não satisfaz `> 120`; eventos_24h 5 não satisfaz `> 5`. O nome canônico da coluna é `disponibilidade_recursos`; o alias com espaço do enunciado é aceito e normalizado, mas valores conflitantes são recusados.

## 🎥 5. Demonstração e Entrega Acadêmica

**Vídeo da Fase 6: [Clique aqui para assistir no YouTube](https://youtu.be/BlShZcZ5NaM)

Relatórios: [modelo, duas páginas](docs/relatorio_tecnico_modelo.pdf) e [arquitetura multiagente, três páginas](docs/arquitetura_multiagente.pdf)

## 🛡️ Uso Responsável e Referências

Os protocolos e os casos são simulados, e o sistema não toma decisões sobre pacientes reais. O histórico fica restrito a um caso; entradas extras e valores inválidos são rejeitados. Não foram incorporados os opcionais de auditoria persistente ou simulação de carga.

Referências de desenvolvimento:

- [OpenAI: definição de agentes](https://developers.openai.com/api/docs/guides/agents/define-agents)
- [OpenAI: orquestração e handoffs](https://developers.openai.com/api/docs/guides/agents/orchestration)
- [Planejamento e pendências](docs/planejamento.md)
