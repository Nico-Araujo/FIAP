# Planejamento e entregas da Fase 7

A Fase 7 reúne a Web React + Vite, o APK React Native + Expo, a API Python, o modelo preditivo, a conversa com Ollama e a simulação do ESP32 em MicroPython. [Quadro da equipe](https://trello.com/b/xOYTjFR3/fiap) · [Inventário das fases anteriores](inventario.md)

## Frentes de trabalho

| Cartões | Frente | Entrega |
| --- | --- | --- |
| F7-01 a F7-03 | Planejamento | Inventário, arquitetura e contratos da API |
| F7-04 a F7-07 | Backend e IA | FastAPI, autenticação, SQLite, previsão e conversa local |
| F7-08 a F7-13 | Web e Android | Deploy na Vercel, CI/CD, APK no Expo e teste no Galaxy S23 FE |
| F7-14 a F7-16 | IoT e MicroPython | Circuito no Wokwi com telemetria HTTPS e feedback no OLED e nos LEDs |
| F7-17 | Integração | Registros de testes do Wokwi, Web e APK. A correlação da mesma leitura nas duas interfaces em uma única sessão permanece pendente |
| F7-18 a F7-22 | Documentação e entrega | README, diagrama, PDF, vídeo e registros de validação |

## Responsabilidades

| Integrante | Trabalho principal |
| --- | --- |
| Nicolas Antonio Silva Araujo — RM 566307 | Repositório, backend, IA, MicroPython e documentação |
| Vitória Pereira Bagatin — RM 566519 | UX, Web e aplicativo Android |

## Operação

O ESP32 produz uma amostra a cada 3 segundos. A API registra a leitura no SQLite, executa a previsão e coloca a análise do caso na fila. A Web e o APK consultam o painel a cada 5 segundos e o histórico a cada 15 segundos.

Os serviços usados na demonstração são Vercel Hobby, Expo EAS Free e Cloudflare Quick Tunnel. O acesso externo à API depende do computador com o backend, o Ollama e o túnel ativos. O endpoint de classificação de imagens retorna `503` enquanto os pesos e as classes da Fase 4 estiverem indisponíveis.

[Arquitetura](arquitetura.md) · [Contrato da API](contrato-api.md) · [Registros de teste](evidencias/) · [Material de entrega](entrega/)
