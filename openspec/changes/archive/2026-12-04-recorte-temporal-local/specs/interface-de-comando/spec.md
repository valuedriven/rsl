## ADDED Requirements

### Requirement: Declaração de execução sem filtro
`busca importar` SHALL aceitar `--sem-filtro`, que declara a execução sem filtro aplicado e
grava `filtros` vazio. A opção MUST ser exclusiva de `--filtro`: com os dois, o subcomando sai
com USO e nada é registrado. `--lote` MUST NOT aceitar `--sem-filtro` como opção da linha de
comando; o manifesto declara `sem_filtro = true` na entrada.

#### Scenario: Ajuda do registro da execução sem filtro
- **WHEN** se executa `python3 -m rsl busca importar -h`
- **THEN** a ajuda mostra `--sem-filtro`, dizendo que declara a execução sem filtro e grava
  `filtros` vazio
