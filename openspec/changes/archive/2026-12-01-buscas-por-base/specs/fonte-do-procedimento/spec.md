# Spec Delta

## MODIFIED Requirements

### Requirement: Fonte localizada pela sigla
A fonte do procedimento de cada base SHALL ser o conjunto dos três arquivos editáveis da
pasta da base (`pasta-de-busca-por-base`): `adaptador.toml`, `sondagens.toml` e
`estrategia.toml`, localizados pela sigla no padrão `[documentos] buscas` do `config.toml`. A
prosa da fonte fica nos próprios arquivos, na tabela `[prosa]` de cada um. Arquivo
inexistente MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho procurado.

#### Scenario: Fonte ausente
- **WHEN** a tabela de bases do protocolo traz `eric` e não existe
  `buscas/eric/adaptador.toml`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando BD3, `eric` e o caminho

#### Scenario: Padrão sem a sigla
- **WHEN** `[documentos] buscas` não contém `{sigla}`
- **THEN** o comando termina com CONFIGURACAO, nomeando a chave

#### Scenario: Pasta antiga deixada para trás
- **WHEN** existem `buscas/wos/` e o arquivo `docs/procedimentos/wos.toml`
- **THEN** a leitura da WoS usa só a pasta, e a configuração não tem chave que aponte o
  arquivo antigo

### Requirement: Esquema do arquivo de dados
Cada arquivo da fonte SHALL seguir o esquema que a gramática declara para ele, com as tabelas
e os campos de cada uma, e com o tipo, a exigência e o domínio de cada campo. Os casos abaixo
MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a base, o arquivo, a tabela e o campo:
- TOML inválido;
- campo obrigatório ausente;
- campo de tipo errado;
- valor fora do domínio;
- campo desconhecido.

#### Scenario: Situação fora do domínio
- **WHEN** um elemento de `[[sintaxe]]` do `adaptador.toml` da WoS tem `situacao = "medido"`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando o arquivo, `sintaxe`,
  `situacao` e os valores admitidos; as demais bases não são afetadas

#### Scenario: Campo desconhecido
- **WHEN** `[cobertura]` do `estrategia.toml` da Scopus traz `plurais = "explícito"`
- **THEN** a leitura da Scopus reprova, nomeando o arquivo e o campo desconhecido

#### Scenario: Tabelas do esquema
- **WHEN** se executa `documentos gramatica`
- **THEN** o contrato traz, distribuídas pelos três arquivos editáveis, as tabelas
  `[[sintaxe]]`, `[[criterios]]`, `[cobertura]`, `[[reducao]]`, `[composicao]`,
  `[[consultas_de_campo]]`, `[[subconjuntos]]`, `[[radical]]`, `[execucao]`,
  `[[regras_de_montagem]]`, `[[curadas]]`, `[[sementes]]`, `ressalvas`, `[[sondagens]]`,
  `[adaptador]` e `[prosa]`

### Requirement: Capacidades do adaptador declaradas na fonte
O `adaptador.toml` SHALL declarar, em `[adaptador]`, as capacidades que a base usa: `campo`,
`frase`, `truncamento`, `numero`, `vocabulario_controlado`, `filtros`, `execucao` e
`particao`. Cada capacidade SHALL apontar, em `elemento`, o elemento de `[[sintaxe]]` que a
sustenta; o estado é calculado dele (`estado-calculado-da-sintaxe`). Capacidade desconhecida,
ou elemento inexistente, MUST reprovar a base com PROTOCOLO_ILEGIVEL.

#### Scenario: Capacidade não verificada
- **WHEN** `[adaptador.vocabulario_controlado]` da ERIC aponta um elemento de situação
  `nao_verificado`
- **THEN** a leitura aceita a capacidade, com estado `nao_verificado`, e o adaptador não a
  aplica

#### Scenario: Capacidade ativa sem evidência
- **WHEN** `[adaptador.truncamento]` aponta um elemento que não está em `[[sintaxe]]`, ou
  declara `estado = "medido"`
- **THEN** a leitura reprova a base, nomeando a capacidade e o elemento ausente ou o estado
  transcrito

#### Scenario: Capacidade desconhecida
- **WHEN** o `adaptador.toml` traz `[adaptador.sinonimos]`
- **THEN** a leitura reprova, nomeando a capacidade e os valores admitidos

### Requirement: Autoteste prova a fonte
O autoteste SHALL injetar, numa cópia da fonte de uma única base, um defeito de cada vez
para cada validação desta capacidade, e exigir PROTOCOLO_ILEGIVEL só naquela base. Cada caso
MUST falhar com a validação correspondente desligada.

#### Scenario: Defeitos cobertos
- **WHEN** se executa `projeto autoteste`
- **THEN** há caso para campo obrigatório ausente, campo desconhecido, valor fora do domínio,
  categoria mínima sem elemento, filtro sem cláusula, campo de `[prosa]` desconhecido, título
  proibido em campo de `[prosa]`, marca `PENDENTE`, capacidade desconhecida e capacidade com
  elemento inexistente

#### Scenario: Validação desligada
- **WHEN** a exigência de elemento existente na capacidade é desligada
- **THEN** o caso da capacidade ativa sem evidência falha

## REMOVED Requirements

### Requirement: Medição exige citação
**Reason**: A citação da medição passa a ser calculada do resultado registrado; não há mais
campo `citacao` editado no elemento medido.
**Migration**: O elemento medido declara só `sondagem`; ver "Elemento verificado por sondagem
tem situação calculada" em `estado-calculado-da-sintaxe`. A migração retira `situacao` e
`citacao` dos elementos com `sondagem`.

### Requirement: Situação do elemento é editada na fonte
**Reason**: A situação transcrita à mão divergia do resultado e exigia levar cada resultado à
fonte; passa a ser calculada (`estado-calculado-da-sintaxe`).
**Migration**: Nenhuma edição de situação depois de `sondagens registrar`; o procedimento
regenerado mostra a situação calculada.

### Requirement: Início da fonte de uma base nova
**Reason**: O início passa a criar a pasta da base com os três arquivos editáveis.
**Migration**: Ver "Início da pasta de uma base nova" em `pasta-de-busca-por-base`.

### Requirement: Início recusado
**Reason**: As recusas passam ao início da pasta da base.
**Migration**: Ver os cenários "Pasta já existente" e "Base fora do protocolo" de "Início da
pasta de uma base nova" em `pasta-de-busca-por-base`.
