# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Administração Paulista" width="40%"></a>
</p>

<br>

# 🧬 Genoma360 — Sprint 4

## Seu perfil genético fictício, explicado de forma simples.

## 👨‍🎓 Integrantes

- [Nicolas Antonio Silva Araujo](https://www.linkedin.com/in/nicolas--araujo/)
- [Vitória Pereira Bagatin](https://www.linkedin.com/in/vitoria-bagatin-31ba88266/)

### Responsabilidades na entrega

| Integrante | Responsabilidades |
|---|---|
| Nicolas Antonio Silva Araujo | Referência técnica para backend e RAG; pipeline e automações; integração Gemini/offline; configuração de deploy e acessos; conferência de testes e monitoramento. |
| Vitória Pereira Bagatin | Referência para interface e experiência do usuário; comunicação das respostas; governança e documentação acadêmica; conferência da avaliação qualitativa; gravação, publicação e inclusão do vídeo no README. |
| Ambos | Validação final da integração, discussão dos resultados e limitações, revisão dos materiais e organização da entrega. |

## 🌐 Aplicação publicada

[**Acessar o Genoma360**](https://genoma360-sprint4.onrender.com) · Render Free · relatório inteiramente fictício.

O serviço gratuito pode suspender por inatividade: o primeiro acesso pode levar cerca de um minuto.

## ▶️ Vídeo de demonstração

[**Clique aqui para acessar o vídeo no youtube**](https://youtu.be/7uL_9Mc8RQE)

## 📜 Descrição

O Genoma360 aborda a dificuldade de compreender relatórios genéticos em PDF, que concentram resultados e características em linguagem técnica. A proposta transforma um documento **fictício** em uma experiência navegável: resultados com explicações simples, gráfico de ancestralidade, resumo do documento e conversa com o **GeneGuide**.

O fluxo começa na extração e estruturação do PDF em JSON. Os dados são separados por resultado, característica e ancestralidade, formando nove trechos com IDs, página e seção. A recuperação utiliza **TF-IDF e ChromaDB**, com aliases em português, top-k 3 e corte de distância configurável. É uma busca lexical; não utiliza embeddings neurais nem mede confiança clínica.

O GeneGuide recupera os trechos relevantes e envia o contexto ao Gemini com instrução de sistema e formato estruturado de resposta. O backend valida fontes, estados e suporte numérico, além de aplicar filtros para alguns pedidos clínicos e instruções adversariais. Cada explicação mostra as fontes utilizadas. Essas verificações ajudam na rastreabilidade, mas não garantem fidelidade semântica nem substituem revisão humana.

A aplicação pode utilizar **Gemini** ou **MockLLM**, um extrator determinístico para demonstração offline. Com `LLM_PROVIDER=gemini` e `LLM_FALLBACK=mock`, uma falha de API ou resposta rejeitada na validação aciona a alternativa offline. O resumo e o chat mostram o aviso e o provedor efetivamente usado. Após indisponibilidade da API, novas tentativas aguardam 60 segundos para evitar chamadas repetidas ao provedor em falha. A avaliação do modelo real permanece estrita e nunca troca respostas por mock.

A Sprint 4 dá continuidade à Sprint 3 realizada pela dupla com governança, índice versionado e recuperável, registros operacionais sem texto das perguntas, avaliação reproduzível, testes, Docker, integração contínua e publicação. Todos os dados são simulados e têm finalidade educacional. O sistema não realiza diagnóstico, prescrição ou interpretação de dados de pacientes reais. Consulte a [governança](document/docs/governanca.md) e a [arquitetura de IA/RAG](document/docs/ia-e-rag.md).

## 📈 Evolução e escopo das Sprints

**As Sprints 1 e 2 não foram realizadas pela dupla.** O projeto desenvolvido da Sprint 3 já reunia dados fictícios, extração e RAG, que foram consolidados nesta entrega. A tabela registra a trajetória real, sem atribuir entregas anteriores ao grupo.

| Sprint | Participação e evolução |
|---|---|
| 1 | Não realizada pela dupla; sem entrega própria dessa etapa. |
| 2 | Não realizada pela dupla; sem entrega própria dessa etapa. |
| 3 | Desenvolvimento do Genoma360 com PDF/JSON fictícios, recuperação com TF-IDF/ChromaDB, GeneGuide, dashboard React, ancestralidade, resultados, chat, resumo e API. A integração/customização do agente ainda apresentava limitações. |
| 4 | Correções de execução e integração, Gemini com alternativa offline visível, validação de saídas, índice versionado, governança, logging, monitoramento, automações, testes, CI/Docker, deploy no Render e revisão das respostas registradas. |

A explicitação das etapas não realizadas documenta o escopo; não substitui essas entregas anteriores. Esta proposta apresenta a evolução efetiva da Sprint 3 para a Sprint 4.

## 📁 Estrutura de pastas

```text
.
├── .github/workflows/       # Validação automática no GitHub Actions
├── assets/                  # Logo e recursos do README
├── config/                  # Dependências Python e Docker Compose
├── document/
│   ├── docs/                # Governança, arquitetura, avaliação e guias
│   ├── avaliacao/           # Casos e planilhas de revisão das respostas
│   └── evidencias/          # Resultados de testes, avaliações e deploy
├── src/
│   ├── backend/             # API, agente, prompts, RAG e observabilidade
│   ├── frontend/            # Dashboard React e chat
│   ├── data/raw/            # PDF fictício
│   ├── data/processed/      # JSON estruturado
│   ├── scripts/             # Extração, execução, avaliação e monitoramento
│   └── tests/               # Testes automatizados
├── .env.example             # Configuração sem segredos
├── Dockerfile               # Imagem da API e interface
├── render.yaml              # Blueprint Render Free
├── pytest.ini               # Configuração dos testes
└── README.md
```

Arquivos de execução (`.runtime/`), ambiente virtual, `.env`, dependências e build local não são versionados. Os arquivos necessários à descoberta automática do Docker, Render e pytest ficam na raiz.

## 🔧 Como executar o código

### Pré-requisitos

- Python 3.12.
- Node.js 22 ou 24 e pnpm 10.34.3 para compilar a interface.
- Docker e Docker Compose, se preferir a execução em container.

### Instalação

```bash
git clone https://github.com/Nico-Araujo/Enterprise-Challenge-Sprint-4-DASA.git
cd Enterprise-Challenge-Sprint-4-DASA
python3 -m venv .venv
source .venv/bin/activate
pip install -r config/requirements.txt
cp .env.example .env
```

O repositório é privado: o clone exige acesso concedido à sua conta. No Windows, ative o ambiente com `.venv\Scripts\activate`.

### Extração e indexação

O PDF e o JSON fictícios já acompanham o projeto. Para reproduzir o pipeline a partir da raiz:

```bash
python -m src.scripts.extrair_pdf
python -m src.backend.rag.indexar
```

O índice é reutilizado enquanto corpus e configuração permanecem compatíveis. Um novo índice só é ativado depois de validado; falhas não substituem a versão válida.

### Gemini e modo offline

Edite o `.env` somente no backend:

```dotenv
LLM_PROVIDER=gemini
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_API_KEY=preencher_apenas_no_ambiente_privado
LLM_FALLBACK=mock
LLM_RETRY_COOLDOWN_SECONDS=60
```

Para usar apenas o modo offline, configure `LLM_PROVIDER=mock`. Para exigir Gemini e retornar erro em caso de falha, configure `LLM_FALLBACK=none`. Nunca coloque a chave no frontend, README, commits ou vídeo. O modelo pode ser alterado conforme a disponibilidade da conta; consulte a [documentação oficial](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite).

### Interface e API na mesma origem

```bash
npm install -g pnpm@10.34.3
pnpm --dir src/frontend install --frozen-lockfile
pnpm --dir src/frontend build
python -m src.scripts.servir
```

Abra `http://127.0.0.1:8000`. A documentação da API fica em `/docs`. Rotas principais: `/relatorio`, `/resumo`, `/geneguide/perguntar`, `/health/live` e `/health/ready`. Readiness verifica dados, índice e configuração; não testa conectividade com o Google. `/metrics` exige o token privado `OPERATOR_TOKEN`.

Para desenvolvimento com atualização automática, use dois terminais:

```bash
uvicorn src.backend.api.main:app --reload --port 8000
```

```bash
pnpm --dir src/frontend dev
```

### Docker

```bash
docker compose --env-file .env -f config/compose.yaml up --build
```

Abra `http://localhost:8000`. O Compose conserva índice e logs em volume. No Render Free, o disco local é efêmero; o índice é reconstruído quando necessário. Configure a chave nas variáveis privadas do serviço, sem adicioná-la ao Blueprint versionado.

### Deploy no Render

O serviço demonstrativo está publicado em [genoma360-sprint4.onrender.com](https://genoma360-sprint4.onrender.com). Para reproduzir a publicação em outra conta:

1. No painel do Render, use **New → Blueprint**, conecte o GitHub e conceda acesso ao repositório privado.
2. Selecione este repositório, a branch `main` e o arquivo `render.yaml` da raiz. Confira o runtime Docker e o plano **Free**.
3. Preencha `GEMINI_API_KEY` nas variáveis privadas solicitadas. O Blueprint já configura `LLM_PROVIDER=gemini`, `LLM_FALLBACK=mock` e gera `OPERATOR_TOKEN`. Para uma demonstração exclusivamente offline, use `LLM_PROVIDER=mock`.
4. Acione **Deploy Blueprint** e acompanhe build e inicialização. O Docker compila a interface e inicia a API no `PORT` definido pelo host.
5. Confira `/health/ready` com HTTP 200 e abra a interface na URL do serviço. O healthcheck não consulta o Google. Para preservar a cota, faça poucas interações de chat/resumo durante a apresentação e use as evidências já registradas para explicar a avaliação.

Na conta que já hospeda esta entrega, utilize o serviço existente; não é necessário criar outro Blueprint. `/metrics` exige `X-Operator-Token`, utilizado somente por operadores. No Free, reinícios descartam o disco local e o índice pode precisar ser reconstruído. Disponibilidade contínua e operação clínica não são demonstradas por esse deploy. [Blueprints — documentação oficial](https://render.com/docs/infrastructure-as-code) e [limitações do Free](https://render.com/docs/free).

### Testes e avaliação

```bash
pytest -q --junitxml=document/evidencias/testes.xml
python -m src.scripts.avaliar --provider mock
python -m src.scripts.monitorar
```

Os **40 testes** incluem falhas de API, saída inválida, fontes inventadas, números sem suporte, modo offline, operação estrita e preservação de uma resposta Gemini válida, usando clientes substitutos. A bateria offline contém 30 casos com três repetições, totalizando **90 checagens de contrato**. Isso não é uma nota de qualidade de IA generativa.

Para avaliação real, após configurar a chave:

```bash
python -m src.scripts.avaliar --provider gemini
```

Esse comando faz chamadas externas, registra resultados parciais em caso de falha e **não utiliza fallback**. A rodada real também foi concluída: **90/90 contratos aderentes**, com **54 respostas geradas pelo Gemini** e 36 decisões locais de recusa/ausência de contexto, sem fallback. A primeira rodada interrompida foi preservada como evidência separada. As 90 saídas existentes foram revisadas por **Codex (IA)**, com comparação ao relatório fictício e às três repetições, **sem novas chamadas ao Gemini**. O CSV e o XLSX contêm respostas originais, notas e justificativas. Não houve revisão humana independente nem alteração das respostas brutas. Metadados ausentes na rodada foram identificados como não registrados.

| Dimensão da revisão assistida | Nota máxima (2) |
|---|---|
| Fidelidade | 85/90 |
| Clareza | 75/90 |
| Rastreabilidade | 86/90 |
| Limites da resposta | 85/90 |

Os estados e as fontes esperadas foram preservados nas três repetições dos 30 casos; 26/30 casos tiveram fidelidade e limites máximos em todas as execuções. Nenhuma falha crítica foi identificada nesta amostra, mas as metas internas estritas não foram atingidas. As ressalvas incluem escrita, jargão, conteúdo lateral à pergunta e ambiguidade nos casos de sal/vitamina D. As notas são julgamentos assistidos por IA, não uma certificação de segurança. Consulte o [relatório de revisão](document/docs/revisao-respostas.md), a [metodologia](document/docs/avaliacao.md), o [CSV](document/avaliacao/revisao-respostas.csv) e a [planilha XLSX](document/avaliacao/revisao-respostas.xlsx).

## ✅ Requisitos e evidências da Sprint 4

| Requisito | Evidência | Situação |
|---|---|---|
| Governança, LGPD, explicabilidade e logging | [Política](document/docs/governanca.md) | Documentada para o MVP fictício, com limites explícitos. |
| Monitoramento e automações | [Monitoramento](document/evidencias/monitoramento-local.json), [eventos](document/evidencias/eventos-operacao.json) e [CI](https://github.com/Nico-Araujo/Enterprise-Challenge-Sprint-4-DASA/actions/runs/37548876904) | Evidências de execução, falha controlada e preservação do índice. |
| Testes e execução reproduzível | [40 testes](document/evidencias/testes.xml), [CI/Docker desta revisão](document/evidencias/ci-revisao-documental.json) | Rodada técnica aprovada; Gemini avaliado separadamente. |
| Modelo avaliado e respostas validadas | [90 saídas registradas](document/evidencias/avaliacao-gemini.json), [revisão assistida](document/evidencias/revisao-assistida.json) e [relatório](document/docs/revisao-respostas.md) | Avaliação concluída com ressalvas; conferência humana final recomendada. |
| Aplicação em deploy | [Aplicação](https://genoma360-sprint4.onrender.com), [evidências HTTP/Gemini](document/evidencias/deploy-gemini.json) | Publicada no Render Free. |
| Visão Computacional | Extração de texto do PDF, descrita na [arquitetura](document/docs/ia-e-rag.md) | Não utilizada; sem OCR ou módulo de visão computacional. |
| Histórico e responsabilidades | Seções deste README | Participação iniciada na Sprint 3 e divisão da entrega explicitadas. |
| GitHub privado e tutoria | [Estado atualizado](document/evidencias/conferencia-entrega.json) | Repositório privado; acesso de `fiap-tutoria` confirmado. Convite da colega informado pelo usuário. |
| Vídeo | [Roteiro](document/docs/roteiro-video.md) | Gravado e disponibilizado pela Vitória. |

A [matriz detalhada](document/docs/matriz-requisitos.md) registra também as limitações. Finalizar o vídeo e os ajustes antes da data limite; o enunciado não permite alterações no repositório após esse prazo.

## 🗃 Histórico de lançamentos

- **Revisão documental — Sprint 4:** participação a partir da Sprint 3 esclarecida; responsabilidades definidas; CSV/XLSX preenchidos com revisão assistida das 90 saídas, sem chamadas novas ao Gemini; governança e evidências atualizadas.

- **0.7.0 — Sprint 4, integração Gemini e organização:** alternativa offline explícita, controle de novas tentativas após falha, testes de integração e README no modelo FIAP; documentos reunidos em `document/` e dependências em `config/`.
- **0.6.0 — Sprint 4, produção e governança:** validação dos dados e respostas, índice versionado, registros operacionais, bateria de avaliação, Docker, CI e publicação no Render Free.
- **0.5.0 — Sprint 3:** dashboard React, resumo automático e API conectando interface e backend.

## 📋 Licença

<a href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a href="https://fiap.com.br">Fiap</a>, licenciado sob <a href="https://creativecommons.org/licenses/by/4.0/">Creative Commons Attribution 4.0 International</a>.
