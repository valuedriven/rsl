## ADDED Requirements

### Requirement: Papel da geral e perda da restrição nas saídas
A expressão de classe `geral` SHALL ser nomeada "geral", e as de classe `complementar`,
"complementar", na ajuda, nas
mensagens, nos relatórios, nos arquivos gravados e nos cabeçalhos que os comandos escrevem, e
`geral` nas chaves de saída legível por máquina (`--json`). O conjunto dos registros da
geral fora da união das complementares SHALL ser nomeado "perda da restrição". Nenhuma saída
de comando MUST nomear um papel de controle nem usar "sonda" para designar papel de expressão.
"Sondagem" continua designando só a sondagem de sintaxe da base.

#### Scenario: Configuração com a geral
- **WHEN** se executa `python3 -m rsl projeto mostrar --configuracao`
- **THEN** a saída traz a geral e as complementares declaradas, com a origem `protocolo (classe)`, e não traz
  `controle` nem `sonda`

#### Scenario: Relatório com a perda da restrição
- **WHEN** se executa `python3 -m rsl indicadores gerar`
- **THEN** o relatório nomeia a perda da restrição da geral às complementares, e as palavras "sonda" e
  "expressão de controle" não aparecem nele

#### Scenario: Nome da perda por construção
- **WHEN** o autoteste troca, numa cópia, o nome declarado da perda da restrição
- **THEN** a ajuda e o relatório sintético passam a exibir o nome trocado, o que prova que
  nenhum literal está repetido fora da declaração

## MODIFIED Requirements

### Requirement: Ajuda do ensaio seco com cobertura lexical
A ajuda de `termos ensaiar` SHALL nomear o comando como cobertura lexical em dry run, sobre
as sementes lidas do Zotero (a coleção viva por padrão, o instantâneo com `--copia`), e as
composições que ele relata (facetas âncora, geral e restrição às complementares), e SHALL
dizer que o dry run é distinto da recuperação das sementes de `indicadores medir --recuperacao`, a única que
se compara ao limiar, e que o comando não grava arquivo.

#### Scenario: Ajuda do ensaio
- **WHEN** se executa `python3 -m rsl termos ensaiar -h`
- **THEN** a ajuda traz a marca "dry run", a distinção para a recuperação das sementes de
  `indicadores medir --recuperacao` e o `--copia` como leitura do instantâneo

#### Scenario: Ensaio seco com cobertura lexical
- **WHEN** se executa `python3 -m rsl termos ensaiar`
- **THEN** o bloco de cobertura lexical (dry run) é impresso e nenhum arquivo é gravado

## REMOVED Requirements

### Requirement: Papel da expressão de controle nas saídas
**Reason**: Não há expressão de controle.
**Migration**: "Papel da geral e perda da restrição nas saídas".
