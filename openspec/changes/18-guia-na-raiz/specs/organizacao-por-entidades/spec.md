## MODIFIED Requirements

### Requirement: Configuração por entidade
O `config.toml` SHALL localizar cada artefato versionado por uma chave das seções
`[protocolo]`, `[gestao]` (com `[gestao.plano]`), `[execucao]`, `[relato]` e `[guia]`, e cada temporário
por `[temporarios]` ou `[saidas]`. Cada uma das cinco seções versionadas SHALL declarar
`pasta`, e toda chave de caminho da seção MUST ficar dentro dela, ou a configuração reprova com
CONFIGURACAO, nomeando a chave e a pasta. `[relato]` guarda as saídas finais da revisão,
geradas ou redigidas. `[guia]` guarda o guia de procedimentos, na pasta própria da raiz.

#### Scenario: Chave fora da pasta da entidade
- **WHEN** `[gestao] pasta = "gestao"` e `[gestao] avaliacao` aponta um arquivo em `protocolo/`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[gestao] avaliacao` e `[gestao] pasta`

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** `configuracao mostrar` exibe cada chave das cinco seções com o caminho resolvido

### Requirement: Pastas das entidades versionadas
`[protocolo] pasta`, `[gestao] pasta`, `[execucao] pasta`, `[relato] pasta` e `[guia] pasta` MUST NOT ficar
dentro de `[temporarios] pasta` nem ser ignoradas pelo `.gitignore` da raiz, e MUST NOT se
sobrepor umas às outras; a violação reprova com CONFIGURACAO, nomeando a chave.

#### Scenario: Execução nos temporários
- **WHEN** `[execucao] pasta` fica dentro de `[temporarios] pasta`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[execucao] pasta` e dizendo que
  o artefato da execução é versionado

#### Scenario: Relato sobreposto ao protocolo
- **WHEN** `[relato] pasta` é igual a `[protocolo] pasta`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando as duas chaves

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
- **WHEN** uma skill cita o caminho resolvido de `[guia] fluxo`
- **THEN** `projeto validar --configuracao` reprova, nomeando a skill, a linha e `[guia] fluxo`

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
