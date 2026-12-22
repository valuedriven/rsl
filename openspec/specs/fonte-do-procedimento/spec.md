# fonte-do-procedimento Specification

## Purpose

Guardar, por base, numa fonte que se edita, o conhecimento próprio da base que o
procedimento de busca expõe: os dados estruturados e a prosa livre. O procedimento passa a
ser saída de geração, e nenhum valor de base fica no código.

## Requirements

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
  `[[sintaxe]]`, `[[criterios]]`, `[cobertura]`, `[composicao]`,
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

### Requirement: Critérios declarados com destino
Cada linha de `[[criterios]]` SHALL ter:
- `ids`, uma lista de `CEn`;
- `rotulo`;
- `destino`, que é `consulta`, `ancora`, `interface`, `local`, `variante`, `aproximado`,
  `dispensado` ou `nao`;
- `como`.

O destino `consulta` e o destino `variante` SHALL ter `clausula`, que é a sintaxe literal do
filtro, sem conector na borda: o `AND` que a liga ao bloco é posto pela composição. A
`clausula` de destino `consulta` é a única fonte dos filtros dos blocos de expressão.

O destino `local` SHALL valer só para critério da dimensão do recorte temporal do protocolo
(`[conferencia] dimensao_recorte`): o recorte se aplica pelo ano do registro exportado, e o
procedimento gerado o apresenta como aplicado localmente.

#### Scenario: Filtro sem cláusula
- **WHEN** o critério de recorte temporal da WoS tem `destino = "consulta"` sem `clausula`
- **THEN** a leitura da WoS reprova, nomeando o id desse critério e `clausula`

#### Scenario: Cláusula com conector na borda
- **WHEN** a `clausula` de um critério começa ou termina com `AND`, `OR` ou `NOT`
- **THEN** a leitura da base reprova, nomeando o critério e `clausula`

#### Scenario: Recorte local declarado
- **WHEN** a fonte da ERIC declara os dois critérios de recorte temporal com `destino = "local"`
- **THEN** a leitura aceita, e a §2 do procedimento gerado diz que o critério se aplica
  localmente, pelo ano do registro exportado

#### Scenario: Recorte local fora do intervalo temporal
- **WHEN** a fonte de uma base declara o critério de idioma com `destino = "local"`
- **THEN** a leitura da base reprova, nomeando o critério e dizendo que `local` vale só para
  o critério de intervalo temporal

### Requirement: Fragmento não quebra o esqueleto
Os casos abaixo MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando o campo de `[prosa]` ou
a variante, e a linha dentro dele:
- título de qualquer nível em qualquer campo de `[prosa]` ou na `forma` de uma variante;
- a linha `- Execução:` em qualquer campo de `[prosa]` ou na `forma` de uma variante.

#### Scenario: Título que quebraria o esqueleto
- **WHEN** `[prosa] como_executar` da Scopus traz `## Passos`
- **THEN** a leitura da Scopus reprova, nomeando o campo e a linha

#### Scenario: Título na forma da variante
- **WHEN** a `forma` de uma variante da ERIC traz `#### Camada 3`
- **THEN** a leitura da ERIC reprova, nomeando a variante e a linha, porque o título da
  variante é gerado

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

### Requirement: Nenhum valor de base no código
O código MUST NOT conter sigla de base, nome de campo de base, operador de proximidade de
base, cláusula de filtro nem texto específico de uma base. Tudo o que difere de base para
base SHALL vir da fonte. O esqueleto, o texto fixo e as categorias mínimas são forma e SHALL
ser declarados uma única vez na gramática.

#### Scenario: Campo de base no código
- **WHEN** se procura `TS=`, `TITLE-ABS-KEY` ou `abstract:` nos módulos de `src/rsl/`, fora
  do autoteste
- **THEN** não há ocorrência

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

### Requirement: Classes de derivação declaradas na cobertura
`[cobertura] derivacoes` SHALL admitir `morfologia`, `radical`, `singular` e `padrao`. A
base SHALL declarar as classes que o adaptador usa; classe fora do domínio MUST reprovar a
base, nomeando o valor.

