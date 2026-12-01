# Desperdício em padarias e público da POC

## O problema

Em uma pequena padaria, decidir a quantidade do último lote envolve equilibrar dois riscos: faltar produto nas últimas horas de venda e terminar o dia com mais unidades do que a equipe consegue aproveitar. A contagem no fechamento ajuda a medir o descarte, mas nessa hora a produção do dia já aconteceu e pode ser tarde para combinar uma retirada. A pergunta do projeto é se uma previsão feita mais cedo ajuda o responsável a tomar essas decisões com tempo.

O *Food Waste Index Report 2024*, do Programa das Nações Unidas para o Meio Ambiente (PNUMA), estima que o varejo gerou 131 milhões de toneladas de desperdício alimentar no mundo em 2022. A estimativa inclui partes comestíveis e não comestíveis e cobre todo o varejo alimentar. Ela dimensiona o problema no setor. [PNUMA, 2024, tabela 1](https://wedocs.unep.org/bitstream/handle/20.500.11822/45230/food_waste_index_report_2024.pdf)

Em uma padaria de Cubatão (SP), um estudo exploratório da Etec registrou o relato de que, em algumas ocasiões, sobravam cerca de 20 pães franceses em uma produção diária de 800 unidades. A padaria oferecia o excedente a preços mais baixos. O relato mostra como a variação da demanda pode gerar sobra mesmo quando o produto costuma vender rápido. Os números se referem ao estabelecimento estudado. [Souza et al., 2023, seção 2.5.2](https://ric.cps.sp.gov.br/handle/123456789/19349)

O Sesc Mesa Brasil é uma referência de como excedentes próprios para consumo chegam a instituições socioassistenciais. Na operação de Santa Catarina, o programa combina local, dias e horários de retirada com o doador. Isso informa o desenho da POC: a recomendação de encaminhamento depende de elegibilidade, capacidade e janela de retirada, com confirmação humana. [Sesc Mesa Brasil](https://www.sesc.com.br/assistencia/sesc-mesa-brasil/) · [Orientações a doadores do Sesc-SC](https://www.sesc-sc.com.br/mesa-brasil-sesc/quero-ser-doador)

## Quem usa e quem pode se beneficiar

| Público | Necessidade que orienta a POC |
| --- | --- |
| Pessoa responsável pela produção ou pelo fechamento da padaria | Saber quanto pode sobrar por produto, por que a ação foi sugerida e até quando precisa decidir. Aprovar ou dispensar a sugestão no painel. |
| Equipe de produção e balcão | Fornecer os registros de produção, vendas e saldo. Se houver ajuste aprovado, receber a nova quantidade antes do início do lote. |
| Banco de alimentos ou organização receptora | Conhecer o produto, a quantidade elegível e o horário proposto. Confirmar se consegue receber ou retirar. Na POC, esse papel é representado por condições simuladas. |
| Pessoas atendidas pela organização | Podem se beneficiar quando o excedente elegível é efetivamente recebido e distribuído. O protótipo usa apenas dados operacionais da padaria. |

## Rotina considerada na POC

```mermaid
flowchart LR
    A["Padaria registra produção, vendas e estoque"] --> B["15h: responsável avalia ajuste do último lote"]
    B --> C["17h: responsável avalia o excedente previsto"]
    C --> D["Se houver excedente elegível e janela, avaliar oferta"]
    D --> E["Organização receptora verifica capacidade e retirada"]
    C --> F["19h: registrar saldo e destino das unidades"]
    E --> F
```

Às **15h**, a decisão é manter ou reduzir o lote ainda pendente, previsto para 16h. Às **17h**, o lote já foi produzido. A decisão passa a ser manter a venda normal ou reservar parte do excedente elegível para uma retirada simulada. No fechamento às **19h**, a contagem registra separadamente unidades vendidas, redistribuídas e descartadas. Os horários seguem a base usada para treinar o modelo. [Escopo e contrato da POC](escopo-e-contrato.md)

## Hipóteses para validar em campo

A dupla usou fontes publicadas para fundamentar o problema. As hipóteses abaixo ainda precisam ser verificadas com uma padaria e uma organização receptora. A base da POC é sintética.

| Hipótese da POC | O que verificar em uma conversa breve |
| --- | --- |
| O saldo e as vendas parciais ajudam a distinguir os dias com maior risco de sobra. | Como a padaria registra produção, vendas e sobras? Quais produtos e dias mais variam? |
| O responsável tem tempo e autonomia para mudar a quantidade antes do último lote. | Quem decide o lote e até que horário? Qual é a menor alteração viável? |
| Ainda existe tempo para combinar a retirada quando o risco é detectado antes do fechamento. | Até que horário o receptor consegue confirmar? Quais produtos, volumes e condições de recebimento aceita? |

## Texto-base para a introdução do relatório

O Programa das Nações Unidas para o Meio Ambiente estima que o varejo gerou 131 milhões de toneladas de desperdício alimentar em 2022. Em um estudo exploratório de uma padaria de Cubatão (SP), a variação da demanda fez com que, em algumas ocasiões, sobrassem cerca de 20 pães franceses, segundo relato registrado pelos autores. Neste projeto, a pessoa responsável pela padaria é o público direto de uma prova de conceito que estima a sobra por produto antes do fechamento. A previsão orienta duas decisões simuladas: ajustar o último lote ou reservar excedentes elegíveis para retirada. A avaliação compara o descarte, as unidades redistribuídas e a demanda não atendida sob a mesma demanda simulada. [PNUMA, 2024](https://wedocs.unep.org/items/dbe2cd4c-8384-4636-8359-5847f42b9711) · [Souza et al., 2023](https://ric.cps.sp.gov.br/handle/123456789/19349)
