# 💓 CardioIA - Coração Sob Controle

## 📋 Descrição do Projeto

O CardioIA reúne sinais simulados de um ESP32, uma API Python e interfaces Web e Android. A API usa o modelo preditivo e os agentes da [Fase 6](https://github.com/lab-ia-shared/CARDIO-IA-6) para calcular e explicar os resultados do caso simulado.

**Disciplina/projeto:** 2º ano, Fase 7, Capítulo 1 — *Da Construção de Módulos à Solução Integrada*.

[Abrir a Web](https://nico-cardioia-fase7.vercel.app/) · [Baixar o APK](https://expo.dev/artifacts/eas/yThsjI3TQKRuaBoJCp7nMaZosOtBSa6_FkIgCPejPNE.apk) · [Abrir o Wokwi](https://wokwi.com/projects/480345789543663617) · [Relatório técnico](output/pdf/CardioIA-Fase7-Relatorio-Final.pdf)

> Projeto acadêmico com dados e protocolos simulados. Os resultados não constituem diagnóstico, prescrição ou recomendação para uso clínico.

## 👨‍⚕️ Integrantes da Equipe

- [Nicolas Antonio Silva Araujo](https://www.linkedin.com/in/nicolas--araujo/) — RM **566307**
- [Vitória Pereira Bagatin](https://www.linkedin.com/in/vitoria-bagatin-31ba88266/) — RM **566519**

### Organização do trabalho

| Integrante | Frente principal |
| --- | --- |
| Nicolas | Repositório, backend, integração de IA e IoT, preparação da documentação |
| Vitória | UX, Web e Mobile, publicação na Vercel e build do APK pelo Expo |

O planejamento foi dividido em 22 cartões com checklists e dependências no [Trello da equipe](https://trello.com/b/xOYTjFR3/fiap).

## 📂 Estrutura de Arquivos

```text
CARDIO-IA-7/
├── Web/                    # Aplicação React + Vite e configuração da Vercel
├── Mobile/                 # Aplicativo React Native + Expo e configuração do EAS
├── Backend/                # API, modelo, agentes, dados, scripts e testes
├── IoT/                    # Firmware MicroPython, circuito Wokwi e guia de execução
├── docs/
│   ├── planejamento.md
│   ├── inventario.md
│   ├── arquitetura.md
│   ├── contrato-api.md
│   ├── evidencias/          # Registros de testes e capturas
│   ├── contratos/          # JSON Schemas da API
│   ├── entrega/            # Relatório e diagrama
│   └── exemplos/           # Payloads sintéticos
├── .env.example
├── .gitignore
└── README.md
```

[Planejamento](docs/planejamento.md) · [Inventário das fases anteriores](docs/inventario.md) · [Contrato da API](docs/contrato-api.md) · [Exemplos de payload](docs/exemplos/README.md)

## 🧠 1. Continuidade da Fase 6

A [Fase 6](https://github.com/lab-ia-shared/CARDIO-IA-6) desenvolveu um classificador supervisionado de `pico_risco` sobre uma base sintética e um fluxo com quatro agentes: **Orquestrador, Analista de Risco, Especialista em Protocolos e Planejador de Resposta**.

O projeto anterior utiliza um pipeline **StandardScaler + LogisticRegression**, modelo persistido, contratos de dados, tools, handoffs e validação da saída. A execução dos agentes foi documentada com **OpenAI Agents SDK + Qwen3 no Ollama local**.

A API integra a função assíncrona `run_pipeline` em `Backend/src/cardioia/orchestrator.py`. Ela recebe um `PatientCase` validado e devolve recomendação, histórico, eventos e metadados. O modelo original é carregado após conferência do manifesto SHA-256; o backend monta suas dez features a partir dos sinais e do contexto sintético.

A suíte da Fase 7 passou em **105 testes**, incluindo regressões da Fase 6. A verificação HTTP executa dois cenários de risco e uma conversa com o Ollama real; as respostas e os eventos ficam em `docs/evidencias`. As métricas de treinamento da Fase 6 continuam documentadas no repositório anterior.

A conversa usa o Ollama e o conteúdo adaptado da Fase 5 em `Backend/data/conversa.json`.

O modelo da Fase 6 recebe variáveis fisiológicas e operacionais. Temperatura e batimentos do simulador não preenchem, sozinhos, todo o contrato do modelo. O [contrato](docs/contrato-api.md) documenta o mapeamento das entradas e a origem dos campos adicionais, distinguindo sinais simulados, valores de contexto e resultados da IA.

## ⚙️ 2. Arquitetura Integrada

Fluxo de dados do projeto

```text
Sensor simulado
      ↓
MicroPython / Wokwi
      ↓
Backend Python
      ↓
APIs e motores de IA — modelo preditivo e LLM
      ↓
Interfaces Web e Mobile
```

| Componente | Responsabilidade |
| --- | --- |
| IoT / MicroPython | Capturar e processar temperatura e batimentos simulados; apresentar feedback visual por LED/OLED |
| Backend Python | Validar e integrar dados, conectar os motores de IA e disponibilizar os resultados às interfaces |
| Modelo preditivo | Calcular o risco a partir das entradas compatíveis com o modelo treinado |
| LLM / assistência conversacional | Integrar os recursos das fases anteriores e apresentar recomendações simuladas com o contexto necessário |
| Web | Disponibilizar login, dados cardíacos, indicadores de risco e recomendações pela URL pública |
| Mobile | Disponibilizar os fluxos do aplicativo Android instalado a partir do APK |

A API FastAPI recebe a telemetria por HTTPS e grava o histórico no SQLite. A Web e o APK consultam o painel a cada cinco segundos. [Arquitetura](docs/arquitetura.md) · [Diagrama](docs/entrega/arquitetura.svg)

O backend e o Ollama rodam no computador da demonstração. O acesso externo depende do Cloudflare Quick Tunnel ativo. A Web e o APK consultam o endereço da API em [runtime-config.json](https://nico-cardioia-fase7.vercel.app/runtime-config.json).

## 🌐 3. Aplicação Web e Deploy

A aplicação **React + Vite** foi importada do [repositório da Vitória](https://github.com/Vitoriabg/Vitoriabg-CARDIO-IA-7/tree/7c7d7e0ebf34e32ee55b0ab882cbc07af4f39ba8/CARDIO-IA-7-main/Web). Login, atualização de sinais, análise e conversa foram testados [localmente](docs/evidencias/web_local.json) e [na Vercel](docs/evidencias/web_vercel.json). O [guia Web](Web/README.md) descreve a publicação da pasta `Web`.

- [Aplicação em produção](https://nico-cardioia-fase7.vercel.app/) com login e dados da API.
- `vercel.json` com suporte a rotas SPA. Acesso direto e recarga verificados em `/painel`.
- [Histórico de deploys da branch `main`](https://vercel.com/nicolas-araujo/nico-cardioia-fase7/deployments?environment=production).

## 📱 4. Aplicativo Mobile

O aplicativo em **React Native + Expo** está em `Mobile`. O perfil `preview` gera o [APK integrado](https://expo.dev/artifacts/eas/yThsjI3TQKRuaBoJCp7nMaZosOtBSa6_FkIgCPejPNE.apk) no [projeto Expo da equipe](https://expo.dev/accounts/nico-araujo/projects/cardioia-fase7/builds/60665000-5a66-461e-a7f6-2c25a1c68513). O [guia Mobile](Mobile/README.md) reúne as instruções de instalação e a [evidência do build](docs/evidencias/android_eas.json) registra o pacote e a URL de configuração.

<img src="docs/evidencias/android_s23_fe.jpg" alt="Painel CardioIA no Galaxy S23 FE com 180 BPM, 26 °C e previsão fora do domínio" width="300" />

*Teste em Galaxy S23 FE com Android 16. A tela mostra a leitura atual e a referência da análise anterior.*

## 🔌 5. IoT e MicroPython

O circuito anterior foi convertido para **MicroPython no ESP32**. O DHT22 e o potenciômetro alimentam as leituras de temperatura e BPM, mostradas no OLED. LEDs distinguem sinais dentro e fora da faixa de entrada do modelo. O botão azul permite pausar o envio e testar a fila em memória.

Abra a [simulação pública](https://wokwi.com/projects/480345789543663617) e clique em Start. O [guia do IoT](IoT/README.md) descreve o circuito e a configuração da API. A [validação do Wokwi](docs/evidencias/iot_validacao.md) registra o envio HTTPS, a alteração do potenciômetro e o resultado da IA.

<img src="docs/evidencias/wokwi_circuito.jpg" alt="Circuito CardioIA em execução no Wokwi com ESP32, DHT22, potenciômetro, OLED e LEDs" width="655" />

*Simulação local no Wokwi com 84 BPM e 26,7 °C. O LED verde indica que os sinais estão dentro da faixa de entrada do modelo.*

## 🎨 6. Experiência do Usuário

O painel reúne a leitura mais recente, o histórico e a previsão do modelo. Quando uma análise pertence a outra leitura, a interface indica o horário e o identificador da medição. As telas também informam quando os dados estão carregando ou a API está indisponível.

## 🚀 7. Instalação e Execução

O [guia do backend](Backend/README.md) contém instalação com Python 3.12, geração das configurações locais, execução da API, Ollama, testes e abertura do túnel HTTPS. As dependências de execução estão fixadas em `Backend/requirements.txt`.

O [guia do IoT](IoT/README.md) descreve a reprodução do circuito. Os guias de [Web](Web/README.md) e [Mobile](Mobile/README.md) incluem instalação, build e configuração dos clientes. O classificador visual da Fase 4 permanece indisponível enquanto os pesos e as classes não forem recuperados; a API informa esse estado com `503`.

Use `.env.example` como referência para as variáveis locais.

### Instalação do APK

Abra o [APK de entrega](https://expo.dev/artifacts/eas/yThsjI3TQKRuaBoJCp7nMaZosOtBSa6_FkIgCPejPNE.apk) em um Android 7 ou mais recente. Siga o [guia Mobile](Mobile/README.md) para instalar e o [roteiro](docs/entrega/roteiro-validacao.md) para conferir o login e as leituras.

## 🎥 8. Demonstração e Entrega Acadêmica

| Entregável | Situação |
| --- | --- |
| Estrutura, inventário, arquitetura e contratos | Documentados; contrato HTTP implementado |
| Backend, modelo preditivo e conversa local | Implementados; 105 testes automatizados e validação HTTP com motores reais |
| Código completo Web, Mobile, Backend e IoT no GitHub privado | Módulos reunidos neste repositório |
| Acesso do tutor ao repositório | Acesso de `fiap-tutoria` confirmado em 10/11/2026 |
| Web pública na Vercel com CI/CD | [Publicada](https://nico-cardioia-fase7.vercel.app/), com [teste de integração](docs/evidencias/web_vercel.json) |
| APK no Expo EAS Build | [Build concluído](https://expo.dev/accounts/nico-araujo/projects/cardioia-fase7/builds/60665000-5a66-461e-a7f6-2c25a1c68513). [Login e dados verificados no Android 16](docs/evidencias/android_s23_fe.jpg) |
| Projeto público MicroPython no Wokwi | [Publicado e testado](https://wokwi.com/projects/480345789543663617) |
| Diagrama da arquitetura final | [Diagrama atualizado](docs/entrega/arquitetura.svg) |
| Relatório técnico PDF — **máximo de 5 páginas** | [Relatório final, quatro páginas](output/pdf/CardioIA-Fase7-Relatorio-Final.pdf) |
| Vídeo demonstrativo — **até 5 minutos** | [Vídeo com os registros de execução, 2min](https://youtu.be/H5iBgWZ4jo8) |
| Prints do deploy e instruções de instalação | [Vercel](docs/evidencias/vercel_deploys.jpg), [Expo](docs/evidencias/expo_build.jpg) e [guia Android](Mobile/README.md) |

O [material de entrega](docs/entrega/README.md) reúne a versão editável do relatório, o diagrama e o roteiro de validação.

O vídeo apresenta os registros de telemetria e análise do Wokwi, a atualização da Web publicada em execução separada e o build Android. O teste em aparelho físico está registrado na [captura do Android](docs/evidencias/android_s23_fe.jpg).

### Links de entrega

| Recurso | Link / estado |
| --- | --- |
| Aplicação Web na Vercel | [CardioIA Fase 7](https://nico-cardioia-fase7.vercel.app/) |
| Build APK no Expo | [Baixar APK](https://expo.dev/artifacts/eas/yThsjI3TQKRuaBoJCp7nMaZosOtBSa6_FkIgCPejPNE.apk) · [Build e logs](https://expo.dev/accounts/nico-araujo/projects/cardioia-fase7/builds/60665000-5a66-461e-a7f6-2c25a1c68513) |
| Simulação pública no Wokwi | [CardioIA Fase 7 — ESP32 MicroPython](https://wokwi.com/projects/480345789543663617) |
| Relatório técnico PDF | [Relatório final](output/pdf/CardioIA-Fase7-Relatorio-Final.pdf) |
| Vídeo demonstrativo | [Youtube](https://youtu.be/H5iBgWZ4jo8) |
| Planejamento no Trello | [Quadro FIAP](https://trello.com/b/xOYTjFR3/fiap) |

### Critérios de avaliação

| Critério | Pontos |
| --- | ---: |
| URLs funcionais e build mobile acessível | 3,0 |
| Unificação funcional do backend, interfaces e motores de IA | 2,5 |
| Conversão e funcionamento dos sensores no Wokwi | 1,5 |
| Clareza do diagrama e comunicação de dados | 1,5 |
| Qualidade do README, PDF e demonstração | 1,5 |
| **Total principal** | **10,0** |

O enunciado prevê 1 ponto extra para equipes de 4 a 5 integrantes. A equipe identificada neste README é composta por duas pessoas. Os desafios **Ir Além não fazem parte do escopo** deste projeto.

## 🛡️ Uso Responsável e Referências

- [CardioIA — Fase 6](https://github.com/lab-ia-shared/CARDIO-IA-6): modelo preditivo e arquitetura multiagente que servem de base para esta evolução.
- [CardioIA — Fase 5](https://github.com/lab-ia-shared/Cardio-IA-5): etapa anterior de assistência conversacional.
- Material da FIAP: **Fase 7, Capítulo 1 — Da Construção de Módulos à Solução Integrada** e enunciado **Coração Sob Controle: Previsão de Crises com IA**.
