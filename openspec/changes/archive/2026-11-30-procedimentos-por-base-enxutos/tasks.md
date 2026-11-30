# Tasks

## 1. Referência antes da migração

- [x] 1.1 Gravar em `tmp/` o derivado de cada base e as seções 2 a 6 de cada procedimento gerado, com o código atual; verificar que os quatro arquivos de referência existem

## 2. Fonte em arquivo único

- [x] 2.1 Declarar `[prosa]` e os seus campos na gramática, no lugar dos fragmentos, e fazer o leitor ler a fonte de `docs/procedimentos/<sigla>.toml`; verificar com `documentos gramatica` que o grupo da fonte traz `[prosa]`
- [x] 2.2 Aplicar aos campos de `[prosa]` as regras dos fragmentos (nome fixo, `como_executar` obrigatório, título proibido, `####` só em `variantes`, `- Execução:` proibida, `PENDENTE` por linha), com mensagem que nomeia o campo e a linha; verificar com o autoteste da fonte, cada caso falhando com a validação desligada (demonstrar a falha)
- [x] 2.3 Reprovar a pasta com o nome da sigla ao lado do arquivo; incluir o caso no autoteste e demonstrar que falha com a conferência desligada
  - Prova da falha com a validação desligada, levada ao autoteste em 2026-11-30 (verificação da change): as validações escritas no corpo de `le_fonte` e de `inicia` passaram a funções próprias (`_citacao_na_medicao`, `_motivo_do_nao_verificado`, `_elementos_da_sondagem`, `_leitura_inconclusiva`, `_categorias_minimas`, `_clausula_do_filtro`, `_conector_na_borda`, `_marcador_do_doi`, `_base_no_protocolo`, `_fonte_inexistente`), sem mudar regra nem mensagem; cada caso do bloco da fonte, de `[prosa]`, da pasta antiga e das recusas de `iniciar` traz a contraprova "com `<validação>` desligada, o caso falharia". A recusa desligada de `iniciar` roda com a gravação interceptada: nada se grava.
- [x] 2.4 Fazer `procedimentos iniciar` criar o arquivo único com `[prosa] como_executar = "PENDENTE"` e recusar arquivo existente; verificar com o autoteste de início da fonte

## 3. Procedimento gerado enxuto

- [x] 3.1 Gerar `### Sondagens registradas` com uma linha por sondagem com resultado vigente e restringir `### Sondagens a executar` às sem resultado, com dependência registrada marcada "SDn (registrada)"; verificar com autoteste de geração que uma sondagem registrada sai do roteiro e entra na tabela
- [x] 3.2 Acrescentar `--sondagem SDn` a `procedimentos gerar`, imprimindo o roteiro completo sem gravar e saindo com USO para sondagem inexistente; verificar com autoteste e com `procedimentos gerar eric --sondagem SD8`
- [x] 3.3 Atualizar as skills `gerar-procedimento-de-busca`, `executar-sondagens-de-sintaxe` e `declarar-flexao-por-base` e o README; verificar com `catalogo gerar` sem reprovação

## 4. Migração das quatro bases

- [x] 4.1 Migrar BRAPCI, ERIC, Scopus e WoS para `docs/procedimentos/<sigla>.toml`, com a prosa em `[prosa]`, `git rm` das pastas e `config.toml` atualizado; verificar com `documentos conferir` sem reprovação nova
- [x] 4.2 Regenerar os procedimentos (`procedimentos gerar --gravar`) e conferir contra a referência da tarefa 1.1: derivado e seções 2 a 6 idênticos byte a byte; registrar neste item o número de linhas de cada procedimento antes e depois
  - Conferência: `tmp/procedimentos-enxutos/compara.py` contra a referência gravada na 1.1 (`referencia_<sigla>.json`), desfazendo só as transformações previstas (caminho da fonte `<sigla>/` → `<sigla>.toml`, chave `pasta` → `arquivo`, prosa de `fragmentos` para `[prosa]`): derivado e seções 2 a 6 idênticos nas quatro bases. Sem essa normalização, diferem só a linha "Declarada em …" da §3 e o caminho da fonte no derivado.
  - Linhas (`wc -l`): BRAPCI 553 → 553 (nenhuma sondagem com resultado registrado); ERIC 1198 → 335; Scopus 711 → 297; WoS 638 → 310.
