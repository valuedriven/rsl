# Spec Delta

## MODIFIED Requirements

### Requirement: Conferências leem a fonte
As conferências desta capacidade SHALL ler a estrutura derivada dos arquivos da fonte da
base (`fonte-do-procedimento`), com a situação e o estado calculados
(`estado-calculado-da-sintaxe`), e não o markdown gerado, que se confere só por igualdade
(`geracao-dos-procedimentos`). O campo e o filtro de cada bloco SHALL vir de `[composicao]`
e de `[[criterios]]`, e MUST NOT ser reconhecidos pelo texto do bloco.

#### Scenario: Correspondência com a fonte
- **WHEN** a conferência examina o que antes lia nas seções 1, 2 e 3, nos blocos e na forma
  curada
- **THEN** lê, respectivamente, `[[sintaxe]]` do `adaptador.toml`, `[[criterios]]`,
  `[cobertura]` e `[[reducao]]` do `estrategia.toml`, os blocos compostos pelo gerador e
  `[[curadas]]`

#### Scenario: Campo declarado, não inferido
- **WHEN** o `estrategia.toml` da ERIC declara FCT1 no campo `title`
- **THEN** a conferência trata FCT1 da ERIC como campo `title`, sem ler o prefixo do bloco

#### Scenario: Invariante protege contra gerador errado
- **WHEN** o autoteste faz o compositor omitir um termo da STR3 no bloco de EB4 de uma base
- **THEN** a conferência "Termos do bloco conferem com as facetas declaradas" reprova só
  aquela base

### Requirement: Citação de sondagem resolve no arquivo de sondagens
A citação `BDn/<id>` cujo `id` tem a forma de resultado de sondagem da gramática SHALL
resolver só no bloco de resultados do `sondagens.toml` da base, e MUST NOT depender do
registro das execuções. Toda menção a resultado de sondagem na prosa da fonte SHALL trazer a
citação. A conferência MUST reprovar só aquela base, nomeando a referência, nos casos dos
cenários.

#### Scenario: Citação em prosa
- **WHEN** `[prosa] notas_sintaxe` da BRAPCI diz "apurada por medição, com as sondagens no
  `sondagens.toml`"
- **THEN** `dados conferir` reprova a BRAPCI pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-12-02` e o bloco de resultados da WoS tem esse
  `id`
- **THEN** essa dimensão não reprova, ainda que o registro das execuções não exista

#### Scenario: Sondagem citada inexistente
- **WHEN** a prosa da Scopus cita `BD2/sd5-2026-11-25` e o bloco de resultados da Scopus não
  tem esse `id`
- **THEN** `dados conferir` reprova a Scopus, nomeando a referência e o `sondagens.toml`

#### Scenario: Sondagem citada só no registro das execuções
- **WHEN** a prosa da Scopus cita `BD2/sd5-2026-11-25`, o registro das execuções tem uma
  entrada com esse `id` e o bloco de resultados da Scopus não
- **THEN** `dados conferir` reprova a Scopus: a citação de sondagem não resolve no registro
  das execuções

#### Scenario: Sondagem de outra base
- **WHEN** a prosa da ERIC cita `BD1/sd1-2026-11-25`
- **THEN** `dados conferir` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Arquivo de sondagens ausente
- **WHEN** a prosa cita `BD3/sd8-2026-11-26` e o `sondagens.toml` da ERIC não tem bloco de
  resultados
- **THEN** `dados conferir` reprova a ERIC pela citação sem lastro

#### Scenario: Registro das execuções ausente
- **WHEN** `data/consulta_bases.json` não existe e toda citação de sondagem da prosa resolve
  no bloco de resultados da base
- **THEN** nenhuma citação de sondagem reprova; a falta do registro das execuções é problema
  do registro, relatado por ele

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
- **THEN** `dados conferir` reprova a WoS, nomeando o arquivo, o campo e a falta do
  identificador, e as demais bases não são afetadas

#### Scenario: Citação em prosa
- **WHEN** `[prosa] notas_execucao` da Scopus diz "medido, ver `data/consulta_bases.json`"
- **THEN** `dados conferir` reprova a Scopus pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Base trocada na citação
- **WHEN** a prosa da ERIC cita `BD1/sonda-near`
- **THEN** `dados conferir` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-12-02`, na forma de resultado de sondagem
- **THEN** esta exigência não a procura no registro das execuções: a citação resolve no
  `sondagens.toml` da WoS, e a falta ou a presença dela no registro das execuções não muda o
  resultado

#### Scenario: Execução citada inexistente
- **WHEN** a prosa da Scopus cita `BD2/sonda-w5` e o registro das execuções não tem esse
  `id` em BD2
- **THEN** `dados conferir` reprova a Scopus, nomeando a referência ausente

#### Scenario: Execução citada só no arquivo de sondagens
- **WHEN** a prosa da Scopus cita `BD2/sonda-w5`, o bloco de resultados da Scopus tem um
  resultado com esse `id` e o registro das execuções não
- **THEN** `dados conferir` reprova a Scopus: a citação de execução não resolve no bloco de
  sondagens

#### Scenario: Registro ausente
- **WHEN** a prosa cita uma execução e `data/consulta_bases.json` não existe
- **THEN** `dados conferir` reprova aquela base pela citação sem lastro, além de relatar o
  arquivo ausente

#### Scenario: Elemento não verificado
- **WHEN** o elemento tem situação `nao_verificado` e nenhuma prosa cita o registro
- **THEN** essa dimensão não reprova

#### Scenario: Citação válida
- **WHEN** a prosa da WoS cita `BD1/sonda-near` e o registro das execuções tem esse `id` em
  `bases.BD1.execucoes`
- **THEN** essa dimensão não reprova
