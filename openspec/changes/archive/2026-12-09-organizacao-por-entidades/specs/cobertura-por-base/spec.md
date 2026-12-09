## MODIFIED Requirements

### Requirement: Verificação por medição remete a execução registrada
Toda citação de execução ou de sondagem na fonte do procedimento SHALL ter a forma `BDn/<id>`
(no texto, `(BDn/<id>)`), com o `BDn` da própria base. Isso vale para o texto dos campos de
`[prosa]` e dos demais campos. Também SHALL estar nessa forma toda menção ao arquivo de
registro das execuções.

A citação cujo `id` não tem a forma de resultado de sondagem que a gramática declara é
citação de execução, e SHALL resolver só em `bases.BDn.execucoes` do registro das execuções
(`[execucao] registro`); ela MUST NOT ser procurada no bloco de resultados das sondagens. A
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
- **WHEN** `[prosa] notas_execucao` da Scopus diz "medido, ver `[execucao] registro`"
- **THEN** `dados validar` reprova a Scopus pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Base trocada na citação
- **WHEN** a prosa da ERIC cita `BD1/expressão de controle-near`
- **THEN** `dados validar` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-12-02`, na forma de resultado de sondagem
- **THEN** esta exigência não a procura no registro das execuções: a citação resolve no
  `sondagens.toml` da WoS, e a falta ou a presença dela no registro das execuções não muda o
  resultado

#### Scenario: Execução citada inexistente
- **WHEN** a prosa da Scopus cita `BD2/expressão de controle-w5` e o registro das execuções não tem esse
  `id` em BD2
- **THEN** `dados validar` reprova a Scopus, nomeando a referência ausente

#### Scenario: Execução citada só no arquivo de sondagens
- **WHEN** a prosa da Scopus cita `BD2/expressão de controle-w5`, o bloco de resultados da Scopus tem um
  resultado com esse `id` e o registro das execuções não
- **THEN** `dados validar` reprova a Scopus: a citação de execução não resolve no bloco de
  sondagens

#### Scenario: Registro ausente
- **WHEN** a prosa cita uma execução e o arquivo de `[execucao] registro` não existe
- **THEN** `dados validar` reprova aquela base pela citação sem lastro, além de relatar o
  arquivo ausente

#### Scenario: Elemento não verificado
- **WHEN** o elemento tem situação `nao_verificado` e nenhuma prosa cita o registro
- **THEN** essa dimensão não reprova

#### Scenario: Citação válida
- **WHEN** a prosa da WoS cita `BD1/expressão de controle-near` e o registro das execuções tem esse `id` em
  `bases.BD1.execucoes`
- **THEN** essa dimensão não reprova

### Requirement: Autoteste prova a reprovação da verificação sem lastro
O autoteste SHALL injetar, numa cópia, citação de medição sem identificador e citação de
execução inexistente no procedimento de busca de uma única base, e exigir que só aquela base reprove. Sem
o registro das execuções, esses casos SHALL constar como não executados, com o motivo.

#### Scenario: Defeito injetado numa base
- **WHEN** o autoteste injeta `(BD1)` sem identificador no procedimento de busca da WoS, com registro
  presente
- **THEN** a conferência da WoS reprova e as das demais bases não reprovam

#### Scenario: Registro ausente no autoteste
- **WHEN** o autoteste roda sem o arquivo de `[execucao] registro`
- **THEN** os casos desta exigência constam como não executados e não contam como
  resultado esperado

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
- **WHEN** o arquivo de `[execucao] registro` não existe e toda citação de sondagem da prosa resolve
  no bloco de resultados da base
- **THEN** nenhuma citação de sondagem reprova; a falta do registro das execuções é problema
  do registro, relatado por ele
