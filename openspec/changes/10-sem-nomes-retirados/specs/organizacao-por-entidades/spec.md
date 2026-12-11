## ADDED Requirements

### Requirement: Caminho de artefato escrito só na configuração
`projeto validar --configuracao` MUST reprovar todo arquivo versionado, exceto o `config.toml`, o
`.gitignore` e as changes do OpenSpec, ativas ou arquivadas, que contenha:

- literalmente o caminho resolvido de uma chave de caminho do `config.toml`, com `{sigla}` e
  `{base}` expandidos para as bases do protocolo; ou
- o mesmo caminho com marcador no lugar de um segmento ou de parte dele (`<base>`, `{base}`,
  `*`).

A reprovação SHALL nomear o arquivo, a linha e a chave a citar em lugar do caminho. O conjunto conferido SHALL derivar da
configuração, sem lista própria.
Endereço com esquema (`https://`) e caminho que não seja o de uma chave conferida MUST NOT
reprovar.

#### Scenario: Skill com caminho literal
- **WHEN** uma skill cita o caminho resolvido de `[protocolo] guia`
- **THEN** `projeto validar --configuracao` reprova, nomeando a skill, a linha e `[protocolo] guia`

#### Scenario: Caminho com marcador
- **WHEN** uma skill cita o caminho de `[saidas] perda` com um marcador (`<base>`, `{base}` ou `*`)
- **THEN** `projeto validar --configuracao` reprova, nomeando a skill, a linha e `[saidas] perda`

#### Scenario: Caminho de chave de execução com marcador
- **WHEN** um arquivo do protocolo cita o caminho da chave de `[execucao] sensibilidade`, com
  ou sem marcador
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo, a linha e
  `[execucao] sensibilidade`

#### Scenario: Caminho que não é de artefato
- **WHEN** uma skill cita `src/rsl/busca/` ou um endereço `https://…/data/…`
- **THEN** essa dimensão não reprova

#### Scenario: Caminho sem chave na configuração
- **WHEN** um arquivo cita `tmp/arquivo_nao_configurado.csv`
- **THEN** essa dimensão não reprova, porque não há chave a citar

#### Scenario: Chave nova protegida
- **WHEN** uma chave de caminho é acrescentada ao `config.toml`, numa cópia, e um documento
  cita o caminho dela
- **THEN** a reprovação ocorre sem que a conferência seja alterada

#### Scenario: Procedimento gerado
- **WHEN** se executa `buscas gerar --base <sigla> --gravar`
- **THEN** o procedimento gravado não contém caminho configurado, e sim a chave

#### Scenario: Conferência desligada
- **WHEN** a reprovação de caminho literal é desligada no autoteste
- **THEN** os casos da skill com caminho literal e do caminho com marcador falham

### Requirement: Sem arquivo de decisões nem de pendências registradas
Nenhum subcomando SHALL ler ou gravar arquivo de decisões ou de pendências registradas; o
histórico das decisões e as pendências ficam no controle de versão, na mensagem do commit. A
chave de configuração que apontasse tal arquivo MUST reprovar com CONFIGURACAO, como chave
desconhecida da seção.

#### Scenario: Chave de arquivo de decisões ou de pendências
- **WHEN** o `config.toml` traz, na seção de gestão, chave que aponta arquivo de decisões ou de
  pendências
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando a chave
  como desconhecida da seção

#### Scenario: Arquivo de decisões ou de pendências na pasta da gestão
- **WHEN** existe, sob a pasta da gestão, arquivo de decisões ou de pendências
- **THEN** `dados validar` reprova, nomeando o arquivo e a seção, porque nenhuma chave o declara

## REMOVED Requirements

### Requirement: Caminho escrito só na configuração
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Caminho de artefato escrito só na configuração», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Chaves retiradas pela organização por entidade
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; a chave ou seção fora do esquema reprova com CONFIGURACAO como desconhecida.

### Requirement: Registro central das execuções retirado
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; o registro das execuções fica nas pastas das bases (`registro-das-execucoes`), `[execucao] registro` reprova como chave desconhecida, e um arquivo deixado sob `[execucao] pasta` reprova `dados validar` como arquivo fora das chaves.

### Requirement: Sem arquivo de decisões nem de pendências
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Sem arquivo de decisões nem de pendências registradas», só com a regra genérica.
