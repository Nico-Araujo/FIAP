# Validação das interfaces e roteiro do vídeo

Use este roteiro para reproduzir os testes com a Web publicada e o APK do Expo. [Registros de execução](../evidencias/) · [Vídeo da entrega](../../output/video/CardioIA-Fase7-Demonstracao.mp4)

## Preparação

1. Abrir a API e o Ollama conforme o [guia do backend](../../Backend/README.md). Iniciar o túnel e checar `/health` pelo endereço público.
2. Conferir que Web e APK apontam para o mesmo endereço da API. Autorizar a origem exata da Vercel em `CARDIOIA_ALLOWED_ORIGINS` e reiniciar a API se a origem mudar. A configuração pública deve conter a URL, sem tokens ou senhas.
3. Abrir o [Wokwi](https://wokwi.com/projects/480345789543663617), iniciar a simulação e configurar o token de telemetria em memória conforme o [guia IoT](../../IoT/README.md). Usar somente o caso de demonstração.
4. Baixar o APK da página do build EAS e instalar em um Android real. Anotar modelo do aparelho, versão do Android e identificador do build para a evidência.

## Aceite de F7-13 e F7-17

| Verificação | Aceite | Registro |
| --- | --- | --- |
| Vercel e CI/CD | Abrir a URL pública, recarregar uma rota interna e confirmar um deploy gerado por push. | URL, commit e print do deploy. |
| Login Web e Android | Usar a conta de demonstração e abrir o caso nas duas interfaces. | Prints legíveis sem expor credenciais. |
| Entrada válida no Wokwi | Usar 26 °C e cerca de 81 BPM. A leitura, o risco calculado e o estado da análise aparecem nas duas interfaces. | Horário e `measurement_id` para correlacionar com a API. |
| Mudança de sinal | Levar o potenciômetro ao máximo. A leitura de 180 BPM aparece com o estado fora da faixa e sem score. | OLED e LED vermelho, Web e APK. |
| Recomendação anterior | Se houver resultado de outra medição, indicar horário e referência. Não atribuir a recomendação à leitura de 180 BPM. | Uma captura mostrando a distinção. |
| Falha de rede | Pausar o envio no botão azul ou encerrar o túnel no fim do teste. A UI mostra estado de indisponibilidade ou a última atualização. | Print do estado e resultado do teste. |

O teste Web e Android pode ser feito na mesma rede para conferir as telas. Para validar acesso externo, repetir o login e a consulta pelo Android com dados móveis. Registrar ambiente, hora, resultado e falha encontrada. A leitura e o cálculo já validados no backend estão em [iot_wokwi.json](../evidencias/iot_wokwi.json).

## Roteiro de demonstração

| Tempo | Mostrar |
| --- | --- |
| 0:00–0:25 | Apresentar o objetivo acadêmico, a equipe e o fluxo do diagrama. |
| 0:25–1:05 | Mostrar o ESP32 no Wokwi, o DHT22, o potenciômetro e os LEDs. |
| 1:05–2:15 | Entrar na Web publicada, mostrar a leitura válida e a análise. Alterar o BPM para 180 e mostrar o novo estado. |
| 2:15–3:35 | Abrir o APK instalado em Android real, entrar e mostrar a mesma leitura e o estado de risco. |
| 3:35–4:40 | Explicar como a API encaminha a análise ao Ollama, onde estão os links e como iniciar a demonstração. |

Aguardar a análise válida durante o ensaio antes de gravar a mudança para 180 BPM. Se houver edição para reduzir a espera, preservar a ordem dos eventos. Não exibir segredos nos terminais, no QR Code ou no navegador. O vídeo da entrega tem 2min03s e reúne registros de execuções separadas do Wokwi e da Web.
