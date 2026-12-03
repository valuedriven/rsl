## ADDED Requirements

### Requirement: Importação por manifesto
`busca importar --lote <manifesto>` SHALL importar as execuções declaradas no manifesto, um
arquivo TOML com uma tabela `[[execucoes]]` por exportação, com `base`, `expressao`,
`arquivo`, `retorno`, `data_hora` e `filtros` obrigatórios e `texto` e `justificar`
opcionais, com o mesmo sentido das opções da importação individual. O comando SHALL:
- conferir, antes de qualquer acesso ao Zotero, todas as entradas pelas regras da importação
  individual que não dependem do Zotero; havendo recusa, MUST NOT importar nenhuma, MUST
  listar todas as recusas e MUST terminar com o código mais grave entre elas;
- importar as entradas uma por vez, na ordem do manifesto, sem requisição em paralelo;
- pular, listando-a, a entrada cujo identificador calculado já está no registro das
  execuções, de modo que repetir o manifesto retoma de onde parou;
- parar na primeira falha de fonte externa, sem nova tentativa, com FONTE_EXTERNA, mantendo
  registradas as entradas já importadas e listando as que faltam.
`--lote` com argumento posicional ou opção da importação individual MUST sair com USO.

#### Scenario: Manifesto aceito
- **WHEN** o manifesto declara as quatro exportações da WoS de uma rodada, todas válidas
- **THEN** as quatro são importadas em sequência, cada uma na sua coleção, e o registro das
  execuções ganha quatro entradas

#### Scenario: Recusa antes do Zotero
- **WHEN** a terceira entrada aponta arquivo inexistente
- **THEN** nenhuma entrada é importada, o Zotero não é acessado, e a saída lista a recusa e
  termina com DADOS

#### Scenario: Retomada após falha externa
- **WHEN** o Zotero falha na terceira entrada e o manifesto é executado de novo depois
- **THEN** a primeira execução termina com FONTE_EXTERNA, com duas entradas registradas; a
  segunda pula as duas, listando-as, e importa as restantes

#### Scenario: Lote com argumento individual
- **WHEN** se executa `busca importar --lote manifesto.toml wos EB4 arquivo.ris`
- **THEN** a saída tem o código USO, e nada é importado
