# Arquitetura da integração

## Componentes

```mermaid
flowchart LR
  S[Wokwi: ESP32 + DHT22 + potenciômetro] --> M[MicroPython + LED/OLED]
  M -->|POST HTTPS /telemetry| T[Cloudflare Quick Tunnel]
  W[Web React/Vite na Vercel] -->|login e consulta JSON| T
  A[APK React Native/Expo] -->|login e consulta JSON| T
  C[Configuração pública na Vercel] --> W
  C --> A
  T --> B[FastAPI em loopback no computador]
  B --> D[(SQLite)]
  B --> P[Modelo e protocolos da Fase 6]
  B --> X[Extração e triagem textual das Fases 1/2]
  B --> V[Adaptador de imagens da Fase 4]
  B --> G[Agentes + conteúdo conversacional da Fase 5]
  G -->|loopback| O[Ollama + Qwen3 local]
  P --> B
  G --> B
  X --> B
  V --> B
```

O Wokwi enviou telemetria por HTTPS e a API produziu previsão e análise com Ollama. A Web foi testada na Vercel em uma execução separada, com dados sintéticos enviados à API. O APK do Expo foi instalado em um Galaxy S23 FE com Android 16. O adaptador de imagens retorna `503` enquanto os pesos e as classes da Fase 4 estiverem indisponíveis. [Diagrama](entrega/arquitetura.svg) · [Wokwi](evidencias/iot_validacao.md) · [Web](evidencias/web_vercel.json) · [Android](evidencias/android_eas.json)

## Escolhas de implementação

| Camada | Escolha | Motivo |
| --- | --- | --- |
| API | FastAPI / Python 3.12 | Contratos tipados e integração assíncrona com `run_pipeline` |
| Dados | SQLite, um processo da API | Histórico simples sem contratar banco remoto |
| Inferência numérica | Pipeline persistido da Fase 6 | Preservar transformação, features e classificação do experimento |
| Agentes/LLM | SDK já usado na Fase 6 e Ollama `qwen3:0.6b` | Reaproveitar execução local sem cobrança de API |
| Conversa | Fluxos exportados da Fase 5 e adaptador de texto | Reutilizar o conteúdo no Ollama local |
| IoT | ESP32 MicroPython, HTTPS JSON | Wokwi alcança a URL pública sem gateway privado pago |
| Atualização | Painel a cada 5 s e histórico a cada 15 s | Compatível com Quick Tunnel e com os dois clientes |
| Web | React + Vite / Vercel Hobby | Atender ao deploy e CI/CD pedidos |
| Android | React Native + Expo / EAS Free | Gerar APK preview e instalar diretamente |

## Execução gratuita e disponibilidade

Backend, SQLite, modelos e Ollama rodam no computador da demonstração. O túnel HTTPS encaminha somente a API na porta 8000. O endereço do túnel é temporário e depende do computador, da conexão e do processo do túnel.

A Web e o APK consultam o mesmo arquivo de configuração na Vercel.

```json
{
  "config_version": 1,
  "api_base_url": "https://ENDERECO-DO-TUNEL"
}
```

O APK usa `EXPO_PUBLIC_CONFIG_URL` para localizar o arquivo. Se a URL do túnel mudar, atualize `CARDIOIA_API_BASE_URL` na Vercel e refaça o deploy da Web. O build atualiza `/runtime-config.json` para os dois clientes.

## Dados e consistência

- MicroPython envia temperatura e BPM a cada 3 segundos, com identificação do dispositivo, sessão de inicialização e sequência.
- O token do dispositivo determina o caso simulado associado. Um dispositivo não pode escolher outro caso no payload.
- SQLite conserva medições, contexto, previsões e análises com seus identificadores. `(device_id, boot_id, sequence)` é único para evitar duplicação em reenvios.
- A API calcula `fc_media` sobre até cinco leituras recentes válidas, em uma janela máxima de 15 segundos. O número real de amostras acompanha a previsão, inclusive no início da sessão.
- Temperatura e BPM vêm do simulador; as outras oito features são contexto sintético explícito. O painel identifica essa origem.
- Alteração do contexto incrementa sua revisão. Uma análise aponta para uma medição e uma revisão de contexto específicas, evitando apresentar resultado antigo como se fosse da leitura atual.
- Leituras fora do domínio do modelo permanecem visíveis; nenhuma delas é truncada para caber no treinamento. Sem entrada elegível, risco e classe ficam nulos com motivo informado.

## Processamento preditivo e conversacional

A inferência numérica é executada ao receber uma leitura elegível. A recomendação multiagente segue em tarefa separada, com estados `queued`, `running`, `completed` e `failed`.

A fila global comporta até 10 tarefas pendentes. Para cada caso, uma leitura nova substitui a análise automática pendente e preserva a tarefa em execução. A API reutiliza uma análise já solicitada para a mesma medição e revisão de contexto, exceto quando a tentativa anterior falhou.

O painel mostra a leitura atual, a previsão e a referência da última análise. Se a análise corresponder a outra leitura, a interface sinaliza isso. A API registra falha quando o LLM retorna um erro ou excede o tempo limite.

O chat usa o conteúdo adaptado da Fase 5 e mantém o histórico por usuário e sessão. A triagem textual da Fase 2 tem uma rota própria, separada da previsão numérica.

## Acesso e configuração

A senha de demonstração é armazenada por hash. O login emite um JWT de uma hora por padrão e permite acesso aos casos autorizados. O token do dispositivo serve apenas para enviar telemetria ao caso simulado associado. O Wokwi recebe o endereço e o token em memória pelo monitor serial. [Guia do IoT](../IoT/README.md)

O FastAPI escuta em `127.0.0.1` por padrão, valida os payloads e aplica limites de requisição. A configuração CORS lista as origens Web autorizadas.

## Referências verificadas em 10/11/2026

- [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/): URL temporária, dependência do processo ativo e ausência de suporte a SSE. Por isso, foi escolhida consulta periódica.
- [Rede Wi-Fi ESP32 no Wokwi](https://docs.wokwi.com/guides/esp32-wifi): requisições HTTPS em MicroPython e gateway público sem acesso à rede local. Usar exclusivamente sinais sintéticos.
- [Vercel Hobby](https://vercel.com/docs/plans/hobby): modalidade gratuita para projetos pessoais e não comerciais, sujeita a limites.
- [Primeiro build Expo](https://docs.expo.dev/build/setup/): builds disponíveis para contas Free, sujeitos às condições e cotas do serviço.
