# Dados exclusivamente sintéticos

`base_sintetica.csv` reproduz o gerador do enunciado: 5.000 linhas, seed 42, dez variáveis de entrada e o alvo `pico_risco`. Para regenerar, execute `python -m cardioia treinar` a partir da raiz do repositório, após a instalação.

`protocolos.json` contém as dez regras simuladas. `exemplos/` contém o caso do enunciado e um caso de baixo risco. As unidades de percentuais são 0 a 100, tempo de espera em minutos, temperatura em °C e contadores em inteiros não negativos. São casos acadêmicos, sem dados de pessoas reais.

O rótulo resulta de ao menos duas entre seis condições verdadeiras, exatamente como no enunciado. A base não contém uma coluna de `risk_score`, que poderia expor a fórmula do alvo ao treinamento.

## Perfis no LinkedIn

- [Nicolas Antonio Silva Araujo](https://www.linkedin.com/in/nicolas--araujo/)
- [Vitória Pereira Bagatin](https://www.linkedin.com/in/vitoria-bagatin-31ba88266/)
