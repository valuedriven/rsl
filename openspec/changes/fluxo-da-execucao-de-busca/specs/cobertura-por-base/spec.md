# Spec Delta

## MODIFIED Requirements

### Requirement: Verificação por medição remete a execução registrada
Toda citação de execução ou de sondagem na fonte do procedimento SHALL ter a forma `BDn/<id>`
(no texto, `(BDn/<id>)`), com o `BDn` da própria base. Isso vale para os campos `citacao` e
para o texto dos fragmentos e dos demais campos. Também SHALL estar nessa forma toda menção
ao arquivo de registro das execuções.

A citação cujo `id` não tem a forma de resultado de sondagem que a gramática declara é
citação de execução, e SHALL resolver só em `bases.BDn.execucoes` do registro das execuções
(`[dados] registro`); ela MUST NOT ser procurada no arquivo de sondagens. A citação de
sondagem resolve no arquivo de sondagens (`sondagens-por-base` e "Citação de sondagem
resolve no arquivo de sondagens").

A conferência dos arquivos alimentados MUST reprovar, só naquela base, nomeando a fonte, o
campo ou a linha e a referência, nestes casos:
- falta o identificador;
- o `BDn` é de outra base;
- o `id` de execução não existe em `bases.BDn.execucoes` do registro das execuções.

#### Scenario: Citação sem identificador de execução
- **WHEN** o elemento "`NEAR/x` entre grupos" da WoS tem `situacao = "medicao"` e
  `citacao = "BD1"`
- **THEN** `dados conferir` reprova a WoS, nomeando o elemento e a falta do identificador, e
  as demais bases não são afetadas

#### Scenario: Citação em prosa
- **WHEN** `notas_execucao.md` da Scopus diz "medido, ver `data/execucoes.json`"
- **THEN** `dados conferir` reprova a Scopus pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Base trocada na citação
- **WHEN** um elemento de `[[sintaxe]]` da ERIC tem `citacao = "BD1/sonda-near"`
- **THEN** `dados conferir` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Citação de sondagem registrada
- **WHEN** um elemento da WoS cita `BD1/sd1-2026-12-02`, na forma de resultado de sondagem
- **THEN** esta exigência não a procura no registro das execuções: a citação resolve no
  arquivo de sondagens, e a falta ou a presença dela no registro das execuções não muda o
  resultado

#### Scenario: Execução citada inexistente
- **WHEN** a fonte da Scopus cita `BD2/sonda-w5` e o registro das execuções não tem esse
  `id` em BD2
- **THEN** `dados conferir` reprova a Scopus, nomeando a referência ausente

#### Scenario: Execução citada só no arquivo de sondagens
- **WHEN** a fonte da Scopus cita `BD2/sonda-w5`, o arquivo de sondagens tem uma entrada com
  esse `id` em BD2 e o registro das execuções não
- **THEN** `dados conferir` reprova a Scopus: a citação de execução não resolve no arquivo
  de sondagens

#### Scenario: Registro ausente
- **WHEN** a fonte cita uma execução e `data/execucoes.json` não existe
- **THEN** `dados conferir` reprova aquela base pela citação sem lastro, além de relatar o
  arquivo ausente

#### Scenario: Elemento não verificado
- **WHEN** o elemento tem `situacao = "nao_verificado"` e não cita o registro
- **THEN** essa dimensão não reprova

#### Scenario: Citação válida
- **WHEN** a fonte da WoS cita `BD1/sonda-near` e o registro das execuções tem esse `id` em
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
- **WHEN** o autoteste roda sem `data/execucoes.json`
- **THEN** os casos desta exigência constam como não executados e não contam como
  resultado esperado
