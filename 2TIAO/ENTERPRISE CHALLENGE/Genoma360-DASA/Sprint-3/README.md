# FIAP - Faculdade de Informática e Administração Paulista
<p align="center">
<a href= "https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Admnistração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# 🧬 Genoma360

## Seu perfil genético, explicado de forma simples.

## 👨‍🎓 Integrantes:
- <a href="https://www.linkedin.com/in/nicolas--araujo/">Nicolas Antonio Silva Araujo</a>
- <a href="https://www.linkedin.com/in/vitoria-bagatin-31ba88266/">Vitória Pereira Bagatin</a>

## [▶️ Assistir ao vídeo de demonstração](https://youtu.be/rxfDH80XSmw)

## 📜 Descrição

O Genoma360 nasceu de um problema concreto enfrentado por quem recebe um
relatório de teste genético como o do Genera: o documento chega em PDF,
carregado de linguagem técnica, e a maior parte das pessoas — pacientes e,
muitas vezes, até profissionais de saúde em um primeiro contato — tem
dificuldade real para compreender o que aquelas informações significam na
prática. O relatório contém dados valiosos (ancestralidade, resultados
genéticos, características), mas o formato técnico dificulta o acesso a
esse valor.

A proposta do projeto não é criar apenas mais um chatbot. O Genoma360 é
uma plataforma de exploração do perfil genético: ela transforma o
relatório inteiro em uma experiência interativa, visual e acessível, onde
o usuário pode navegar por seus resultados, visualizar sua ancestralidade
em gráficos, ler um resumo automático gerado por IA, e — quando quiser se
aprofundar — conversar com o **GeneGuide**, o assistente inteligente do
sistema, que responde perguntas específicas sobre o relatório usando uma
arquitetura real de RAG (Retrieval-Augmented Generation).

Tecnicamente, o fluxo completo do sistema é: um relatório genético
fictício em PDF passa por um pipeline de extração e estruturação,
transformando-se em um JSON estruturado; esse JSON é dividido em chunks
semânticos (por resultado/característica), transformado em embeddings e
indexado em uma base vetorial (ChromaDB); quando o usuário faz uma
pergunta ao GeneGuide, o sistema busca os trechos mais relevantes do
relatório, verifica se há contexto suficiente e confiável (via threshold
de similaridade) e só então envia a pergunta, junto com esse contexto, a
um LLM configurado com um System Prompt rígido de guardrails — que proíbe
diagnósticos, prescrições e qualquer afirmação não sustentada pelo
relatório. Toda resposta do GeneGuide vem acompanhada da fonte exata
(resultado, página, seção) de onde a informação foi extraída,
garantindo rastreabilidade.

Como o projeto lida com um tema sensível — dados genéticos e de saúde —,
todos os dados usados são **inteiramente fictícios**, criados
especificamente para fins acadêmicos, e o sistema nunca deve ser
confundido com uma ferramenta médica real. Isso é reforçado tanto na
arquitetura (guardrails testados automaticamente) quanto na interface
(disclaimer permanente) e na documentação de governança do projeto (ver
`docs/governanca.md`).

O projeto foi desenvolvido de forma incremental ao longo de três Sprints
do Challenge Dasa/FIAP: a Sprint 1 estabeleceu a fundação (problema,
usuários, dados simulados e arquitetura); a Sprint 2 implementou a
inteligência real do sistema (RAG completo e o GeneGuide com guardrails);
e a Sprint 3 transformou o sistema técnico em um produto navegável, com
dashboard, resumo automático e uma API que conecta todo o backend ao
frontend. O resultado é um MVP pequeno, funcional e tecnicamente coerente,
que demonstra — de ponta a ponta e com testes automatizados — como uma
camada de IA responsável pode tornar um relatório genético complexo em
algo que qualquer pessoa consegue entender.

## 📁 Estrutura de pastas

Dentre os arquivos e pastas presentes na raiz do projeto, definem-se:

