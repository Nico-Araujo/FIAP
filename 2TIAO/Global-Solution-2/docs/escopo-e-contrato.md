# Previsão de sobras na padaria

## Escopo da POC

A tela é para quem decide a produção e o destino das sobras em uma pequena padaria. A POC usa uma padaria simulada e três produtos vendidos por unidade: pão francês (`pao_frances`), pão doce (`pao_doce`) e croissant (`croissant`). Uma organização receptora simulada representa a possibilidade de aproveitar parte do excedente.

| Corte local | Decisão disponível | Prazo do cenário |
| --- | --- | --- |
| 15h, antes do último lote | Manter o plano ou sugerir uma redução no lote ainda não iniciado | Último lote às 16h |
| 17h, antes do fechamento | Manter o plano ou sugerir reservar uma quantidade para oferta e retirada simuladas | Confirmar até o horário do cenário. A padaria fecha às 19h |

Os horários seguem a base usada para treinar a regressão, no fuso `America/Sao_Paulo`. Produção, oferta e retirada são decisões simuladas. Qualquer encaminhamento depende de confirmação humana e de quantidade elegível e capacidade disponíveis no cenário. A POC cobre um painel web local e usa apenas dados sintéticos, sem cadastros pessoais, mensagens a destinatários, pagamentos ou integração com o caixa.

## Fluxo dos módulos

```mermaid
flowchart LR
    A["Dados sintéticos de produção, vendas e estoque"] --> B["Validação e fotografia do produto no horário de corte"]
    B --> C["Regressão: sobra prevista no fechamento"]
    B --> D["Agente: cruza previsão e contexto operacional"]
    C --> D
    D --> E["Painel: previsão, quantidade, ação e motivo"]
    E --> F["Operador: aprova ou dispensa a sugestão"]
    F --> G["Simulação: compara a operação habitual com a intervenção"]
    A --> G
    G --> E
```

| Componente | Decisão para a POC |
| --- | --- |
| Dados e regressão em Python | O alvo é a quantidade de unidades em estoque no fechamento sob a operação habitual. Avaliar em datas posteriores ao treino e comparar o erro absoluto médio em unidades com a média histórica por produto e dia da semana. |
| Governança de dados | Identificar a origem sintética, versionar base, esquema e modelo, validar entradas e registrar o corte. Vendas, descartes e saldo posteriores ao corte ficam disponíveis só para avaliar e simular. |
| Agente de recomendação | Usar regras verificáveis para interpretar a previsão, consultar as restrições do cenário e explicar a ação. A aprovação fica com a pessoa operadora. |
| Painel em React | Consumir o contrato JSON para trocar de horário, comparar produtos, mostrar o motivo e permitir aprovar ou dispensar a ação simulada. O painel apresenta a recomendação calculada pelo agente. |

Regressão supervisionada e Python retomam o conteúdo de modelagem do primeiro ano. Governança de dados, colaboração entre agentes e modelos e interfaces com React aplicam conteúdos do segundo ano.

## Contrato v1

O [esquema JSON](contrato/cenario.schema.json) descreve a troca de dados da POC. A unidade de medida é **uma unidade do produto**. Quantidades observadas e sugeridas são inteiras. A previsão pode ser decimal. Horários seguem ISO 8601 com o deslocamento local. Cada registro identifica uma combinação de cenário, produto e corte.

| Dados | Tipo e responsabilidade |
| --- | --- |
| `schema_version`, `scenario_id`, `source`, `business_date`, `timezone` | Metadados do cenário. `source` vale `synthetic` e `business_date` é a data local da operação. |
| `window`, `cutoff_at`, `product_id` | Identificam o corte efetivo e o produto. As janelas são `before_last_batch` e `before_close`. |
| `input.stock_units`, `input.produced_units`, `input.sold_units` | Saldo verificado e totais acumulados até o corte. `null` significa dado indisponível. Zero significa quantidade conhecida igual a zero. |
| `input.planned_batch_units` | Lote ainda previsto após o corte. Ao fim da produção usa-se zero. `null` significa que o plano é desconhecido. |
| `context.redistribution` | No segundo corte, traz unidades elegíveis e capacidade e prazo de confirmação da retirada simulada. `null` significa ausência de janela configurada. O agente usa esse contexto para decidir. |
| `forecast.status`, `forecast.expected_surplus_units` | Saída da previsão. `ok` traz um número não negativo. `insufficient_data` traz `null` e indica que a previsão não está disponível. |
| `recommendation` | Ação, quantidade, motivo legível, código de motivo, prazo e status produzidos pelo agente. O painel mostra esses dados junto à previsão. |

