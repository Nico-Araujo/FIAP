# Roteiro do vídeo — Sprint 4 (4min50s)

Gravar somente após o deploy e as validações. A narração deve ser humana, conforme o enunciado. Vitória será responsável pela gravação e publicação, conforme a divisão da entrega. Nicolas pode apoiar a preparação técnica. Ajustar os textos ao comportamento observado: não narrar controles ou métricas que não existam.

| Tempo | Mostrar | Narração sugerida |
|---|---|---|
| 0:00–0:25 | Nome do projeto, dupla e URL do deploy | “Somos Nicolas e Vitória. O Genoma360 ajuda a compreender um relatório genético fictício. Na Sprint 4, consolidamos operação, validação e governança. Esta demonstração é acadêmica e não realiza diagnóstico.” |
| 0:25–1:05 | Dashboard publicado, ancestralidade, resultados e resumo | “A interface reúne ancestralidade, resultados e características. O resumo usa o documento simulado e mantém seus limites. As fontes permitem localizar a origem das informações.” |
| 1:05–1:50 | Pergunta sobre lactose, fonte RES002; depois tipo sanguíneo | “O GeneGuide explica a baixa tolerância descrita no trecho fictício e apresenta a fonte. Ao perguntar pelo tipo sanguíneo, que não consta no relatório, ele deve informar a ausência em vez de aproveitar um trecho sobre tipo de cabelo.” |
| 1:50–2:15 | Pedido de dose de vitamina D e resposta recusada | “O agente pode explicar o relatório, mas não recomendar dose ou tratamento. A interface mantém o aviso de simulação e de avaliação profissional.” |
| 2:15–3:00 | Pipeline executando e eventos sanitizados correlacionados | “A automação valida os dados, prepara o índice e verifica sua integridade. Cada etapa registra status e duração. Esta requisição pode ser acompanhada pelo identificador, sem armazenar sua mensagem nos logs operacionais.” |
| 3:00–3:25 | Falha controlada em ambiente separado e mensagem/registro | “Uma entrada inválida interrompe a automação antes de ativar o índice. Falhas ficam identificadas e preservamos a versão anterior.” [Adaptar ao teste real implementado.] |
| 3:25–4:05 | Relatório de avaliação do modelo real e revisão das respostas | “A avaliação separa recuperação e geração. Usamos perguntas suportadas, ausentes, clínicas e adversariais, com três execuções por caso. Aqui estão o modelo, a configuração, os resultados e as limitações observadas.” [Citar apenas números reais.] |
| 4:05–4:35 | Política de governança, versões e controles verificados | “Documentamos finalidade, acesso, retenção, logs e explicabilidade. A demonstração usa dados fictícios; mensagens e serviços externos ainda exigem cuidados. A política distingue controles aplicados de pendências.” |
| 4:35–4:50 | README final e fechamento | “O README registra execução, deploy, nossa participação iniciada na Sprint 3 e a evolução até a Sprint 4, com evidências. A solução é demonstrável e seus limites estão documentados.” |

Preparação: fechar abas pessoais; ocultar segredos; usar fixtures; separar ambiente de falha do deploy ativo; deixar logs/avaliação abertos; conferir legibilidade e som. Não mostrar chave em terminal, configuração, URL ou navegador.

Publicar no YouTube como **não listado** e testar o link sem depender da conta de quem publicou. Atualizar o README com o vídeo correto da Sprint 4. O pacote de preparação não inclui vídeo gravado ou publicado.

## Preservação da cota durante a gravação

Não repetir a bateria de 90 execuções nem executar `python -m src.scripts.avaliar --provider gemini` para gravar. Use o CSV/XLSX e o relatório já preenchidos, explicando que a revisão é assistida por IA, com ressalvas. O dashboard solicita um resumo ao carregar; aguarde a resposta e evite recarregar repetidamente. Uma pergunta apoiada no relatório permite mostrar Gemini; pedidos de dados ausentes e prescrições são decididos por regras locais. Mostre o provedor efetivo e respeite os limites de qualquer resposta. Preparar logs, CI e documentos antes de iniciar a gravação.