- [x] 4.3 Revisar o conteúdo migrado: corrigir instrução operacional desatualizada (como o caminho `data/execucoes/eric/` em `como_executar` da ERIC) e listar neste item cada correção; listar sem corrigir o que depende de decisão do pesquisador
  - Corrigido em `[prosa] como_executar` da ERIC: exportação "em `data/execucoes/eric/`" → "em `tmp/`, fora do controle de versão", com a remissão à importação para a coleção da execução no Zotero (`[dados] temporarios = "tmp"`; nada temporário se grava em `data/`).
  - Corrigido em `[prosa] como_executar` das quatro bases: `busca registrar` sem `--filtro`, que o comando exige (ao menos um; recusa com USO) → `--filtro <CHAVE>=<VALOR>`, um por filtro aplicado. Os valores dos filtros não se escreveram: são da execução.
  - Decidido pelo pesquisador e aplicado: (a) `[prosa] como_executar` da BRAPCI, passo 2, remete à SD4, com a consulta longa não aceita inteira levada ao pesquisador conforme a leitura da SD4; (b) retirado o comentário "Migração de 2026-11-23 …" do topo das quatro fontes (proveniência; não é decisão arquitetural e não entra em `data/historico.md`).
  - `docs/procedimentos.md`: fonte do passo "Gerar o procedimento de busca…" (arquivo TOML com `[prosa]`), fonte do passo das sondagens ("Sondagens registradas") e o script `procedimentos gerar SIGLA --sondagem SDn`; bloco gerado regravado por `catalogo gerar --gravar`.

## 5. Integração

- [x] 5.1 Rodar `projeto autoteste`, `documentos conferir`, `dados conferir` e `catalogo gerar` e registrar os códigos de saída neste item
  - 2026-11-29: `projeto autoteste` 1 (REPROVADO: 3 de 971 casos, todos do limiar de aderência no protocolo — "limiar de aderência ilegível", "limiar ausente do protocolo vale pelo padrão", frase-padrão "recuperação inferior a N%" —, depois da alteração de `docs/protocolo_geral.md` feita fora desta change durante a implementação; nenhum caso da fonte, da geração ou das sondagens falha); `documentos conferir` 0; `dados conferir` 0; `catalogo gerar` 0. Item aberto até o autoteste sair com 0.
  - 2026-11-29, depois de restaurado no protocolo o marcador "Regra de ajuste:" (decisão do pesquisador): `projeto autoteste` 0 (988 casos, todos com o resultado esperado); `documentos conferir` 0; `dados conferir` 0; `catalogo gerar` 0.
  - 2026-11-30, depois das contraprovas da 2.3: `projeto autoteste` 0 (1055 casos, todos com o resultado esperado); `documentos conferir` 0; `dados conferir` 0; `catalogo gerar` 0.
  - 2026-11-30, achados da verificação: deltas MODIFIED de "Procedimento inteiro é saída de geração" (`geracao-dos-procedimentos`) e de "Bases lidas da tabela do protocolo" (`leitura-do-protocolo`, delta novo), que ainda descreviam pasta e fragmentos; o roteiro deixa de escrever "**Elementos verificados:** ." para sondagem sem elemento, com caso no autoteste que falha com a correção desfeita; Scopus e WoS regenerados, diferindo só nessa linha. `projeto autoteste` 0 (1056 casos); `documentos conferir` 0; `dados conferir` 0; `catalogo gerar` 0.

## Workflow follow-up

- Implementar depois de `caminhos-e-nomes-dos-artefatos` arquivada.
- Sincronizar as specs e arquivar depois da verificação.
