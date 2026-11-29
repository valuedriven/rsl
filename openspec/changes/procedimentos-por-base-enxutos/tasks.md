# Tasks

## 1. Referência antes da migração

- [ ] 1.1 Gravar em `tmp/` o derivado de cada base e as seções 2 a 6 de cada procedimento gerado, com o código atual; verificar que os quatro arquivos de referência existem

## 2. Fonte em arquivo único

- [ ] 2.1 Declarar `[prosa]` e os seus campos na gramática, no lugar dos fragmentos, e fazer o leitor ler a fonte de `docs/procedimentos/<sigla>.toml`; verificar com `documentos gramatica` que o grupo da fonte traz `[prosa]`
- [ ] 2.2 Aplicar aos campos de `[prosa]` as regras dos fragmentos (nome fixo, `como_executar` obrigatório, título proibido, `####` só em `variantes`, `- Execução:` proibida, `PENDENTE` por linha), com mensagem que nomeia o campo e a linha; verificar com o autoteste da fonte, cada caso falhando com a validação desligada (demonstrar a falha)
- [ ] 2.3 Reprovar a pasta com o nome da sigla ao lado do arquivo; incluir o caso no autoteste e demonstrar que falha com a conferência desligada
- [ ] 2.4 Fazer `procedimentos iniciar` criar o arquivo único com `[prosa] como_executar = "PENDENTE"` e recusar arquivo existente; verificar com o autoteste de início da fonte

## 3. Procedimento gerado enxuto

- [ ] 3.1 Gerar `### Sondagens registradas` com uma linha por sondagem com resultado vigente e restringir `### Sondagens a executar` às sem resultado, com dependência registrada marcada "SDn (registrada)"; verificar com autoteste de geração que uma sondagem registrada sai do roteiro e entra na tabela
- [ ] 3.2 Acrescentar `--sondagem SDn` a `procedimentos gerar`, imprimindo o roteiro completo sem gravar e saindo com USO para sondagem inexistente; verificar com autoteste e com `procedimentos gerar eric --sondagem SD8`
- [ ] 3.3 Atualizar as skills `gerar-procedimento-de-busca`, `executar-sondagens-de-sintaxe` e `declarar-flexao-por-base` e o README; verificar com `catalogo gerar` sem reprovação

## 4. Migração das quatro bases

- [ ] 4.1 Migrar BRAPCI, ERIC, Scopus e WoS para `docs/procedimentos/<sigla>.toml`, com a prosa em `[prosa]`, `git rm` das pastas e `config.toml` atualizado; verificar com `documentos conferir` sem reprovação nova
- [ ] 4.2 Regenerar os procedimentos (`procedimentos gerar --gravar`) e conferir contra a referência da tarefa 1.1: derivado e seções 2 a 6 idênticos byte a byte; registrar neste item o número de linhas de cada procedimento antes e depois
- [ ] 4.3 Revisar o conteúdo migrado: corrigir instrução operacional desatualizada (como o caminho `data/execucoes/eric/` em `como_executar` da ERIC) e listar neste item cada correção; listar sem corrigir o que depende de decisão do pesquisador

## 5. Integração

- [ ] 5.1 Rodar `projeto autoteste`, `documentos conferir`, `dados conferir` e `catalogo gerar` e registrar os códigos de saída neste item

## Workflow follow-up

- Implementar depois de `caminhos-e-nomes-dos-artefatos` arquivada.
- Sincronizar as specs e arquivar depois da verificação.
