# Spec Delta

## MODIFIED Requirements

### Requirement: Arquivos de entrada e de saída lidos da configuração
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
- **THEN** `execucoes importar`, `execucoes obter`, `registros deduplicar`, `expressoes derivar`,
  `registros derivar`, `filtragem derivar` e `dados validar` leem e gravam o `execucoes.toml`
  dessa pasta, e as mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[temporarios] execucoes` aponta outra pasta
- **THEN** `execucoes importar` e `execucoes obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[protocolo] sementes` aponta outro arquivo
- **THEN** `cobertura ensaiar` e `recuperacao medir` leem as sementes desse arquivo

#### Scenario: Chave antiga do arquivo de conferência
- **WHEN** o `config.toml` traz a chave `[dados] sementes`
- **THEN** a configuração reprova, nomeando a chave, como as demais chaves fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo
- **THEN** `cobertura ensaiar`, `recuperacao medir` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `expressoes derivar`, `registros derivar` e `filtragem derivar` rodam com a
  configuração do projeto
- **THEN** `contagens_busca.csv`, `registros.csv` e `ordem_filtragem.csv` são gravados na
  pasta de `[saidas]`, e nenhum deles se grava em pasta versionada

#### Scenario: Instantâneo em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo e se executa uma análise com `--copia`
- **THEN** as sementes são lidas desse arquivo, sem acesso ao Zotero

### Requirement: Retorno declarado obrigatório no registro de execução
`execucoes importar` SHALL exigir `--retorno` na validação de argumentos. Sem ele, o
subcomando MUST sair com USO antes de ler qualquer arquivo, e nada é registrado. A ajuda
(`-h`) SHALL apresentar `--retorno` como obrigatório.

#### Scenario: Sem retorno
- **WHEN** `execucoes importar wos EB4 exportacao.txt` é executado sem `--retorno`
- **THEN** o subcomando sai com USO, nomeia `--retorno` como argumento exigido, e o
  registro das execuções não muda

#### Scenario: Ajuda
- **WHEN** `execucoes importar -h` é executado
- **THEN** a sinopse mostra `--retorno RETORNO` fora de colchetes

#### Scenario: Retorno no arquivo novo
- **WHEN** `execucoes importar` conclui uma execução com `--retorno 49`
- **THEN** a entrada em `[[execucoes]]` do `execucoes.toml` da base traz `retorno` igual a 49

### Requirement: Registro de execução ausente remete à primeira execução registrada
Quando nenhuma base tem `execucoes.toml`, `pendencias mostrar` SHALL relatar a ausência e orientar o
registro da primeira execução com `execucoes importar`. A orientação MUST NOT mandar
reconstituir o registro a partir dos procedimentos de busca ou da memória.

#### Scenario: Registro ausente
- **WHEN** `pendencias mostrar` é executado sem `execucoes.toml` nas pastas das bases
- **THEN** a linha da ausência nomeia `execucoes importar` e não contém "reconstitua"
