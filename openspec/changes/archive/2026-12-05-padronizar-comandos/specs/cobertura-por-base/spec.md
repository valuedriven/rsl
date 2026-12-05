# Spec Delta

## MODIFIED Requirements

### Requirement: Verificação por medição remete a execução registrada
Toda citação de execução ou de sondagem na fonte do procedimento SHALL ter a forma `BDn/<id>`
(no texto, `(BDn/<id>)`), com o `BDn` da própria base. Isso vale para o texto dos campos de
`[prosa]` e dos demais campos. Também SHALL estar nessa forma toda menção ao arquivo de
registro das execuções.

A citação cujo `id` não tem a forma de resultado de sondagem que a gramática declara é
citação de execução, e SHALL resolver só em `bases.BDn.execucoes` do registro das execuções
(`[dados] registro`); ela MUST NOT ser procurada no bloco de resultados das sondagens. A
citação de sondagem resolve no `sondagens.toml` da base (`sondagens-por-base` e "Citação de
sondagem resolve no arquivo de sondagens").

A conferência dos arquivos alimentados MUST reprovar, só naquela base, nomeando o arquivo, o
campo ou a linha e a referência, nestes casos:
- falta o identificador;
- o `BDn` é de outra base;
- o `id` de execução não existe em `bases.BDn.execucoes` do registro das execuções.

#### Scenario: Citação sem identificador de execução
- **WHEN** `[prosa] notas_sintaxe` da WoS diz "medido em (BD1)", sem o `id`
- **THEN** `dados validar` reprova a WoS, nomeando o arquivo, o campo e a falta do
  identificador, e as demais bases não são afetadas

#### Scenario: Citação em prosa
- **WHEN** `[prosa] notas_execucao` da Scopus diz "medido, ver `data/consulta_bases.json`"
- **THEN** `dados validar` reprova a Scopus pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Base trocada na citação
- **WHEN** a prosa da ERIC cita `BD1/sonda-near`
- **THEN** `dados validar` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-12-02`, na forma de resultado de sondagem
- **THEN** esta exigência não a procura no registro das execuções: a citação resolve no
  `sondagens.toml` da WoS, e a falta ou a presença dela no registro das execuções não muda o
  resultado

#### Scenario: Execução citada inexistente
- **WHEN** a prosa da Scopus cita `BD2/sonda-w5` e o registro das execuções não tem esse
  `id` em BD2
- **THEN** `dados validar` reprova a Scopus, nomeando a referência ausente

#### Scenario: Execução citada só no arquivo de sondagens
- **WHEN** a prosa da Scopus cita `BD2/sonda-w5`, o bloco de resultados da Scopus tem um
  resultado com esse `id` e o registro das execuções não
- **THEN** `dados validar` reprova a Scopus: a citação de execução não resolve no bloco de
  sondagens

#### Scenario: Registro ausente
- **WHEN** a prosa cita uma execução e `data/consulta_bases.json` não existe
- **THEN** `dados validar` reprova aquela base pela citação sem lastro, além de relatar o
  arquivo ausente

#### Scenario: Elemento não verificado
- **WHEN** o elemento tem situação `nao_verificado` e nenhuma prosa cita o registro
- **THEN** essa dimensão não reprova

#### Scenario: Citação válida
- **WHEN** a prosa da WoS cita `BD1/sonda-near` e o registro das execuções tem esse `id` em
  `bases.BD1.execucoes`
- **THEN** essa dimensão não reprova

### Requirement: Plural pela lematização exige lematização medida
Para cada idioma com `pela lematização`, a fonte SHALL ter um elemento de `[[sintaxe]]` de
`categoria = "lematizacao"` com `situacao = "medicao"` e `citacao` de execução ou sondagem
registrada daquela base. O elemento com `idioma` vale para esse idioma; o elemento sem
`idioma` vale para todos. A conferência MUST reprovar só aquela base quando, para o idioma,
não há elemento medido com citação.

#### Scenario: Lematização não verificada
- **WHEN** a fonte da ERIC declara `plural = "pela lematização"` e o único elemento de
  `lematizacao` é `nao_verificado`
- **THEN** `documentos validar` reprova a ERIC, nomeando a declaração e o elemento sem
  medição; as demais bases não são afetadas

#### Scenario: Lematização medida
- **WHEN** a fonte declara `plural = "pela lematização"` e o elemento de `lematizacao`, sem
  `idioma`, é `medicao` com `citacao = "BD3/sonda-plural"`
- **THEN** essa dimensão não reprova em `documentos validar`, porque a medição vale para
  todos os idiomas, e a existência de `BD3/sonda-plural` é conferida por `dados validar`

#### Scenario: Lematização medida num idioma só
- **WHEN** a fonte da WoS declara en `pela lematização`, e o elemento de `lematizacao` com
  `idioma = "en"` é `medicao` com `citacao = "BD1/sd5-2026-12-02"`
- **THEN** essa dimensão não reprova em `documentos validar`, e a existência da citação é
  conferida por `dados validar`

#### Scenario: Plural explícito
- **WHEN** a fonte declara `plural = "explícito"`
- **THEN** a situação dos elementos de `lematizacao` não reprova

### Requirement: Termo só no singular reprova
Em idioma com plural explícito, a conferência MUST reprovar, por base, o termo da STR
presente nos blocos da base numa só forma de número. A reprovação nomeia a faceta, o termo e
o idioma, e não vale quando:
- o termo é `nao_contavel` no arquivo de exceções (`flexao-dos-termos`);
- o termo tem forma `vetada` no arquivo de exceções;
- um truncamento declarado na fonte alcança o termo.

A regra vale também para a forma curada e para os subconjuntos, que são as partes da fonte
onde se escrevem termos à mão.

#### Scenario: Plural esquecido
- **WHEN** a ERIC declara plural explícito em en, e o subconjunto `STR1b` da fonte traz
  `metadata schema` sem `metadata schemas` e sem exceção
- **THEN** `documentos validar` reprova a ERIC, nomeando `metadata schema`, FCT1 e en; as
  demais bases passam

#### Scenario: Plural esquecido na forma curada
- **WHEN** uma consulta de `[[curadas]]` da fonte traz `"teaching strategy"` sem `"teaching
  strategies"` e sem exceção, e a base declara plural explícito em en
- **THEN** `documentos validar` reprova a base, nomeando `teaching strategy`, FCT3 e en;
  as demais bases passam

#### Scenario: Não contável
- **WHEN** o bloco traz `"education"` só no singular e o arquivo de exceções declara
  `education`, en, `nao_contavel`
- **THEN** essa dimensão não reprova

### Requirement: Consulta acima do teto reprova a base
Com teto numérico, a conferência SHALL medir o comprimento, em caracteres, de cada consulta
executável da base e MUST reprovar só aquela base quando alguma passar do teto, nomeando a
expressão, a consulta, o comprimento e o teto. Consulta executável é cada bloco das
expressões da seção 4, salvo a forma longa e o bloco rotulado como não executado, e cada
consulta da forma curada. Com `nenhum`, a conferência SHALL relatar, sem reprovar, a maior
consulta executável da base.

#### Scenario: Consulta acima do teto
- **WHEN** o procedimento de busca da ERIC declara `teto de caracteres | 1400` e a consulta 4a2 tem 1.450
  caracteres
- **THEN** `documentos validar` reprova a ERIC, nomeando EB4, a consulta 4a2, 1450 e 1400; as demais
  bases não são afetadas

#### Scenario: Consulta no limite
- **WHEN** a maior consulta da base tem exatamente o comprimento do teto declarado
- **THEN** essa dimensão não reprova

#### Scenario: Sem teto
- **WHEN** o procedimento de busca da Scopus declara `teto de caracteres | nenhum`
- **THEN** `documentos validar` relata a maior consulta da Scopus com o comprimento, e o código não
  muda por esse relato

### Requirement: Citação de sondagem resolve no arquivo de sondagens
A citação `BDn/<id>` cujo `id` tem a forma de resultado de sondagem da gramática SHALL
resolver só no bloco de resultados do `sondagens.toml` da base, e MUST NOT depender do
registro das execuções. Toda menção a resultado de sondagem na prosa da fonte SHALL trazer a
citação. A conferência MUST reprovar só aquela base, nomeando a referência, nos casos dos
cenários.

#### Scenario: Citação em prosa
- **WHEN** `[prosa] notas_sintaxe` da BRAPCI diz "apurada por medição, com as sondagens no
  `sondagens.toml`"
- **THEN** `dados validar` reprova a BRAPCI pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-12-02` e o bloco de resultados da WoS tem esse
  `id`
- **THEN** essa dimensão não reprova, ainda que o registro das execuções não exista

#### Scenario: Sondagem citada inexistente
- **WHEN** a prosa da Scopus cita `BD2/sd5-2026-11-25` e o bloco de resultados da Scopus não
  tem esse `id`
- **THEN** `dados validar` reprova a Scopus, nomeando a referência e o `sondagens.toml`

#### Scenario: Sondagem citada só no registro das execuções
- **WHEN** a prosa da Scopus cita `BD2/sd5-2026-11-25`, o registro das execuções tem uma
  entrada com esse `id` e o bloco de resultados da Scopus não
- **THEN** `dados validar` reprova a Scopus: a citação de sondagem não resolve no registro
  das execuções

#### Scenario: Sondagem de outra base
- **WHEN** a prosa da ERIC cita `BD1/sd1-2026-11-25`
- **THEN** `dados validar` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Arquivo de sondagens ausente
- **WHEN** a prosa cita `BD3/sd8-2026-11-26` e o `sondagens.toml` da ERIC não tem bloco de
  resultados
- **THEN** `dados validar` reprova a ERIC pela citação sem lastro

#### Scenario: Registro das execuções ausente
- **WHEN** `data/consulta_bases.json` não existe e toda citação de sondagem da prosa resolve
  no bloco de resultados da base
- **THEN** nenhuma citação de sondagem reprova; a falta do registro das execuções é problema
  do registro, relatado por ele
