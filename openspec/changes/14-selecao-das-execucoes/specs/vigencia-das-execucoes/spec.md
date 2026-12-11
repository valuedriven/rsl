# Spec Delta

## Purpose

Garantir que nenhum resultado seja calculado sobre execuções de uma estratégia que já não é a
vigente: uma alteração no controle terminológico torna obsoletas, por cálculo, as etapas que
consomem as execuções.

## ADDED Requirements

### Requirement: Cadeia vigente exigida por quem consome execuções
Os comandos `indicadores medir`, `indicadores diagnosticar`, `indicadores simular`,
`corpus deduplicar`, `corpus complementar`, `corpus derivar`, `corpus filtrar` e
`corpus contar` SHALL conferir a cadeia antes de ler os registros e antes de qualquer gravação
ou acesso ao Zotero. Cadeia defasada MUST fazê-los sair com REPROVADO, sem gravar.
`indicadores gerar` SHALL fazer o mesmo diante de STR ou procedimento defasado; diante da
execução defasada, segue a marca de `relatorio-de-indicadores`.

#### Scenario: Execução defasada na anatomia
- **WHEN** a execução de um nível da anatomia da Scopus tem texto diferente do vigente
- **THEN** `indicadores diagnosticar --recuperacao --base scopus` sai com REPROVADO, nomeando
  a execução e o motivo, em vez de pular o nível

#### Scenario: Corpus sobre executada defasada
- **WHEN** a EB4 da WoS está registrada com o texto de antes da mudança das STRs
- **THEN** `corpus derivar` sai com REPROVADO, nomeia a WoS, a EB4 e a execução, e não grava
  nenhuma saída

#### Scenario: Deduplicação não toca o Zotero
- **WHEN** a cadeia está defasada e se executa `corpus deduplicar --gravar`
- **THEN** o comando sai com REPROVADO sem acessar o Zotero e sem gravar o registro

### Requirement: Elos da cadeia
A cadeia está defasada quando qualquer um destes elos está defasado:
- uma STR do protocolo não é a gerada do quadro da sua faceta;
- o procedimento gravado de uma base lida não é o gerado da sua fonte;
- uma execução lida tem texto registrado diferente do texto vigente da expressão na fonte da
  base, ou não tem texto registrado.

A recusa SHALL nomear cada elo defasado e o comando que o corrige: `termos validar --gravar`,
`buscas gerar --base B --gravar`, ou reexecução e `buscas importar`.

#### Scenario: Quadro editado, STRs ainda não regeneradas
- **WHEN** o pesquisador acrescenta um termo ao quadro da FCT3 e não regenera as STRs
- **THEN** todo comando da lista reprova, nomeando a STR3 e `termos validar --gravar`, mesmo
  que o texto das execuções seja igual ao da STR antiga

#### Scenario: STRs regeneradas, buscas não reexecutadas
- **WHEN** as STRs e os procedimentos foram regenerados depois da mudança do quadro e as
  execuções não foram refeitas
- **THEN** todo comando da lista reprova, nomeando as execuções com o motivo "texto diferente
  do vigente" e a reexecução com importação

#### Scenario: Mudança do quadro que não altera a STR
- **WHEN** a mudança do quadro não altera a STR gerada (termo subsumido)
- **THEN** nenhuma execução fica defasada, e os comandos seguem

### Requirement: Alcance da recusa
A STR defasada SHALL bloquear todas as bases. O procedimento defasado e a execução defasada
SHALL bloquear só a sua base. O comando que processa base por base SHALL processar as demais e
sair com o código mais grave. O comando que calcula sobre a união das bases SHALL reprovar
inteiro.

#### Scenario: Uma base defasada entre várias na medida por base
- **WHEN** só a Scopus tem execução defasada e se executa `indicadores medir --sensibilidade`
  sem base
- **THEN** a WoS é medida, a Scopus é recusada, e o código é REPROVADO

#### Scenario: Uma base defasada na união
- **WHEN** só a Scopus tem execução defasada e se executa `corpus derivar`
- **THEN** o comando reprova inteiro, sem gravar

### Requirement: Diagnóstico e manutenção relatam sem recusar
`projeto mostrar` e `projeto avaliar` SHALL relatar a cadeia defasada como estado, sem recusar.
Os comandos de manutenção do registro (`buscas importar`, `buscas versionar`,
`buscas expurgar`, `buscas obter`) MUST NOT ser bloqueados pela execução defasada, porque são
eles que a corrigem.

#### Scenario: Reexecução depois da mudança
- **WHEN** as execuções da Scopus estão defasadas e as STRs e o procedimento estão vigentes
- **THEN** `buscas importar` da nova execução da Scopus segue

### Requirement: Autoteste prova a cadeia
O autoteste SHALL provar, para cada comando da lista, a recusa por cada elo defasado. SHALL
provar também que a mudança do quadro que não altera a STR não reprova. Cada caso MUST falhar
quando a conferência da cadeia é retirada da leitura das execuções.

#### Scenario: Conferência retirada
- **WHEN** o autoteste desliga a conferência da cadeia na leitura das execuções
- **THEN** os casos de recusa falham, nomeando o comando
