## MODIFIED Requirements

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
- **WHEN** se executa `projeto mostrar --gramatica`
- **THEN** o contrato traz, distribuídas pelos três arquivos editáveis, as tabelas
  `[[sintaxe]]`, `[[criterios]]`, `[cobertura]`, `[[reducao]]`, `[composicao]`,
  `[[consultas_de_campo]]`, `[[subconjuntos]]`, `[[radical]]`, `[execucao]`,
  `[[regras_de_montagem]]`, `[[curadas]]`, `[[sementes]]`, `ressalvas`, `[[sondagens]]`,
  `[adaptador]` e `[prosa]`

### Requirement: Elementos de sintaxe cobrem as categorias mínimas
Cada elemento de `[[sintaxe]]` SHALL ter `categoria`, com um valor do domínio de categorias
mínimas que a gramática declara. Cada categoria SHALL ter ao menos um elemento na fonte de cada base, ainda que com `situacao =
"inexistente"`. A categoria sem elemento MUST reprovar a base com PROTOCOLO_ILEGIVEL,
nomeando a categoria. O elemento de `lematizacao` admite `idioma`.

#### Scenario: Domínio das categorias
- **WHEN** se executa `projeto mostrar --gramatica`
- **THEN** as categorias mínimas exibidas são `campos`, `operadores`, `frase`,
  `truncamento`, `lematizacao`, `proximidade`, `agrupamento`, `limite_consulta`,
  `limite_retorno`, `limite_exportacao`, `filtros`, `vocabulario_controlado`,
  `idioma_indexacao` e `exportacao`

#### Scenario: Categoria esquecida
- **WHEN** a fonte da Scopus não tem elemento de categoria `limite_exportacao`
- **THEN** a leitura da Scopus reprova, nomeando a categoria; as demais bases não são
  afetadas

#### Scenario: Recurso que a base não tem
- **WHEN** a BRAPCI não oferece vocabulário controlado, e a fonte o declara com `situacao =
  "inexistente"` e a fonte da ausência
- **THEN** a categoria está coberta

### Requirement: Campo pendente impede a geração
O valor `PENDENTE` num campo da fonte, e a linha `PENDENTE` num campo de `[prosa]`,
SHALL marcar o que ainda não foi apurado. A fonte com marca pendente MUST reprovar a leitura
da base com PROTOCOLO_ILEGIVEL. A reprovação SHALL listar de uma vez todas as marcas, com
tabela e campo, e linha quando o campo é de `[prosa]`. `buscas gerar` MUST NOT gravar o procedimento
dessa base.

#### Scenario: Fonte recém-iniciada
- **WHEN** a fonte da base `lisa` foi criada por `buscas iniciar --base lisa` e ainda não foi
  preenchida
- **THEN** `buscas gerar --base lisa` reprova, listando todos os campos `PENDENTE`, e não
  grava

### Requirement: Autoteste prova a fonte
O autoteste SHALL injetar, numa cópia da fonte de uma única base, um defeito de cada vez
para cada validação desta capacidade, e exigir PROTOCOLO_ILEGIVEL só naquela base. Cada caso
MUST falhar com a validação correspondente desligada.

#### Scenario: Defeitos cobertos
- **WHEN** se executa `projeto validar --autoteste`
- **THEN** há caso para campo obrigatório ausente, campo desconhecido, valor fora do domínio,
  categoria mínima sem elemento, filtro sem cláusula, campo de `[prosa]` desconhecido, título
  proibido em campo de `[prosa]`, marca `PENDENTE`, capacidade desconhecida e capacidade com
  elemento inexistente

#### Scenario: Validação desligada
- **WHEN** a exigência de elemento existente na capacidade é desligada
- **THEN** o caso da capacidade ativa sem evidência falha
