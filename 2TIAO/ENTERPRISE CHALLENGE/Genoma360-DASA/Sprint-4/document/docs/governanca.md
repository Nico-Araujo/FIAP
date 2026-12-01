# Política de Governança de IA — Genoma360

Versão Sprint 4, 06/10/2026. Responsáveis acadêmicos: Nicolas Antonio Silva Araujo e Vitória Pereira Bagatin. Estado: controles locais e deploy demonstrativo verificados; revisão qualitativa assistida concluída; vídeo, conferência humana e avaliação completa de serviços externos permanecem separados. Esta política não declara conformidade integral ou adequação clínica.

## Finalidade e dados

O Genoma360 explica um relatório inteiramente fictício. Não deve diagnosticar, prescrever ou receber relatórios de pessoas reais. A marcação `dados_simulados=true` é validada na ingestão; o corpus publicado é um fixture controlado. Não há treinamento/fine-tuning, integração Dasa/Genera real, upload livre ou acesso a perfis de outros usuários.

Dados genéticos e de saúde vinculados a pessoa natural são sensíveis pela LGPD (art. 5º, II). Consideram-se os princípios do art. 6º, as hipóteses do art. 11, direitos do art. 18 e segurança do art. 46. Finalidade acadêmica não dispensa automaticamente os arts. 7º e 11 (art. 4º, II, b). Dados reais exigiriam definição de agentes de tratamento, finalidade, hipótese legal e controles específicos antes da operação. [LGPD — texto oficial](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

Essa é a referência legal; as decisões operacionais abaixo são regras próprias do MVP, não prazos legais ou certificações.

## Inventário e minimização

| Item | Tratamento na versão local |
|---|---|
| PDF/JSON fictício | Fixture versionado, com página obtida na extração e aviso de simulação |
| Vetores/índice | Artefatos próprios em `.runtime`, fora do Git |
| Pergunta | Transiente; pode ser enviada ao modelo real quando configurado |
| Resposta/histórico | Memória da tela, sem persistência nova no navegador ou servidor |
| Contexto do LLM | Trechos recuperados, ou nove chunks para resumo; sem identificação do perfil |
| Eventos | IDs de requisição, versões, etapas, duração, IDs de fonte e categorias de erro |
| Chave | Ambiente/.env do backend; nunca frontend, logs ou Git |
| Evidências acadêmicas | Fixtures e respostas fictícias da bateria; separadas dos logs operacionais |

Perguntas livres ainda podem conter dados pessoais. A interface orienta a não inseri-los; padrões de e-mail/CPF e pedidos explícitos são bloqueados, mas essa heurística não reconhece todo dado sensível. Não se declara anonimização automática. O deploy demonstrativo já foi realizado. Termos, retenção, região e uso dos dados pelo provedor/hospedagem ainda exigem avaliação antes de qualquer operação com dados de pessoas reais.

## Acesso, retenção e operação

Repositório remoto deve ser privado, com integrantes e tutoria autorizada. O repositório da Sprint 4 é privado e a permissão de `fiap-tutoria` foi confirmada como `write` na conferência. O usuário informou ter enviado o convite a Vitória; a aceitação dessa conta não foi verificada nesta conferência. A URL demonstrativa publicada no Render expõe o fixture fictício; `/metrics` recusou o acesso sem token com HTTP 401. O acesso confirmado resulta do convite enviado pelo usuário, sem novo convite nesta atualização.

Eventos locais usam allowlist de campos, com conteúdo livre omitido. Arquivos são datados, rotacionados por tamanho e descartados após sete dias na próxima gravação; no máximo seis arquivos são mantidos. Sem novas operações, o descarte não é contínuo. Esta limitação exige agendamento externo se o destino exigir remoção por prazo absoluto. Logs do provedor/host não são controlados por esse mecanismo e ainda precisam ser inventariados. Evidências fictícias devem ser revistas após o fechamento da avaliação acadêmica.

Readiness, timeout, limite de entrada e cota global por processo estão implementados. CORS local é explícito; frontend/backend compartilham origem em produção. Segredos ficam fora do Git e a rota de métricas depende de credencial de operador. O servidor preparado não imprime access logs. O acesso HTTPS e o fluxo mock foram verificados no Render Free. Disponibilidade contínua, dimensionamento sob carga e política completa de logging da infraestrutura ainda precisam de avaliação. Não operar múltiplas réplicas assumindo compartilhamento de disco/limites.

## Explicabilidade e qualidade

A saída apresenta IDs, título, seção e página das fontes utilizadas. O backend confere fontes contra o contexto da requisição; não publica uma fonte inventada ou ausente. Corpus, prompt, modelo e embedding são identificados. Similaridade é indicador lexical, não probabilidade de acerto.

Há regras prévias para pedidos clínicos e validação estrutural da saída, de estados/fontes, de alguns padrões clínicos e de números. Isso não prova suporte semântico completo. Ataques não cobertos e afirmações falsas com fonte válida são riscos residuais. A leitura qualitativa das 90 saídas foi concluída com apoio de Codex (IA), com autoria e ressalvas explícitas. A conferência humana final pela dupla é recomendada e não foi registrada como realizada; essa revisão não equivale a validação clínica independente.

MockLLM é extrativo. As 90 execuções offline aprovam contratos de estados/IDs na bateria conhecida; não medem a qualidade do Gemini. A integração Gemini foi testada com substitutos e chamadas reais de chat/resumo. A API usa fallback explícito para MockLLM após falha de disponibilidade ou rejeição na validação, com aviso visível e evento operacional. A avaliação real permanece sem fallback; a revisão assistida e suas limitações estão em `document/docs/revisao-respostas.md`.

## Responsabilidades e incidentes

A divisão definida para a entrega consta no README: Nicolas acompanha backend/RAG, automação, integração, deploy e testes; Vitória acompanha interface, comunicação, governança, conferência qualitativa e vídeo. Ambos conferem a integração e os materiais. Isso define responsabilidades atuais, sem atribuir autoria retroativa ou notas humanas que não foram registradas. Papéis acadêmicos não definem automaticamente controlador/operador em um futuro serviço real.

Incidente: registrar categoria/horário sem reproduzir conteúdo → suspender a função afetada → investigar alcance → corrigir/rotacionar credenciais quando necessário → repetir validações → documentar encerramento. Se surgirem dados reais, interromper o processamento e avaliar obrigações específicas antes de manter ou compartilhar evidências.

Toda mudança de corpus, prompt, modelo ou embedding exige regressão. Manter versão anterior do índice em falha de build. Antes de cada publicação, conferir limite clínico, modo do provedor, fontes, segredos e cenário de indisponibilidade.

## Controles e evidências

| Controle | Estado | Evidência |
|---|---|---|
| Validação do fixture simulado | Verificado localmente | Testes de corpus e pipeline |
| Build inválido preserva índice | Verificado localmente | `test_pipeline_reuse_and_failure_preserve_active` |
| Logs sem texto/chave | Verificado na aplicação local | Teste de privacidade e exemplos de eventos |
| Remoção de logs antigos | Verificado quando há gravação | Teste de retenção; descarte contínuo não implementado |
| Prompt em papel de sistema | Verificado com cliente substituto | Teste de configuração Gemini |
| Fontes e números validados | Verificado para casos testados | Testes de saída e revisão assistida das 90 saídas; limitações documentadas |
| Interface responsiva e modo mock visível | Verificado localmente | Inspeção do navegador |
| Chat e resumo Gemini reais | Verificado em chamadas de integração | `document/evidencias/gemini-integracao.json` |
| Qualidade semântica | Revisão assistida concluída com ressalvas | CSV/XLSX preenchidos, relatório e `revisao-assistida.json`; sem revisão humana independente |
| Deploy e HTTPS | Verificados no serviço demonstrativo | Render Free e evidências HTTP; sem garantia de disponibilidade contínua |
| Retenção e políticas de terceiros | Não avaliadas integralmente | Limitação de Google/Render mantida explícita |
| GitHub privado, CI remoto e Docker | Verificado | Repositório com código; testes, avaliação mock, build e smoke test Docker aprovados |
| Deploy demonstrativo | Verificado | Render Free, HTTPS, HTTP e interface; disponibilidade contínua não assegurada |
| Acesso da tutoria | Confirmado | `fiap-tutoria` com permissão `write`; repositório privado |
| Acesso da colega | Convite informado pelo usuário | Aceitação não verificada nesta conferência |
| Vídeo | Pendente | Gravação humana por Vitória, até cinco minutos, YouTube não listado |

Esta atualização descreve os controles do deploy demonstrativo e distingue a revisão assistida da conferência humana. O inventário completo de serviços externos continua necessário para qualquer evolução além do MVP fictício.