O modelo de regressão usa produto, calendário, contexto meteorológico sintético, movimentação do estoque, ritmo das vendas até o corte e referência histórica calculada no treino. O integrador converte o resultado para o formato consumido pelo painel e pelo agente. A previsão fica entre zero e o estoque conhecido mais a produção planejada restante. Se faltar um número operacional obrigatório, o agente pede revisão e o painel exibe indisponibilidade.

### Recomendações

Para demonstrar a regra, usar uma margem preliminar de oito unidades por produto e corte. O limite sugerido é o inteiro inferior da sobra prevista menos a margem, com piso zero. A margem é uma hipótese da POC e pode ser recalibrada depois da avaliação. Ela não garante atendimento da demanda.

| `action` | `status` | Quantidade e motivo |
| --- | --- | --- |
| `reduce_next_batch` | `pending_approval` | Antes do último lote, a menor quantidade entre o limite sugerido e o lote pendente. Motivo `high_surplus_before_last_batch`. |
| `offer_surplus` | `pending_approval` | Antes do fechamento, a menor quantidade entre o limite sugerido, o estoque, as unidades elegíveis e a capacidade de retirada. Exige janela vigente. Motivo `high_surplus_with_pickup`. |
| `maintain_plan` | `no_action` | Zero. Motivo `low_surplus` se a previsão não deixa margem para agir, ou `no_feasible_action` se o lote ou a retirada não permitem ação. |
| `review_data` | `blocked` | Zero. Motivo `missing_operational_data`. Pede conferência dos dados ausentes. |

Para ações pendentes, `act_by_at` indica o prazo limite do lote ou da confirmação de retirada. Nos demais casos vale `null`. Uma mudança no estoque ou uma ação vencida exige nova avaliação. A POC usa fotografias fixas da operação habitual para comparar as alternativas de forma independente. Em uma operação acompanhada, o ajuste às 15h precisaria ser refletido no estoque observado às 17h.

### Decisão humana e simulação

A confirmação devolve um recibo com o identificador do cenário, o produto, o horário de corte, a ação, a quantidade em unidades e uma decisão `approved` ou `dismissed`, com horário. Só uma recomendação pendente e vigente pode ser aprovada. O painel guarda o recibo na sessão do navegador. Cada alternativa da comparação presume adesão à respectiva recomendação.

A simulação compara a operação habitual com a intervenção sob a mesma demanda e as mesmas condições iniciais. Retorna por cenário e alternativa as unidades descartadas, redistribuídas e de demanda não atendida, além do descarte evitado em unidades e percentual. Usar percentual `null` quando o descarte habitual for zero. Descarte evitado é descarte habitual menos descarte após intervenção, com possibilidade de valor negativo. Uma mesma unidade não pode ser contabilizada simultaneamente como redistribuída e descartada.

## Exemplos para desenvolvimento

- [Sobra alta](contrato/exemplos/sobra-alta.json). O pão francês tem uma previsão de 30,4 unidades antes do último lote e uma sugestão de reduzi-lo em 22. Às 17h, em um recorte independente da operação habitual, o agente sugere reservar 18 unidades, limitado pela capacidade da retirada.
- [Dados incompletos](contrato/exemplos/dados-incompletos.json). A contagem de croissants não foi registrada. A previsão fica indisponível e o agente pede revisão do estoque.

Os JSONs contêm entradas e respostas esperadas para testar o contrato. As previsões desses exemplos são fixas. A avaliação integrada usa a saída do modelo treinado nas datas reservadas. [Integração e validação](integracao-e-validacao.md)
