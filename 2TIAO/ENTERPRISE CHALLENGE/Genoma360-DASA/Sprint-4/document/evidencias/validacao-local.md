# Validação local da Sprint 4

Evidências produzidas em 6 de outubro de 2026, em modo mock, a partir do ZIP da Sprint 3 fornecido pela dupla. Não comprovam avaliação do Gemini, execução de Docker, CI remoto ou deploy público.

## Resultados

- `testes.xml`: 32 testes aprovados, sem falhas. Há um aviso de depreciação do TestClient/httpx.
- `avaliacao-mock.json`: 30 casos, três repetições por caso, 90 contratos de estado/IDs de fontes aderentes. Não é uma pontuação de qualidade semântica; revisão humana permanece pendente.
- `estado-entrega.json`: configuração/versionamento, seis consultas HTTP locais e situação dos itens externos.
- `monitoramento-local.json` e `eventos-operacao.json`: eventos sanitizados do pipeline e da API, incluindo rejeição controlada de fixture inválido. A versão ativa foi preservada após a falha; reexecução íntegra reutilizou o índice.
- Frontend compilado com Node 24.19.0 e pnpm 11.19.0. O build emitiu aviso de bundle acima de 500 kB. O CI remoto posteriormente confirmou Node 22.23.3 e pnpm 10.34.3; consultar `ci-github.json`. Esta página descreve as evidências locais.
- Inspeção visual desktop e viewport de 390 × 844: navegação, leitura dos cartões, detalhe de lactose, envio ao chat e visualização de fontes; ausência de rolagem horizontal no viewport conferido.
- Fluxos locais: resposta sobre lactose com RES002, tipo sanguíneo ausente com estado `nao_encontrado` e dose de vitamina D com estado `recusado`. A configuração mock é identificada na interface.

## Limites

Os testes de integração Gemini utilizam um cliente substituto para verificar a montagem da solicitação e o tratamento de falhas. Nenhuma chamada real ao Gemini foi feita. O conjunto de avaliação foi consultado durante o desenvolvimento. Contratos de fontes, números e estados não garantem verdade semântica ou proteção contra toda instrução adversarial.

A extração atual usa texto do PDF fictício, sem visão computacional/OCR. A operação demonstrada é local; a aplicação pública deve ser verificada separadamente. A evidência de falha controlada não envolve dados reais.

Para o estado atual, consultar a [matriz de requisitos](../docs/matriz-requisitos.md) e a [metodologia de avaliação](../docs/avaliacao.md). As observações anteriores descrevem a rodada local original.

## Atualização — integração Gemini e organização

A validação atual tem 40 testes aprovados (`testes.xml`), build React e CI/Docker aprovados (`ci-github.json`). As evidências antigas de operação offline foram preservadas e mantêm o escopo da execução original. Chat e resumo reais foram verificados (`gemini-integracao.json`, `deploy-gemini.json`). A rodada completa tem 90/90 contratos aderentes (`avaliacao-gemini.json`), com 54 gerações Gemini e 36 decisões locais; a primeira rodada interrompida foi preservada. O modo offline automático foi verificado na API e interface em ambiente local sem chave. Qualidade semântica e adequação ainda exigem revisão humana.

## Atualização — revisão assistida das respostas

As 90 saídas já existentes da rodada Gemini foram avaliadas por Codex (IA), sem novas chamadas à API e sem modificar as respostas originais. O CSV/XLSX agora contém notas e justificativas. Ver [relatório](../docs/revisao-respostas.md) e `revisao-assistida.json`. Houve ressalvas de escrita, clareza e limites; não se registrou revisão humana independente. Os resultados das rodadas técnicas anteriores e seus escopos foram preservados.
