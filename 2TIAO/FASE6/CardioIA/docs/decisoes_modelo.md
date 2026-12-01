# Decisões e avaliação do modelo

O classificador utiliza as dez variáveis originais da base sintética do enunciado. O alvo `pico_risco` resulta de seis condições operacionais/fisiológicas: carga > 80, espera > 60, SPO2 < 92, FC > 110, eventos_24h > 4 e recursos < 40. Ao menos duas condições verdadeiras geram a classe 1. O contador `risk_score` não integra X.

A regressão logística é usada no capítulo 02 da Fase 6 com `predict_proba` e joblib. Aqui foi adaptada a atributos numéricos, com StandardScaler no mesmo pipeline. A padronização é ajustada exclusivamente no treino. A divisão estratificada 70/30, random_state=42, segue o procedimento do capítulo 08: 3.500 casos para treino e 1.500 para teste. O algoritmo e o limiar foram escolhidos antes da avaliação; o teste não foi usado para otimizar parâmetros.

## Resultados calculados

Os arquivos de métricas e o notebook contêm os resultados reproduzíveis:

| Métrica | Valor |
| --- | --- |
| Acurácia | 81,93% |
| Precisão da classe pico | 71,05% |
| Recall da classe pico | 54,14% |
| F1 da classe pico | 61,45% |
| Classe 0 na base completa | 3.671 (73,42%) |
| Classe 1 na base completa | 1.329 (26,58%) |

Matriz de confusão, com linhas verdadeiras e colunas previstas:

| Verdadeira / prevista | Sem pico (0) | Pico (1) |
| --- | ---: | ---: |
| Sem pico (0) | 1.013 | 88 |
| Pico (1) | 183 | 216 |

Os 88 falsos positivos indicam acionamentos potencialmente desnecessários no contexto da simulação. Os 183 falsos negativos indicam picos sintéticos não detectados. O recall de 54,14% exige atenção: a acurácia global não autoriza concluir que o modelo está pronto para uso em saúde. Uma referência que sempre prevê a classe majoritária obteria 73,42% de acurácia nessa base.

## Persistência e inferência

`models/pico_risco.joblib` contém o pipeline completo e os metadados. O artefato preserva as features, limiar, versões e índices usados no split. `models/metadata.json` permite inspecionar essas decisões sem desserializar o modelo. A inferência seleciona explicitamente a probabilidade da classe 1, e não presume a ordem das classes.

No novo caso do enunciado, o modelo recarregado produz p = 0,9986424786256043, risco alto. Esse resultado não precisa coincidir com o 0,91 ilustrativo do enunciado. A regra de risco sistêmico alto aciona o protocolo correspondente a partir do limiar operacional 0,5.

## Limitações e melhorias

A base foi gerada artificialmente, e seu alvo foi criado por regras conhecidas. Não contém pacientes reais, rótulos observados de eventos cardíacos, dependências temporais ou validação clínica. Diversos campos descrevem o contexto do sistema, não uma condição individual. Temperatura e idade, por exemplo, não participam diretamente da fórmula do alvo.

O classificador linear não representa perfeitamente as descontinuidades e a combinação dos limiares que criam os rótulos. A probabilidade não foi calibrada para interpretar eventos reais; seu valor alto em um caso não comprova precisão clínica. Propostas futuras incluem dados representativos, validação externa, investigação dos falsos negativos, avaliação de outros algoritmos ensinados e eventual ajuste de limiar em conjunto de validação separado. O conjunto de teste atual deve permanecer reservado, sem servir para escolher essas melhorias.

Relatório final: [PDF técnico do modelo](relatorio_tecnico_modelo.pdf), com duas páginas. Este Markdown mantém a explicação técnica em formato editável.