#### Scenario: Padrão declarado
- **WHEN** a fonte declara `derivacoes = ["morfologia", "padrao"]`
- **THEN** a leitura aceita as duas classes e o adaptador as aplica

#### Scenario: Classe fora do domínio
- **WHEN** a fonte declara `derivacoes = ["flexao"]`
- **THEN** a leitura reprova, nomeando `flexao` e as classes admitidas

### Requirement: Variantes estruturadas
O `estrategia.toml` SHALL poder declarar `[[variantes]]`, cada uma com `titulo` único na base,
`classe` (`contingencia`, `revocacao`, `precisao` ou `medicao`), `degrau` (exigido em
`revocacao` e `precisao`, proibido nas demais), `disparo`, `nota_disparo` opcional e `forma`
em markdown, que pode trazer bloco de código com a consulta literal. Violação MUST reprovar a
base com PROTOCOLO_ILEGIVEL, nomeando a variante e o campo.

#### Scenario: Contingência sem degrau
- **WHEN** a WoS declara a variante "Fracionamento do intervalo temporal" com `classe =
  "contingencia"` e `disparo = "teto_retorno"`, sem `degrau`
- **THEN** a leitura aceita

### Requirement: Degrau e disparo coerentes com a escada
O `degrau` SHALL ser da escada do protocolo e da classe da variante; mais de uma variante no
mesmo degrau é admitida, e o `NOT` é admitido como qualquer degrau. O `disparo` SHALL ser da
classe: `recusa_interface` ou `teto_retorno` em `contingencia`; `recuperacao_sementes` ou
`anatomia_da_perda` em `revocacao`; `volume` em `precisao`; `medicao` em `medicao`. Violação
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a variante e os valores admitidos.

#### Scenario: Degrau inexistente
- **WHEN** uma variante da Scopus declara `classe = "precisao"` e um degrau que a escada de
  precisão não admite
- **THEN** a leitura da Scopus reprova, nomeando a variante, o degrau e os degraus admitidos

#### Scenario: Disparo incoerente com a classe
- **WHEN** uma variante declara `classe = "precisao"` e `disparo = "recuperacao_sementes"`
- **THEN** a leitura reprova, nomeando a variante e os disparos admitidos para a classe

#### Scenario: Duas variantes no mesmo degrau
- **WHEN** a ERIC declara duas variantes de classe `revocacao` no mesmo degrau, com títulos
  distintos
- **THEN** a leitura aceita

### Requirement: Degrau sustentado pela sintaxe da base
O degrau cuja categoria de sintaxe não tem, na base, elemento com situação diferente de
`inexistente` MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando o degrau e a categoria.

#### Scenario: Degrau sem sintaxe na base
- **WHEN** a BRAPCI declara uma variante no degrau de restrição por categoria, e o seu
  `adaptador.toml` não tem elemento dessa categoria com situação diferente de `inexistente`
- **THEN** a leitura da BRAPCI reprova, nomeando o degrau e a categoria

### Requirement: Semente citada pelo DOI na fonte
Cada `[[sementes]]` do `estrategia.toml` SHALL trazer `doi` e `observacao`, e não `id`, e o
procedimento gerado SHALL mostrar a observação na linha da semente de mesmo DOI, com o `id`
vigente.

#### Scenario: Semente renumerada
- **WHEN** a fonte da WoS traz a observação do DOI `10.5771/9783956507762-484`, e o arquivo
  de sementes passa esse DOI de uma semente posterior para uma anterior
- **THEN** o procedimento regenerado da WoS mostra a observação na linha da semente anterior, e nenhuma
  outra linha a mostra

### Requirement: Semente citada pelo DOI na prosa
A prosa da fonte SHALL citar semente por `{semente:DOI}`, que a geração troca pelo `id`
vigente. Marcador com DOI fora do arquivo de sementes, ou de semente sem a base em `bases`,
e identificador de semente escrito por extenso (`SE` seguido de número) MUST reprovar a base
com PROTOCOLO_ILEGIVEL, nomeando o campo de prosa e o trecho.

#### Scenario: Marcador resolvido
- **WHEN** `notas_sementes` da BRAPCI traz `{semente:10.5433/1981-8920.2018v23n1p271}` e o
  DOI é de uma semente da base
