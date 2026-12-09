# organizacao-por-entidades Specification

## Purpose
Organizar os artefatos da revisão pela entidade a que pertencem (protocolo, gestão, execução)
e fazer do `config.toml` o único lugar onde se escreve o caminho de um artefato.

## Requirements

### Requirement: Configuração por entidade
O `config.toml` SHALL localizar cada artefato versionado por uma chave das seções
`[protocolo]`, `[gestao]` (com `[gestao.plano]`) e `[execucao]`, e cada temporário por
`[temporarios]` ou `[saidas]`. Cada uma das três primeiras SHALL declarar `pasta`, e toda
chave de caminho da seção MUST ficar dentro dela, ou a configuração reprova com CONFIGURACAO,
nomeando a chave e a pasta.

#### Scenario: Chave fora da pasta da entidade
- **WHEN** `[gestao] pasta = "gestao"` e `[gestao] decisoes` aponta um arquivo em `protocolo/`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[gestao] decisoes` e `[gestao] pasta`

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** `configuracao mostrar` exibe cada chave das quatro seções com o caminho resolvido

### Requirement: Pastas das entidades versionadas
`[protocolo] pasta`, `[gestao] pasta` e `[execucao] pasta` MUST NOT ficar dentro de
`[temporarios] pasta` nem ser ignoradas pelo `.gitignore` da raiz, e MUST NOT se sobrepor
umas às outras; a violação reprova com CONFIGURACAO, nomeando a chave.

#### Scenario: Execução nos temporários
- **WHEN** `[execucao] pasta` fica dentro de `[temporarios] pasta`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[execucao] pasta` e dizendo que
  o artefato da execução é versionado

### Requirement: Pastas das entidades fechadas
`dados validar` MUST reprovar todo arquivo ou pasta sob a pasta de uma entidade que não seja o
caminho de uma chave dessa entidade, inclusive o resolvido por `{sigla}` para as bases do
protocolo e por `{base}`. A reprovação SHALL nomear o caminho e a entidade. Nenhum subcomando
SHALL gravar sob a pasta de uma entidade arquivo que não seja o de uma chave.

#### Scenario: Arquivo de apoio na execução
- **WHEN** existe um arquivo `leitura_sensibilidade_wos.md` sob `[execucao] pasta`
- **THEN** `dados validar` reprova, nomeando o arquivo e `[execucao]`

#### Scenario: Pasta de base fora do protocolo
- **WHEN** existe a pasta de busca de uma sigla que a tabela de bases do protocolo não declara
- **THEN** `dados validar` reprova, nomeando a pasta

#### Scenario: Só arquivos das chaves
- **WHEN** as três pastas contêm só os arquivos das chaves
- **THEN** essa dimensão não reprova

#### Scenario: Conferência desligada
- **WHEN** a reprovação de arquivo fora das chaves é desligada no autoteste
- **THEN** o caso do arquivo de apoio na execução falha

### Requirement: Caminho escrito só na configuração
`documentos validar` MUST reprovar todo arquivo versionado, exceto o `config.toml`, o
`.gitignore` e as changes do OpenSpec, ativas ou arquivadas, que contenha literalmente o caminho resolvido
de uma chave de caminho do `config.toml`, com `{sigla}` e `{base}` expandidos para as bases do
protocolo. A reprovação SHALL nomear o arquivo, a linha e a chave a citar em lugar do caminho.
O conjunto de caminhos conferidos SHALL derivar da configuração, sem lista própria.

#### Scenario: Skill com caminho literal
- **WHEN** uma skill cita o caminho resolvido de `[protocolo] guia`
- **THEN** `documentos validar` reprova, nomeando a skill, a linha e `[protocolo] guia`

#### Scenario: Chave nova protegida
- **WHEN** uma chave de caminho é acrescentada ao `config.toml`, numa cópia, e um documento
  cita o caminho dela
- **THEN** a reprovação ocorre sem que a conferência seja alterada

#### Scenario: Procedimento gerado
- **WHEN** se executa `base gerar <sigla> --gravar`
- **THEN** o procedimento gravado não contém caminho configurado, e sim a chave

#### Scenario: Conferência desligada
- **WHEN** a reprovação de caminho literal é desligada no autoteste
- **THEN** o caso da skill com caminho literal falha

### Requirement: Chaves retiradas pela organização por entidade
As seções `[documentos]`, `[documentos.protocolo]`, `[dados]` e `[analise]` e a chave
`[dados] reservados` MUST reprovar com CONFIGURACAO. A mensagem de cada chave dessas seções
SHALL nomear a chave nova que a substitui, ou dizer que foi retirada.

#### Scenario: Protocolo na seção antiga
- **WHEN** o `config.toml` traz `[documentos.protocolo] busca`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] busca`

#### Scenario: Histórico como reservado
- **WHEN** o `config.toml` traz `[dados] reservados`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[gestao] decisoes` e `[gestao] pendencias`

### Requirement: Plano em um arquivo por seção
O plano SHALL ser o conjunto dos arquivos das chaves de `[gestao.plano]`, um por seção de
primeiro nível, com os títulos inalterados. Os subcomandos que conferem a presença ou listam o
plano SHALL tratar cada chave de `[gestao.plano]`, e a chave ausente reprova como documento
ausente.

#### Scenario: Seção ausente
- **WHEN** `[gestao.plano] riscos` aponta arquivo que não existe
- **THEN** `documentos validar` reprova, nomeando `[gestao.plano] riscos` e o caminho

#### Scenario: Panorama do plano
- **WHEN** se executa `projeto mostrar`
- **THEN** a etapa M1 lista cada arquivo de `[gestao.plano]` com a sua presença
