# organizacao-por-entidades Specification

## Purpose
Organizar os artefatos da revisão pela entidade a que pertencem (protocolo, gestão, execução)
e fazer do `config.toml` o único lugar onde se escreve o caminho de um artefato.

## Requirements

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

### Requirement: Pastas das entidades fechadas
`projeto validar --configuracao` MUST reprovar todo arquivo ou pasta sob a pasta de uma seção versionada que
não seja o caminho de uma chave dessa seção, inclusive o resolvido por `{sigla}` para as bases
do protocolo e por `{base}`. A reprovação SHALL nomear o caminho e a seção. Nenhum subcomando
SHALL gravar sob a pasta de uma seção versionada arquivo que não seja o de uma chave.

#### Scenario: Arquivo de apoio na execução
- **WHEN** existe um arquivo `leitura_sensibilidade_wos.md` sob `[execucao] pasta`
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo e `[execucao]`

#### Scenario: Pasta de base fora do protocolo
- **WHEN** existe a pasta de busca de uma sigla que a tabela de bases do protocolo não declara
- **THEN** `projeto validar --configuracao` reprova, nomeando a pasta

#### Scenario: Rascunho no relato
- **WHEN** existe um arquivo `rascunho.md` sob `[relato] pasta` sem chave
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo e `[relato]`

#### Scenario: Só arquivos das chaves
- **WHEN** as pastas versionadas contêm só os arquivos das chaves
- **THEN** essa dimensão não reprova

#### Scenario: Conferência desligada
- **WHEN** a reprovação de arquivo fora das chaves é desligada no autoteste
- **THEN** o caso do arquivo de apoio na execução falha

### Requirement: Plano em um arquivo por seção
O plano SHALL ser o conjunto dos arquivos das chaves de `[gestao.plano]`, um por seção de
primeiro nível, com os títulos inalterados. Os subcomandos que conferem a presença ou listam o
plano SHALL tratar cada chave de `[gestao.plano]`, e a chave ausente reprova como documento
ausente.

#### Scenario: Seção ausente
- **WHEN** `[gestao.plano] riscos` aponta arquivo que não existe
- **THEN** `projeto validar --configuracao` reprova, nomeando `[gestao.plano] riscos` e o caminho

#### Scenario: Panorama do plano
- **WHEN** se executa `projeto mostrar`
- **THEN** a etapa M1 lista cada arquivo de `[gestao.plano]` com a sua presença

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