- <b>assets</b>: arquivos relacionados a elementos não-estruturados deste repositório.
- <b>document</b>: documentos do projeto pedidos pelas atividades, incluindo os guias de execução (`guia-fastapi.md` e `guia-frontend-fase6.md`).
- <b>docs</b>: documentação técnica do projeto — arquitetura de IA/RAG (`ia-e-rag.md`) e governança/riscos (`governanca.md`).
- <b>src</b>: todo o código-fonte criado para o desenvolvimento do projeto ao longo das fases, organizado em:
  - `src/data/raw`: relatório genético fictício em PDF.
  - `src/data/processed`: JSON estruturado gerado a partir do PDF.
  - `src/scripts`: geração do PDF fictício e extração/estruturação (`gerar_relatorio_fake.py`, `extrair_pdf.py`).
  - `src/backend/rag`: chunking, embeddings (TF-IDF) e busca semântica (`indexar.py`, `embeddings.py`, `buscar.py`).
  - `src/backend/agent`: orquestração do GeneGuide, cliente de LLM plugável e resumo automático (`geneguide.py`, `llm_client.py`, `resumo.py`).
  - `src/backend/prompts`: System Prompts (`system_prompt.txt`, `summary_prompt.txt`).
  - `src/backend/api`: API FastAPI que expõe o backend ao frontend (`main.py`).
  - `src/frontend`: dashboard Genoma360 (React), desenvolvido na Fase 6.
  - `src/tests`: suíte de testes automatizados (extração, RAG, guardrails, resumo, API).
- <b>README.md</b>: arquivo que serve como guia e explicação geral sobre o projeto (o mesmo que você está lendo agora).

## 🔧 Como executar o código

### Pré-requisitos
- Python 3.12+
- Node.js 18+ (para o frontend, a partir da Fase 6)
- pip

### Instalação
```bash
git clone <url-do-repositorio>
cd Enterprise-Challenge-Sprint-3-DASA
pip install -r requirements.txt
```

### Fase 2 — Gerar o relatório fictício e extrair os dados
```bash
python3 src/scripts/gerar_relatorio_fake.py
python3 src/scripts/extrair_pdf.py
```
Gera o PDF fictício em `src/data/raw/` e o JSON estruturado em
`src/data/processed/relatorio_estruturado.json`.

### Fase 3 — Indexar a base vetorial (RAG)
```bash
python3 src/backend/rag/indexar.py
```
Cria a base vetorial local em `src/backend/rag/chroma_db/` (não
versionada — recriada a cada execução).

### Fase 4 — Testar o GeneGuide via linha de comando
```bash
python3 src/backend/agent/geneguide.py
```

### Fase 5 — Gerar o resumo automático
```bash
python3 src/backend/agent/resumo.py
```

### Rodando com o LLM real (Gemini)
Por padrão, o projeto usa um `MockLLM` (sem custo, sem chave de API). Para
usar o Gemini de verdade, defina as variáveis de ambiente antes de
executar qualquer um dos comandos acima:
```bash
export USE_GEMINI=true
export GEMINI_API_KEY=sua_chave_aqui
```
Nunca versionar a chave de API — use um arquivo `.env` local (já
ignorado pelo `.gitignore`).

### API (Fase 5/6)
```bash
uvicorn src.backend.api.main:app --reload --port 8000
```
Documentação interativa em `http://localhost:8000/docs`. Ver
`document/guia-fastapi.md` para exemplos completos de uso.

### Frontend (Fase 6)
```bash
cd src/frontend
npm install
npm run dev
```
Ver `document/guia-frontend-fase6.md` para o guia completo de construção
do dashboard.

### Testes
```bash
pytest src/tests/ -v
```

## 🗃 Histórico de lançamentos
* 0.5.0 - Fase 5/6 (em andamento)
    * Resumo automático do relatório via LLM plugável
    * API FastAPI expondo GeneGuide, resumo e dados do relatório
    * Guias de execução para API e frontend
    * Documentação de IA/RAG e Governança
* 0.4.0 - Fase 4
    * Implementação do GeneGuide (RAG + System Prompt + LLM plugável)
    * Guardrails testados nos 6 casos de uso definidos no planejamento
* 0.3.0 - Fase 3
    * Chunking, embeddings (TF-IDF) e indexação vetorial (ChromaDB)
    * Busca semântica com threshold anti-alucinação
* 0.2.0 - Fase 2
    * Geração do relatório genético fictício em PDF
    * Pipeline de extração e estruturação (PDF → JSON)
* 0.1.0 - Fase 1
    * Planejamento geral, escopo, arquitetura e stack tecnológica

## 📋 Licença
<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
