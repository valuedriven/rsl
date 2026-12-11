## ADDED Requirements

### Requirement: Arquivos de entrada e de saída da derivação lidos da configuração
A derivação, a recuperação das sementes, a fidelidade, a sensibilidade e o instrumento de recuperação das sementes
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`execucoes.toml` nas pastas de `[execucao] buscas`), o cache das
exportações (`[temporarios] execucoes`), o arquivo de sementes (`[protocolo] sementes`), o
instantâneo da coleção do Zotero (`[temporarios] zotero`, lido só com `--copia`), as saídas
regeneráveis na pasta de `[saidas]`, dentro de `[temporarios] pasta`, e o arquivo de
sensibilidade (`[execucao] sensibilidade`). Sem `--copia`, as sementes SHALL ser lidas do
Zotero vivo pela via de `[zotero] acesso`, e não do arquivo de `[temporarios] zotero`.

#### Scenario: Registro em outro caminho
- **WHEN** `[execucao] buscas` aponta outra pasta das bases
- **THEN** `buscas importar`, `buscas obter`, `corpus deduplicar`, `expressoes contar`,
  `corpus derivar`, `corpus filtrar` e `buscas validar` leem e gravam o `execucoes.toml`
  dessa pasta, e as mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[temporarios] execucoes` aponta outra pasta
- **THEN** `buscas importar` e `buscas obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[protocolo] sementes` aponta outro arquivo
- **THEN** `termos ensaiar` e `indicadores medir --recuperacao` leem as sementes desse arquivo

#### Scenario: Chave fora do esquema de [dados]
- **WHEN** o `config.toml` traz, em `[dados]`, chave que o esquema não declara
- **THEN** a configuração reprova, nomeando a chave como desconhecida, como as demais chaves
  fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo
- **THEN** `termos ensaiar`, `indicadores medir --recuperacao` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `expressoes contar`, `corpus derivar` e `corpus filtrar` rodam com a
  configuração do projeto
- **THEN** `contagens_busca.csv`, `registros.csv` e `ordem_filtragem.csv` são gravados na
  pasta de `[saidas]`, e nenhum deles se grava em pasta versionada

#### Scenario: Instantâneo em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo e se executa uma análise com `--copia`
- **THEN** as sementes são lidas desse arquivo, sem acesso ao Zotero

## REMOVED Requirements

### Requirement: Arquivos de entrada e de saída lidos da configuração
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Arquivos de entrada e de saída da derivação lidos da configuração», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Saídas preservadas
**Reason**: vale o estado atual; o histórico fica no git.
**Migration**: nenhuma; a comparação era com o estado anterior a uma change passada.
