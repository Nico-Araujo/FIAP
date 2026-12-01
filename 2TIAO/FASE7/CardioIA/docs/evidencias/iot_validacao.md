# Validação do IoT — 10/11/2026

O ESP32 executou o firmware em MicroPython 1.28.0 no editor Wokwi. O DHT22 foi inicializado em 26 °C. Com o potenciômetro no valor 300, o OLED mostrou 81 BPM e o LED verde acendeu. Ao mover o potenciômetro ao máximo, o monitor serial e o OLED mostraram 180 BPM e `Fora da faixa`. Esses estados descrevem a faixa de entrada do modelo, não uma avaliação clínica.

O teste da fila confirmou o limite de 20 itens, a preservação da primeira sequência, a prioridade para a leitura atual e o reenvio do mesmo payload após falha ambígua.

No [teste de transporte no computador](iot_transporte_host.json), a função de envio do firmware foi executada em CPython com adaptação da interface de socket TLS. O servidor de teste estava isolado e continha apenas dados fictícios. A API recebeu `201` para os primeiros envios e `200` para duplicatas. A leitura de 180 BPM foi registrada com `out_of_domain`; a de 81 BPM produziu previsão e análise multiagente com Ollama. O registro contém identificadores e horários sem credenciais.

O primeiro teste no editor terminou com `MBEDTLS_ERR_SSL_CONN_EOF` antes de enviar a leitura. No reteste, o [projeto público](https://wokwi.com/projects/480345789543663617) usou o firmware com resolução IPv4 e enviou telemetria pelo gateway público do Wokwi a uma API de teste por HTTPS, com verificação de certificado ativa. O monitor serial registrou HTTP `201`. O link foi conferido sem login.

O [registro da simulação publicada](iot_wokwi.json) confirma a mudança de **81 para 180 BPM** com o mesmo `boot_id`. A primeira leitura gerou previsão e análise concluída pelo Ollama; a segunda foi recebida com `out_of_domain`, sem pontuação, e acionou o LED vermelho no circuito. As duas medições aparecem no histórico da API. O teste usou dados sintéticos.

O endereço de teste do túnel era temporário. Para repetir o envio, inicie o backend e configure o endereço HTTPS e o token de telemetria pelo monitor serial, conforme o [guia do IoT](../../IoT/README.md). A verificação das telas Web e Mobile fica para a integração das interfaces.
