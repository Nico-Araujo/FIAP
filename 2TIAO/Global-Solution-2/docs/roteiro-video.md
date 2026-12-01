# Roteiro de ensaio do vídeo demonstrativo

A versão publicada tem 2min45s e é o vídeo vinculado ao PDF da entrega. [Vídeo demonstrativo no YouTube](https://youtu.be/JPVfg6btZUw)

O roteiro abaixo foi preparado para o ensaio, com duração-alvo de **4min35s**. Para reproduzir os exemplos, prepare o painel com o modelo treinado.

| Tempo | Tela | Fala sugerida |
| --- | --- | --- |
| 0:00–0:35 | Título, nomes e painel | “Somos Nicolas Araujo e Vitória Bagatin. Nosso projeto é Previsão de sobras em padarias. No fechamento, parte da produção pode virar descarte. Nessa hora já é tarde para ajustar o lote. A nossa POC estima a sobra para que a pessoa responsável pela padaria possa agir antes.” |
| 0:35–1:15 | Painel e fluxo em uma página do relatório | “Geramos a rotina sintética de três produtos, com produção, demanda, vendas e estoque. Os cortes são às 15h e às 17h. A regressão em Python usa o que está disponível no corte e prevê a sobra às 19h. Escolhemos o modelo na validação e medimos o erro em datas posteriores. O agente transforma a previsão em uma sugestão, e o painel React mostra quantidade, motivo e prazo.” |
| 1:15–2:05 | Dia 27/06/2026, corte 15h, produto Croissant | “Aqui o painel indica que são dados simulados e previsões do modelo treinado. Às 15h, o modelo prevê 41,9 croissants de sobra. O agente sugere reduzir 16 unidades do último lote, que começa às 16h. A pessoa responsável pode aceitar ou dispensar a sugestão.” |
| 2:05–2:55 | Mesmo dia, corte 17h, Croissant. Usar **Aprovar sugestão** e depois **Confirmar aprovação** | “No corte das 17h, estamos vendo a situação de referência, com o lote habitual já produzido. A previsão chega a 44,6 unidades, e o agente sugere reservar 18 para oferta. A quantidade é limitada pela capacidade simulada de retirada. O painel registra nossa aprovação nesta sessão. Uma organização receptora ainda teria de confirmar a retirada em um piloto.” |
| 2:55–3:50 | Comparação no painel e tabela agregada do relatório | “No painel vemos o dia e o produto selecionados. No conjunto de 96 datas sintéticas, o ajuste do lote reduziu o descarte em 44,8% e a redistribuição em 27,4%. São alternativas separadas, com a mesma demanda simulada. Ambas aumentaram um pouco a demanda não atendida. Por isso a padaria deve acompanhar os dois indicadores.” |
| 3:50–4:35 | ODS e links do relatório | “O ODS principal é o 12, na meta de redução do desperdício. O aproveitamento potencial do excedente também toca o ODS 2, e a redução local de resíduos se relaciona ao ODS 11. O piloto precisa pesar o descarte, acompanhar pedidos sem atendimento e confirmar com o receptor o que foi retirado. O GitHub tem o código, os testes e as instruções para reproduzir a POC.” |

## Preparação e publicação

- Siga a seção **Executar com o modelo treinado** do [guia](../src/README.md). Abra o painel, confirme a origem da previsão e deixe o dia e produto do primeiro exemplo selecionados. Use o [relatório de validação](integracao-e-validacao.md) para mostrar os totais agregados.
- Em uma nova sessão do navegador, ensaie a aprovação para que o recibo apareça durante a gravação. A sugestão das 15h e a oferta das 17h são demonstrações independentes da operação habitual. Evite apresentar a segunda tela como consequência de um lote que já teria sido reduzido.
- Se a dupla optar pelo pódio, diga o nome do grupo e “QUERO CONCORRER” nos primeiros segundos e registre a frase no README. A demonstração e a explicação técnica seguem iguais nas duas modalidades.
- Antes de enviar, confira se há até cinco minutos, áudio legível e números visíveis. Se hospedado no YouTube, selecione **Não listado** e teste a reprodução pelo link em uma janela anônima. O link entra no final do PDF.
