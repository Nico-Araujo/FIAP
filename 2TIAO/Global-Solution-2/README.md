# 🥖 Previsão de sobras em padarias

## 📋 Descrição do Projeto

A prova de conceito estima quanto vai sobrar de cada produto antes do fechamento. Às 15h, a pessoa responsável pela padaria pode avaliar se deve reduzir o último lote. Às 17h, pode reservar parte do excedente elegível para retirada. O painel mostra a previsão, a ação sugerida, a quantidade e o prazo para decidir.

**Projeto acadêmico** · FIAP · Inteligência Artificial, 2º ano · Turma **2TIAOA** · Global Solution 2026.2, tema CitizenTech.

[Ver o painel em ação](#visão-geral-do-painel) · [Executar a POC](src/README.md) · [Vídeo demonstrativo](https://youtu.be/JPVfg6btZUw) · [Relatório final](docs/Global-Solution-2026-2-Entrega-Final.pdf) · [Resultados e evidências](docs/integracao-e-validacao.md)

> A POC usa dados sintéticos. As reduções de descarte e as retiradas são resultados da simulação.

## 👥 Integrantes da Equipe

- **Nicolas Antonio Silva Araujo**
- **Vitória Pereira Bagatin**

### Organização do trabalho

| Integrante | Frente principal |
| --- | --- |
| Nicolas | Agente de recomendação, painel React, integração e documentação técnica. |
| Vitória | Base sintética, análise de dados, preparação das variáveis e modelo de previsão. |

O planejamento, as dependências e as evidências de cada etapa estão no quadro da equipe. [Trello da FIAP](https://trello.com/b/xOYTjFR3/fiap)

## 📂 Estrutura de Arquivos

~~~text
Global-Solution-2-2026/
├── previsao/
│   ├── data/              # Bases sintéticas, dicionário de dados e metadados
│   ├── modelo/            # Partições, regressão treinada e métricas
│   ├── relatorios/        # Validação da base e análise de padrões
│   ├── src modelo/        # Geração, preparação, treino e inferência
│   └── rodar_tudo.sh      # Reproduz o pipeline da previsão
├── src/                   # Agente, integrador, simulação, API, painel e testes
├── docs/
│   ├── contrato/          # Esquema JSON v1 e exemplos
│   ├── problema-e-publico.md
│   ├── escopo-e-contrato.md
│   ├── integracao-e-validacao.md
│   ├── resultados-simulados.json
│   ├── ods-e-medicao.md
│   ├── painel-*.png       # Capturas da demonstração
│   ├── Global-Solution-2026-2-Entrega-Final.pdf
│   └── roteiro-video.md
└── README.md
~~~

## 🧠 1. Problema, Dados e Previsão

Quando a sobra só aparece na contagem do fechamento, o último lote já foi produzido e pode ser tarde para combinar uma retirada. O público direto é a equipe de produção e fechamento. Uma organização receptora pode confirmar a viabilidade da retirada e dar destino ao excedente elegível. [Problema, público e fontes](docs/problema-e-publico.md)

A base sintética versão 1.0.0, gerada com semente 42, cobre **638 dias**, três produtos (pão francês, pão doce e croissant), **24.882 registros horários** e **3.828 observações** nos cortes das 15h e 17h. A base passou por **16 verificações de qualidade**, incluindo chaves únicas, dados ausentes e balanço de estoque. [Base e reprodução](previsao/README.md) · [Relatório de qualidade](previsao/relatorios/gs06/relatorio_validacao.md)

O modelo estima a sobra às 19h com dados disponíveis no horário de decisão, como estoque, vendas recentes e produção planejada. Treino, validação e teste foram separados por data. O **HistGradientBoosting** foi escolhido na validação e comparado com a média histórica por produto e dia da semana em **96 datas de teste**, com **576 previsões**. [Partições](previsao/modelo/particoes.json) · [Relatório da regressão](previsao/modelo/relatorio_gs08.md)

## ⚙️ 2. Arquitetura Integrada

~~~mermaid
flowchart LR
    D["Base sintética"] --> M["Regressão em Python"]
    M --> I["Integrador · contrato JSON v1"]
    I --> A["Agente de recomendação"]
    D --> S["Simulação com demanda horária"]
    A --> S
    A --> P["API local · painel React"]
    S --> P
    P --> R["Decisão humana · recibo na sessão"]
~~~

| Componente | Responsabilidade |
| --- | --- |
| Regressão em Python e scikit-learn | Estimar o saldo no fechamento por produto e horário de corte. |
| Integrador | Executar a inferência, converter a resposta para o contrato v1 e limitar a previsão ao estoque mais a produção restante. |
| Agente em Python | Considerar o lote planejado, a margem operacional e as condições de retirada para devolver uma sugestão com quantidade, motivo e prazo. |
| Simulador | Comparar operação habitual, ajuste de lote e redistribuição com o mesmo estoque inicial e a mesma demanda. |
| API local e painel React + Vite | Consultar cenários, mostrar a comparação e registrar a decisão da pessoa responsável. |

[Escopo e contrato dos módulos](docs/escopo-e-contrato.md) · [Esquema JSON](docs/contrato/cenario.schema.json) · [Exemplo de sobra alta](docs/contrato/exemplos/sobra-alta.json) · [Exemplo com dados incompletos](docs/contrato/exemplos/dados-incompletos.json)

## 🖥️ 3. Painel e Demonstração

### Visão geral do painel

![Painel às 17h com a previsão por produto, a recomendação de oferta e a tabela de cenários](docs/painel-previsao-e-cenarios.png)

_Em 26/09/2026 às 17h, a previsão é de **46,5 pães franceses** de sobra. A tabela compara operação habitual, ajuste do lote e redistribuição para esse produto e dia, com a mesma demanda simulada._

### Ajuste do lote às 15h

![Captura da simulação com 41,9 croissants de sobra prevista e a sugestão de reduzir 16 unidades do último lote](docs/painel-ajuste-do-lote.png)

_No cenário de 27/06/2026, o agente sugere reduzir **16 unidades** do lote de croissants que começa às 16h._

### Confirmação da oferta às 17h

![Janela de confirmação da reserva de 18 pães franceses para oferta na simulação](docs/painel-confirmacao-da-oferta.png)

_No cenário de 26/09/2026, o agente sugere reservar **18 pães franceses** até **17h35**. A pessoa responsável revisa a quantidade e confirma a sugestão. O painel registra a aprovação na sessão do navegador._

[Roteiro de ensaio](docs/roteiro-video.md) · [Matriz de validação](docs/integracao-e-validacao.md#matriz-de-validação)

## 📊 4. Resultados e Validação

O erro absoluto médio (MAE) no teste sintético foi de **4,03 unidades** para a regressão e **26,10 unidades** para a média histórica. Após aplicar o limite de estoque e produção, a previsão usada pelo painel teve MAE de **4,02 unidades**. [Métricas por produto e corte](previsao/modelo/metricas_teste.csv)

| Alternativa simulada | Descarte | Descarte evitado | Redistribuídas | Demanda não atendida |
| --- | ---: | ---: | ---: | ---: |
| Operação habitual | 8.512 un. | Referência | 0 un. | 1.645 un. |
| Ajuste do lote | 4.702 un. | **3.810 un. (44,8%)** | 0 un. | 1.701 un. |
| Redistribuição | 6.179 un. | **2.333 un. (27,4%)** | 2.360 un. | 1.672 un. |

As alternativas foram simuladas separadamente sobre **288 combinações de produto e dia**, com a mesma demanda. Frente à operação habitual, o ajuste deixou **56 unidades adicionais** de demanda sem atendimento e a redistribuição deixou **27**. A simulação presume adesão total e capacidade de retirada de até 18 unidades por produto e dia. [Premissas e resultados](docs/integracao-e-validacao.md#simulação-de-impacto) · [Totais em JSON](docs/resultados-simulados.json)

**14 testes automatizados** passaram. O navegador confirmou a recomendação de ajuste às 15h e o registro da aprovação da oferta às 17h. Os testes também cobriram estoque ausente, retirada indisponível, dados inválidos e balanço de estoque. [Evidências e reprodução](docs/integracao-e-validacao.md)

## 🌱 5. ODS e Como Medir o Impacto

| Meta | Indicador proposto para o piloto |
| --- | --- |
| **ODS 12.3**, desperdício no varejo | Unidades e peso descartados no fechamento, acompanhados junto da demanda não atendida. |
| **ODS 2.1**, acesso a alimentos | Quantidade elegível aceita e efetivamente retirada, com confirmação da organização receptora. |
| **ODS 11.6**, resíduos urbanos | Peso e destino do resíduo alimentar do estabelecimento, como contribuição local indireta. |

Um piloto deve conferir a qualidade das previsões com vendas reais, a adesão da equipe e as condições da retirada. [ODS, indicadores e limites](docs/ods-e-medicao.md)

## 🚀 6. Instalação e Execução

Com **Python 3.12+** e **Node.js 20+**, execute na raiz do repositório.

~~~sh
python3 -m venv previsao/.venv
source previsao/.venv/bin/activate
python -m pip install -r previsao/requirements.txt
npm --prefix src ci
npm --prefix src run build
python src/integrar_previsao.py
python src/serve.py --model-run-dir src/gerados
~~~

Abra o painel e confira a indicação **Previsões do modelo treinado**. [Painel local](http://127.0.0.1:8000) · [Guia do painel e exemplos](src/README.md) · [Guia para regenerar a base e treinar](previsao/README.md)

Rode os testes com o ambiente virtual ativo.

~~~sh
python -m unittest discover -s src -v
~~~

## 🎥 7. Demonstração e Entrega Acadêmica

| Entregável | Situação |
| --- | --- |
| POC integrada, arquitetura e código | Implementados e validados. [Guia de execução](src/README.md) |
| Base sintética, métricas e resultados | Versionados. [Previsão](previsao/README.md) · [Validação](docs/integracao-e-validacao.md) |
| Plano de medição | Concluído. [ODS e indicadores](docs/ods-e-medicao.md) |
| PDF único da entrega | [Relatório final para anexar no Portal FIAP](docs/Global-Solution-2026-2-Entrega-Final.pdf) |
| Vídeo demonstrativo de até 5 minutos | [Demonstração no YouTube](https://youtu.be/JPVfg6btZUw) · 2min45s · Não listado. |
| Revisão de acessos e envio | Repositório privado. Conferir o acesso de **fiap-tutoria** e registrar o envio no Portal FIAP. [Cartão de entrega](https://trello.com/c/M0jfeD21) |
