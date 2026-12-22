## MODIFIED Requirements

### Requirement: Autoteste prova a reprovação por base
O autoteste SHALL injetar, um de cada vez, um defeito no procedimento de busca de uma única base — termo que
só consta do quadro, referência a conjunto `#n` no bloco executado e termo defasado em
relação à seção 3 —, exigindo que a conferência dessa base reprove e que a das demais não
reprove.

#### Scenario: Defeito só na BRAPCI
- **WHEN** o autoteste devolve ao procedimento de busca da BRAPCI um termo que só consta do quadro
- **THEN** a conferência da BRAPCI reprova e as das demais bases passam; outro resultado
  faz o autoteste falhar

#### Scenario: Conjunto devolvido ao bloco
- **WHEN** o autoteste troca o bloco da geral de uma base por um bloco que referencia `#n`
- **THEN** a conferência daquela base reprova e as das demais passam

#### Scenario: Bloco defasado em uma base
- **WHEN** o autoteste troca um termo do bloco executado de uma base por termo fora das
  facetas declaradas
- **THEN** a conferência daquela base reprova e as das demais passam

### Requirement: Expressão executada é bloco literal
Os blocos das expressões que se executam — a geral e as complementares com execução direta — SHALL
ser submetidos como estão. Nenhum desses blocos SHALL referenciar conjunto de busca `#n`;
referência MUST reprovar a conferência daquela base, nomeando base e expressão.

#### Scenario: Bloco composto por conjuntos
- **WHEN** o bloco da geral da WoS é `#5 AND (#3 OR #4) AND PY=(2017-2026)`
- **THEN** a conferência da WoS reprova, nomeando a geral e a referência a conjunto, e as
  demais bases não são afetadas

#### Scenario: Bloco literal
- **WHEN** todos os blocos das expressões que se executam se submetem
  como estão, sem `#n`
- **THEN** essa dimensão não reprova nenhuma base

#### Scenario: Expressão derivada sem bloco
- **WHEN** uma complementar derivada localmente não tem bloco no procedimento de busca
- **THEN** a ausência não reprova, porque a expressão não se executa

### Requirement: Expressão derivada não leva bloco
Expressão derivada que não se executa MUST NOT ter bloco na forma padrão; bloco presente
MUST reprovar a conferência daquela base, nomeando a expressão derivada. A forma longa
declarada é representação não executada e não entra nessa conferência.

#### Scenario: Bloco em expressão derivada
- **WHEN** uma complementar derivada localmente traz um bloco cercado na forma padrão
- **THEN** a conferência daquela base reprova, nomeando a expressão derivada, e as demais
  não são afetadas

### Requirement: Termos do bloco conferem com as facetas declaradas
O conjunto de termos de cada bloco de expressão que se executa SHALL ser o das
strings das facetas que a expressão declara. Operador, campo e valor de filtro MUST NOT
contar como termo. Termo ausente ou termo estranho MUST reprovar a conferência daquela
base, nomeando expressão e termo.

#### Scenario: Bloco defasado por emenda na seção 3
- **WHEN** um termo da STR3 é alterado e o bloco da geral mantém o termo anterior
- **THEN** a conferência daquela base reprova, nomeando o termo ausente e o termo que
  deixou de ser vigente

#### Scenario: Termo estranho no bloco
- **WHEN** um bloco traz termo que não consta de nenhuma faceta declarada nem de filtro
- **THEN** a conferência daquela base reprova, nomeando o termo

#### Scenario: Valor de filtro não é termo
- **WHEN** o bloco traz `DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")`
- **THEN** os valores do filtro não contam como termos estranhos

#### Scenario: Operador de proximidade não é termo
- **WHEN** o bloco traz `NEAR/5` ou `W/5` entre grupos de termos
- **THEN** o operador não conta como termo estranho

### Requirement: Consulta acima do teto reprova a base
Com teto numérico, a conferência SHALL medir o comprimento, em caracteres, de cada consulta
executável da base e MUST reprovar só aquela base quando alguma passar do teto, nomeando a
expressão, a consulta, o comprimento e o teto. Consulta executável é cada bloco das
expressões da seção 4, salvo a forma longa e o bloco rotulado como não executado, e cada
consulta da forma curada. Com `nenhum`, a conferência SHALL relatar, sem reprovar, a maior
consulta executável da base, nomeando a expressão e o comprimento; o rótulo da consulta SHALL
aparecer só quando difere do número da expressão.

#### Scenario: Consulta acima do teto
- **WHEN** o procedimento de busca da ERIC declara `teto de caracteres | 1400` e a consulta 4a2 tem 1.450
  caracteres
- **THEN** `buscas validar` reprova a ERIC, nomeando a geral, a consulta `<n>a2`, 1450 e 1400; as demais
  bases não são afetadas

#### Scenario: Consulta no limite
- **WHEN** a maior consulta da base tem exatamente o comprimento do teto declarado
- **THEN** essa dimensão não reprova

#### Scenario: Sem teto
- **WHEN** o procedimento de busca da Scopus declara `teto de caracteres | nenhum`
- **THEN** `buscas validar` relata a maior consulta da Scopus com o comprimento, e o código não
  muda por esse relato

#### Scenario: Rótulo igual ao número da expressão
- **WHEN** a maior consulta da WoS é o bloco da geral, de rótulo igual ao número dela
- **THEN** o relato nomeia a geral e o comprimento, e não traz o rótulo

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
  `[cobertura]` do `estrategia.toml` e `reducao` do arquivo de termos (`[protocolo] termos`), os blocos compostos pelo gerador e
  `[[curadas]]`

