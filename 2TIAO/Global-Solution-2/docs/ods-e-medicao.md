# ODS e plano de medição

A POC prevê a sobra de cada produto e propõe duas ações antes das 19h. O ajuste do último lote, avaliado às 15h, busca prevenir a sobra. A oferta de excedente elegível, avaliada às 17h, busca dar destino ao alimento já produzido. A pessoa responsável pela padaria decide se aceita a sugestão. Uma organização receptora define o que pode receber e confirma a retirada em um piloto.

| Meta da ONU | Ação e indicador da POC | Fonte no piloto | Limite da medida |
| --- | --- | --- | --- |
| [ODS 12, meta 12.3](https://sdgs.un.org/goals/goal12), redução do desperdício de alimentos no varejo | Comparar o descarte no fechamento entre operação habitual e cada alternativa. Na simulação, o ajuste evitou 3.810 unidades (44,8%) e a redistribuição evitou 2.333 (27,4%), de 8.512 descartadas na referência. | Registro de fechamento, pesagem dos descartes por produto e registro da decisão por corte. | Resultados de demanda sintética e adesão integral. As unidades da padaria são uma métrica local. |
| [ODS 2, meta 2.1](https://sdgs.un.org/goals/goal2), acesso a alimentos seguros e suficientes | Ofertar excedente elegível e acompanhar o que o receptor de fato aceita e retira. A simulação atribuiu 2.360 unidades à retirada. | Conferência de elegibilidade pela padaria e confirmação de quantidade, horário e aceite pela organização receptora. | Capacidade e retirada supostas. A quantidade encaminhada indica potencial de aproveitamento. O alcance social depende da destinação pela organização. |
| [ODS 11, meta 11.6](https://sdgs.un.org/goals/goal11), redução do impacto ambiental urbano, incluindo resíduos | Reduzir a quantidade de resíduo alimentar gerada no comércio local. As unidades de descarte evitado são a evidência indireta disponível na POC. | Peso dos resíduos alimentares descartados diariamente e seu destino registrado pela padaria, em kg. | A base registra unidades, sem massa ou rota de coleta. O piloto mede um estabelecimento. |

## O que medir no piloto

1. **Linha de base.** Registrar a operação habitual por produto e dia. Comparar dias do mesmo dia da semana, com horários e condições semelhantes. Identificar feriados, promoções, interrupções ou mudanças de produção em vez de ignorá-los.
2. **Nos cortes das 15h e das 17h.** Registrar lote planejado, estoque, vendas parciais, previsão, versão do modelo e decisão efetiva. Guardar quantidade e motivo quando a equipe aceitar, adaptar ou dispensar a sugestão.
3. **Na retirada e no fechamento.** Registrar quantidade elegível, ofertada, aceita e retirada como etapas separadas. O receptor confirma a quantidade recebida e a janela de retirada. A padaria registra produção final, vendas, unidades descartadas, peso e destino do resíduo e pedidos observados sem atendimento. Atribuir cada unidade a um único destino no balanço.
4. **Na revisão semanal.** Comparar descarte e demanda não atendida por produto em dias comparáveis. Acompanhar o MAE em unidades entre previsão e sobra observada no fechamento nos dias sem intervenção e a adesão às sugestões. Contar separadamente a sobra pós-intervenção para avaliar a ação. Usar identificadores de dia, produto e corte, sem nome de clientes ou beneficiários.

| Indicador local | Cálculo |
| --- | --- |
| Descarte evitado | Descarte da referência menos descarte com a ação, usando a mesma unidade (unidades ou kg). |
| Redução de descarte | Descarte evitado ÷ descarte da referência × 100. Registrar como indisponível se a referência for zero. |
| Retirada efetiva | Unidades elegíveis recebidas e confirmadas. Para a taxa, dividir pelas unidades elegíveis ofertadas, se o total ofertado for positivo. |
| Adesão | Ações executadas ÷ sugestões acionáveis. Registrar a diferença entre aprovar no painel e executar na rotina. |
| Demanda não atendida | Pedidos observados que ficaram sem atendimento, em unidades por produto e dia. A captura é parcial se o cliente sair sem pedir. |

A comparação da POC usa 288 pares de produto e dia em 96 datas, com a mesma trajetória de demanda em cada alternativa. A simulação destacou que reduzir mais descarte pode aumentar pedidos sem atendimento. No piloto, acompanhar os dois indicadores juntos antes de adotar um ajuste de produção. A elegibilidade do alimento e as condições de retirada são confirmadas pela padaria e pelo receptor. [Premissas e resultados simulados](integracao-e-validacao.md) · [Resultados em JSON](resultados-simulados.json)
