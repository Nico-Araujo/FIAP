# CardioIA: Coração sob Controle

**Relatório técnico final | Fase 7 | 2º ano de Inteligência Artificial**

Capítulo 1: Da Construção de Módulos à Solução Integrada

**Nicolas Antonio Silva Araujo** (RM 566307) e **Vitória Pereira Bagatin** (RM 566519)

Entrega de 10/11/2026. Código integrado em [repositório privado compartilhado com a tutoria](https://github.com/Nico-Araujo/CARDIO-IA-7).

## Objetivo

A CardioIA reúne sinais cardíacos simulados, um serviço Python e os motores de IA das fases anteriores. A equipe integrou a coleta em MicroPython, a previsão de risco, a análise por agentes e a consulta por duas interfaces. A aplicação usa dados e protocolos sintéticos para fins acadêmicos.

## Implementação

| Camada | Implementação entregue |
| --- | --- |
| IoT | ESP32 simulado no Wokwi. O DHT22 informa a temperatura e o potenciômetro representa BPM. OLED e LEDs mostram a leitura e sua faixa de operação. |
| Backend | FastAPI valida a telemetria HTTPS e registra medições, contexto, previsões e análises no SQLite. Login emite um token JWT e a telemetria usa credencial própria do dispositivo. |
| IA | O modelo da Fase 6 calcula o score. Quatro agentes organizam a análise com Qwen3 no Ollama local. O assistente Web reaproveita o conteúdo da Fase 5. |
| Interfaces | Web React + Vite na Vercel, com CI/CD pela branch main. Android React Native + Expo, com APK assinado gerado pelo perfil preview do EAS. |

## Divisão do trabalho

Nicolas trabalhou no repositório, backend, integração dos motores de IA, firmware MicroPython e documentação. Vitória desenvolveu a experiência visual e os clientes Web e Android. As interfaces foram integradas ao repositório principal e publicadas nos projetos da equipe.

<!-- quebra -->

# Arquitetura e fluxo de dados

![Diagrama da arquitetura CardioIA](arquitetura.svg)

**Figura 1.** Sensores, ESP32, API Python, motores de IA e interfaces publicadas. O acesso externo chega ao FastAPI pelo túnel HTTPS. SQLite e Ollama executam no computador da demonstração.

A previsão usa a temperatura, a média de BPM de até cinco leituras recentes e oito variáveis do contexto sintético. A análise roda em segundo plano e mantém o identificador da medição e a revisão do contexto. A interface sinaliza quando a recomendação exibida pertence a uma leitura anterior.

<!-- quebra -->

# Validação do fluxo de dados

## Simulação no Wokwi e integração Python

Com o DHT22 a 26 °C, a equipe variou o potenciômetro no projeto público. O ESP32 enviou as duas medições por HTTPS na mesma sessão. A API retornou HTTP 201 e registrou horário, sequência e identificador no histórico.

| Entrada simulada | Resultado no circuito e na API |
| --- | --- |
| 26 °C e 81 BPM | LED verde. Entrada na faixa do modelo. No contexto testado, classe experimental alta e score de 0,9973. Análise concluída no Ollama. |
| 26 °C e 180 BPM | LED vermelho e aviso no OLED. A medição ficou no histórico com estado out_of_domain, sem classe ou score. |

O LED verde indica que a entrada está na faixa do modelo. A classificação depende também do contexto e da janela recente. O score experimental não representa risco clínico individual.

A suíte do backend teve **105 testes aprovados**, incluindo regressões da Fase 6. A execução HTTP com os motores reais confirmou autenticação, ingestão, previsão, análise e conversa. [Registro do Wokwi](https://github.com/Nico-Araujo/CARDIO-IA-7/blob/main/docs/evidencias/iot_wokwi.json)

## Web publicada na Vercel

Em execução separada, duas leituras sintéticas foram enviadas por HTTP para verificar a interface publicada. Login, leitura de 81 BPM, análise e chat funcionaram. Aos 180 BPM, o painel informou entrada fora da faixa e manteve a recomendação anterior identificada. Acesso direto e recarga em /painel retornaram HTTP 200. Um push em main disparou um segundo deploy de produção. [Evidência Web](https://github.com/Nico-Araujo/CARDIO-IA-7/blob/main/docs/evidencias/web_vercel.json) · [Deploy por push](https://vercel.com/nicolas-araujo/nico-cardioia-fase7/B1NGQ3oihfHvVER9chmqViPr5pES)

<!-- quebra -->

# Publicação e operação

## Android

O Expo EAS concluiu o build preview e disponibilizou o APK de com.cardioia.fase7. O arquivo foi baixado e verificado quanto à integridade, assinatura, identificador e URL de configuração. As funções de rede do código Mobile autenticaram e consultaram casos, painel e histórico pela API pública. Em um Samsung Galaxy S23 FE com Android 16, a equipe confirmou instalação, login e painel com 180 BPM e 26 °C. O histórico mostrou também 81 BPM. A tela indicou entrada fora do domínio e identificou a análise anterior. [Captura do Android](https://github.com/Nico-Araujo/CARDIO-IA-7/blob/main/docs/evidencias/android_s23_fe.jpg). [Evidência do APK](https://github.com/Nico-Araujo/CARDIO-IA-7/blob/main/docs/evidencias/android_eas.json)

## Reproduzir a demonstração

1. Iniciar o FastAPI e o Ollama conforme o [guia do backend](https://github.com/Nico-Araujo/CARDIO-IA-7/tree/main/Backend). Abrir o túnel HTTPS e conferir o endpoint /health.
2. Abrir o [projeto público no Wokwi](https://wokwi.com/projects/480345789543663617). Informar a origem da API e o token de demonstração no monitor serial, em memória, e variar o potenciômetro.
3. Abrir a [Web na Vercel](https://nico-cardioia-fase7.vercel.app/) e observar o histórico, a previsão e o estado da análise. No Android, [baixar o APK](https://expo.dev/artifacts/eas/yThsjI3TQKRuaBoJCp7nMaZosOtBSa6_FkIgCPejPNE.apk) e seguir o [guia de instalação](https://github.com/Nico-Araujo/CARDIO-IA-7/tree/main/Mobile).

## Disponibilidade e limites

O túnel gratuito exige computador ligado, internet, API e Ollama ativos. Se o endereço do túnel mudar, atualizar CARDIOIA_API_BASE_URL na Vercel e republicar a Web. O APK lê a mesma configuração pública em tempo de execução. Os tokens e senhas permanecem fora do repositório e do Wokwi público.

O classificador visual da Fase 4 retorna HTTP 503 porque os pesos e as classes não estão disponíveis. A análise e a conversa destinam-se à simulação acadêmica. A latência varia conforme a máquina e a fila.

**Acessos:** [GitHub privado](https://github.com/Nico-Araujo/CARDIO-IA-7) · [Web pública](https://nico-cardioia-fase7.vercel.app/) · [Build no Expo](https://expo.dev/accounts/nico-araujo/projects/cardioia-fase7/builds/60665000-5a66-461e-a7f6-2c25a1c68513) · [Wokwi](https://wokwi.com/projects/480345789543663617) · [Vídeo](https://github.com/Nico-Araujo/CARDIO-IA-7/blob/main/output/video/CardioIA-Fase7-Demonstracao.mp4)