- **THEN** o procedimento da BRAPCI traz o id vigente dessa semente no lugar do marcador

#### Scenario: Id por extenso
- **WHEN** `notas_sementes` da WoS traz o identificador de uma semente escrito por extenso
  (`SE` seguido de número)
- **THEN** a leitura da WoS reprova, nomeando `notas_sementes` e o identificador escrito por
  extenso

### Requirement: Autoteste prova a citação pelo DOI
O autoteste SHALL, numa cópia, renumerar as sementes e exigir que o procedimento gerado leve
cada observação e cada marcador ao `id` novo; e SHALL injetar cada defeito da citação (tabela
com `id`, DOI ausente, DOI de outra base, DOI repetido, `SEn` na prosa, marcador com DOI
ausente) e exigir PROTOCOLO_ILEGIVEL.

#### Scenario: Defeito injetado
- **WHEN** o autoteste injeta o identificador de uma semente escrito por extenso em `notas_sementes` de uma cópia da fonte
- **THEN** a leitura da cópia reprova com PROTOCOLO_ILEGIVEL

### Requirement: Fonte localizada pela sigla da base
A fonte do procedimento de cada base SHALL ser o conjunto dos três arquivos editáveis da
pasta da base (`pasta-de-busca-por-base`): `adaptador.toml`, `sondagens.toml` e
`estrategia.toml`, localizados pela sigla no padrão `[execucao] buscas` do `config.toml`. A
prosa da fonte fica nos próprios arquivos, na tabela `[prosa]` de cada um. Arquivo
inexistente MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho procurado.

#### Scenario: Fonte ausente
- **WHEN** a tabela de bases do protocolo traz `eric` e não existe
  o `adaptador.toml` da pasta `eric` de `[execucao] buscas`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o id da base, `eric` e o caminho

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas` não contém `{sigla}`
- **THEN** o comando termina com CONFIGURACAO, nomeando a chave

#### Scenario: Arquivo avulso fora da pasta da base
- **WHEN** existem a pasta `wos` de `[execucao] buscas` e um arquivo avulso com o nome da base
  fora dela
- **THEN** a leitura da WoS usa só a pasta, e a configuração não tem chave que aponte o
  arquivo avulso

### Requirement: Fragmentos de prosa com nome do conjunto
A tabela `[prosa]` da fonte SHALL admitir só os campos de texto que a gramática declara,
cada um em markdown, em texto de várias linhas:
- `notas_sintaxe`;
- `estrategia_de_proximidade`;
- `como_executar`, obrigatório;
- `notas_execucao`;
- `notas_sementes`.

Campo de nome desconhecido em `[prosa]`, ou a falta de `como_executar`, MUST reprovar a base
com PROTOCOLO_ILEGIVEL, nomeando o campo e os nomes admitidos.

#### Scenario: Fragmento com nome errado
- **WHEN** a fonte da BRAPCI traz `[prosa] variante`
- **THEN** a leitura da BRAPCI reprova, nomeando o campo e os nomes admitidos

#### Scenario: Campo de prosa fora do conjunto
- **WHEN** a fonte da WoS traz, em `[prosa]`, campo fora do conjunto
- **THEN** a leitura da WoS reprova o campo como desconhecido, nomeando a base e o campo

### Requirement: DOI da fonte casado com as sementes
O `doi` de cada `[[sementes]]` da fonte SHALL casar, em caixa baixa e sem prefixo de URL, com
uma semente cuja lista `bases` contém a sigla da base. DOI ausente do arquivo
de sementes, DOI de semente sem a base e DOI repetido na fonte MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando o DOI.

#### Scenario: DOI fora do arquivo de sementes
- **WHEN** a fonte da ERIC traz a observação de um DOI que saiu do arquivo de sementes
- **THEN** a leitura da ERIC reprova, nomeando o DOI

#### Scenario: Campo de semente fora do conjunto
- **WHEN** um `[[sementes]]` da fonte traz campo fora do conjunto
- **THEN** a leitura da base reprova o campo como desconhecido, nomeando a base e o campo