#### Scenario: Campo declarado, não inferido
- **WHEN** o `estrategia.toml` da ERIC declara FCT1 no campo `title`
- **THEN** a conferência trata FCT1 da ERIC como campo `title`, sem ler o prefixo do bloco

#### Scenario: Invariante protege contra gerador errado
- **WHEN** o autoteste faz o compositor omitir um termo da STR3 no bloco da geral de uma base
- **THEN** a conferência "Termos do bloco conferem com as facetas declaradas" reprova só
  aquela base

### Requirement: Composição da base segue o protocolo
As facetas de cada expressão no procedimento de busca SHALL ser as que a composição lida do protocolo
determina, e a expressão executada pela base SHALL ser a geral que o protocolo declara.

#### Scenario: Base executa outra expressão
- **WHEN** o procedimento de busca executa uma expressão diferente da geral declarada no protocolo
- **THEN** a conferência daquela base reprova, nomeando as duas

### Requirement: Verificação por medição remete a execução registrada
Toda citação de execução ou de sondagem na fonte do procedimento SHALL ter a forma `BDn/<id>`
(no texto, `(BDn/<id>)`), com o `BDn` da própria base. Isso vale para o texto dos campos de
`[prosa]` e dos demais campos. Também SHALL estar nessa forma toda menção ao `execucoes.toml`
da pasta da base.

A citação cujo `id` não tem a forma de resultado de sondagem que a gramática declara é
citação de execução, e SHALL resolver só nas `[[execucoes]]` do `execucoes.toml` da base
(`[execucao] buscas`); ela MUST NOT ser procurada no bloco de resultados das sondagens. A
citação de sondagem resolve no `sondagens.toml` da base (`sondagens-por-base` e "Citação de
sondagem resolve no arquivo de sondagens").

A conferência dos arquivos alimentados MUST reprovar, só naquela base, nomeando o arquivo, o
campo ou a linha e a referência, nestes casos:
- falta o identificador;
- o `BDn` é de outra base;
- o `id` de execução não existe nas `[[execucoes]]` do `execucoes.toml` da base.

#### Scenario: Citação sem identificador de execução
- **WHEN** `[prosa] notas_sintaxe` da WoS diz "medido em (BD1)", sem o `id`
- **THEN** `buscas validar` reprova a WoS, nomeando o arquivo, o campo e a falta do
  identificador, e as demais bases não são afetadas

#### Scenario: Citação em prosa
- **WHEN** `[prosa] notas_execucao` da Scopus diz "medido, ver o `execucoes.toml` da base"
- **THEN** `buscas validar` reprova a Scopus pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Base trocada na citação
- **WHEN** a prosa da ERIC cita `BD1/EX2-near`
- **THEN** `buscas validar` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-12-02`, na forma de resultado de sondagem
- **THEN** esta exigência não a procura no registro das execuções: a citação resolve no
  `sondagens.toml` da WoS, e a falta ou a presença dela no registro das execuções não muda o
  resultado

#### Scenario: Execução citada inexistente
- **WHEN** a prosa da Scopus cita `BD2/EX3-w5` e o registro das execuções não tem esse
  `id` em BD2
- **THEN** `buscas validar` reprova a Scopus, nomeando a referência ausente

#### Scenario: Execução citada só no arquivo de sondagens
- **WHEN** a prosa da Scopus cita `BD2/EX3-w5`, o bloco de resultados da Scopus tem um
  resultado com esse `id` e o registro das execuções não
- **THEN** `buscas validar` reprova a Scopus: a citação de execução não resolve no bloco de
  sondagens

#### Scenario: Registro ausente
- **WHEN** a prosa cita uma execução e o `execucoes.toml` da base não existe
- **THEN** `buscas validar` reprova aquela base pela citação sem lastro

#### Scenario: Elemento não verificado
- **WHEN** o elemento tem situação `nao_verificado` e nenhuma prosa cita o registro
- **THEN** essa dimensão não reprova

#### Scenario: Citação válida
- **WHEN** a prosa da WoS cita `BD1/EX2-near` e o `execucoes.toml` da base
  tem esse `id` em `[[execucoes]]`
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
- **THEN** `buscas validar` reprova a ERIC, nomeando a declaração e o elemento sem
  medição; as demais bases não são afetadas

#### Scenario: Lematização medida
- **WHEN** a fonte declara `plural = "pela lematização"` e o elemento de `lematizacao`, sem
  `idioma`, é `medicao` com `citacao = "BD3/EX4-plural"`
- **THEN** essa dimensão não reprova em `buscas validar`, porque a medição vale para
  todos os idiomas, e a existência de `BD3/EX4-plural` é conferida por `buscas validar`

#### Scenario: Lematização medida num idioma só
- **WHEN** a fonte da WoS declara en `pela lematização`, e o elemento de `lematizacao` com
  `idioma = "en"` é `medicao` com `citacao = "BD1/sd5-2026-12-02"`
- **THEN** essa dimensão não reprova em `buscas validar`, e a existência da citação é
  conferida por `buscas validar`

#### Scenario: Plural explícito
- **WHEN** a fonte declara `plural = "explícito"`
- **THEN** a situação dos elementos de `lematizacao` não reprova
