## MODIFIED Requirements

### Requirement: Caminho escrito só na configuração
`documentos validar` MUST reprovar todo arquivo versionado, exceto o `config.toml`, o
`.gitignore` e as changes do OpenSpec, ativas ou arquivadas, que contenha:

- literalmente o caminho resolvido de uma chave de caminho do `config.toml`, com `{sigla}` e
  `{base}` expandidos para as bases do protocolo; ou
- o mesmo caminho com marcador no lugar de um segmento ou de parte dele (`<base>`, `{base}`,
  `*`); ou
- o caminho de uma chave de seção retirada, que a configuração já recusa, com ou sem marcador.

A reprovação SHALL nomear o arquivo, a linha e a chave a citar em lugar do caminho, ou, para
caminho de seção retirada, a chave que a substituiu. O conjunto conferido SHALL derivar da
configuração e da lista de seções retiradas que a configuração já recusa, sem lista própria.
Endereço com esquema (`https://`) e caminho que não seja o de uma chave conferida MUST NOT
reprovar.

#### Scenario: Skill com caminho literal
- **WHEN** uma skill cita o caminho resolvido de `[protocolo] guia`
- **THEN** `documentos validar` reprova, nomeando a skill, a linha e `[protocolo] guia`

#### Scenario: Caminho com marcador
- **WHEN** uma skill cita o caminho de `[saidas] perda` com um marcador (`<base>`, `{base}` ou `*`)
- **THEN** `documentos validar` reprova, nomeando a skill, a linha e `[saidas] perda`

#### Scenario: Caminho de pasta retirada
- **WHEN** um arquivo do protocolo cita o caminho antigo da chave de `[execucao] sensibilidade`,
  da seção retirada `[analise]`, com ou sem marcador
- **THEN** `documentos validar` reprova, nomeando o arquivo, a linha e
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
- **WHEN** se executa `base gerar <sigla> --gravar`
- **THEN** o procedimento gravado não contém caminho configurado, e sim a chave

#### Scenario: Conferência desligada
- **WHEN** a reprovação de caminho literal é desligada no autoteste
- **THEN** os casos da skill com caminho literal, do caminho com marcador e do caminho de
  pasta retirada falham
